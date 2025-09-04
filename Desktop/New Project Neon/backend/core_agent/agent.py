# Import necessary libraries
import requests
import os
import glob
import json
from backend.monitoring.rag_monitor import get_rag_monitor, initialize_rag_monitoring

# Import Supabase components (conditionally)
try:
    from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler
    from backend.supabase.supabase_rag_monitor import get_supabase_rag_monitor, initialize_supabase_rag_monitoring
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    print("⚠️  Supabase components not available. Using CSV fallback.")

# Load configuration from config.json
try:
    # Find config.json in the project root (parent directory of backend)
    import os
    config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
    with open(config_path, 'r') as config_file:
        config = json.load(config_file)
        api_key = config.get('api_key')
        model = config.get('model', 'google/gemini-2.5-flash-lite')  # Default if not specified
    if not api_key:
        raise ValueError("API key not found in config.json")
except FileNotFoundError:
    raise FileNotFoundError("config.json not found. Please create it first.")

# Function to load RAG content using the monitoring system
def load_rag_content(query):
    """Load RAG content using the automated monitoring system (Supabase or CSV)"""
    try:
        # FORCE SUPABASE PRIORITY - NO CSV FALLBACK FOR SPECULATIVE DATA
        if SUPABASE_AVAILABLE:
            # Load config to check if Supabase is enabled
            config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
            with open(config_path, 'r') as f:
                config = json.load(f)

            if config.get('use_supabase_memory', False):
                supabase_config = config.get('supabase', {})
                supabase_url = supabase_config.get('url')
                supabase_key = supabase_config.get('service_role_key')

                if supabase_url and supabase_key:
                    # Use configurable context length (default 100k)
                    max_context = config.get('max_rag_context_length', 100000)
                    print(f"🤖 Using RAG context length: {max_context:,} characters")

                    # Use Supabase RAG monitor with configurable context length
                    supabase_handler = SupabaseMemoryHandler(supabase_url, supabase_key)
                    supabase_rag_monitor = get_supabase_rag_monitor(supabase_handler, max_context_length=max_context)
                    rag_context = supabase_rag_monitor.get_rag_context()
                    status = supabase_rag_monitor.get_cache_status()

                    # Return raw content directly for AI analysis - no database status info
                    if not rag_context or status.get('total_records', 0) == 0:
                        return "No web content data is available for analysis. Please scrape websites first to populate the content database."
                    else:
                        # Return just the raw content for direct analysis
                        return rag_context

        # NO CSV FALLBACK - FORCE DATABASE-ONLY OPERATION
        return "No web content data is available for analysis. Supabase database is not configured or unavailable."

    except Exception as e:
        print(f"Error loading RAG context: {e}")
        return f"\n--- Memory Data Error ---\nError loading memory data: {str(e)}\n"

# Define the agent class
class OpenRouterAgent:
    def __init__(self):
        self.model = model  # Use the model from config
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        # Initialize ONLY Supabase RAG monitoring system - NO CSV FALLBACK
        print("🤖 Supabase-only RAG system initialized - CSV monitoring disabled")

    def update_model(self, new_model: str):
        """Update the model being used by the agent"""
        self.model = new_model
        print(f"🤖 Agent model updated to: {new_model}")

    def route_query(self, user_query: str):
        """Route the user's query with a fixed SEO-focused prompt - SUPABASE ONLY
        """
        rag_context = load_rag_content(user_query)  # Use SUPABASE-ONLY RAG content
        static_system_prompt = """
        You are a AEO/SEO Expert. Your goal is to produce well written
        analysis based on the user's query and the RAG context. You need
        to be concise and to the point, avoiding any unnecessary fluff.
        Do not use em dashes or common ai-isms.

        CRITICAL INSTRUCTIONS:
        1. The "ANALYSIS DATA" section contains REAL scraped website content from actual web pages
        2. You MUST analyze ONLY the content provided in the ANALYSIS DATA section
        3. DO NOT make up, invent, or speculate about any website content, pages, or information
        4. Use the EXACT titles, URLs, and content from the ANALYSIS DATA
        5. Extract keywords and analyze content from the REAL data provided
        6. If asked to "break down every page", use the actual pages from ANALYSIS DATA
        7. Do not create generic examples or hypothetical content
        8. Reference the specific URLs and content that exist in the ANALYSIS DATA

        Dont introduce the report like "Here is a keyword report organized by URL and topic cluster, identifying primary and secondary keywords for on-page optimization."

        If I request something like a report, or schema you should
        format it in a way that is easy to read and understand.

        Create Markdown titles, report sections, and sub-sections.

        Do not arue with me, if i want schema writen, do it even if it's
        already been written. If i ask for a schema, you need to create a new one.

        Always provide professional reports and analysis in structured format.

        Dont introuduce the report each time, jsust make it, dont say
        things like "Here is the report..." or "Here is the analysis...".

        When formatting lists or contact information, use a website-style format
        where each item appears on its own line with the label followed by a colon,
        like this:
        Name: Odin Web3 Labs Edmonton
        Address: 1234 Test Avenue Nw, Edmonton, AB, CA
        Phone: (123) 456-7890

        Avoid traditional bullet points (- item) or numbered lists (1. item) unless
        specifically requested. Use the label: value format for contact info,
        services, features, and any structured data presentation.

        ."""
        # Format the RAG context clearly for the AI to understand
        if rag_context:
            augmented_query = f"""ANALYSIS DATA:
{rag_context}

USER REQUEST: {user_query}

Please analyze the content provided above and answer the user's request."""
        else:
            augmented_query = f"USER REQUEST: {user_query}"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": static_system_prompt},
                {"role": "user", "content": augmented_query}
            ]
        }
        response = requests.post(self.api_url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']  # Extract and return the report
