
# Native imports
import csv
import time
import os
import logging
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

# 3rd party imports
from bs4 import BeautifulSoup
from lingua import LanguageDetectorBuilder, Language
import requests

# Set up logging
logging.basicConfig(
    format='[%(asctime)s] %(message)s', 
    level=logging.INFO, 
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Create a language detector
detector = LanguageDetectorBuilder.from_all_languages().build()

# Repo dir
REPO = './data/repository'

# Controls
MAX_OUTLINKS = 50 # <- Max outlinks per page, None for no limit
SLEEP_TIME = 1 # <- Time to sleep between requests
MAX_RETRY = 3 # <- Max retries for failed requests

class Crawler:
    def __init__(self, url_seeds: list, webpages: int = 50, clean: bool = False, disable_language: bool = False) -> None:
        self.urls = url_seeds    # Base seed url
        self.webpages = webpages # Number of pages to crawl
        self.clean = clean       # Clean repository flag
        self.disable_language = disable_language
        
        # Restrictions on domains to crawl
        self.domain_restrictions = [urlparse(url).netloc for url in url_seeds]

        self.__url_cache = {} # Cache of url data
        self.__visited_urls = set() # Visited urls
        self.robot_parsers = {}  # Store `robots.txt` rules per domain
        
        # Initialize crawler
        self.__initialize_crawler()

    def crawl(self) -> None:
        """ Main access point to the crawler."""
        logging.info(f"Starting crawl with seeds: {self.urls}")
        
        # Calculate the number of pages to crawl per seed
        pages_per_seed = self.webpages // len(self.urls) if len(self.urls) > 0 else 0
        
        # For now, use a single-threaded approach as requested
        for seed_url in self.urls:
            # Create a directory for this seed URL
            seed_dir = self.__create_seed_directory(seed_url)
            self.__crawl_seed(seed_url, seed_dir, pages_per_seed)
            
        logging.info(f"Crawl complete. Visited {len(self.__visited_urls)} pages.")

    def create_report(self) -> None:
        """Creates a separate report for each seed URL."""
        logging.info("Creating reports for each seed...")

        for seed_url in self.urls:
            safe_domain = urlparse(seed_url).netloc.replace('.', '_')
            filename = f"{REPO}/{safe_domain}_report.csv"
            os.makedirs(os.path.dirname(filename), exist_ok=True)

            report = []
            if seed_url in self.__url_cache:
                # Extract data from cache
                outlinks = self.__url_cache.get(seed_url, {}).get('outlinks', [])
                language = self.__url_cache.get(seed_url, {}).get('language')
                
                for outlink in outlinks:
                    report.append(outlink + [language.name.lower() if language else None])

            with open(filename, "w", newline='') as f:
                write = csv.writer(f)
                write.writerow(['url', 'outlinks', 'language'])
                write.writerows(report)

            logging.info(f"Report created successfully at {filename}")
    
    ## Private methods ##
    def __initialize_crawler(self) -> None:
        """ Initializes the crawler. """
        logging.info("Initializing crawler...")
        
        # Initialize the cache
        for url in self.urls:
            logging.info(f"Initializing cache for seed {url}...")
            self.__url_cache[url] = {
                'outlinks': [],
                'language': self.__check_language(self.__fetch_url(url))  # Initial language check,
            }
            
        # Clean repository if requested
        if self.clean:
            for seed_url in self.urls: self.__clean_repository(seed_url)
    
    def __clean_repository(self, seed_url: str) -> None:
        """ Cleans the repository by removing old data. """
        logging.info(f"Cleaning repository for seed {seed_url}...")
        
        # Extract domain from the seed URL to use as directory name
        domain = urlparse(seed_url).netloc
        safe_domain = domain.replace('.', '_')
        
        # Path to the seed's directory
        seed_dir = os.path.join(REPO, safe_domain)
        
        # Check if directory exists before trying to clean it
        if os.path.exists(seed_dir):
            for filename in os.listdir(seed_dir):
                file_path = os.path.join(seed_dir, filename)
                if os.path.isfile(file_path):
                    try:
                        os.remove(file_path)
                        logging.info(f"Deleted file: {file_path}")
                    except Exception as e:
                        logging.error(f"Error deleting {file_path}: {str(e)}")
        else:
            logging.info(f"Directory {seed_dir} does not exist, nothing to clean")
    
    def __create_seed_directory(self, seed_url: str) -> str:
        """ Create and return a directory path for a seed URL. """  
        # Extract domain from the seed URL to use as directory name
        domain = urlparse(seed_url).netloc
        safe_domain = domain.replace('.', '_')
        
        # Create a unique directory for this seed
        seed_dir = os.path.join(REPO, safe_domain)
        os.makedirs(seed_dir, exist_ok=True)
        
        logging.info(f"Created directory for seed {seed_url}: {seed_dir}")
        return seed_dir
    
    def __crawl_seed(self, seed_url: str, seed_dir: str, pages_per_seed: int) -> None:
        """ Crawls a seed url and its outlinks. """
        to_visit = [seed_url]
        pages_crawled = 0
        
        while to_visit and pages_crawled < pages_per_seed:
            # Get the next URL to process
            current_url = to_visit.pop(0)
            
            # Skip if already visited
            if current_url in self.__visited_urls:
                logging.info(f"Already crawled {current_url}, skipping...")
                continue
                
            logging.info(f"Crawling {current_url}...")
            
            # Fetch the url
            html = self.__fetch_url(current_url)
            if not html:
                logging.warning(f"Failed to fetch {current_url}")
                continue
            
            # Mark as visited
            self.__visited_urls.add(current_url)
            
            # Check language of the page
            language = self.__check_language(html)
            seed_language = self.__url_cache.get(seed_url, {}).get('language')
            
            if not self.disable_language and seed_language and language != seed_language:
                logging.info(f"Skipping {current_url} - language mismatch ({language} vs {seed_language})")
                continue
            
            # Parse outlinks
            outlinks = self.__parse_outlinks(current_url, html)
            
            # Filter through the outlinks
            for link in outlinks:
                if not self.__should_visit(link) or link in self.__visited_urls:
                    outlinks.remove(link)
            
            # Limit the number of outlinks if specified
            if MAX_OUTLINKS is not None:
                outlinks = outlinks[:MAX_OUTLINKS]
                
            logging.info(f"Found {len(outlinks)} outlinks for {current_url}")
            
            # Update cache with outlinks
            self.__url_cache[seed_url].get('outlinks').append([current_url, len(outlinks)])
            
            # Add new outlinks to visit queue
            to_visit.extend(outlinks)
            
            # Save HTML content to the seed's directory
            self.__save_html(current_url, html, seed_dir)
            pages_crawled += 1
                
            time.sleep(SLEEP_TIME)

    def __obey_robots(self, url: str) -> bool:
        """Checks if a URL is allowed to be crawled based on robots.txt rules."""
        parsed_url = urlparse(url)
        domain = f"{parsed_url.scheme}://{parsed_url.netloc}"
    
        if domain not in self.robot_parsers:
            robots_url = f"{domain}/robots.txt"
            logging.info(f"Checking robots.txt for {domain} at {robots_url}")
            self.robot_parsers[domain] = RobotFileParser()
            self.robot_parsers[domain].set_url(robots_url)
            try:
                self.robot_parsers[domain].read()
            except:
                logging.warning(f"Could not read robots.txt from {robots_url}")

        return self.robot_parsers[domain].can_fetch("*", url)
    
    def __should_visit(self, url: str) -> bool:
        """Check if URL should be visited based on domain restrictions."""
        parsed_url = urlparse(url)
        flag = any(domain in parsed_url.netloc for domain in self.domain_restrictions)
        
        if not flag:
            logging.info(f"Skipping {url} due to domain restrictions")
            return False
        elif not self.__obey_robots(url):
            logging.info(f"Skipping {url} due to robots.txt restrictions")
            return False
        
        return flag
                    
    def __fetch_url(self, url: str) -> str:
        """ Fetches the content of a URL. """
        retries = 0
        
        while retries < MAX_RETRY:
            try:
                headers = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36' }
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    return response.text
                else:
                    logging.warning(f"Failed to fetch {url}: HTTP {response.status_code}")
                
                # Increment retry count and wait before retrying 
                retries += 1
                time.sleep(SLEEP_TIME + retries)
            except Exception as e:
                logging.error(f"Error fetching {url}: {str(e)}")
        
        return None
    
    def __parse_outlinks(self, base_url: str, html: str) -> list[str]:
        """ Parses the HTML content of a page for outlinks. """
        if not html:
            return []
            
        soup = BeautifulSoup(html, features="html.parser")
        
        urls = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            
            # Skip empty links, javascript, anchors, etc.
            if not href or href.startswith(('javascript:', 'mailto:', 'tel:', '#')):
                continue
                
            # Convert relative URLs to absolute
            absolute_url = urljoin(base_url, href)
            
            # Filter URLs based on domain restrictions
            if self.__should_visit(absolute_url):
                urls.append(absolute_url)
        
        return urls
    
    def __save_html(self, url: str, html: str, seed_dir: str) -> None:
        """ Saves the HTML content of a page to the seed's directory. """
        # Create a safe filename from the URL
        safe_url = url.replace('://', '_').replace('/', '_').replace(':', '_')
        
        logging.info(f"Saving HTML content for {url} to {seed_dir}")
        
        # Save HTML content to the seed's directory
        file_path = os.path.join(seed_dir, f"{safe_url}.html")
        with open(file_path, "w", encoding='utf-8') as f:
            f.write(html)
        
    def __check_language(self, text: str) -> Language:
        if not text:
            return None
            
        try:
            results = detector.compute_language_confidence_values(text)
            language = results[0].language if results else None
            return language
        except Exception as e:
            logging.error(f"Error detecting language: {str(e)}")
            return None