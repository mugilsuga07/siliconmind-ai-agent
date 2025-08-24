import requests
import streamlit as st
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import json

class NewsAPI:
    """News data fetching using GNews API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://gnews.io/api/v4"
    
    @st.cache_data(ttl=300)  # Cache for 5 minutes
    def search_news(_self, query: str, max_articles: int = 10) -> List[Dict]:
        """
        Search for news articles related to the query
        
        Args:
            query: Search query string
            max_articles: Maximum number of articles to return
            
        Returns:
            List of news article dictionaries
        """
        try:
            # Enhanced search query focusing on business and product news
            enhanced_query = f"{query} (product OR launch OR update OR announcement OR AI OR GPU OR chip OR platform OR tools OR cloud OR software)"
            
            params = {
                'q': enhanced_query,
                'lang': 'en',
                'country': 'us',
                'max': max_articles,
                'apikey': _self.api_key,
                'sortby': 'publishedAt'
            }
            
            # Debug: Log the request
            st.write(f"🔍 **News API Debug**: Searching for '{enhanced_query}' with key: {_self.api_key[:8]}...")
            
            response = requests.get(f"{_self.base_url}/search", params=params, timeout=10)
            
            # Debug: Log response status
            st.write(f"📡 **News API Response**: Status {response.status_code}")
            
            if response.status_code != 200:
                st.error(f"❌ **News API Error**: HTTP {response.status_code} - {response.text}")
                return []
            
            data = response.json()
            
            # Debug: Log response data
            st.write(f"📊 **News API Data**: Received {len(data.get('articles', []))} articles")
            
            if 'articles' not in data:
                st.warning("⚠️ **News API Warning**: No 'articles' key in response")
                st.write(f"🔍 **Response keys**: {list(data.keys())}")
                if 'errors' in data:
                    st.error(f"❌ **API Errors**: {data['errors']}")
                return []
            
            # Normalize and clean the data
            articles = []
            for article in data['articles']:
                normalized_article = {
                    'title': article.get('title', 'No Title'),
                    'description': article.get('description', 'No Description'),
                    'url': article.get('url', ''),
                    'source': article.get('source', {}).get('name', 'Unknown Source'),
                    'published_at': article.get('publishedAt', ''),
                    'content': article.get('content', ''),
                    'relevance_score': _self._calculate_relevance(article, query)
                }
                articles.append(normalized_article)
            
            # Filter articles to prioritize business/product news
            filtered_articles = _self._filter_articles(articles, query)
            
            # Sort by relevance and return top articles
            filtered_articles.sort(key=lambda x: x['relevance_score'], reverse=True)
            top_articles = filtered_articles[:max_articles]
            
            st.success(f"✅ **News API Success**: Found {len(top_articles)} relevant articles after filtering")
            return top_articles
            
        except requests.exceptions.RequestException as e:
            st.error(f"❌ **News API Request Error**: {str(e)}")
            return []
        except Exception as e:
            st.error(f"❌ **News API Unexpected Error**: {str(e)}")
            st.write(f"🔍 **Error details**: {type(e).__name__}")
            return []
    
    def _calculate_relevance(self, article: Dict, query: str) -> float:
        """Calculate relevance score for an article based on query"""
        score = 0.0
        query_lower = query.lower()
        
        # Title relevance (highest weight)
        if article.get('title'):
            title_lower = article['title'].lower()
            if query_lower in title_lower:
                score += 3.0
            elif any(word in title_lower for word in query_lower.split()):
                score += 1.5
        
        # Description relevance
        if article.get('description'):
            desc_lower = article['description'].lower()
            if query_lower in desc_lower:
                score += 2.0
            elif any(word in desc_lower for word in query_lower.split()):
                score += 1.0
        
        # Content relevance
        if article.get('content'):
            content_lower = article['content'].lower()
            if query_lower in content_lower:
                score += 1.5
            elif any(word in content_lower for word in query_lower.split()):
                score += 0.5
        
        # Recency bonus (newer articles get slight boost)
        if article.get('published_at'):
            try:
                pub_date = datetime.fromisoformat(article['published_at'].replace('Z', '+00:00'))
                days_old = (datetime.now(pub_date.tzinfo) - pub_date).days
                if days_old <= 1:
                    score += 0.5
                elif days_old <= 7:
                    score += 0.2
            except:
                pass
        
        return score
    
    def _filter_articles(self, articles: List[Dict], query: str) -> List[Dict]:
        """Filter articles to prioritize business and product news over political/investor content"""
        filtered_articles = []
        
        for article in articles:
            title = article.get('title', '').lower()
            description = article.get('description', '').lower()
            source = article.get('source', '').lower()
            
            # Skip articles that are primarily political/investor focused
            political_keywords = ['etf', 'investor', 'stock', 'market', 'trading', 'china warning', 'geopolitical', 'sanctions']
            if any(keyword in title or keyword in description for keyword in political_keywords):
                continue
            
            # Prioritize articles with business/product keywords
            business_keywords = ['product', 'launch', 'update', 'announcement', 'ai', 'gpu', 'chip', 'platform', 'tools', 'cloud', 'software', 'technology', 'innovation']
            business_score = sum(1 for keyword in business_keywords if keyword in title or keyword in description)
            
            # Boost relevance score for business-focused articles
            if business_score > 0:
                article['relevance_score'] += business_score * 0.5
            
            filtered_articles.append(article)
        
        return filtered_articles
    
    def get_company_news(self, company_name: str, max_articles: int = 8) -> List[Dict]:
        """Get news specifically for a company"""
        news = self.search_news(company_name, max_articles)
        
        # Fallback: If no news found, try without semiconductor context
        if not news:
            st.info(f"🔄 **News API Fallback**: Trying search without semiconductor context...")
            fallback_params = {
                'q': company_name,
                'lang': 'en',
                'country': 'us',
                'max': max_articles,
                'apikey': self.api_key,
                'sortby': 'publishedAt'
            }
            
            try:
                response = requests.get(f"{self.base_url}/search", params=fallback_params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if 'articles' in data and data['articles']:
                        articles = []
                        for article in data['articles'][:max_articles]:
                            normalized_article = {
                                'title': article.get('title', 'No Title'),
                                'description': article.get('description', 'No Description'),
                                'url': article.get('url', ''),
                                'source': article.get('source', {}).get('name', 'Unknown Source'),
                                'published_at': article.get('publishedAt', ''),
                                'content': article.get('content', ''),
                                'relevance_score': self._calculate_relevance(article, company_name)
                            }
                            articles.append(normalized_article)
                        
                        if articles:
                            st.success(f"✅ **Fallback Success**: Found {len(articles)} articles for {company_name}")
                            return articles
            except Exception as e:
                st.warning(f"⚠️ **Fallback Failed**: {str(e)}")
        
        return news
    
    def get_industry_news(self, topic: str, max_articles: int = 5) -> List[Dict]:
        """Get industry-wide news for a specific topic"""
        return self.search_news(topic, max_articles)
    
    def test_api_connection(self) -> Dict[str, Any]:
        """Test the API connection and return status"""
        try:
            test_params = {
                'q': 'technology',
                'lang': 'en',
                'country': 'us',
                'max': 1,
                'apikey': self.api_key,
                'sortby': 'publishedAt'
            }
            
            response = requests.get(f"{self.base_url}/search", params=test_params, timeout=10)
            
            return {
                'status_code': response.status_code,
                'success': response.status_code == 200,
                'response_text': response.text[:200] if response.text else 'No response text',
                'api_key_length': len(self.api_key) if self.api_key else 0,
                'api_key_preview': self.api_key[:8] + '...' if self.api_key else 'No key'
            }
            
        except Exception as e:
            return {
                'status_code': 0,
                'success': False,
                'error': str(e),
                'api_key_length': len(self.api_key) if self.api_key else 0,
                'api_key_preview': self.api_key[:8] + '...' if self.api_key else 'No key'
            }
