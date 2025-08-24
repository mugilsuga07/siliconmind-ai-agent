import streamlit as st
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
import json

class SemiconductorToolkit:
    """Enhanced toolkit for gathering semiconductor industry data from multiple sources"""
    
    def __init__(self, news_api, financial_api):
        self.news_api = news_api
        self.financial_api = financial_api
        self.benchmark_data = self._load_benchmark_data()
        self.patent_data = self._load_patent_data()
    
    def get_company_news_batch(self, companies: List[str], max_articles_per_company: int = 3) -> Dict[str, Any]:
        """
        Get news for multiple companies in batch
        
        Args:
            companies: List of company names
            max_articles_per_company: Maximum articles per company
            
        Returns:
            Dictionary with news data organized by company
        """
        try:
            all_news = {}
            
            for company in companies:
                # Use get_company_news for better company-specific results
                company_news = self.news_api.get_company_news(company, max_articles_per_company)
                st.info(f"🔍 DEBUG: Fetched {len(company_news)} articles for {company}")
                all_news[company] = {
                    'articles': company_news,
                    'article_count': len(company_news),
                    'latest_article': company_news[0] if company_news else None,
                    'topics': self._extract_topics(company_news)
                }
            
            return {
                'companies_analyzed': companies,
                'total_articles': sum(len(data['articles']) for data in all_news.values()),
                'company_news': all_news,
                'gathered_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': f'Failed to get company news batch: {str(e)}'}
    
    def get_topic_news(self, topic: str, max_articles: int = 5) -> Dict[str, Any]:
        """
        Get news for a specific topic across the industry
        
        Args:
            topic: Topic to search for
            max_articles: Maximum number of articles
            
        Returns:
            Dictionary with topic news data
        """
        try:
            articles = self.news_api.search_news(topic, max_articles)
            
            return {
                'topic': topic,
                'articles': articles,
                'article_count': len(articles),
                'topics': self._extract_topics(articles),
                'gathered_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': f'Failed to get topic news: {str(e)}'}
    
    def get_companies_financials(self, companies: List[str]) -> Dict[str, Any]:
        """
        Get financial data for multiple companies
        
        Args:
            companies: List of company names
            
        Returns:
            Dictionary with financial data organized by company
        """
        try:
            all_financials = {}
            
            for company in companies:
                company_financials = self.financial_api.get_company_financials(company)
                all_financials[company] = company_financials
            
            return {
                'companies_analyzed': companies,
                'financial_data': all_financials,
                'gathered_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': f'Failed to get companies financials: {str(e)}'}
    
    def get_performance_benchmarks(self, products: List[str]) -> Dict[str, Any]:
        """
        Get performance benchmarks for semiconductor products
        
        Args:
            products: List of product names/identifiers
            
        Returns:
            Dictionary with benchmark data
        """
        try:
            benchmarks = {}
            
            for product in products:
                if product.lower() in self.benchmark_data:
                    benchmarks[product] = self.benchmark_data[product.lower()]
                else:
                    # Try to find similar products
                    similar_products = self._find_similar_products(product)
                    if similar_products:
                        benchmarks[product] = {
                            'found': False,
                            'similar_products': similar_products,
                            'note': 'Exact product not found, showing similar alternatives'
                        }
                    else:
                        benchmarks[product] = {
                            'found': False,
                            'note': 'No benchmark data available'
                        }
            
            return {
                'products_requested': products,
                'benchmarks': benchmarks,
                'gathered_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': f'Failed to get performance benchmarks: {str(e)}'}
    
    def get_company_patents(self, companies: List[str]) -> Dict[str, Any]:
        """
        Get patent activity data for companies
        
        Args:
            companies: List of company names
            
        Returns:
            Dictionary with patent data
        """
        try:
            patent_data = {}
            
            for company in companies:
                company_key = company.lower().replace(' ', '_')
                if company_key in self.patent_data:
                    patent_data[company] = self.patent_data[company_key]
                else:
                    patent_data[company] = {
                        'found': False,
                        'note': 'Patent data not available for this company'
                    }
            
            return {
                'companies_analyzed': companies,
                'patent_data': patent_data,
                'gathered_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': f'Failed to get company patents: {str(e)}'}
    
    def get_market_overview(self) -> Dict[str, Any]:
        """
        Get comprehensive market overview data
        
        Returns:
            Dictionary with market overview data
        """
        try:
            # Get general semiconductor industry news
            industry_news = self.get_topic_news("semiconductor industry market trends", 5)
            
            # Get financial data for major companies
            major_companies = ['NVIDIA', 'AMD', 'Intel', 'TSMC', 'Qualcomm']
            financials = self.get_companies_financials(major_companies)
            
            # Get technology trend news
            tech_trends = self.get_topic_news("AI chips artificial intelligence semiconductors", 3)
            
            return {
                'market_news': industry_news,
                'major_companies_financials': financials,
                'technology_trends': tech_trends,
                'gathered_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': f'Failed to get market overview: {str(e)}'}
    
    def get_competitive_analysis(self, companies: List[str]) -> Dict[str, Any]:
        """
        Get comprehensive competitive analysis data
        
        Args:
            companies: List of companies to compare
            
        Returns:
            Dictionary with competitive analysis data
        """
        try:
            # Get news for all companies
            news_data = self.get_company_news_batch(companies, 4)
            
            # Get financial data for comparison
            financial_data = self.get_companies_financials(companies)
            
            # Get patent activity for innovation comparison
            patent_data = self.get_company_patents(companies)
            
            # Get industry context news
            industry_context = self.get_topic_news("semiconductor competition market share", 3)
            
            return {
                'companies_compared': companies,
                'news_analysis': news_data,
                'financial_comparison': financial_data,
                'innovation_metrics': patent_data,
                'industry_context': industry_context,
                'gathered_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': f'Failed to get competitive analysis: {str(e)}'}
    
    def _extract_topics(self, articles: List[Dict[str, Any]]) -> List[str]:
        """Extract common topics from articles"""
        if not articles:
            return []
        
        # Simple topic extraction based on common semiconductor terms
        semiconductor_topics = [
            'AI', 'GPU', 'CPU', 'memory', 'foundry', 'manufacturing',
            'innovation', 'patents', 'financial', 'earnings', 'launch',
            'technology', 'performance', 'benchmarks', 'supply chain'
        ]
        
        found_topics = []
        for article in articles:
            title_desc = f"{article.get('title', '')} {article.get('description', '')}".lower()
            for topic in semiconductor_topics:
                if topic.lower() in title_desc and topic not in found_topics:
                    found_topics.append(topic)
        
        return found_topics[:5]  # Return top 5 topics
    
    def _find_similar_products(self, product: str) -> List[str]:
        """Find similar products in benchmark data"""
        product_lower = product.lower()
        similar = []
        
        for benchmark_product in self.benchmark_data.keys():
            if any(word in benchmark_product for word in product_lower.split()):
                similar.append(benchmark_product)
        
        return similar[:3]  # Return top 3 similar products
    
    def _load_benchmark_data(self) -> Dict[str, Any]:
        """Load benchmark data (placeholder - in real implementation, this would come from a database or API)"""
        return {
            'nvidia_rtx_4090': {
                'product': 'NVIDIA RTX 4090',
                'category': 'GPU',
                'performance_score': 100,
                'benchmarks': {
                    '3dmark_timespy': 25000,
                    'cinebench_r23': 45000,
                    'blender_bmw': '2.1s'
                },
                'launch_date': '2022-10-12',
                'price': '$1599'
            },
            'amd_rx_7900_xtx': {
                'product': 'AMD RX 7900 XTX',
                'category': 'GPU',
                'performance_score': 92,
                'benchmarks': {
                    '3dmark_timespy': 23000,
                    'cinebench_r23': 42000,
                    'blender_bmw': '2.3s'
                },
                'launch_date': '2022-12-13',
                'price': '$999'
            },
            'intel_core_i9_13900k': {
                'product': 'Intel Core i9-13900K',
                'category': 'CPU',
                'performance_score': 95,
                'benchmarks': {
                    'cinebench_r23_single': 2200,
                    'cinebench_r23_multi': 40000,
                    'geekbench_5_single': 2200,
                    'geekbench_5_multi': 28000
                },
                'launch_date': '2022-10-20',
                'price': '$589'
            },
            'amd_ryzen_9_7950x': {
                'product': 'AMD Ryzen 9 7950X',
                'category': 'CPU',
                'performance_score': 93,
                'benchmarks': {
                    'cinebench_r23_single': 2100,
                    'cinebench_r23_multi': 38000,
                    'geekbench_5_single': 2100,
                    'geekbench_5_multi': 27000
                },
                'launch_date': '2022-09-27',
                'price': '$699'
            }
        }
    
    def _load_patent_data(self) -> Dict[str, Any]:
        """Load patent data (placeholder - in real implementation, this would come from a patent API)"""
        return {
            'nvidia': {
                'company': 'NVIDIA',
                'total_patents': 8500,
                'recent_patents': 150,
                'key_areas': ['AI/ML', 'Graphics Processing', 'Data Center'],
                'innovation_score': 95,
                'patent_trend': 'increasing'
            },
            'amd': {
                'company': 'AMD',
                'total_patents': 4200,
                'recent_patents': 85,
                'key_areas': ['CPU Architecture', 'GPU Design', 'Power Efficiency'],
                'innovation_score': 88,
                'patent_trend': 'stable'
            },
            'intel': {
                'company': 'Intel',
                'total_patents': 12000,
                'recent_patents': 200,
                'key_areas': ['CPU Design', 'Manufacturing', 'AI Acceleration'],
                'innovation_score': 92,
                'patent_trend': 'stable'
            },
            'tsmc': {
                'company': 'TSMC',
                'total_patents': 6800,
                'recent_patents': 120,
                'key_areas': ['Manufacturing', 'Process Technology', 'Packaging'],
                'innovation_score': 90,
                'patent_trend': 'increasing'
            },
            'qualcomm': {
                'company': 'Qualcomm',
                'total_patents': 4500,
                'recent_patents': 95,
                'key_areas': ['Wireless', 'Mobile Processors', 'AI/ML'],
                'innovation_score': 87,
                'patent_trend': 'stable'
            }
        }
    
    def get_data_summary(self) -> Dict[str, Any]:
        """Get a summary of available data sources and capabilities"""
        return {
            'available_tools': [
                'news_api',
                'financial_api', 
                'benchmark_api',
                'patent_api'
            ],
            'data_sources': [
                'GNews API',
                'Yahoo Finance',
                'Alpha Vantage',
                'Performance Benchmarks',
                'Patent Activity Data'
            ],
            'capabilities': [
                'Multi-company news analysis',
                'Financial performance comparison',
                'Product performance benchmarking',
                'Innovation and patent analysis',
                'Market trend analysis',
                'Competitive intelligence'
            ],
            'last_updated': datetime.now().isoformat()
        }
