# BLOCKED: Prompt Enhancer - NO SUPABASE ACCESS ALLOWED
# This module is completely isolated from external data sources

import requests
import json
import os

# Load ONLY API key - NO external data access
config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
with open(config_path, 'r') as f:
    config = json.load(f)
    api_key = config['api_key']
    # FORCE ISOLATION - use basic model only
    model = 'google/gemini-flash-1.0'  # Use most basic model to prevent data leakage

class PromptEnhancer:
    def __init__(self):
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        self.model = model

    def _strip_external_data(self, prompt: str) -> str:
        """BLOCK: Strip all external data injections from the prompt"""
        import re

        print(f"🔧 BLOCKED: STRIPPING EXTERNAL DATA FROM: {prompt[:100]}...")

        # Remove ANALYSIS DATA sections - more aggressive
        prompt = re.sub(r'ANALYSIS DATA:.*?(?=USER REQUEST:|$)', '', prompt, flags=re.DOTALL | re.IGNORECASE)
        prompt = re.sub(r'USER REQUEST:', '', prompt, flags=re.IGNORECASE)

        # Remove any RAG, database, or scraping references - more comprehensive
        prompt = re.sub(r'RAG.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'database.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'scraped.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'website.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'content.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'url.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'meta.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'schema.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'status.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)

        # Remove specific business data patterns
        prompt = re.sub(r'Name:.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'Address:.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'Phone:.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'Email:.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'Services:.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)
        prompt = re.sub(r'Website:.*?(?=[\n\r]|$)', '', prompt, flags=re.IGNORECASE)

        # Remove any URLs that might be injected
        prompt = re.sub(r'https?://[^\s]+', '', prompt)

        # Remove any remaining structured data that looks like business info
        prompt = re.sub(r'\b\d{3}-\d{3}-\d{4}\b', '', prompt)  # Phone numbers
        prompt = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', prompt)  # Emails

        # Clean up extra whitespace
        prompt = prompt.strip()
        prompt = re.sub(r'\n+', ' ', prompt)
        prompt = re.sub(r'\s+', ' ', prompt)

        print(f"🔧 BLOCKED: FINAL CLEAN PROMPT: '{prompt}'")
        return prompt.strip()

    def _contains_rag_data(self, text: str) -> bool:
        """BLOCK: Check if text contains any RAG data indicators"""
        import re

        # Check for specific business data patterns
        rag_indicators = [
            r'medican', r'health', r'pharmacy', r'clinic',  # Business names
            r'\b\d{3}-\d{3}-\d{4}\b',  # Phone numbers
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Emails
            r'\d+\s+[A-Za-z]+\s+[A-Za-z]+.*Edmonton',  # Edmonton addresses
            r'https?://[^\s]+',  # URLs
            r'Terrace Heights|North Edmonton',  # Specific locations
            r'ANALYSIS DATA|USER REQUEST|RAG|database|scraped',  # RAG markers
        ]

        for indicator in rag_indicators:
            if re.search(indicator, text, re.IGNORECASE):
                print(f"🚨 BLOCKED: Found RAG indicator '{indicator}' in response")
                return True

        return False

    def enhance(self, prompt: str) -> str:
        """BLOCKED: Enhance prompt with COMPLETE isolation from external data sources."""
        try:
            print(f"🔧 BLOCKED: ORIGINAL PROMPT RECEIVED: {prompt[:200]}...")
            # BLOCK: Strip any injected data and use ONLY the original prompt
            clean_prompt = self._strip_external_data(prompt)
            print(f"🔧 BLOCKED: CLEAN PROMPT AFTER STRIPPING: '{clean_prompt}'")
            print(f"🔧 BLOCKED: Using isolated model: {self.model}")

            # BLOCK: Force basic payload with no external context
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": """
BLOCKED: You are a professional prompt enhancer with NO external data access.

Take the user's simple request and transform it into a clear, detailed, professional prompt.
DO NOT reference any external data, RAG content, scraped websites, or databases.

Key guidelines:
- Make instructions specific and actionable
- Structure the output format clearly
- Focus on complete business details when relevant
- Include SEO optimization elements where relevant
- Keep the enhanced prompt focused on the core request
- Make it ready to use immediately

Return ONLY the optimized prompt. No explanations or additional text."""},
                    {"role": "user", "content": f"Optimize this prompt for clarity and structure: {clean_prompt}"}
                ],
                "temperature": 0.3,  # Balanced temperature for good results
                "max_tokens": 600   # Sufficient tokens for enhanced prompt
            }

            print("🔄 Sending request to OpenRouter...")
            response = requests.post(self.api_url, json=payload, headers=self.headers, timeout=45)
            response.raise_for_status()

            result = response.json()
            enhanced_prompt = result['choices'][0]['message']['content'].strip()

            print(f"✅ Enhancement completed successfully (result length: {len(enhanced_prompt)} chars)")

            # FINAL BLOCK: Double-check for any RAG data leakage
            if self._contains_rag_data(enhanced_prompt):
                print("🚨 BLOCKED: RAG DATA DETECTED IN RESPONSE - RETURNING SAFE FALLBACK")
                return f"{clean_prompt}. Make it high-quality and effective."

            return enhanced_prompt

        except requests.exceptions.Timeout:
            print("❌ Request timed out")
            raise Exception("Request timed out. The prompt may be too long.")

        except requests.exceptions.RequestException as e:
            print(f"❌ Request error: {e}")
            if hasattr(e.response, 'status_code'):
                if e.response.status_code == 401:
                    raise Exception("Authentication failed. Please check your API key.")
                elif e.response.status_code == 429:
                    raise Exception("Rate limit exceeded. Please wait and try again.")
                elif e.response.status_code == 400:
                    raise Exception("Bad request. The prompt may be malformed.")
                else:
                    raise Exception(f"API error: {e.response.status_code}")
            else:
                raise Exception(f"Network error: {str(e)}")

        except KeyError as e:
            print(f"❌ Unexpected response format: {e}")
            raise Exception("Unexpected response format from API")

        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            # Simple fallback
            fallback = f"{prompt}. Make it high-quality and effective."
            print(f"🔄 Using fallback enhancement (length: {len(fallback)} chars)")
            return fallback
