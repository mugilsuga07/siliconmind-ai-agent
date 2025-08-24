import streamlit as st
import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

class ExecutiveReporter:
    """Enhanced reporting module for executive-level semiconductor intelligence reports"""
    
    def __init__(self):
        self.report_templates = self._load_report_templates()
    
    def generate_executive_report(self, analysis_results: Dict[str, Any], reasoning_trace: List[Dict[str, Any]]) -> None:
        """
        Generate a comprehensive executive report from analysis results
        
        Args:
            analysis_results: Results from the reasoning engine
            reasoning_trace: Complete reasoning trace for transparency
        """
        try:
            # Executive Summary
            self._render_executive_summary(analysis_results)
            
            # Main Analysis
            if 'analysis_results' in analysis_results:
                self._render_main_analysis(analysis_results['analysis_results'])
            
            # Data Summary
            if 'data_gathered' in analysis_results:
                self._render_data_summary(analysis_results['data_gathered'])
            
            # Execution Trace
            if 'execution_trace' in analysis_results:
                self._render_execution_trace(analysis_results['execution_trace'])
            
            # Reasoning Transparency
            if reasoning_trace:
                self._render_reasoning_transparency(reasoning_trace)
            
            # Sources and Confidence
            self._render_sources_and_confidence(analysis_results)
            
        except Exception as e:
            st.error(f"Error generating executive report: {str(e)}")
    
    def _render_executive_summary(self, analysis_results: Dict[str, Any]) -> None:
        """Render the executive summary section"""
        st.markdown("## 📊 **EXECUTIVE SUMMARY**")
        
        query_type = analysis_results.get('query_type', 'Analysis')
        entities = analysis_results.get('entities', [])
        
        summary_text = f"""
        **Query Type:** {query_type.title()}
        **Entities Analyzed:** {', '.join(entities) if entities else 'Industry-wide'}
        **Analysis Completed:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        """
        
        st.info(summary_text)
        
        # Show confidence indicator
        if 'analysis_results' in analysis_results:
            confidence = analysis_results['analysis_results'].get('confidence_score', 'unknown')
            self._render_confidence_badge(confidence)
    
    def _render_main_analysis(self, analysis_results: Dict[str, Any]) -> None:
        """Render the main AI-generated analysis"""
        st.markdown("## 🔍 **STRATEGIC ANALYSIS**")
        
        if 'synthesized_insights' in analysis_results:
            insights = analysis_results['synthesized_insights']
            st.markdown(insights)
        else:
            st.warning("No synthesized insights available")
    
    def _render_data_summary(self, data_gathered: Dict[str, Any]) -> None:
        """Render a summary of gathered data"""
        st.markdown("## 📈 **DATA GATHERING SUMMARY**")
        
        # Create summary metrics
        total_tasks = len(data_gathered)
        successful_tasks = sum(1 for data in data_gathered.values() if 'error' not in data)
        failed_tasks = total_tasks - successful_tasks
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Tasks", total_tasks)
        
        with col2:
            st.metric("Successful", successful_tasks, delta=successful_tasks)
        
        with col3:
            st.metric("Failed", failed_tasks, delta=-failed_tasks)
        
        with col4:
            success_rate = (successful_tasks / total_tasks * 100) if total_tasks > 0 else 0
            st.metric("Success Rate", f"{success_rate:.1f}%")
        
        # Show detailed task results
        with st.expander("📋 **Detailed Task Results**", expanded=False):
            for task_id, task_data in data_gathered.items():
                self._render_task_result(task_id, task_data)
    
    def _render_task_result(self, task_id: str, task_data: Dict[str, Any]) -> None:
        """Render individual task result"""
        st.markdown(f"**Task {task_id}**")
        
        if 'error' in task_data:
            st.error(f"❌ Failed: {task_data['error']}")
        else:
            st.success("✅ Completed successfully")
            
            # Show data summary
            if 'articles' in task_data:
                st.info(f"📰 Found {len(task_data['articles'])} articles")
            elif 'financial_data' in task_data:
                companies = list(task_data['financial_data'].keys())
                st.info(f"💰 Retrieved financial data for {len(companies)} companies: {', '.join(companies)}")
            elif 'benchmarks' in task_data:
                products = list(task_data['benchmarks'].keys())
                st.info(f"📊 Found benchmark data for {len(products)} products")
            elif 'patent_data' in task_data:
                companies = list(task_data['patent_data'].keys())
                st.info(f"🔬 Retrieved patent data for {len(companies)} companies")
        
        st.divider()
    
    def _render_execution_trace(self, execution_trace: List[Dict[str, Any]]) -> None:
        """Render the execution trace for transparency"""
        st.markdown("## ⚡ **EXECUTION TRACE**")
        
        # Create a timeline view
        for i, trace in enumerate(execution_trace):
            with st.expander(f"🔍 **Step {i+1}: {trace.get('description', 'Unknown task')}**", expanded=False):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Tool Used:** {trace.get('tool_used', 'Unknown')}")
                    st.markdown(f"**Result:** {trace.get('result_summary', 'No summary')}")
                
                with col2:
                    st.caption(f"⏱️ {trace.get('timestamp', 'Unknown time')}")
    
    def _render_reasoning_transparency(self, reasoning_trace: List[Dict[str, Any]]) -> None:
        """Render reasoning transparency section"""
        st.markdown("## 🧠 **REASONING TRANSPARENCY**")
        
        st.info("""
        This section shows how the AI agent arrived at its conclusions. 
        Understanding the reasoning process builds trust and enables executives to validate insights.
        """)
        
        # Show reasoning steps
        for i, step in enumerate(reasoning_trace):
            step_type = step.get('step', 'Unknown')
            
            with st.expander(f"🧮 **Step {i+1}: {step_type.replace('_', ' ').title()}**", expanded=False):
                if step_type == 'query_decomposition':
                    self._render_decomposition_step(step)
                elif step_type == 'insight_synthesis':
                    self._render_synthesis_step(step)
                else:
                    st.json(step)
    
    def _render_decomposition_step(self, step: Dict[str, Any]) -> None:
        """Render query decomposition step"""
        st.markdown("**Original Query:**")
        st.code(step.get('query', 'No query found'))
        
        st.markdown("**Decomposed into:**")
        decomposition = step.get('decomposition', {})
        
        if 'subtasks' in decomposition:
            st.markdown("**Subtasks:**")
            for subtask in decomposition['subtasks']:
                st.markdown(f"• **{subtask.get('id', 'Unknown')}**: {subtask.get('description', 'No description')}")
                st.markdown(f"  - Tool: {subtask.get('tool', 'Unknown')}")
                st.markdown(f"  - Priority: {subtask.get('priority', 'Unknown')}")
        
        if 'comparison_dimensions' in decomposition:
            st.markdown("**Comparison Dimensions:**")
            for dim in decomposition['comparison_dimensions']:
                st.markdown(f"• {dim}")
    
    def _render_synthesis_step(self, step: Dict[str, Any]) -> None:
        """Render insight synthesis step"""
        st.markdown("**Data Gathered:**")
        
        data_gathered = step.get('data_gathered', {})
        for task_id, task_data in data_gathered.items():
            if 'error' not in task_data:
                st.success(f"✅ {task_id}: Data gathered successfully")
            else:
                st.error(f"❌ {task_id}: {task_data['error']}")
        
        st.markdown("**Synthesized Insights:**")
        synthesis = step.get('synthesis', 'No synthesis available')
        st.markdown(synthesis)
    
    def _render_sources_and_confidence(self, analysis_results: Dict[str, Any]) -> None:
        """Render sources and confidence information"""
        st.markdown("## 🔗 **SOURCES & CONFIDENCE**")
        
        # Confidence score
        if 'analysis_results' in analysis_results:
            confidence = analysis_results['analysis_results'].get('confidence_score', 'unknown')
            st.markdown(f"**Confidence Level:** {self._get_confidence_description(confidence)}")
        
        # Data sources
        if 'data_gathered' in analysis_results:
            st.markdown("**Data Sources Used:**")
            sources_used = set()
            
            for task_data in analysis_results['data_gathered'].values():
                if 'error' not in task_data:
                    if 'articles' in task_data:
                        sources_used.add('📰 News APIs (GNews)')
                    if 'financial_data' in task_data:
                        sources_used.add('💰 Financial APIs (Yahoo Finance, Alpha Vantage)')
                    if 'benchmarks' in task_data:
                        sources_used.add('📊 Performance Benchmarks')
                    if 'patent_data' in task_data:
                        sources_used.add('🔬 Patent Activity Data')
            
            for source in sorted(sources_used):
                st.markdown(f"• {source}")
        
        # Timestamp
        st.caption(f"**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    def _render_confidence_badge(self, confidence: str) -> None:
        """Render confidence badge with appropriate styling"""
        if confidence == 'high':
            st.success("🟢 **High Confidence Analysis**")
        elif confidence == 'medium':
            st.warning("🟡 **Medium Confidence Analysis**")
        elif confidence == 'low':
            st.error("🔴 **Low Confidence Analysis**")
        else:
            st.info("⚪ **Confidence Level Unknown**")
    
    def _get_confidence_description(self, confidence: str) -> str:
        """Get human-readable confidence description"""
        descriptions = {
            'high': '🟢 High - Analysis based on comprehensive, high-quality data from multiple sources',
            'medium': '🟡 Medium - Analysis based on good data with some limitations',
            'low': '🔴 Low - Analysis limited by data availability or quality issues'
        }
        
        return descriptions.get(confidence, '⚪ Unknown confidence level')
    
    def _load_report_templates(self) -> Dict[str, Any]:
        """Load report templates for different query types"""
        return {
            'comparison': {
                'title': 'Competitive Analysis Report',
                'sections': ['Executive Summary', 'Company Comparison', 'Strategic Insights', 'Recommendations']
            },
            'analysis': {
                'title': 'Strategic Analysis Report',
                'sections': ['Executive Summary', 'Key Findings', 'Market Implications', 'Action Items']
            },
            'trend': {
                'title': 'Market Trend Report',
                'sections': ['Executive Summary', 'Trend Analysis', 'Market Impact', 'Strategic Implications']
            },
            'impact': {
                'title': 'Impact Assessment Report',
                'sections': ['Executive Summary', 'Impact Analysis', 'Risk Assessment', 'Mitigation Strategies']
            }
        }
    
    def generate_comparison_table(self, data_gathered: Dict[str, Any], entities: List[str]) -> None:
        """Generate a comparison table for competitive analysis"""
        st.markdown("## 📊 **COMPARISON TABLE**")
        
        try:
            # Extract financial data for comparison
            financial_data = {}
            for task_data in data_gathered.values():
                if 'financial_data' in task_data:
                    financial_data = task_data['financial_data']
                    break
            
            if financial_data and len(entities) > 1:
                # Create comparison dataframe
                comparison_data = []
                
                for entity in entities:
                    if entity in financial_data:
                        entity_data = financial_data[entity]
                        if 'stock_info' in entity_data and 'error' not in entity_data['stock_info']:
                            stock_info = entity_data['stock_info']
                            
                            comparison_data.append({
                                'Company': entity,
                                'Current Price': f"${stock_info.get('current_price', 'N/A')}",
                                'Price Change %': f"{stock_info.get('price_change_pct', 'N/A')}%",
                                'Market Cap': f"${stock_info.get('market_cap', 'N/A'):,}" if isinstance(stock_info.get('market_cap'), (int, float)) else stock_info.get('market_cap', 'N/A'),
                                'P/E Ratio': stock_info.get('pe_ratio', 'N/A'),
                                'Sector': stock_info.get('sector', 'N/A')
                            })
                
                if comparison_data:
                    df = pd.DataFrame(comparison_data)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.warning("No financial data available for comparison")
            else:
                st.info("Financial comparison data not available")
                
        except Exception as e:
            st.error(f"Error generating comparison table: {str(e)}")
    
    def generate_quick_insights(self, analysis_results: Dict[str, Any]) -> None:
        """Generate quick insights summary"""
        st.markdown("## 💡 **QUICK INSIGHTS**")
        
        if 'analysis_results' in analysis_results:
            insights = analysis_results['analysis_results'].get('synthesized_insights', '')
            
            # Extract key points (simple extraction)
            lines = insights.split('\n')
            key_points = []
            
            for line in lines:
                if line.strip().startswith('•') or line.strip().startswith('-'):
                    key_points.append(line.strip())
            
            if key_points:
                for point in key_points[:5]:  # Show top 5 insights
                    st.markdown(point)
            else:
                st.info("No structured insights available")
        else:
            st.warning("No analysis results available")
