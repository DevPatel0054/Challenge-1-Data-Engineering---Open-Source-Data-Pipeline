# COVID-19 ETL Pipeline — Country-Wise Dataset

This project implements a complete end-to-end ETL pipeline using a public COVID-19 dataset.  
It includes programmatic data ingestion, transformation, schema definition, loading into SQLite, a CLI interface for summary statistics, and unit tests.  
It fulfills **all assignment requirements** including documentation, testing, and reproducibility.

---

## Documentation

This README includes:

- setup instructions

- dependency installation steps

- how to run the full ETL pipeline

- example CLI commands for queries

- how to execute unit tests

## Project Structure

covid_project/
├─ app.py # CLI (ETL + Query Interface)
├─ download_data.py # Ingest CSV/URL
├─ db.py # SQLite load + queries
├─ covid_pipeline/
│ ├─ init.py
│ └─ transform.py # Data cleaning / normalization
├─ tests/
│ └─ test_pipeline.py # Unit tests (6)
├─ data/
│ └─ country_wise_latest.csv
└─ README.md


## Requirements (All Completed)

### **• Data Source**  
The project fetches data from one public dataset (`country_wise_latest.csv`).

### **• Schema (3–6 Columns)**  
The cleaned dataset is stored in a 5-column table:

| column     | type    |
|------------|---------|
| country    | TEXT    |
| confirmed  | INTEGER |
| deaths     | INTEGER |
| recovered  | INTEGER |
| active     | INTEGER |

### **• Transform**  
Cleaning and normalization steps applied:

- Trim whitespace  
- Type conversion (numbers → integers)  
- Deduplication (keep row with highest confirmed per country)  
- Remove empty or invalid country rows  
- Filter rows where confirmed = 0  


---

##  Setup Instructions

### **1. Clone the Repository**

- git clone <your_repo_url> 

- cd covid_project

### 2. Install Dependencies
- pip install -r requirements.txt

### Run the ETL Pipeline

Run the entire ETL (Ingest → Transform → Load):

- python app.py init-db

To use a custom dataset path or URL:

- python app.py init-db --source <path_or_url>

---

## Querying the Data
Top N Countries by Metric
- python app.py top --metric confirmed --n 10

Example:

- python app.py top --metric deaths --n 5

Global Summary
- python app.py summary
---

## • Storage 
Cleaned dataset persists into:

covid.db (SQLite database)





---
###  Interface 
---
Lightweight CLI to retrieve summary statistics:

- `python app.py init-db`  
- `python app.py top --metric confirmed --n 10`  
- `python app.py summary`


## Running Tests

Run all tests:

- pytest -q
### **• Testing**  
Includes **6 unit tests** covering:

- successful ingestion  
- cleaning logic  
- SQLite persistence  
- query correctness  
- global summary  
- error handling  






