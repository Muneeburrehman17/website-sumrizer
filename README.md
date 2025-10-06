# Website Summarizer

A simple Streamlit web application that extracts and summarizes content from any website URL.

## Features
- Extract text content from any website
- Generate concise summaries
- Clean and user-friendly interface
- Fast processing

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
streamlit run app.py
```

## Usage
1. Enter any website URL
2. Click "Summarize" button
3. Get AI-powered summary of the website content

## How it works
- Extracts text content using BeautifulSoup
- Removes unnecessary elements (scripts, styles, navigation)
- Applies simple extractive summarization
- Displays results in a clean interface