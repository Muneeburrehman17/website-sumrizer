import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
from collections import Counter
import math

class AdvancedWebsiteSummarizer:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Common stop words for keyword extraction
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these',
            'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them',
            'my', 'your', 'his', 'her', 'its', 'our', 'their', 'from', 'up', 'about', 'into', 'over',
            'after', 'as', 'so', 'than', 'too', 'very', 'just', 'now', 'here', 'there', 'when', 'where',
            'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such'
        }
    
    def extract_content(self, url):
        """Extract comprehensive content from website"""
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(["script", "style", "nav", "footer", "header", "aside", "form", "button"]):
                element.decompose()
            
            # Get title
            title = soup.find('title')
            title = title.get_text().strip() if title else "No title found"
            
            # Get meta description
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            meta_description = meta_desc.get('content', '') if meta_desc else ''
            
            # Extract main content with priority
            priority_tags = soup.find_all(['article', 'main', 'div'], class_=re.compile(r'content|article|main|post', re.I))
            
            if priority_tags:
                content_tags = []
                for tag in priority_tags:
                    content_tags.extend(tag.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li']))
            else:
                content_tags = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li'])
            
            # Extract text with structure preservation
            text_content = []
            headings = []
            
            for tag in content_tags:
                text = tag.get_text().strip()
                if text and len(text) > 15:
                    if tag.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                        headings.append(text)
                    text_content.append(text)
            
            full_text = ' '.join(text_content)
            
            # Clean up text
            full_text = re.sub(r'\s+', ' ', full_text)
            full_text = re.sub(r'[^\w\s.,!?;:-]', '', full_text)
            
            return {
                'title': title,
                'content': full_text,
                'meta_description': meta_description,
                'headings': headings,
                'word_count': len(full_text.split()),
                'sentences': self.split_sentences(full_text)
            }
            
        except Exception as e:
            raise Exception(f"Failed to extract content: {str(e)}")
    
    def split_sentences(self, text):
        """Split text into sentences"""
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 20]
    
    def extract_keywords(self, text, top_n=15):
        """Extract keywords using TF-IDF-like approach"""
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        words = [word for word in words if word not in self.stop_words]
        
        word_freq = Counter(words)
        total_words = len(words)
        
        # Calculate TF-IDF-like scores
        word_scores = {}
        for word, freq in word_freq.items():
            tf = freq / total_words
            # Simple IDF approximation
            idf = math.log(total_words / freq)
            word_scores[word] = tf * idf
        
        # Get top keywords
        top_keywords = sorted(word_scores.items(), key=lambda x: x[1], reverse=True)[:top_n]
        return [word for word, score in top_keywords]
    
    def analyze_sentiment(self, text):
        """Simple sentiment analysis"""
        positive_words = {
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'awesome', 'best',
            'love', 'like', 'enjoy', 'happy', 'pleased', 'satisfied', 'perfect', 'outstanding',
            'brilliant', 'superb', 'magnificent', 'incredible', 'remarkable', 'impressive',
            'successful', 'effective', 'efficient', 'valuable', 'useful', 'helpful', 'beneficial'
        }
        
        negative_words = {
            'bad', 'terrible', 'awful', 'horrible', 'worst', 'hate', 'dislike', 'sad', 'angry',
            'disappointed', 'frustrated', 'annoyed', 'upset', 'worried', 'concerned', 'problem',
            'issue', 'error', 'mistake', 'fail', 'failure', 'difficult', 'hard', 'challenging',
            'poor', 'weak', 'useless', 'ineffective', 'inadequate', 'insufficient'
        }
        
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        positive_count = sum(1 for word in words if word in positive_words)
        negative_count = sum(1 for word in words if word in negative_words)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def calculate_readability(self, text):
        """Calculate readability score (simplified Flesch Reading Ease)"""
        sentences = self.split_sentences(text)
        words = text.split()
        
        if not sentences or not words:
            return 0
        
        avg_sentence_length = len(words) / len(sentences)
        
        # Count syllables (simplified)
        syllable_count = 0
        for word in words:
            word = word.lower().strip('.,!?;:')
            syllables = max(1, len(re.findall(r'[aeiouAEIOU]', word)))
            syllable_count += syllables
        
        avg_syllables_per_word = syllable_count / len(words)
        
        # Simplified Flesch Reading Ease formula
        score = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
        
        # Convert to 0-10 scale
        return max(0, min(10, score / 10))
    
    def advanced_summarize(self, text, sentences, max_sentences=6):
        """Advanced extractive summarization with multiple scoring factors"""
        if len(sentences) <= max_sentences:
            return '. '.join(sentences) + '.'
        
        # Score sentences
        scored_sentences = []
        
        for i, sentence in enumerate(sentences[:30]):  # Consider first 30 sentences
            score = 0
            words = sentence.split()
            
            # Length score (prefer medium-length sentences)
            length_score = min(len(words) / 20, 1.0) if len(words) > 5 else 0.5
            score += length_score * 0.3
            
            # Position score (prefer early sentences)
            position_score = max(0, 1 - (i / 10))
            score += position_score * 0.4
            
            # Keyword density score
            important_words = ['important', 'key', 'main', 'primary', 'significant', 'major', 'crucial']
            keyword_score = sum(1 for word in words if word.lower() in important_words) / len(words)
            score += keyword_score * 0.3
            
            scored_sentences.append((score, sentence, i))
        
        # Sort by score and select top sentences
        scored_sentences.sort(reverse=True)
        selected = scored_sentences[:max_sentences]
        
        # Sort selected sentences by original order
        selected.sort(key=lambda x: x[2])
        
        summary_sentences = [sent for _, sent, _ in selected]
        return '. '.join(summary_sentences) + '.'
    
    def analyze_website(self, url, max_sentences=6, extract_keywords=True, analyze_sentiment=True, calculate_readability=True):
        """Main method for comprehensive website analysis"""
        try:
            # Extract content
            content_data = self.extract_content(url)
            
            if not content_data['content']:
                return None
            
            # Generate summary
            summary = self.advanced_summarize(
                content_data['content'], 
                content_data['sentences'], 
                max_sentences
            )
            
            result = {
                'title': content_data['title'],
                'summary': summary,
                'word_count': content_data['word_count'],
                'url': url
            }
            
            # Optional analyses
            if extract_keywords:
                result['keywords'] = self.extract_keywords(content_data['content'])
            
            if analyze_sentiment:
                result['sentiment'] = self.analyze_sentiment(content_data['content'])
            
            if calculate_readability:
                result['readability'] = self.calculate_readability(content_data['content'])
            
            return result
            
        except Exception as e:
            raise Exception(f"Analysis failed: {str(e)}")

# Backward compatibility
class WebsiteSummarizer(AdvancedWebsiteSummarizer):
    def summarize_website(self, url):
        return self.analyze_website(url, max_sentences=5, extract_keywords=False, analyze_sentiment=False, calculate_readability=False)