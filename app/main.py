import streamlit as st
import time
from datetime import datetime
from typing import List, Dict, Any

# Import our modules
from utils.config import config
from data.news_api import NewsAPI
from data.financial_api import FinancialAPI
from agent.core import SemiconductorAgent
from agent.reasoning import ReasoningEngine
from agent.toolkit import SemiconductorToolkit
from agent.reporting import ExecutiveReporter
from ui.chat_interface import ChatInterface

def main():
    """Main Streamlit application"""
    
    # Page configuration
    st.set_page_config(
        page_title="SiliconMind",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling and readability
    st.markdown("""
    <style>
    /* Main page styling - BACKGROUND COLORS HERE */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        background-color: #F8E8EE;  /* Light pink/rose background */
    }
    
    /* Page background */
    .stApp {
        background-color: #F8E8EE;  /* Light pink/rose background */
    }
    
    /* Chat message styling */
    .stChatMessage {
        background-color: #ffffff;
        border: 2px solid #e0e0e0;
        border-radius: 15px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .stChatMessage.user {
        background-color: #e3f2fd;
        border-color: #2196f3;
    }
    
    .stChatMessage.assistant {
        background-color: #f3e5f5;
        border-color: #9c27b0;
    }
    
    /* Text readability */
    .stMarkdown {
        color: #000000;  /* Black text */
        line-height: 1.6;
        font-size: 16px;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #000000 !important;  /* Black headers - force override */
        font-weight: 600;
    }
    
    /* Specific title styling for SiliconMind */
    .main .block-container h1 {
        color: #000000 !important;  /* Force black color for main title */
        font-weight: 600;
    }
    
    /* Streamlit title override */
    .stTitle {
        color: #000000 !important;  /* Force black color for Streamlit title */
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #F8E8EE;  /* Light pink/rose background */
    }
    
    /* Button styling */
    .stButton > button {
        background-color: #F2BED1 !important;
        color: #000000 !important;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 500;
        border: none !important;
    }
    
    .stButton > button:hover {
        background-color: #E8A5C4 !important;
        color: #000000 !important;
    }
    
    /* Input styling */
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #e0e0e0;
        background-color: #ffffff;
        color: #000000;  /* Black text in input */
    }
    
    /* Metric containers */
    .metric-container {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        border: 2px solid #e0e0e0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Better contrast for text */
    .stText {
        color: #000000;  /* Black text */
    }
    
    /* Success/Error messages */
    .stSuccess {
        background-color: #d4edda;
        border-color: #c3e6cb;
        color: #155724;
    }
    
    .stError {
        background-color: #f8d7da;
        border-color: #f5c6cb;
        color: #721c24;
    }
    
    /* Warning messages */
    .stWarning {
        background-color: #fff3cd;
        border-color: #ffeaa7;
        color: #856404;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize chat interface
    chat_ui = ChatInterface()
    
    # Check API configuration
    if not config.validate():
        missing_keys = config.get_missing_keys()
        st.error(f"❌ Missing API keys: {', '.join(missing_keys)}")
        st.info("Please create a `.env` file with the required API keys. See `config/env_example.txt` for reference.")
        st.stop()
    
    # Initialize APIs and Phase 2 components
    try:
        news_api = NewsAPI(config.GNEWS_API_KEY)
        financial_api = FinancialAPI(config.ALPHA_VANTAGE_API_KEY)
        
        # Store APIs in session state for debug access
        st.session_state.news_api = news_api
        st.session_state.financial_api = financial_api
        
        # Phase 1: Basic agent
        agent = SemiconductorAgent(config.OPENAI_API_KEY, config.OPENAI_MODEL)
        
        # Phase 2: Enhanced components
        toolkit = SemiconductorToolkit(news_api, financial_api)
        reasoning_engine = ReasoningEngine(agent.client, config.OPENAI_MODEL)
        reporter = ExecutiveReporter()
        

        
    except Exception as e:
        st.error(f"❌ Error initializing APIs: {str(e)}")
        st.stop()
    
    # Simple title
    st.title("SiliconMind")
    st.markdown("---")
    
    # Chat input at the top
    st.markdown("### 💬 **Ask Your Question**")
    
    # Initialize query input key if not exists
    if 'input_key' not in st.session_state:
        st.session_state.input_key = 0
    
    query = st.text_input(
        "Ask about semiconductor companies, markets, or technologies...",
        key=f"top_chat_input_{st.session_state.input_key}",
        placeholder="e.g., What's new with NVIDIA?",
        label_visibility="collapsed"
    )
    
    # Generate button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("Generate", use_container_width=True, type="primary"):
            if query and not st.session_state.get('processing', False):
                # Set processing state to prevent multiple triggers
                st.session_state.processing = True
                
                # Clear the input field by incrementing the key
                st.session_state.input_key += 1
                
                # Check if this is a complex query that needs Phase 2
                if _is_complex_query(query):
                    process_user_query_phase2(query, news_api, financial_api, agent, toolkit, reasoning_engine, reporter, chat_ui)
                else:
                    # Use Phase 1 for simple queries
                    process_user_query_phase1(query, news_api, financial_api, agent, chat_ui)
                
                # Force a rerun to show the cleared input and processing
                st.rerun()
    
    st.markdown("---")
    
    # Chat messages
    chat_ui.render_chat_messages()
    


def _is_complex_query(query: str) -> bool:
    """Determine if a query needs Phase 2 processing"""
    complex_keywords = [
        'compare', 'versus', 'vs', 'analysis', 'comprehensive', 'overview',
        'strategy', 'trends', 'market', 'competitive', 'benchmark'
    ]
    
    query_lower = query.lower()
    return any(keyword in query_lower for keyword in complex_keywords)

def process_user_query_phase1(query: str, news_api: NewsAPI, financial_api: FinancialAPI, 
                             agent: SemiconductorAgent, chat_ui: ChatInterface):
    """Process user query using Phase 1 capabilities (simple data fetching + GPT-4 analysis)"""
    
    # Set processing state
    st.session_state.processing = True
    start_time = time.time()
    
    try:
        # Add user message to chat
        chat_ui.add_user_message(query)
        
        # Show processing state
        with st.spinner("📡 **Phase 1**: Fetching real-time data and generating insights..."):
            
            # Phase 1: Fetch real-time data
            st.info("🔍 **Step 1**: Fetching latest news and financial data...")
            
            # Extract company names from query
            companies = extract_entities(query)
            
            # Fetch news data
            news_data = []
            if companies:
                for company in companies:
                    st.info(f"🔍 Fetching news for {company}...")
                    company_news = news_api.get_company_news(company, 6)
                    if company_news:
                        news_data.extend(company_news)
                        st.success(f"✅ Found {len(company_news)} articles for {company}")
                    else:
                        st.warning(f"⚠️ No news found for {company}")
            else:
                # Fallback: search for general semiconductor news
                st.info("🔍 Searching for general semiconductor news...")
                news_data = news_api.search_news(query, 8)
                if news_data:
                    st.success(f"✅ Found {len(news_data)} general articles")
                else:
                    st.warning("⚠️ No general news found")
            
            # Fetch financial data
            financial_data = {}
            if companies:
                for company in companies:
                    try:
                        st.info(f"💰 Fetching financial data for {company}...")
                        company_financials = financial_api.get_company_financials(company)
                        if 'error' not in company_financials:
                            financial_data[company] = company_financials
                            st.success(f"✅ Financial data retrieved for {company}")
                        else:
                            st.warning(f"⚠️ Financial data error for {company}: {company_financials.get('error', 'Unknown error')}")
                    except Exception as e:
                        st.warning(f"⚠️ Could not fetch financial data for {company}: {str(e)}")
            
            # Data quality check
            if not news_data and not financial_data:
                st.error("❌ **Critical Issue**: No data retrieved from any source. Please check API configurations.")
                return
            elif len(news_data) < 3:
                st.warning("⚠️ **Limited Data**: Only a few news articles found. Analysis may be limited.")
            
            # Phase 1: Generate insights using GPT-4
            st.info("🧠 **Step 2**: Analyzing data with GPT-4...")
            
            analysis_result = agent.analyze_query(query, news_data, financial_data)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Add assistant response to chat
            metadata = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'confidence': analysis_result.get('confidence', 'medium'),
                'processing_time': processing_time,
                'phase': 'Phase 1 - Data Fetching + AI Analysis',
                'data_sources': len(news_data) + len(financial_data)
            }
            
            chat_ui.add_assistant_message(
                analysis_result['analysis'],
                analysis_result.get('sources', []),
                metadata
            )
            
            # Show success message
            st.success(f"Phase 1 analysis complete in {processing_time:.1f} seconds")
            
    except Exception as e:
        error_msg = f"Error in Phase 1 processing: {str(e)}"
        chat_ui.show_error_message(error_msg)
        st.error(error_msg)
    
    finally:
        # Reset processing state
        st.session_state.processing = False


    

    


def process_user_query_phase2(query: str, news_api: NewsAPI, financial_api: FinancialAPI, 
                             agent: SemiconductorAgent, toolkit: SemiconductorToolkit,
                             reasoning_engine: ReasoningEngine, reporter: ExecutiveReporter,
                             chat_ui: ChatInterface):
    """Process user query using Phase 2 reasoning and analysis capabilities"""
    
    # Set processing state
    st.session_state.processing = True
    start_time = time.time()
    
    try:
        # Add user message to chat
        chat_ui.add_user_message(query)
        
        # Show processing state
        with st.spinner("🧠 **Phase 2 AI Agent**: Decomposing query and executing multi-step analysis..."):
            
            # Phase 2: Query Decomposition
            st.info("🔍 **Step 1**: Decomposing complex query into subtasks...")
            decomposition = reasoning_engine.decompose_query(query)
            
            # Phase 2: Execute Analysis Plan (using Phase 1 data fetching)
            st.info("⚡ **Step 2**: Executing analysis plan with multiple data sources...")
            
            # Always fetch fresh data for the current query
            st.info("🔄 **Fetching Fresh Data**: Getting real-time data for current query...")
            
            # Extract companies from decomposition
            companies = decomposition.get('entities', [])
            st.info(f"🔍 **DEBUG PHASE2**: Companies from decomposition: {companies}")
            
            # Fetch Phase 1 data
            phase1_data = {
                'news_data': [],
                'financial_data': {},
                'companies': companies
            }
            
            # Get news data
            for company in companies:
                st.info(f"🔍 Fetching news for {company}...")
                company_news = news_api.get_company_news(company, 3)
                phase1_data['news_data'].extend(company_news)
            
            # Get financial data
            for company in companies:
                try:
                    st.info(f"💰 Fetching financial data for {company}...")
                    company_financials = financial_api.get_company_financials(company)
                    phase1_data['financial_data'][company] = company_financials
                except Exception as e:
                    st.warning(f"⚠️ Could not fetch financial data for {company}: {str(e)}")
            
            # Store Phase 1 data
            st.session_state.phase1_data = phase1_data
            st.success(f"✅ **Fresh Data**: Fetched {len(phase1_data['news_data'])} articles and financial data for {len(companies)} companies")
            
            # Now execute Phase 2 analysis with the data
            analysis_results = reasoning_engine.execute_analysis_plan(decomposition, toolkit)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Phase 2: Generate Executive Report
            st.info("📊 **Step 3**: Generating comprehensive executive report...")
            
            # Get reasoning trace for transparency
            reasoning_trace = reasoning_engine.get_reasoning_trace()
            
            # Add assistant response to chat with Phase 2 capabilities
            metadata = {
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'confidence': analysis_results.get('analysis_results', {}).get('confidence_score', 'low'),
                'processing_time': processing_time,
                'phase': 'Phase 2 - Advanced Reasoning',
                'tasks_executed': len(analysis_results.get('execution_trace', [])),
                'data_sources': len(analysis_results.get('data_gathered', {}))
            }
            
            # Generate the response content
            response_content = generate_phase2_response(analysis_results, decomposition)
            
            chat_ui.add_assistant_message(
                response_content,
                [],  # Sources will be shown in the detailed report
                metadata
            )
            
            # Phase 2: Display Comprehensive Executive Report
            st.markdown("---")
            st.markdown("## 📋 **PHASE 2: COMPREHENSIVE EXECUTIVE REPORT**")
            
            # Generate the full executive report
            reporter.generate_executive_report(analysis_results, reasoning_trace)
            
            # Add comparison table for competitive analysis
            if decomposition.get('query_type') == 'comparison' and 'entities' in decomposition:
                reporter.generate_comparison_table(
                    analysis_results.get('data_gathered', {}),
                    decomposition['entities']
                )
            
            # Show success message
            chat_ui.show_success_message(f"Phase 2 analysis complete in {processing_time:.1f} seconds")
            
    except Exception as e:
        error_msg = f"Error in Phase 2 processing: {str(e)}"
        chat_ui.show_error_message(error_msg)
        st.error(error_msg)
    
    finally:
        # Reset processing state
        st.session_state.processing = False

def generate_phase2_response(analysis_results: Dict[str, Any], decomposition: Dict[str, Any]) -> str:
    """Generate a concise response for the chat interface"""
    
    if 'analysis_results' in analysis_results and 'synthesized_insights' in analysis_results['analysis_results']:
        insights = analysis_results['analysis_results']['synthesized_insights']
        
        # Extract the executive summary and key insights
        lines = insights.split('\n')
        response_parts = []
        
        for line in lines:
            if line.strip().startswith('📊') or line.strip().startswith('🔍'):
                response_parts.append(line.strip())
            elif line.strip().startswith('•') and len(response_parts) < 4:  # Limit to first 4 bullet points
                response_parts.append(line.strip())
        
        if response_parts:
            return "\n\n".join(response_parts)
    
    # Fallback response
    query_type = decomposition.get('query_type', 'analysis')
    entities = decomposition.get('entities', [])
    
    return f"""
🧠 **Phase 2 Analysis Complete**

**Query Type:** {query_type.title()}
**Entities Analyzed:** {', '.join(entities) if entities else 'Industry-wide'}

The comprehensive analysis has been completed using advanced reasoning and multiple data sources. 
See the detailed executive report below for strategic insights and recommendations.
    """.strip()

def extract_entities(query: str) -> List[str]:
    """Extract company names and entities from user query"""
    
    # Common semiconductor companies
    companies = {
        'nvidia': 'NVIDIA',
        'amd': 'AMD',
        'intel': 'Intel',
        'tsmc': 'TSMC',
        'qualcomm': 'Qualcomm',
        'broadcom': 'Broadcom',
        'micron': 'Micron',
        'nxp': 'NXP',
        'marvell': 'Marvell',
        'skyworks': 'Skyworks',
        'samsung': 'Samsung',
        'sk hynix': 'SK Hynix',
        'mediatek': 'MediaTek',
        'infineon': 'Infineon',
        'stmicroelectronics': 'STMicroelectronics',
        'analog devices': 'Analog Devices',
        'texas instruments': 'Texas Instruments',
        'maxim integrated': 'Maxim Integrated',
        'onsemi': 'onsemi',
        'microchip': 'Microchip Technology'
    }
    
    # Extract company names from query
    found_entities = []
    query_lower = query.lower()
    
    st.info(f"🔍 DEBUG MAIN EXTRACT: Query = '{query}'")
    st.info(f"🔍 DEBUG MAIN EXTRACT: Query lower = '{query_lower}'")
    
    for company_key, company_name in companies.items():
        if company_key in query_lower:
            found_entities.append(company_name)
            st.info(f"🔍 DEBUG MAIN EXTRACT: Found '{company_key}' -> '{company_name}'")
    
    # If no specific companies found, look for industry terms
    if not found_entities:
        industry_terms = [
            'semiconductor', 'chip', 'ai chip', 'gpu', 'cpu', 'memory',
            'foundry', 'fab', 'design', 'manufacturing', 'supply chain'
        ]
        
        for term in industry_terms:
            if term in query_lower:
                found_entities.append(term.title())
    
    st.info(f"🔍 DEBUG MAIN EXTRACT: Final entities = {found_entities}")
    return found_entities



if __name__ == "__main__":
    main()
