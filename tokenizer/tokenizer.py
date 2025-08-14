import os
import re
import pandas as pd
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from langdetect import detect, LangDetectException
import langcodes

# Repository directory where crawled HTML files are stored
REPO_BASE = './data/repository'
TOKENIZED_DIR = './data/tokenized_output'

# Function to find corresponding CSV file for a given repository
def find_csv_for_repo(repo_name):
    csv_file = os.path.join(REPO_BASE, f"{repo_name}_report.csv")
    normalized_csv_file = os.path.normpath(csv_file)  # Normalize the path
    print(f"Checking for CSV file: {normalized_csv_file}")
    return normalized_csv_file if os.path.exists(normalized_csv_file) else None

# Load language mapping from CSV
def load_language_mapping(csv_file):
    if not csv_file:
        return {}
    df = pd.read_csv(csv_file)
    if 'url' in df.columns and 'language' in df.columns:
        df['normalized_url'] = df['url'].apply(lambda x: urlparse(x).netloc.replace('.', '_') + urlparse(x).path.replace('/', '_'))
        return dict(zip(df['normalized_url'], df['language']))
    return {}

# Function to extract text from HTML and detect language
def extract_text_and_detect_language(file_path: str, language_mapping: dict, normalized_file_name: str) -> tuple:
    """Extracts text from an HTML file and detects its language."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return "", 'unknown'

    soup = BeautifulSoup(html_content, 'html.parser')

    # Extract the language from the HTML tag
    html_lang = soup.html.get('lang', None)

    # Use the language from the HTML file if present
    if html_lang:
        language = html_lang
    else:
        # If not found, check the language mapping from the CSV
        language = language_mapping.get(normalized_file_name, 'unknown')

    # If no language in CSV mapping, use langdetect to detect the language from content
    if language == 'unknown':
        try:
            text = soup.get_text()
            detected_language = detect(text)
            language = detected_language
        except LangDetectException:
            language = 'unknown'

    # Map the detected language code to its full name
    if language != 'unknown':
        language = langcodes.Language.get(language).display_name()

    # Remove unwanted elements (script, style)
    for script in soup(["script", "style"]):
        script.extract()

    text = soup.get_text()
    tokens = re.findall(r'\b\w+\b', text)  # Tokenization: Keep only alphanumeric words
    return " ".join(tokens), language

# Process crawled data
def process_crawled_data():
    """Processes all crawled HTML files and saves tokenized text to .txt files."""
    if not os.path.exists(TOKENIZED_DIR):
        os.makedirs(TOKENIZED_DIR)
    
    for repo_name in os.listdir(REPO_BASE):
        repo_path = os.path.join(REPO_BASE, repo_name)
        if not os.path.isdir(repo_path):
            continue
        
        csv_file = find_csv_for_repo(repo_name)
        language_mapping = load_language_mapping(csv_file)
        
        for root, _, files in os.walk(repo_path):
            for file in files:
                if file.endswith('.html'):
                    file_path = os.path.join(root, file)
                    normalized_file_name = file.replace('.html', '')
                    
                    tokens, language = extract_text_and_detect_language(file_path, language_mapping, normalized_file_name)
                    
                    if tokens:
                        # Add dollar sign ($) before language name
                        output_file = os.path.join(TOKENIZED_DIR, f"{normalized_file_name}${language}.txt")
                        
                        with open(output_file, 'w', encoding='utf-8') as f:
                            f.write(f"Language: {language}\n")  
                            f.write(tokens)

                        print(f"Tokenized content saved to: {output_file}")