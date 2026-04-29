# 📊 Gmail API based Expense Tracker

An Gmail API based expense tracking system that reads transaction emails from Gmail and generates structured financial insights.

## Features

- Fetches transaction emails using Gmail API
- Cleans and processes email content
- Extracts:
  - Amount
  - Merchant
  - Category
- Stores data in CSV
## Tech Stack
- Python
- Gmail API
- Pandas
- BeautifulSoup
- Regex

## Setup Instructions

1. Clone repo
2. Install dependencies:
   pip install -r requirements.txt
3. Add your `credentials.json`
4. Run:
   python main.py

## Note
- Do NOT upload your credentials.json
- This project uses Gmail API OAuth authentication

## 📊 Future Improvements
- AI-based categorization
- Dashboard visualization
- Automated weekly reports
