import openai
import streamlit as st
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

class ReasoningEngine:
    """Advanced reasoning engine for complex semiconductor intelligence queries"""
    
    def __init__(self, openai_client: openai.OpenAI, model: str = "gpt-4"):
        self.client = openai_client
        self.model = model
        self.reasoning_trace = []
    
    def decompose_query(self, user_query: str) -> Dict[str, Any]:
        """
        Break down a complex query into logical subtasks
        
        Args:
            user_query: Complex user query (e.g., "Compare AMD and NVIDIA's GPU strategies")
            
        Returns:
            Dictionary with decomposed subtasks and reasoning plan
        """
        try:
            system_prompt = self._create_decomposition_prompt()
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Decompose this query: {user_query}"}
                ],
                temperature=0.1,
                max_tokens=1000
            )
            
            decomposition = response.choices[0].message.content
            
            # Parse the structured response
            parsed_decomposition = self._parse_decomposition(decomposition)
            
            # Store reasoning trace
            self.reasoning_trace.append({
                'step': 'query_decomposition',
                'query': user_query,
                'decomposition': parsed_decomposition,
                'timestamp': datetime.now().isoformat()
            })
            
            return parsed_decomposition
            
        except Exception as e:
            st.error(f"Error in query decomposition: {str(e)}")
            return self._fallback_decomposition(user_query)
    
    def _create_decomposition_prompt(self) -> str:
        """Create the system prompt for query decomposition"""
        return """You are a semiconductor industry data analyst. Your task is to break down complex queries into logical subtasks that will gather REAL and SPECIFIC information.

For each query, identify:
1. **Entities** (companies, products, technologies)
2. **Data requirements** (news, financials, benchmarks, patents)
3. **Logical sequence** of analysis steps
4. **Specific data points** to gather

Return your response in this JSON format:
{
    "query_type": "comparison|analysis|trend|impact",
    "entities": ["company1", "company2"],
    "subtasks": [
        {
            "id": "task_1",
            "description": "Fetch recent news about specific products or developments",
            "tool": "news_api",
            "parameters": {"companies": ["AMD", "NVIDIA"], "topic": "specific product names or recent announcements"},
            "priority": 1
        }
    ],
    "comparison_dimensions": ["actual_products", "real_announcements", "concrete_developments"],
    "expected_insights": ["specific_findings", "actual_news", "real_developments"]
}

Focus on gathering SPECIFIC and CURRENT information, not generic business analysis."""
    
    def _parse_decomposition(self, decomposition: str) -> Dict[str, Any]:
        """Parse the AI-generated decomposition response"""
        try:
            # Try to extract JSON from the response
            if '{' in decomposition and '}' in decomposition:
                start = decomposition.find('{')
                end = decomposition.rfind('}') + 1
                json_str = decomposition[start:end]
                return json.loads(json_str)
            else:
                # Fallback parsing
                return self._fallback_decomposition("")
        except json.JSONDecodeError:
            st.warning("Failed to parse AI decomposition, using fallback")
            return self._fallback_decomposition("")
    
    def _fallback_decomposition(self, query: str) -> Dict[str, Any]:
        """Fallback decomposition for common query patterns"""
        query_lower = query.lower()
        
        if 'compare' in query_lower:
            return {
                "query_type": "comparison",
                "entities": self._extract_companies(query),
                "subtasks": [
                    {
                        "id": "task_1",
                        "description": "Get company overviews and recent news",
                        "tool": "news_api",
                        "parameters": {"companies": self._extract_companies(query)},
                        "priority": 1
                    },
                    {
                        "id": "task_2",
                        "description": "Analyze financial performance",
                        "tool": "financial_api",
                        "parameters": {"companies": self._extract_companies(query)},
                        "priority": 2
                    },
                    {
                        "id": "task_3",
                        "description": "Compare technology strategies",
                        "tool": "news_api",
                        "parameters": {"topic": "technology strategy innovation"},
                        "priority": 3
                    }
                ],
                "comparison_dimensions": ["strategy", "performance", "innovation"],
                "expected_insights": ["competitive_positioning", "market_dynamics"]
            }
        else:
            return {
                "query_type": "analysis",
                "entities": self._extract_companies(query),
                "subtasks": [
                    {
                        "id": "task_1",
                        "description": "Research recent developments",
                        "tool": "news_api",
                        "parameters": {"topic": query},
                        "priority": 1
                    }
                ],
                "comparison_dimensions": ["trends", "developments"],
                "expected_insights": ["key_findings", "implications"]
            }
    
    def _extract_companies(self, query: str) -> List[str]:
        """Extract company names from query"""
        companies = {
            'amd': 'AMD', 'nvidia': 'NVIDIA', 'intel': 'Intel', 'tsmc': 'TSMC',
            'qualcomm': 'Qualcomm', 'broadcom': 'Broadcom', 'micron': 'Micron',
            'samsung': 'Samsung', 'sk hynix': 'SK Hynix', 'mediatek': 'MediaTek'
        }
        
        found = []
        query_lower = query.lower()
        st.info(f"🔍 DEBUG EXTRACT: Query = '{query}'")
        st.info(f"🔍 DEBUG EXTRACT: Query lower = '{query_lower}'")
        
        for company_key, company_name in companies.items():
            if company_key in query_lower:
                found.append(company_name)
                st.info(f"🔍 DEBUG EXTRACT: Found '{company_key}' -> '{company_name}'")
        
        st.info(f"🔍 DEBUG EXTRACT: Final companies = {found}")
        return found if found else ['semiconductor industry']
    
    def execute_analysis_plan(self, decomposition: Dict[str, Any], toolkit) -> Dict[str, Any]:
        """
        Execute the analysis plan using the appropriate tools
        
        Args:
            decomposition: Parsed query decomposition
            toolkit: Toolkit instance with data gathering methods
            
        Returns:
            Dictionary with gathered data and analysis results
        """
        try:
            results = {
                'query_type': decomposition.get('query_type', 'analysis'),
                'entities': decomposition.get('entities', []),
                'data_gathered': {},
                'analysis_results': {},
                'execution_trace': []
            }
            
            # Execute subtasks in priority order
            subtasks = sorted(decomposition.get('subtasks', []), key=lambda x: x.get('priority', 1))
            
            for subtask in subtasks:
                task_result = self._execute_subtask(subtask, toolkit)
                results['data_gathered'][subtask['id']] = task_result
                results['execution_trace'].append({
                    'task_id': subtask['id'],
                    'description': subtask['description'],
                    'tool_used': subtask['tool'],
                    'result_summary': self._summarize_task_result(task_result),
                    'timestamp': datetime.now().isoformat()
                })
            
            # Synthesize insights
            results['analysis_results'] = self._synthesize_insights(results['data_gathered'], decomposition)
            
            return results
            
        except Exception as e:
            st.error(f"Error executing analysis plan: {str(e)}")
            return {'error': str(e)}
    
    def _execute_subtask(self, subtask: Dict[str, Any], toolkit) -> Dict[str, Any]:
        """Execute a single subtask using the appropriate tool"""
        try:
            tool_name = subtask.get('tool', '')
            parameters = subtask.get('parameters', {})
            
            if tool_name == 'news_api':
                if 'companies' in parameters:
                    return toolkit.get_company_news_batch(parameters['companies'])
                elif 'topic' in parameters:
                    return toolkit.get_topic_news(parameters['topic'])
            
            elif tool_name == 'financial_api':
                if 'companies' in parameters:
                    return toolkit.get_companies_financials(parameters['companies'])
            
            elif tool_name == 'benchmark_api':
                if 'products' in parameters:
                    return toolkit.get_performance_benchmarks(parameters['products'])
            
            elif tool_name == 'patent_api':
                if 'companies' in parameters:
                    return toolkit.get_company_patents(parameters['companies'])
            
            else:
                return {'error': f'Unknown tool: {tool_name}'}
                
        except Exception as e:
            return {'error': f'Tool execution failed: {str(e)}'}
    
    def _summarize_task_result(self, result: Dict[str, Any]) -> str:
        """Create a summary of task execution result"""
        if 'error' in result:
            return f"Failed: {result['error']}"
        
        if 'articles' in result:
            return f"Found {len(result['articles'])} articles"
        elif 'financial_data' in result:
            return f"Retrieved financial data for {len(result['financial_data'])} companies"
        elif 'benchmarks' in result:
            return f"Found {len(result['benchmarks'])} benchmark results"
        else:
            return "Data gathered successfully"
    
    def _synthesize_insights(self, data_gathered: Dict[str, Any], decomposition: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesize insights from gathered data"""
        try:
            # Prepare context for GPT-4 synthesis
            context = self._prepare_synthesis_context(data_gathered, decomposition)
            
            system_prompt = self._create_synthesis_prompt()
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": context}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            synthesis = response.choices[0].message.content
            
            # Store reasoning trace
            self.reasoning_trace.append({
                'step': 'insight_synthesis',
                'data_gathered': data_gathered,
                'synthesis': synthesis,
                'timestamp': datetime.now().isoformat()
            })
            
            return {
                'synthesized_insights': synthesis,
                'data_summary': self._create_data_summary(data_gathered),
                'confidence_score': self._calculate_confidence_score(data_gathered)
            }
            
        except Exception as e:
            st.error(f"Error in insight synthesis: {str(e)}")
            return {'error': str(e)}
    
    def _prepare_synthesis_context(self, data_gathered: Dict[str, Any], decomposition: Dict[str, Any]) -> str:
        """Prepare context for GPT-4 insight synthesis"""
        # Debug: Show what data we actually have
        st.info(f"🔍 DEBUG: Data gathered keys: {list(data_gathered.keys())}")
        for key, value in data_gathered.items():
            if isinstance(value, dict):
                st.info(f"🔍 DEBUG: {key} contains: {list(value.keys())}")
                if 'company_news' in value:
                    total_articles = sum(len(company_data.get('articles', [])) for company_data in value['company_news'].values())
                    st.info(f"🔍 DEBUG: Total articles in {key}: {total_articles}")
            else:
                st.info(f"🔍 DEBUG: {key} type: {type(value)}")
        context_parts = []
        
        context_parts.append(f"Query Type: {decomposition.get('query_type', 'analysis')}")
        context_parts.append(f"Entities: {', '.join(decomposition.get('entities', []))}")
        context_parts.append(f"Expected Insights: {', '.join(decomposition.get('expected_insights', []))}")
        context_parts.append("\n=== GATHERED DATA ===")
        
        for task_id, task_data in data_gathered.items():
            context_parts.append(f"\nTask {task_id}:")
            if 'error' not in task_data:
                context_parts.append(f"  Data: {self._summarize_task_result(task_data)}")
            else:
                context_parts.append(f"  Error: {task_data['error']}")
        
        return "\n".join(context_parts)
    
    def _create_synthesis_prompt(self) -> str:
        """Create the system prompt for insight synthesis"""
        return """You are a semiconductor industry data analyst synthesizing REAL news and data for executives.

Your task is to create a comprehensive analysis based on the ACTUAL gathered data.

Structure your response as:

📰 **LATEST DEVELOPMENTS**
[Summary of the most recent and important news based on actual articles]

🔍 **KEY FINDINGS**
• [Finding 1 - with specific product names, dates, or company statements from the data]
• [Finding 2 - cite actual news when possible]
• [Finding 3 - focus on what the data actually shows]

📊 **DATA ANALYSIS**
[Analysis of the gathered information, highlighting specific facts and developments]

⚠️ **IMPORTANT NOTES**
• [Any limitations or gaps in the available data]
• [What we know vs. what we don't know from the sources]

**CRITICAL**: Base your response ONLY on the actual data gathered. If the data is limited, acknowledge this instead of making up generic insights. Focus on WHAT THE DATA SHOWS rather than generic business analysis."""
    
    def _create_data_summary(self, data_gathered: Dict[str, Any]) -> Dict[str, Any]:
        """Create a summary of gathered data"""
        summary = {
            'total_tasks': len(data_gathered),
            'successful_tasks': 0,
            'failed_tasks': 0,
            'data_types': []
        }
        
        for task_data in data_gathered.values():
            if 'error' in task_data:
                summary['failed_tasks'] += 1
            else:
                summary['successful_tasks'] += 1
                
                if 'articles' in task_data:
                    summary['data_types'].append('news')
                if 'financial_data' in task_data:
                    summary['data_types'].append('financial')
                if 'benchmarks' in task_data:
                    summary['data_types'].append('benchmarks')
        
        return summary
    
    def _calculate_confidence_score(self, data_gathered: Dict[str, Any]) -> str:
        """Calculate confidence score based on data quality"""
        total_tasks = len(data_gathered)
        successful_tasks = sum(1 for data in data_gathered.values() if 'error' not in data)
        
        success_rate = successful_tasks / total_tasks if total_tasks > 0 else 0
        
        if success_rate >= 0.8:
            return "high"
        elif success_rate >= 0.6:
            return "medium"
        else:
            return "low"
    
    def get_reasoning_trace(self) -> List[Dict[str, Any]]:
        """Get the complete reasoning trace for transparency"""
        return self.reasoning_trace
    
    def clear_trace(self):
        """Clear the reasoning trace"""
        self.reasoning_trace = []
