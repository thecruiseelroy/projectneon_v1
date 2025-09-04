"""Supabase-based memory storage handler to replace CSV file operations."""
import json
from typing import Dict, Optional, List, Any
from supabase import create_client, Client
import os
from backend.data_processing.url_utils import URLUtils


class SupabaseMemoryHandler:
    """Handles memory operations using Supabase instead of local CSV files."""

    def __init__(self, supabase_url: str, supabase_key: str):
        self.supabase: Client = create_client(supabase_url, supabase_key)

    def save_data(self, data: Dict, domain: Optional[str] = None) -> bool:
        """Save scraped data to Supabase"""
        try:
            # Generate domain if not provided
            if domain is None:
                from backend.data_processing.url_utils import URLUtils
                domain = URLUtils.extract_domain(data['url'])

            # Prepare row data
            row = {
                'title': data['title'],
                'url': data['url'],
                'meta': data['meta'],
                'content': data['content'],
                'schema': data['schema'],
                'domain': domain,
                'status': 'scraped'
            }

            # Insert into Supabase
            result = self.supabase.table('scraped_content').insert(row).execute()

            if result.data:
                print(f"   ✅ Successfully saved data to Supabase: {data['title'][:50]}...")
                print(f"   📊 Row data: title='{row['title'][:30]}...', url='{row['url'][:50]}...'")
                return True
            else:
                print(f"   ❌ Failed to save data to Supabase")
                return False

        except Exception as e:
            print(f"Error saving to Supabase: {e}")
            return False

    def update_row_by_url(self, url: str, update_data: Dict) -> bool:
        """Update an existing row in Supabase by URL"""
        try:
            result = self.supabase.table('scraped_content').update(update_data).eq('url', url).execute()

            if result.data:
                print(f"   ✅ Successfully updated row for URL: {url}")
                return True
            else:
                print(f"   ❌ Failed to update row for URL: {url}")
                return False

        except Exception as e:
            print(f"Error updating Supabase row: {e}")
            return False

    def get_data_by_domain(self, domain: str) -> List[Dict]:
        """Get all data for a specific domain"""
        try:
            result = self.supabase.table('scraped_content').select('*').eq('domain', domain).execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error getting data by domain {domain}: {e}")
            return []

    def get_data_by_url(self, url: str) -> Optional[Dict]:
        """Get data for a specific URL"""
        try:
            result = self.supabase.table('scraped_content').select('*').eq('url', url).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error getting data by URL {url}: {e}")
            return None

    def get_all_domains(self) -> List[str]:
        """Get list of all domains in the database"""
        try:
            result = self.supabase.table('scraped_content').select('domain').execute()
            domains = list(set(row['domain'] for row in result.data)) if result.data else []
            return sorted(domains)
        except Exception as e:
            print(f"Error getting domains: {e}")
            return []

    def get_domain_stats(self, domain: str) -> Dict[str, Any]:
        """Get statistics for a specific domain"""
        try:
            # Count records by status for this domain
            total_result = self.supabase.table('scraped_content').select('id', count='exact').eq('domain', domain).execute()
            scraped_result = self.supabase.table('scraped_content').select('id', count='exact').eq('domain', domain).eq('status', 'scraped').execute()
            failed_result = self.supabase.table('scraped_content').select('id', count='exact').eq('domain', domain).eq('status', 'failed').execute()
            discovered_result = self.supabase.table('scraped_content').select('id', count='exact').eq('domain', domain).eq('status', 'discovered').execute()

            total_pages = total_result.count if hasattr(total_result, 'count') else len(total_result.data) if total_result.data else 0
            scraped_pages = scraped_result.count if hasattr(scraped_result, 'count') else len(scraped_result.data) if scraped_result.data else 0
            failed_pages = failed_result.count if hasattr(failed_result, 'count') else len(failed_result.data) if failed_result.data else 0
            discovered_pages = discovered_result.count if hasattr(discovered_result, 'count') else len(discovered_result.data) if discovered_result.data else 0

            return {
                'domain': domain,
                'total_pages': total_pages,
                'scraped_pages': scraped_pages,
                'failed_pages': failed_pages,
                'discovered_pages': discovered_pages,
                'last_updated': None
            }
        except Exception as e:
            print(f"Error getting domain stats for {domain}: {e}")
            return {
                'domain': domain,
                'total_pages': 0,
                'scraped_pages': 0,
                'failed_pages': 0,
                'discovered_pages': 0,
                'last_updated': None
            }

    def delete_by_domain(self, domain: str) -> bool:
        """Delete all records for a specific domain"""
        try:
            result = self.supabase.table('scraped_content').delete().eq('domain', domain).execute()

            if result.data is not None:  # Supabase returns empty list on successful delete
                print(f"   ✅ Successfully deleted all records for domain: {domain}")
                return True
            else:
                print(f"   ❌ Failed to delete records for domain: {domain}")
                return False

        except Exception as e:
            print(f"Error deleting domain {domain}: {e}")
            return False

    def delete_by_url(self, url: str) -> bool:
        """Delete a specific record by URL"""
        try:
            result = self.supabase.table('scraped_content').delete().eq('url', url).execute()

            if result.data is not None:  # Supabase returns empty list on successful delete
                print(f"   ✅ Successfully deleted record for URL: {url}")
                return True
            else:
                print(f"   ❌ Failed to delete record for URL: {url}")
                return False

        except Exception as e:
            print(f"Error deleting URL {url}: {e}")
            return False

    def clear_all_data(self) -> bool:
        """Clear all data from the scraped_content table"""
        try:
            result = self.supabase.table('scraped_content').delete().neq('id', '00000000-0000-0000-0000-000000000000').execute()

            if result.data is not None:
                print("   ✅ Successfully cleared all data from Supabase")
                return True
            else:
                print("   ❌ Failed to clear all data from Supabase")
                return False

        except Exception as e:
            print(f"Error clearing all data: {e}")
            return False

    def get_all_data_for_rag(self) -> str:
        """Get all data formatted for RAG context"""
        try:
            result = self.supabase.table('scraped_content').select('*').order('created_at').execute()

            if not result.data:
                return ""

            content_parts = []
            for row in result.data:
                content_parts.append(self._format_row_for_rag(row))

            return "\n".join(content_parts)

        except Exception as e:
            print(f"Error getting all data for RAG: {e}")
            return ""

    def get_domain_data_for_rag(self, domain: str) -> str:
        """Get data for a specific domain formatted for RAG context"""
        try:
            result = self.supabase.table('scraped_content').select('*').eq('domain', domain).order('created_at').execute()

            if not result.data:
                return ""

            content_parts = []
            for row in result.data:
                content_parts.append(self._format_row_for_rag(row))

            return "\n".join(content_parts)

        except Exception as e:
            print(f"Error getting domain data for RAG {domain}: {e}")
            return ""

    def _format_row_for_rag(self, row: Dict) -> str:
        """Format a database row for RAG context"""
        try:
            row_content = f"\n--- Content from {row['domain']} ---\n"
            row_content += f"Title: {row['title']}\n"
            row_content += f"URL: {row['url']}\n"

            if row['meta']:
                row_content += f"Meta: {row['meta']}\n"

            if row['content']:
                row_content += f"Content: {row['content']}\n"

            if row['schema']:
                row_content += f"Schema: {json.dumps(row['schema'])}\n"

            row_content += f"Status: {row['status']}\n"
            row_content += f"Created: {row['created_at']}\n\n"

            return row_content

        except Exception as e:
            print(f"Error formatting row for RAG: {e}")
            return ""

    def get_data_count(self) -> int:
        """Get total count of records"""
        try:
            result = self.supabase.table('scraped_content').select('id', count='exact').execute()
            return result.count if result.count is not None else 0
        except Exception as e:
            print(f"Error getting data count: {e}")
            return 0

    def get_domain_count(self) -> int:
        """Get count of unique domains"""
        try:
            result = self.supabase.table('scraped_content').select('domain').execute()
            domains = set(row['domain'] for row in result.data) if result.data else set()
            return len(domains)
        except Exception as e:
            print(f"Error getting domain count: {e}")
            return 0

    def search_content(self, query: str, limit: int = 50) -> List[Dict]:
        """Search content using full-text search"""
        try:
            # Use PostgreSQL full-text search
            result = self.supabase.table('scraped_content').select('*').text_search('content', query).limit(limit).execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error searching content: {e}")
            return []

    def get_recent_data(self, limit: int = 100) -> List[Dict]:
        """Get most recently added data"""
        try:
            result = self.supabase.table('scraped_content').select('*').order('created_at', desc=True).limit(limit).execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error getting recent data: {e}")
            return []

    # Prompt management methods
    def save_prompt(self, prompt_data: Dict) -> bool:
        """Save a prompt to Supabase"""
        try:
            # Prepare prompt data (exclude tags for now due to schema cache issues)
            prompt = {
                'id': prompt_data['id'],
                'title': prompt_data['title'],
                'content': prompt_data['content'],
                # 'tags': prompt_data.get('tags', []),  # Temporarily disabled due to schema cache issues
                'created_at': prompt_data['createdAt'],
                'updated_at': prompt_data['createdAt']  # Set updated_at to same as created_at initially
            }

            # Insert into Supabase
            result = self.supabase.table('prompts').insert(prompt).execute()

            if result.data:
                print(f"   ✅ Successfully saved prompt to Supabase: {prompt_data['title'][:50]}...")
                return True
            else:
                print(f"   ❌ Failed to save prompt to Supabase")
                return False

        except Exception as e:
            print(f"Error saving prompt to Supabase: {e}")
            return False

    def get_all_prompts(self) -> List[Dict]:
        """Get all prompts from Supabase"""
        try:
            result = self.supabase.table('prompts').select('*').order('created_at', desc=True).execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error getting all prompts: {e}")
            return []

    def get_prompt_by_id(self, prompt_id: str) -> Optional[Dict]:
        """Get a specific prompt by ID"""
        try:
            result = self.supabase.table('prompts').select('*').eq('id', prompt_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error getting prompt {prompt_id}: {e}")
            return None

    def update_prompt(self, prompt_id: str, update_data: Dict) -> bool:
        """Update an existing prompt"""
        try:
            # Prepare update data (exclude tags for now due to schema cache issues)
            update_payload = {
                'title': update_data.get('title'),
                'content': update_data.get('content'),
                # 'tags': update_data.get('tags'),  # Temporarily disabled due to schema cache issues
                'updated_at': update_data.get('updatedAt', 'NOW()')
            }

            # Remove None values
            update_payload = {k: v for k, v in update_payload.items() if v is not None}

            result = self.supabase.table('prompts').update(update_payload).eq('id', prompt_id).execute()

            if result.data:
                print(f"   ✅ Successfully updated prompt: {prompt_id}")
                return True
            else:
                print(f"   ❌ Failed to update prompt: {prompt_id}")
                return False

        except Exception as e:
            print(f"Error updating prompt {prompt_id}: {e}")
            return False

    def delete_prompt(self, prompt_id: str) -> bool:
        """Delete a prompt by ID"""
        try:
            result = self.supabase.table('prompts').delete().eq('id', prompt_id).execute()

            if result.data is not None:  # Supabase returns empty list on successful delete
                print(f"   ✅ Successfully deleted prompt: {prompt_id}")
                return True
            else:
                print(f"   ❌ Failed to delete prompt: {prompt_id}")
                return False

        except Exception as e:
            print(f"Error deleting prompt {prompt_id}: {e}")
            return False

    def clear_all_prompts(self) -> bool:
        """Clear all prompts from the database"""
        try:
            result = self.supabase.table('prompts').delete().neq('id', '00000000-0000-0000-0000-000000000000').execute()

            if result.data is not None:
                print("   ✅ Successfully cleared all prompts from Supabase")
                return True
            else:
                print("   ❌ Failed to clear all prompts from Supabase")
                return False

        except Exception as e:
            print(f"Error clearing all prompts: {e}")
            return False