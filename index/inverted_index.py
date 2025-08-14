import json

DATA_PATH = './data'
INDEX_PATH = f'{DATA_PATH}/index.json'

class InvertedIndex:
    def __init__(self, existing_index=None):
        """ Initialize the inverted index. """
        self.index = existing_index if existing_index else {}
    
    def create_index(self, document_words: list[str]):
        """Create an inverted index from a list of documents."""
        for doc_id, doc_metadata in document_words.items():
            self.add_document(doc_id, doc_metadata['text'])
        self.__save_index()
            
    def load_index(self):
        """Load the inverted index from a JSON file."""
        self.__load_index()
    
    def add_document(self, doc_id, text):
        """Add a document to the inverted index."""
        for word in text.split():
            # Clean the word: lowercase, remove punctuation
            word = word.lower()
            word = ''.join(char for char in word if char.isalnum())
            
            if word not in self.index:
                self.index[word] = []
            if doc_id not in self.index[word]:
                self.index[word].append(doc_id)
            
    def search(self, word):
        """Search for a word in the inverted index."""
        return self.index.get(word, [])
    
    ## Private methods ##
    def __save_index(self):
        """Save the inverted index to a JSON file."""
        with open(INDEX_PATH, 'w') as file:
            json.dump(self.index, file, indent=4)
        print(f"Index saved to {INDEX_PATH}")
        
    def __load_index(self):
        """Load the inverted index from a JSON file."""
        try:
            with open(INDEX_PATH, 'r') as file:
                self.index = json.load(file)
            print(f"Index loaded from {INDEX_PATH}")
        except FileNotFoundError:
            print(f"No existing index found at {INDEX_PATH}. Starting fresh.")
            self.index = {}
    