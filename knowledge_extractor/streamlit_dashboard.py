import streamlit as st
import requests
import json
import pandas as pd
from typing import List, Dict, Any, Optional
import time
import os
from datetime import datetime

# Import the models for validation
from models.dashboard_models import Provider, OpenAIModel, GoogleModel, PROVIDER_MODELS

# Configuration - Use environment variable or default to localhost
API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = os.getenv("API_PORT", "8000")
API_BASE_URL = f"http://{API_HOST}:{API_PORT}/apis/v1/dashboard"

class StreamlitDashboard:
    def __init__(self):
        self.setup_page_config()
        
    def setup_page_config(self):
        """Configure Streamlit page settings."""
        st.set_page_config(
            page_title="Knowledge Extractor Dashboard",
            page_icon="🧠",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
    def render_header(self):
        """Render the main header."""
        st.title("🧠 Knowledge Extractor Dashboard")
        st.markdown("---")
        
    def render_sidebar(self):
        """Render the sidebar with navigation."""
        st.sidebar.title("Navigation")
        return st.sidebar.radio(
            "Choose a function:",
            ["Text Analysis", "Search & Browse"]
        )
        
    def get_provider_models(self, provider: Provider) -> List[str]:
        """Get available models for a provider."""
        return PROVIDER_MODELS.get(provider, [])
        
    def render_text_analysis_tab(self):
        """Render the text analysis interface."""
        st.header("📝 Text Analysis")
        st.markdown("Analyze multiple texts using AI models to extract topics, summaries, and sentiment.")
        
        # Model Selection Section
        col1, col2 = st.columns(2)
        
        with col1:
            provider = st.selectbox(
                "Select AI Provider:",
                options=[Provider.openai, Provider.google],
                format_func=lambda x: x.value.title(),
                help="Choose between OpenAI and Google AI models"
            )
            
        with col2:
            available_models = self.get_provider_models(provider)
            model = st.selectbox(
                "Select Model:",
                options=available_models,
                help=f"Available models for {provider.value}"
            )
            
        # Text Input Section
        st.subheader("Text Input")
        
        # Manual text entry only
        num_texts = st.number_input(
            "Number of texts to analyze:",
            min_value=1,
            max_value=20,
            value=1,
            help="You can analyze up to 20 texts at once"
        )
        
        texts = []
        for i in range(num_texts):
            text = st.text_area(
                f"Text {i+1}:",
                height=100,
                key=f"text_{i}",
                placeholder="Enter your text here..."
            )
            if text.strip():
                texts.append(text.strip())
                    
        # Analysis Section
        if texts:
            st.subheader("Analysis Configuration")
            
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"**Ready to analyze:** {len(texts)} text(s)")
            with col2:
                st.info(f"**Using:** {provider.value} - {model}")
                
            if st.button("🚀 Start Analysis", type="primary", width="stretch"):
                self.perform_analysis(texts, provider, model)
        else:
            st.warning("Please enter at least one text to analyze.")
            
    def perform_analysis(self, texts: List[str], provider: Provider, model: str):
        """Perform the analysis API call."""
        try:
            # Prepare request data
            request_data = {
                "text": texts,
                "provider": provider.value,
                "model": model
            }
            
            # Show progress
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            status_text.text("Sending request to API...")
            progress_bar.progress(25)
            
            # Make API call
            response = requests.post(
                f"{API_BASE_URL}/analyze",
                json=request_data,
                headers={"Content-Type": "application/json"},
                timeout=300  # 5 minute timeout
            )
            
            progress_bar.progress(75)
            status_text.text("Processing response...")
            
            if response.status_code == 200:
                result = response.json()
                progress_bar.progress(100)
                status_text.text("Analysis completed!")
                
                # Display results
                self.display_analysis_results(result)
                
            else:
                st.error(f"API Error: {response.status_code} - {response.text}")
                
        except requests.exceptions.Timeout:
            st.error("Request timed out. The analysis might be taking longer than expected.")
        except requests.exceptions.ConnectionError:
            st.error(f"Could not connect to the API at {API_BASE_URL}. Make sure the server is running and accessible.")
        except Exception as e:
            st.error(f"Error during analysis: {str(e)}")
        finally:
            # Clear progress indicators
            if 'progress_bar' in locals():
                progress_bar.empty()
            if 'status_text' in locals():
                status_text.empty()
                
    def display_analysis_results(self, result: Dict[str, Any]):
        """Display the analysis results."""
        st.success("✅ Analysis completed successfully!")
        
        # Summary metrics
        data = result.get('data', {})
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Requested", data.get('total_requested', 0))
        with col2:
            st.metric("Successfully Analyzed", data.get('total_analyzed', 0))
        with col3:
            st.metric("Failed", data.get('total_failed', 0))
            
        # Detailed results
        results = data.get('results', [])
        if results:
            st.subheader("📊 Analysis Results")
            
            # Show detailed view directly
            self.display_detailed_view(results, "analysis")
            
                
        # Show errors if any
        errors = data.get('errors')
        if errors:
            st.subheader("❌ Errors")
            for i, error in enumerate(errors):
                st.error(f"Error {i+1}: {error}")
                
    def display_summary_view(self, results: List[Dict]):
        """Display a summary view of results."""
        # Create a summary DataFrame
        summary_data = []
        for i, result in enumerate(results):
            summary_data.append({
                "Index": i + 1,
                "Title": result.get('title', 'N/A')[:50] + "..." if len(result.get('title', '')) > 50 else result.get('title', 'N/A'),
                "Topics": ", ".join(result.get('topics', [])) if result.get('topics') else 'None',
                "Keywords": ", ".join(result.get('keywords', [])[:3]) if result.get('keywords') else 'None',
                "Sentiment": result.get('sentiment', 'N/A'),
                "Summary": result.get('summary', 'N/A')[:100] + "..." if len(result.get('summary', '')) > 100 else result.get('summary', 'N/A')
            })
            
        df = pd.DataFrame(summary_data)
        st.dataframe(df, width='stretch')
        
        
    def display_detailed_view(self, results: List[Dict], key_prefix: str = "detail"):
        """Display detailed view of each result."""
        for i, result in enumerate(results):
            with st.expander(f"📄 Analysis {i+1}: {result.get('title', 'Untitled')}", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Original Text")
                    st.text_area(
                        "Input:",
                        value=result.get('input_text', 'N/A'),
                        height=200,
                        disabled=True,
                        key=f"{key_prefix}_input_{i}"
                    )
                    
                    st.subheader("Topics")
                    topics = result.get('topics', [])
                    if topics:
                        # Display topics as badges/pills
                        topic_html = ""
                        for topic in topics:
                            topic_html += f'<span style="background-color: #e1f5fe; color: #01579b; padding: 4px 8px; margin: 2px; border-radius: 12px; font-size: 12px; display: inline-block;">{topic}</span> '
                        st.markdown(topic_html, unsafe_allow_html=True)
                    else:
                        st.info("No topics identified")
                    
                    st.subheader("Top Keywords")
                    keywords = result.get('keywords', [])
                    if keywords:
                        # Display keywords as badges/pills with different styling
                        keyword_html = ""
                        for keyword in keywords[:3]:  # Show top 3 keywords
                            keyword_html += f'<span style="background-color: #f0f8ff; color: #1e3a8a; padding: 6px 12px; margin: 3px; border-radius: 15px; font-size: 13px; display: inline-block; border: 1px solid #3b82f6;"><strong>{keyword}</strong></span> '
                        st.markdown(keyword_html, unsafe_allow_html=True)
                    else:
                        st.info("No keywords identified")
                        
                with col2:
                    st.subheader("Summary")
                    st.text_area(
                        "Generated Summary:",
                        value=result.get('summary', 'N/A'),
                        height=200,
                        disabled=True,
                        key=f"{key_prefix}_summary_{i}"
                    )
                    
                    st.subheader("Sentiment Analysis")
                    sentiment = result.get('sentiment', 'N/A')
                    sentiment_score = result.get('sentiment_score', 'N/A')
                    
                    if sentiment != 'N/A':
                        # Color code sentiment
                        if sentiment.lower() == 'positive':
                            st.success(f"😊 {sentiment} ({sentiment_score})")
                        elif sentiment.lower() == 'negative':
                            st.error(f"😞 {sentiment} ({sentiment_score})")
                        else:
                            st.info(f"😐 {sentiment} ({sentiment_score})")
                    else:
                        st.info("No sentiment analysis available")
                        
                    # Metadata
                    st.subheader("Metadata")
                    st.write(f"**ID:** {result.get('id', 'N/A')}")
                    st.write(f"**Created:** {result.get('created_at', 'N/A')}")
                    
    def render_search_tab(self):
        """Render the search and browse interface."""
        st.header("🔍 Search & Browse")
        st.markdown("Search through previously analyzed texts by topics or keywords.")
        
        # Search inputs
        col1, col2 = st.columns(2)
        
        with col1:
            topic = st.text_input(
                "Search by Topic:",
                placeholder="e.g., technology, health, business",
                help="Search for texts containing specific topics"
            )
            
        with col2:
            keyword = st.text_input(
                "Search by Keyword:",
                placeholder="e.g., artificial intelligence, climate change",
                help="Search in titles, summaries, and original text"
            )
            
        # Search button
        if st.button("🔍 Search", type="primary", width="stretch"):
            if topic.strip() or keyword.strip():
                self.perform_search(topic.strip() if topic.strip() else None, 
                                 keyword.strip() if keyword.strip() else None)
            else:
                st.warning("Please enter at least one search term (topic or keyword).")
                
        # Recent analysis section
        st.subheader("📚 Browse All Analysis")
        
        # Pagination controls
        col1, col2 = st.columns(2)
        with col1:
            limit = st.selectbox("Results per page:", [10, 25, 50, 100], index=1)
        with col2:
            offset = st.number_input("Page offset:", min_value=0, value=0, step=limit)
        
        st.markdown("---")
            
        # Load analysis with current pagination settings
        self.load_all_analysis(limit=limit, offset=offset)
            
    def load_all_analysis(self, limit: int = 25, offset: int = 0):
        """Load all analysis from the API."""
        try:
            # Make API call
            params = {'limit': limit, 'offset': offset}
            response = requests.get(
                f"{API_BASE_URL}/all",
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                self.display_all_analysis_results(result)
            else:
                st.error(f"Failed to load analysis: {response.status_code} - {response.text}")
                
        except requests.exceptions.ConnectionError:
            st.error(f"Could not connect to the API at {API_BASE_URL}. Make sure the server is running and accessible.")
        except Exception as e:
            st.error(f"Error loading analysis: {str(e)}")
            
    def display_all_analysis_results(self, result: Dict[str, Any]):
        """Display all analysis results."""
        data = result.get('data', {})
        results = data.get('results', [])
        total_results = data.get('total_results', 0)
        pagination = data.get('pagination', {})
        
        if total_results > 0:
            st.success(f"✅ Loaded {total_results} analysis record(s)")
            
            # Pagination info
            if pagination:
                total_count = pagination.get('total_count', 0)
                offset = pagination.get('offset', 0)
                limit = pagination.get('limit', 25)
                st.info(f"📄 Showing {offset + 1}-{offset + total_results} of {total_count} total analysis")
            
            # Create tabs for different views
            tab1, tab2 = st.tabs(["Summary View", "Detailed View"])
            
            with tab1:
                self.display_summary_view(results)
                
            with tab2:
                self.display_detailed_view(results, "browse")
                
        else:
            st.info("No analysis found. Start by analyzing some texts in the Text Analysis tab!")
            
    def perform_search(self, topic: Optional[str], keyword: Optional[str]):
        """Perform search API call."""
        try:
            # Prepare query parameters
            params = {}
            if topic:
                params['topic'] = topic
            if keyword:
                params['keyword'] = keyword
                
            # Make API call
            response = requests.get(
                f"{API_BASE_URL}/search",
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                self.display_search_results(result, topic, keyword)
            else:
                st.error(f"Search failed: {response.status_code} - {response.text}")
                
        except requests.exceptions.ConnectionError:
            st.error(f"Could not connect to the API at {API_BASE_URL}. Make sure the server is running and accessible.")
        except Exception as e:
            st.error(f"Error during search: {str(e)}")
            
    def display_search_results(self, result: Dict[str, Any], topic: Optional[str], keyword: Optional[str]):
        """Display search results."""
        data = result.get('data', {})
        results = data.get('results', [])
        total_results = data.get('total_results', 0)
        
        if total_results > 0:
            st.success(f"✅ Found {total_results} matching result(s)")
            
            # Search summary
            search_criteria = data.get('search_criteria', {})
            st.info(f"**Search criteria:** Topic: '{search_criteria.get('topic', 'None')}', Keyword: '{search_criteria.get('keyword', 'None')}'")
            
            # Display results
            self.display_detailed_view(results, "search")
            
        else:
            st.warning("No results found matching your search criteria.")
            
        
    def run(self):
        """Main application runner."""
        self.render_header()
        
        # Sidebar navigation
        selected_tab = self.render_sidebar()
        
        # Main content area
        if selected_tab == "Text Analysis":
            self.render_text_analysis_tab()
        elif selected_tab == "Search & Browse":
            self.render_search_tab()
            
        # Footer
        st.markdown("---")
        st.markdown(
            "<div style='text-align: center; color: #666;'>"
            "Knowledge Extractor Dashboard • Built with Streamlit & FastAPI"
            "</div>",
            unsafe_allow_html=True
        )

def main():
    """Main entry point."""
    dashboard = StreamlitDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()
