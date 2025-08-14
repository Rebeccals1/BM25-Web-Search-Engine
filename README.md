# CS 4250: Web Search & Recommender Systems  
**Assignment 1 & Assignment 2**

## 👥 Team Members
- **Caleb Ng (CN)**
- **Jonah Lysne (JL)**
- **Iker Goni (IG)**
- **Rebecca Smith (RS)**
- **Andy Nguyen (AN)**

---

## 📌 Overview
This repository contains projects from CS 4250 focusing on **web crawling, text processing, and information retrieval**.  
The work spans from ethical web crawlers to retrieval systems using **BM25**, **PageRank**, and a **combined ranking approach**.

---

## 📝 Assignment 1

### **Web Crawling**
- Built in **Python** using `requests`, `beautifulsoup4`, and `lingua`
- Respects domain restrictions & robots.txt
- Supports max outlink limits, retries, and sleep intervals
- Stores HTML and outlink CSVs for each seed URL

### **Tokenization & Stemming**  
**Contributor:** Rebecca Smith  
- Tokenizes visible text, detects language, and stores structured `.txt` files  
- Uses **NLTK Snowball Stemmer** for multilingual stemming  

### **Text Analysis**
- **Zipf’s Law:** Confirms natural language slope ≈ -1  
- **Heap’s Law:** Shows vocabulary growth slows as text size increases  

---

## 📝 Assignment 2

### **Crawling & Indexing**  
**Contributor:** Jonah Lysne  
- Refactored crawler, collected **500 Wikipedia pages**  
- Built inverted index (JSON) from stemmed tokens  

### **Simple Retrieval**  
**Contributor:** Iker Goni  
- CLI boolean retrieval (**AND** queries) using inverted index  

### **BM25 Search Engine**  
**Contributor:** Rebecca Smith  
- Flask web app for BM25-ranked search  
- Highlights matching snippets, supports pagination  

### **PageRank**  
**Contributor:** Caleb Ng  
- Built web graph from outlinks  
- Used power iteration to rank pages, displayed Top 100  

### **Combined Ranking (BM25 + PageRank)**  
**Contributor:** Andy Nguyen  
- Combines BM25 relevance with PageRank authority for balanced results  

---

## 📂 Project Structure
#### .
#### ├── assignment1/
#### │ ├── crawler/
#### │ ├── tokenizer/
#### │ ├── stemmer/
#### │ ├── analysis/
#### │ └── data/
#### ├── assignment2/
#### │ ├── crawler_indexer/
#### │ ├── retrieval/
#### │ ├── bm25_flask/
#### │ ├── pagerank/
#### │ └── combined/
#### ├── requirements.txt
#### └── README.md


---

## ⚙️ Installation
```bash
git clone https://github.com/yourusername/cs4250-websearch.git
cd cs4250-websearch
pip install -r requirements.txt
```

## License
For academic use in CS 4250 – Web Search & Recommender Systems.
Follow ethical crawling guidelines.
This version is concise for GitHub while still giving proper credit and keeping all the major functionality documented.

