import yfinance as yf
import requests
import streamlit as st
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import pandas as pd

class FinancialAPI:
    """Financial data fetching using yfinance and Alpha Vantage"""
    
    def __init__(self, alpha_vantage_key: str):
        self.alpha_vantage_key = alpha_vantage_key
        self.alpha_vantage_base = "https://www.alphavantage.co/query"
    
    @st.cache_data(ttl=300)  # Cache for 5 minutes
    def get_stock_info(_self, symbol: str) -> Dict:
        """
        Get comprehensive stock information using yfinance
        
        Args:
            symbol: Stock symbol (e.g., 'NVDA', 'AMD')
            
        Returns:
            Dictionary with stock information
        """
        try:
            ticker = yf.Ticker(symbol)
            
            # Get basic info
            info = ticker.info
            
            # Get recent price data
            hist = ticker.history(period="1mo")
            
            if hist.empty:
                return {"error": "No data available for this symbol"}
            
            # Calculate key metrics
            current_price = hist['Close'].iloc[-1]
            price_change = hist['Close'].iloc[-1] - hist['Close'].iloc[-2]
            price_change_pct = (price_change / hist['Close'].iloc[-2]) * 100
            
            # Get market cap and other key info
            market_cap = info.get('marketCap', 'N/A')
            pe_ratio = info.get('trailingPE', 'N/A')
            volume = info.get('volume', 'N/A')
            
            return {
                'symbol': symbol,
                'company_name': info.get('longName', info.get('shortName', 'Unknown')),
                'current_price': round(current_price, 2),
                'price_change': round(price_change, 2),
                'price_change_pct': round(price_change_pct, 2),
                'market_cap': market_cap,
                'pe_ratio': pe_ratio,
                'volume': volume,
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'description': info.get('longBusinessSummary', 'No description available'),
                'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
        except Exception as e:
            st.error(f"Error fetching stock data for {symbol}: {str(e)}")
            return {"error": f"Failed to fetch data: {str(e)}"}
    
    @st.cache_data(ttl=300)
    def get_market_sentiment(_self, symbol: str) -> Dict:
        """
        Get market sentiment data from Alpha Vantage
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with sentiment data
        """
        try:
            params = {
                'function': 'NEWS_SENTIMENT',
                'tickers': symbol,
                'apikey': self.alpha_vantage_key,
                'limit': 10
            }
            
            response = requests.get(self.alpha_vantage_base, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'feed' not in data:
                return {"error": "No sentiment data available"}
            
            # Calculate average sentiment
            sentiments = []
            for item in data['feed']:
                if 'ticker_sentiment' in item:
                    for ticker_sentiment in item['ticker_sentiment']:
                        if ticker_sentiment['ticker'] == symbol:
                            sentiments.append(float(ticker_sentiment['ticker_sentiment_score']))
            
            if not sentiments:
                return {"error": "No sentiment scores found"}
            
            avg_sentiment = sum(sentiments) / len(sentiments)
            
            # Categorize sentiment
            if avg_sentiment > 0.1:
                sentiment_category = "Bullish"
            elif avg_sentiment < -0.1:
                sentiment_category = "Bearish"
            else:
                sentiment_category = "Neutral"
            
            return {
                'symbol': symbol,
                'average_sentiment': round(avg_sentiment, 3),
                'sentiment_category': sentiment_category,
                'articles_analyzed': len(sentiments),
                'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
        except Exception as e:
            st.error(f"Error fetching sentiment data: {str(e)}")
            return {"error": f"Failed to fetch sentiment: {str(e)}"}
    
    @st.cache_data(ttl=300)
    def get_earnings_calendar(_self, symbol: str) -> Dict:
        """
        Get upcoming earnings information
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with earnings data
        """
        try:
            ticker = yf.Ticker(symbol)
            calendar = ticker.calendar
            
            if calendar is None or calendar.empty:
                return {"error": "No earnings calendar data available"}
            
            # Get next earnings
            next_earnings = calendar.iloc[0] if not calendar.empty else None
            
            if next_earnings is not None:
                return {
                    'symbol': symbol,
                    'next_earnings_date': str(next_earnings.get('Earnings Date', 'Unknown')),
                    'estimate': next_earnings.get('EPS Estimate', 'N/A'),
                    'actual': next_earnings.get('EPS Actual', 'N/A'),
                    'surprise': next_earnings.get('EPS Surprise', 'N/A'),
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            else:
                return {"error": "No upcoming earnings found"}
                
        except Exception as e:
            st.error(f"Error fetching earnings data: {str(e)}")
            return {"error": f"Failed to fetch earnings: {str(e)}"}
    
    def get_company_financials(self, company_name: str) -> Dict:
        """
        Get financial data for a company by name
        
        Args:
            company_name: Company name (e.g., 'NVIDIA', 'AMD')
            
        Returns:
            Dictionary with financial data
        """
        # Try to find the stock symbol
        common_symbols = {
            'nvidia': 'NVDA',
            'amd': 'AMD',
            'intel': 'INTC',
            'tsmc': 'TSM',
            'qualcomm': 'QCOM',
            'broadcom': 'AVGO',
            'micron': 'MU',
            'nxp': 'NXPI',
            'marvell': 'MRVL',
            'skyworks': 'SWKS'
        }
        
        symbol = common_symbols.get(company_name.lower())
        if not symbol:
            return {"error": f"Unknown company: {company_name}"}
        
        # Get comprehensive financial data
        stock_info = self.get_stock_info(symbol)
        sentiment = self.get_market_sentiment(symbol)
        earnings = self.get_earnings_calendar(symbol)
        
        return {
            'company_name': company_name,
            'symbol': symbol,
            'stock_info': stock_info,
            'market_sentiment': sentiment,
            'earnings': earnings,
            'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
