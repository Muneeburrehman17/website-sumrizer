import streamlit as st
import requests
from bs4 import BeautifulSoup
from summarizer import AdvancedWebsiteSummarizer
import validators
import json
from datetime import datetime
import plotly.express as px
import pandas as pd

def main():
    st.set_page_config(
        page_title="Advanced Website Summarizer",
        page_icon="🚀",
        layout="wide"
    )
    
    # Sidebar for settings
    with st.sidebar:
        st.header("⚙️ Settings")
        summary_length = st.selectbox(
            "Summary Length",
            ["Short (3-5 sentences)", "Medium (5-8 sentences)", "Long (8-12 sentences)"],
            index=1
        )
        
        include_keywords = st.checkbox("Extract Keywords", value=True)
        include_sentiment = st.checkbox("Sentiment Analysis", value=True)
        include_readability = st.checkbox("Readability Score", value=True)
        
        st.header("📊 History")
        if st.button("Clear History"):
            if 'history' in st.session_state:
                st.session_state.history = []
                st.success("History cleared!")
    
    # Initialize session state
    if 'history' not in st.session_state:
        st.session_state.history = []
    
    st.title("🚀 Advanced Website Summarizer")
    st.markdown("**AI-powered content extraction and analysis with advanced features**")
    
    # Main input area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        url = st.text_input(
            "Enter Website URL:", 
            placeholder="https://example.com",
            help="Enter any valid website URL to analyze"
        )
    
    with col2:
        st.write("")
        st.write("")
        summarize_btn = st.button("🔍 Analyze", type="primary", use_container_width=True)
    
    # Batch processing
    st.subheader("📝 Batch Processing")
    urls_text = st.text_area(
        "Enter multiple URLs (one per line):",
        placeholder="https://example1.com\nhttps://example2.com\nhttps://example3.com",
        height=100
    )
    
    batch_btn = st.button("🔄 Process Batch", type="secondary")
    
    # Process single URL
    if summarize_btn and url:
        process_single_url(url, summary_length, include_keywords, include_sentiment, include_readability)
    
    # Process batch URLs
    if batch_btn and urls_text:
        urls = [u.strip() for u in urls_text.split('\n') if u.strip()]
        if urls:
            process_batch_urls(urls, summary_length, include_keywords, include_sentiment, include_readability)
    
    # Display history
    if st.session_state.history:
        st.subheader("📈 Analysis History")
        
        # Create metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Analyzed", len(st.session_state.history))
        with col2:
            avg_words = sum(h.get('word_count', 0) for h in st.session_state.history) / len(st.session_state.history)
            st.metric("Avg Word Count", f"{avg_words:.0f}")
        with col3:
            sentiments = [h.get('sentiment', 'neutral') for h in st.session_state.history if h.get('sentiment')]
            positive_count = sentiments.count('positive')
            st.metric("Positive Content", f"{positive_count}/{len(sentiments)}")
        with col4:
            readability_scores = [h.get('readability', 0) for h in st.session_state.history if h.get('readability')]
            if readability_scores:
                avg_readability = sum(readability_scores) / len(readability_scores)
                st.metric("Avg Readability", f"{avg_readability:.1f}")
        
        # History table
        for i, item in enumerate(reversed(st.session_state.history[-10:])):
            with st.expander(f"📄 {item['title'][:50]}... - {item['timestamp']}"):
                st.write(f"**URL:** {item['url']}")
                st.write(f"**Summary:** {item['summary']}")
                if item.get('keywords'):
                    st.write(f"**Keywords:** {', '.join(item['keywords'])}")
                if item.get('sentiment'):
                    st.write(f"**Sentiment:** {item['sentiment']}")
                if item.get('readability'):
                    st.write(f"**Readability Score:** {item['readability']}")

def process_single_url(url, summary_length, include_keywords, include_sentiment, include_readability):
    if not validators.url(url):
        st.error("Please enter a valid URL")
        return
    
    with st.spinner("🔄 Analyzing website content..."):
        try:
            summarizer = AdvancedWebsiteSummarizer()
            
            # Configure summarizer
            length_map = {
                "Short (3-5 sentences)": 4,
                "Medium (5-8 sentences)": 6,
                "Long (8-12 sentences)": 10
            }
            max_sentences = length_map[summary_length]
            
            result = summarizer.analyze_website(
                url, 
                max_sentences=max_sentences,
                extract_keywords=include_keywords,
                analyze_sentiment=include_sentiment,
                calculate_readability=include_readability
            )
            
            if result:
                display_results(result)
                
                # Add to history
                result['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state.history.append(result)
                
            else:
                st.error("Could not extract content from the website")
                
        except Exception as e:
            st.error(f"Error: {str(e)}")

def process_batch_urls(urls, summary_length, include_keywords, include_sentiment, include_readability):
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    results = []
    
    for i, url in enumerate(urls):
        if not validators.url(url):
            st.warning(f"Invalid URL skipped: {url}")
            continue
            
        status_text.text(f"Processing {i+1}/{len(urls)}: {url}")
        progress_bar.progress((i+1)/len(urls))
        
        try:
            summarizer = AdvancedWebsiteSummarizer()
            
            length_map = {
                "Short (3-5 sentences)": 4,
                "Medium (5-8 sentences)": 6,
                "Long (8-12 sentences)": 10
            }
            max_sentences = length_map[summary_length]
            
            result = summarizer.analyze_website(
                url, 
                max_sentences=max_sentences,
                extract_keywords=include_keywords,
                analyze_sentiment=include_sentiment,
                calculate_readability=include_readability
            )
            
            if result:
                result['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                results.append(result)
                st.session_state.history.append(result)
                
        except Exception as e:
            st.warning(f"Error processing {url}: {str(e)}")
    
    status_text.text("Batch processing completed!")
    progress_bar.progress(1.0)
    
    if results:
        st.success(f"Successfully processed {len(results)} websites!")
        
        # Display batch results
        for result in results:
            with st.expander(f"📄 {result['title'][:50]}..."):
                display_results(result, compact=True)

def display_results(result, compact=False):
    if not compact:
        st.success("✅ Analysis completed successfully!")
        
        # Main results in columns
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("📋 Summary")
            st.write(result['summary'])
            
        with col2:
            st.subheader("📊 Metrics")
            st.metric("Word Count", result.get('word_count', 'N/A'))
            st.metric("Summary Length", f"{len(result['summary'].split())} words")
            
            if result.get('sentiment'):
                sentiment_color = {
                    'positive': '🟢',
                    'negative': '🔴', 
                    'neutral': '🟡'
                }
                st.metric("Sentiment", f"{sentiment_color.get(result['sentiment'], '⚪')} {result['sentiment'].title()}")
            
            if result.get('readability'):
                st.metric("Readability Score", f"{result['readability']:.1f}/10")
        
        # Additional information
        with st.expander("📝 Detailed Information"):
            st.write(f"**Title:** {result.get('title', 'N/A')}")
            st.write(f"**URL:** {result.get('url', 'N/A')}")
            
            if result.get('keywords'):
                st.write("**Keywords:**")
                keywords_df = pd.DataFrame({
                    'Keyword': result['keywords'][:10],
                    'Relevance': [f"#{i+1}" for i in range(len(result['keywords'][:10]))]
                })
                st.dataframe(keywords_df, use_container_width=True)
    else:
        st.write(f"**Summary:** {result['summary'][:200]}...")
        if result.get('keywords'):
            st.write(f"**Top Keywords:** {', '.join(result['keywords'][:5])}")

if __name__ == "__main__":
    main()