from nltk.stem.snowball import SnowballStemmer
import os, sys

sys.path.append(os.path.abspath('../index'))
from inverted_index import InvertedIndex

# Function to return relevant documents from a user's query
# parameters: 
# List query: list containing each individual word in user's query as strings (stemmed)
# InvertedIndex inverted_index: inverted index, an object which contains list of words and relevant documents
# output:
# List final_documents: list containing final relevant documents
def search_query(query, inverted_index):
    # traverse through each query word and for each word:
    #   get the list of all documents which are relevant and convert to a list
    #   if its the first word in the list continue
    #   else intersect the set with the previous set and store in a var called final_set
    # return the final set of documents as a list

    flag = True
    final_documents = ()
    for word in query:
        if flag:
            flag = False
            final_documents = set(inverted_index.search(word))
            continue

        relevant_documents = set(inverted_index.search(word))
        final_documents = final_documents.intersection(relevant_documents)
        
    
    return list(final_documents)

# Function to stem all the words in the user's query
# parameters: 
# List query: list containing each individual word in user's query as strings
# output:
# List stemmed_query: list containing each individual stemmed word as strings
def stem_query(query):
    snowball_stemmer = SnowballStemmer("english")

    stemmed_query = [snowball_stemmer.stem(word) for word in query]
    
    return stemmed_query


# Command Line Interface
def CLI():
    # user enters their query in the command line
    print("Please enter your query: ", end="")

    # store the user's query as a string
    user_query = str(input())

    # seperate the user's query into a list of each individual word
    user_query = user_query.split(" ")

    # apply the stemmer on each word
    user_query_stemmed = stem_query(user_query)

    # create inverted index instance
    inverted_index = InvertedIndex()

    # load the inverted index with the existing json file
    inverted_index.load_index()

    # search inverted index for relevant documents
    relevant_documents = search_query(user_query_stemmed, inverted_index)

    print("Relevant results are: ", end="")

    for doc in relevant_documents:
        print(f"{doc} ", end="")


CLI()