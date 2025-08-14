from nltk.stem.snowball import SnowballStemmer
import os, re

# create a snowball stemmer object
snowball_stemmerEN = SnowballStemmer("english")
snowball_stemmerFR = SnowballStemmer("french")
snowball_stemmerGE = SnowballStemmer("german")

language_mapper = {"English": snowball_stemmerEN, "French": snowball_stemmerFR, "German": snowball_stemmerGE}

# Location of tokenized documents
TOKENIZED_DIR = './data/tokenized_output'

# Location of the stemmed tokens
STEMMED_DIR = './data/stemmed_output'

"""
Traverse through the tokenized documents directory and for each document apply the stemmer.
Return the new stemmed documents and store them in a new dir called stemmed_output
"""

"""
Go through the tokenized_output dir and for each text file:
    Grab and store the name
    Read through the document and store the tokens in a list
    Call a function to stem the list
"""
def read_tokenized_output():
    # If the tokenized directory does not exist raise an error
    try:
        for name in os.listdir(TOKENIZED_DIR):
            pattern = r'\$(.*?)\.' 

            language = re.findall(pattern, name)[0]

            with open(os.path.join(TOKENIZED_DIR, name)) as f:
                # name of the tokenized document
                document_name = f"./{STEMMED_DIR}/{name}"
                # tokens (list)
                document_tokens = f.read().split()

                # call the stemmer
                stemmer(document_name, document_tokens, language)

        print("Success")
                
    except:
        print("Directory not found")

"""
Parameters: String name of the original tokenized document
List contains all the tokens of the tokenized document

Create a new txt file and store all of the stemmed tokens in the stemmed directory
"""
def stemmer(docName, docTokens, language):
    # If the stemmed directory does not exist, make it
    if not os.path.exists(STEMMED_DIR):
        os.makedirs(STEMMED_DIR)

    snowball_stemmer = language_mapper[language]

    stemmed_tokens = [snowball_stemmer.stem(docToken) for docToken in docTokens]


    with open(docName, 'w') as fp:
        fp.truncate(0)
        for stemmed_token in stemmed_tokens:
            fp.write(f"{stemmed_token} ")
        