import re
import json
from datetime import datetime
import streamlit as st

def validate_url(url):
    """Enhanced URL validation"""
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return url_pattern.match(url) is not None

def format_timestamp(timestamp_str):
    """Format timestamp for display"""
    try:
        dt = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%b %d, %Y at %I:%M %p")
    except:
        return timestamp_str

def export_history_to_json(history):
    """Export analysis history to JSON"""
    return json.dumps(history, indent=2, ensure_ascii=False)

def get_sentiment_emoji(sentiment):
    """Get emoji for sentiment"""
    emoji_map = {
        'positive': '😊',
        'negative': '😞',
        'neutral': '😐'
    }
    return emoji_map.get(sentiment, '❓')

def get_readability_grade(score):
    """Convert readability score to grade"""
    if score >= 9:
        return "Very Easy"
    elif score >= 8:
        return "Easy"
    elif score >= 7:
        return "Fairly Easy"
    elif score >= 6:
        return "Standard"
    elif score >= 5:
        return "Fairly Difficult"
    elif score >= 4:
        return "Difficult"
    else:
        return "Very Difficult"

def truncate_text(text, max_length=100):
    """Truncate text with ellipsis"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def create_download_link(data, filename, link_text):
    """Create download link for data"""
    import base64
    b64 = base64.b64encode(data.encode()).decode()
    href = f'<a href="data:file/json;base64,{b64}" download="{filename}">{link_text}</a>'
    return href