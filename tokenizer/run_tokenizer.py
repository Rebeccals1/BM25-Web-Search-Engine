
from tokenizer import process_crawled_data
from stemmer import read_tokenized_output

def main() -> None:
    # Run tokenizer
    process_crawled_data()
    
    # Run stemmer
    read_tokenized_output()

if __name__ == "__main__":
    main()