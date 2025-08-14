
import json
import logging
import os
from inverted_index import InvertedIndex

# Set up logging
logging.basicConfig(
    format='[%(asctime)s] %(message)s', 
    level=logging.INFO, 
    datefmt='%Y-%m-%d %H:%M:%S'
)

DATA_PATH = './data'
STEMMED_PATH = f'{DATA_PATH}/stemmed_output'
INDEX_OUTPUT_PATH = f'{DATA_PATH}/indexed_output'

# Check if the index directory exists
if not os.path.exists(INDEX_OUTPUT_PATH):
    os.makedirs(INDEX_OUTPUT_PATH)

def init_documents() -> dict[str, str]:
    """ Get documents, assigns it an id, and fetches its text to be indexed. """
    documents = {}
    
    # Fetch list of file names in the stemmed directory
    for doc_num, file_name in enumerate(os.listdir(STEMMED_PATH)):
        # Create a document ID
        doc_id = f'doc_{doc_num}'
        
        # Read the content of the file
        with open(os.path.join(STEMMED_PATH, file_name), 'r', encoding='utf-8') as f:
            # Split the content into words
            text = f.read().split()
            
            # Language specifications are stored in the first two words
            language = text[1]
            document_text = ' '.join(text[2:])
        
        # Store the document ID and its text
        doc_metadata = {
            'language': language,
            'text': document_text
        }
        documents[doc_id] = doc_metadata
        
        # Write to json file
        with open(os.path.join(INDEX_OUTPUT_PATH, f'{doc_id}.json'), 'w', encoding='utf-8') as json_file:
            json.dump(doc_metadata, json_file, indent=4)
            
    return documents
        
def main() -> None:
    """
    Main function to create an index.
    """
    logging.info("Initializing documents...")
    documents = init_documents()
    
    logging.info("Creating index...")
    index = InvertedIndex()
    index.create_index(documents)
    
if __name__ == "__main__":
    main()