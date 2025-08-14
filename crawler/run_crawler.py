
from crawler import Crawler


def main():
    # Example seed URLs in different languages
    urls = [
        "https://en.wikipedia.org/wiki/History_of_the_Internet", 
        "https://en.wikipedia.org/wiki/Artificial_intelligence", 
        "https://en.wikipedia.org/wiki/World_War_II", 
        "https://en.wikipedia.org/wiki/Climate_change", 
        "https://en.wikipedia.org/wiki/Human_brain", 
    ]
    crawler = Crawler(urls, webpages=500, clean=True, disable_language=True)
    
    # Start crawling
    crawler.crawl()
    
    # Create separate reports
    crawler.create_report()

if __name__ == "__main__":
    main()