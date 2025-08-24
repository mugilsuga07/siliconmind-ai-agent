import streamlit as st
from typing import List, Dict
import json

class ChatInterface:
    """Streamlit chat interface for the Semiconductor Intelligence Agent"""
    
    def __init__(self):
        self.setup_session_state()
    
    def setup_session_state(self):
        """Initialize session state variables"""
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        
        if 'current_query' not in st.session_state:
            st.session_state.current_query = ""
        
        if 'processing' not in st.session_state:
            st.session_state.processing = False
    

            

    
    def render_chat_messages(self):
        """Render the chat message history"""
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                
                # Show sources if available
                if "sources" in message and message["sources"]:
                    self.render_sources(message["sources"])
                

    
    def render_sources(self, sources: List[Dict]):
        """Render source information"""
        if not sources:
            return
        
        st.markdown("**📚 Sources:**")
        
        for i, source in enumerate(sources[:3]):  # Show top 3 sources
            with st.expander(f"{i+1}. {source['title']}", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Source:** {source['source']}")
                    if source.get('url'):
                        st.markdown(f"**URL:** [{source['url']}]({source['url']})")
                    if source.get('published_at'):
                        st.markdown(f"**Published:** {source['published_at']}")
                
                with col2:
                    if source.get('relevance_score'):
                        st.metric("Relevance", f"{source['relevance_score']:.1f}")
                
                if source.get('type') == 'news':
                    st.markdown(f"**Type:** 📰 News Article")
                elif source.get('type') == 'financial':
                    st.markdown(f"**Type:** 📊 Financial Data")
    

    
    def render_chat_input(self):
        """Render the chat input area"""
        # Pre-fill with example if selected
        placeholder = "Ask about semiconductor companies, markets, or technologies..."
        
        query = st.chat_input(
            placeholder,
            key="chat_input"
        )
        
        if query:
            st.session_state.current_query = query
            return query
        
        return None
    

    
    def add_user_message(self, content: str):
        """Add a user message to the chat"""
        st.session_state.messages.append({
            "role": "user",
            "content": content,
            "timestamp": st.session_state.get("current_timestamp", "")
        })
    
    def add_assistant_message(self, content: str, sources: List[Dict] = None, metadata: Dict = None):
        """Add an assistant message to the chat"""
        message = {
            "role": "assistant",
            "content": content,
            "timestamp": st.session_state.get("current_timestamp", "")
        }
        
        if sources:
            message["sources"] = sources
        
        if metadata:
            message["metadata"] = metadata
        
        st.session_state.messages.append(message)
    
    def show_processing_state(self, message: str = "Analyzing your query..."):
        """Show processing state with spinner"""
        with st.spinner(message):
            st.info("🤖 AI Agent is analyzing data and generating insights...")
    
    def show_error_message(self, error: str):
        """Show error message to user"""
        st.error(f"❌ Error: {error}")
        
        # Add error message to chat
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"Sorry, I encountered an error: {error}",
            "timestamp": st.session_state.get("current_timestamp", ""),
            "error": True
        })
    
    def show_success_message(self, message: str):
        """Show success message to user"""
        st.success(f"✅ {message}")
    

