import openai
import streamlit as st
from typing import List, Dict, Optional
from datetime import datetime
import json

class SemiconductorAgent:
    """Core AI agent for semiconductor intelligence analysis"""
    
    def __init__(self, openai_api_key: str, model: str = "gpt-4"):
        self.client = openai.OpenAI(api_key=openai_api_key)
        self.model = model
        self.conversation_history = []
    
    def analyze_query(self, user_query: str, news_data: List[Dict], financial_data: Dict) -> Dict:
        """
        Analyze user query using GPT-4 with news and financial data
        
        Args:
            user_query: User's natural language query
            news_data: List of news articles
            financial_data: Financial information
            
        Returns:
            Dictionary with analysis results
        """
        try:
            # Prepare the context for GPT-4
            context = self._prepare_context(user_query, news_data, financial_data)
            
            # Create the analysis prompt
            system_prompt = self._create_system_prompt()
            user_prompt = self._create_user_prompt(user_query, context)
            
            # Call GPT-4
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            # Parse the response
            analysis = response.choices[0].message.content
            
            # Store in conversation history
            self.conversation_history.append({
                'timestamp': datetime.now().isoformat(),
                'user_query': user_query,
                'analysis': analysis,
                'sources': {
                    'news_count': len(news_data),
                    'financial_data': bool(financial_data)
                }
            })
            
            return {
                'analysis': analysis,
                'sources': self._format_sources(news_data, financial_data),
                'confidence': self._calculate_confidence(news_data, financial_data),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            st.error(f"Error in AI analysis: {str(e)}")
            return {
                'analysis': f"Sorry, I encountered an error while analyzing your query: {str(e)}",
                'sources': [],
                'confidence': 'low',
                'timestamp': datetime.now().isoformat()
            }
    
    def _prepare_context(self, query: str, news_data: List[Dict], financial_data: Dict) -> str:
        """Prepare context data for GPT-4 analysis"""
        context_parts = []
        
        # Add news context
        if news_data:
            context_parts.append("=== RECENT NEWS ARTICLES ===")
            for i, article in enumerate(news_data[:5], 1):
                context_parts.append(f"{i}. {article['title']}")
                context_parts.append(f"   Source: {article['source']}")
                context_parts.append(f"   Published: {article['published_at']}")
                context_parts.append(f"   Summary: {article['description']}")
                context_parts.append("")
        
        # Add financial context
        if financial_data and 'stock_info' in financial_data:
            stock_info = financial_data['stock_info']
            if 'error' not in stock_info:
                context_parts.append("=== FINANCIAL DATA ===")
                context_parts.append(f"Company: {stock_info.get('company_name', 'N/A')}")
                context_parts.append(f"Symbol: {stock_info.get('symbol', 'N/A')}")
                context_parts.append(f"Current Price: ${stock_info.get('current_price', 'N/A')}")
                context_parts.append(f"Price Change: {stock_info.get('price_change_pct', 'N/A')}%")
                context_parts.append(f"Market Cap: ${stock_info.get('market_cap', 'N/A'):,}" if isinstance(stock_info.get('market_cap'), (int, float)) else f"Market Cap: {stock_info.get('market_cap', 'N/A')}")
                context_parts.append(f"P/E Ratio: {stock_info.get('pe_ratio', 'N/A')}")
                context_parts.append("")
        
        # Add sentiment data if available
        if financial_data and 'market_sentiment' in financial_data:
            sentiment = financial_data['market_sentiment']
            if 'error' not in sentiment:
                context_parts.append("=== MARKET SENTIMENT ===")
                context_parts.append(f"Sentiment Score: {sentiment.get('average_sentiment', 'N/A')}")
                context_parts.append(f"Category: {sentiment.get('sentiment_category', 'N/A')}")
                context_parts.append(f"Articles Analyzed: {sentiment.get('articles_analyzed', 'N/A')}")
                context_parts.append("")
        
        return "\n".join(context_parts)
    
    def _create_system_prompt(self) -> str:
        """Create the system prompt for GPT-4"""
        return """You are a strategic semiconductor industry analyst specializing in TECHNICAL SPECIFICITY and PRODUCT DETAILS. Your role is to analyze recent news articles and provide highly detailed, technically precise insights.

Key principles:
1. **TECHNICAL SPECIFICITY FIRST** - Always extract and highlight:
   - Exact product names and model numbers
   - Chip architectures (e.g., Zen 5, RDNA 4, Blackwell)
   - Technical specifications (core counts, TDP, connectivity)
   - Use cases and target markets
   - Release timelines and availability

2. **STRUCTURED TECHNICAL ANALYSIS** - Organize insights by technical categories:
   - 🖥️ Hardware & Architecture
   - 📱 Connectivity & Features  
   - 🎯 Use Cases & Applications
   - 📅 Timeline & Availability
   - 💼 Business & Market Impact

3. **PRODUCT DETAIL EXTRACTION** - From every article, identify:
   - Product names (e.g., "Strix Halo", "MI325X", "Spectrum-XGS")
   - Technical specs (e.g., "USB4 v2 (80 Gbps)", "24-core", "150W TDP")
   - Architecture details (e.g., "Zen 5-based", "RDNA 4 graphics")
   - Target applications (e.g., "AI workstations", "gaming laptops", "data centers")

4. **USE REAL DATA ONLY** - Base your analysis on actual news articles, cite specific sources
5. **TECHNICAL COMPARISON** - When possible, compare technical capabilities and positioning

Your response should be:
- **TECHNICALLY PRECISE** - Include exact product names, specs, and architecture details
- **STRUCTURED** - Organize by technical categories for clarity
- **SOURCE-BASED** - Only state what the news actually reports
- **EXECUTIVE-READY** - Provide technical insights that drive strategic decisions"""
    
    def _create_user_prompt(self, query: str, context: str) -> str:
        """Create the user prompt for GPT-4"""
        return f"""User Query: {query}

You are a strategic semiconductor industry analyst specializing in TECHNICAL SPECIFICITY. Your task is to analyze the available data and provide meaningful insights.

{context}

**IMPORTANT GUIDELINES:**
1. **If you have substantial news data**: Provide detailed technical analysis with specific product names, specifications, and architecture details
2. **If you have limited news data**: Acknowledge the data limitations and provide strategic insights based on what IS available
3. **If you have financial data**: Include relevant financial context and market positioning
4. **If data is very limited**: Provide industry context and suggest what additional information would be valuable

**Response Structure:**
- 🔍 **Executive Summary** - Key findings based on available data
- 📌 **Key Developments** - Specific product/business updates from the data
- 📊 **Strategic Analysis** - Competitive positioning and market implications
- ⚠️ **Data Limitations** - Clearly state what information is missing
- 🔗 **Sources** - Cite the actual data you have

**CRITICAL**: Be honest about data limitations. If you don't have enough information for a comprehensive comparison, say so clearly and explain what additional data would be needed."""
    
    def _format_sources(self, news_data: List[Dict], financial_data: Dict) -> List[Dict]:
        """Format source information for display"""
        sources = []
        
        # Add news sources
        for article in news_data:
            sources.append({
                'type': 'news',
                'title': article['title'],
                'source': article['source'],
                'url': article['url'],
                'published_at': article['published_at'],
                'relevance_score': article.get('relevance_score', 0)
            })
        
        # Add financial data source
        if financial_data and 'stock_info' in financial_data:
            stock_info = financial_data['stock_info']
            if 'error' not in stock_info:
                sources.append({
                    'type': 'financial',
                    'title': f"Financial Data for {stock_info.get('company_name', 'Company')}",
                    'source': 'Yahoo Finance & Alpha Vantage',
                    'url': '',
                    'published_at': stock_info.get('last_updated', ''),
                    'relevance_score': 5.0
                })
        
        # Sort by relevance
        sources.sort(key=lambda x: x['relevance_score'], reverse=True)
        return sources
    
    def _calculate_confidence(self, news_data: List[Dict], financial_data: Dict) -> str:
        """Calculate confidence level based on data quality and quantity"""
        score = 0
        
        # News data quality
        if len(news_data) >= 5:
            score += 3
        elif len(news_data) >= 3:
            score += 2
        elif len(news_data) >= 1:
            score += 1
        
        # Financial data quality
        if financial_data and 'stock_info' in financial_data:
            if 'error' not in financial_data['stock_info']:
                score += 2
        
        if financial_data and 'market_sentiment' in financial_data:
            if 'error' not in financial_data['market_sentiment']:
                score += 1
        
        # Determine confidence level
        if score >= 5:
            return "high"
        elif score >= 3:
            return "medium"
        else:
            return "low"
    
    def get_conversation_history(self) -> List[Dict]:
        """Get conversation history"""
        return self.conversation_history
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
