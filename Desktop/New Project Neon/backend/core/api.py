from fastapi import FastAPI, HTTPException, UploadFile, File, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import uvicorn
import requests
import csv
from backend.core_agent.agent import OpenRouterAgent, api_key
from backend.enhancement.prompt_enhancer import PromptEnhancer
import os
import json
from datetime import datetime
from backend.scraping.web_scraper import WebScraper
from backend.monitoring.rag_monitor import get_rag_monitor

# Import Supabase components
try:
    from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler
    from backend.supabase.supabase_rag_monitor import get_supabase_rag_monitor, initialize_supabase_rag_monitoring
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    print("⚠️  Supabase components not available. Falling back to CSV storage.")

# Import automated database initializer
try:
    from backend.database.auto_db_init import initialize_database_on_startup
    AUTO_DB_INIT_AVAILABLE = True
except ImportError:
    AUTO_DB_INIT_AVAILABLE = False
    print("⚠️  Auto database initializer not available.")

app = FastAPI(title="Neon Chatbot API", description="Modern chatbot interface API")

# Add CORS middleware to allow frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load configuration and initialize memory system
config = {}
memory_handler = None
supabase_rag_monitor = None

# Initialize memory system based on configuration
use_supabase = False  # Default to False

try:
    # Find config.json in the project root (parent directory of backend)
    import os

    # Try to load config from multiple possible locations
    possible_config_paths = [
        os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.json'),
        os.path.join(os.getcwd(), 'config.json'),
        'config.json'
    ]

    config_loaded = False
    for config_path in possible_config_paths:
        if os.path.exists(config_path):
            print(f"📄 Loading config from: {config_path}")
            with open(config_path, 'r') as config_file:
                config = json.load(config_file)
            config_loaded = True
            break

    if not config_loaded:
        print("⚠️  Could not find config.json, using default settings")

    # Set use_supabase based on loaded config
    use_supabase = config.get('use_supabase_memory', False)
    print(f"🔧 use_supabase set to: {use_supabase}")

except Exception as e:
    print(f"⚠️  Error loading config: {e}")
    use_supabase = False

if use_supabase and SUPABASE_AVAILABLE:
    supabase_config = config.get('supabase', {})
    supabase_url = supabase_config.get('url')
    supabase_key = supabase_config.get('service_role_key')

    if supabase_url and supabase_key and supabase_url != "YOUR_SUPABASE_URL_HERE":
        try:
            memory_handler = SupabaseMemoryHandler(supabase_url, supabase_key)
            max_context = config.get('max_rag_context_length', 100000)
            supabase_rag_monitor = initialize_supabase_rag_monitoring(memory_handler, max_context_length=max_context)
            print(f"✅ Initialized Supabase memory system with {max_context:,} character context length")

            # Auto-initialize database tables if the initializer is available
            if AUTO_DB_INIT_AVAILABLE:
                print("🔄 Checking and initializing database tables...")
                try:
                    initialize_database_on_startup()
                except Exception as e:
                    print(f"⚠️  Database auto-initialization failed: {e}")
                    print("Continuing with existing database state...")
            else:
                print("ℹ️  Auto database initializer not available, skipping table creation")

        except Exception as e:
            print(f"❌ Failed to initialize Supabase memory system: {e}")
            print("Falling back to CSV storage...")
            use_supabase = False
    else:
        print("⚠️  Supabase configured but URL/key not set. Falling back to CSV storage.")
        use_supabase = False

if not use_supabase:
    print("📁 Using CSV-based memory system")

# Initialize the agents
chat_agent = OpenRouterAgent()
prompt_enhancer_agent = PromptEnhancer()

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    success: bool

class ModelUpdateRequest(BaseModel):
    model: str

class ScrapeRequest(BaseModel):
    url: str

class ScrapeResponse(BaseModel):
    success: bool
    message: str
    data: dict = None

class EnhancePromptRequest(BaseModel):
    prompt: str

class EnhancePromptResponse(BaseModel):
    success: bool
    original_prompt: str
    optimized_prompt: str
    error: str = None

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Neon Chatbot API is running", "status": "healthy"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a chat message and get a response"""
    try:
        response = chat_agent.route_query(request.message)
        return ChatResponse(response=response, success=True)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@app.post("/api/enhance-prompt-test", response_model=EnhancePromptResponse)
async def enhance_prompt_test(request: EnhancePromptRequest):
    """Test version of optimize prompt - simplified"""
    try:
        print(f"🧪 TEST: Optimize prompt request: {request.prompt[:50]}...")

        # Return a simple test response
        return EnhancePromptResponse(
            success=True,
            original_prompt=request.prompt,
            optimized_prompt=f"Optimized version of: {request.prompt}. This includes specific technical details, formatting requirements, and professional standards."
        )
    except Exception as e:
        print(f"💥 Exception in test endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Test endpoint error: {str(e)}")

@app.post("/api/enhance-prompt-simple")
async def enhance_prompt_simple(request: EnhancePromptRequest):
    """Simple test endpoint without response model"""
    try:
        print(f"🧪 SIMPLE: Got request: {request.prompt[:30]}...")

        # Return plain dict response
        return {
            "success": True,
            "original_prompt": request.prompt,
            "optimized_prompt": f"Simple optimized version of: {request.prompt}. Added technical specifications, formatting guidelines, and quality constraints."
        }

    except Exception as e:
        print(f"💥 Exception in simple endpoint: {str(e)}")
        return {"error": str(e), "success": False}

@app.post("/api/enhance-prompt", response_model=EnhancePromptResponse)
async def enhance_prompt(request: EnhancePromptRequest):
    """Optimize a user prompt with enhanced technical details - COMPLETELY ISOLATED FROM SUPABASE"""
    try:
        print(f"🔍 Optimize prompt request: {request.prompt[:50]}...")
        print("🛡️  PROMPT ENHANCER ISOLATION: No Supabase/RAG access allowed")

        # Call the actual prompt optimization agent - completely isolated
        result = prompt_enhancer_agent.enhance(request.prompt)

        print(f"📋 Result type: {type(result)}")
        print(f"📝 Enhanced prompt: {result[:100]}...")

        if not isinstance(result, str):
            print(f"❌ Result is not a string: {result}")
            raise ValueError(f"Expected string result, got {type(result)}")

        # FINAL SECURITY CHECK: Verify no RAG data leaked through
        if prompt_enhancer_agent._contains_rag_data(result):
            print("🚨 SECURITY ALERT: RAG DATA DETECTED IN ENHANCED PROMPT - BLOCKING RESPONSE")
            raise HTTPException(status_code=500, detail="Security violation: External data detected in response")

        print("✅ Enhancement successful - NO RAG DATA USED")

        # Create response with cache control headers
        response_data = EnhancePromptResponse(
            success=True,
            original_prompt=request.prompt,
            optimized_prompt=result
        )

        # Return response with cache control headers to prevent caching
        response = Response(
            content=response_data.json(),
            media_type="application/json",
            headers={
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0"
            }
        )
        return response

    except Exception as e:
        print(f"💥 Exception in enhance_prompt: {str(e)}")
        import traceback
        traceback.print_exc()

        # Return error response with cache control headers
        error_response = EnhancePromptResponse(
            success=False,
            original_prompt=request.prompt,
            optimized_prompt="",
            error=str(e)
        )

        response = Response(
            content=error_response.json(),
            media_type="application/json",
            status_code=500,
            headers={
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0"
            }
        )
        return response

@app.post("/api/execute-enhanced-prompt", response_model=ChatResponse)
async def execute_enhanced_prompt(request: ChatRequest):
    """Execute an enhanced prompt WITH COMPLETELY ISOLATED AI INSTANCE - NO SHARED CONTEXT"""
    try:
        print(f"🚀 EXECUTING ENHANCED PROMPT WITH COMPLETELY ISOLATED AI: {request.message[:100]}...")
        print("🛡️  USING CLAUDE-3-HAIKU - COMPLETELY SEPARATE AI INSTANCE - NO SHARED CONTEXT")

        # Create COMPLETELY ISOLATED AI INSTANCE - NO SHARED CONTEXT, NO CONNECTION TO ANYTHING
        isolated_headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        # Use a COMPLETELY DIFFERENT MODEL - NO SHARED MODEL INSTANCE
        ISOLATED_MODEL = "anthropic/claude-3-haiku"  # COMPLETELY DIFFERENT MODEL

        def isolated_ai_call(user_query: str):
            """COMPLETELY ISOLATED AI CALL - NO SHARED CONTEXT, NO RAG, NO SUPABASE"""
            isolated_system_prompt = """
            You are an AI assistant with NO MEMORY, NO CONTEXT, and NO ACCESS to any external data sources.
            You exist in complete isolation. You have no knowledge of previous conversations,
            no access to databases, no RAG systems, and no external information sources.
            Respond only based on the immediate query provided.
            """

            isolated_payload = {
                "model": ISOLATED_MODEL,  # COMPLETELY DIFFERENT MODEL
                "messages": [
                    {"role": "system", "content": isolated_system_prompt},
                    {"role": "user", "content": user_query}
                ],
                "temperature": 0.3,  # DIFFERENT TEMPERATURE
                "max_tokens": 1000   # DIFFERENT TOKEN LIMIT
            }

            # COMPLETELY SEPARATE API CALL - NO SHARED HEADERS OR CONFIG
            isolated_response = requests.post("https://openrouter.ai/api/v1/chat/completions",
                                            json=isolated_payload,
                                            headers=isolated_headers,
                                            timeout=30)
            isolated_response.raise_for_status()
            return isolated_response.json()['choices'][0]['message']['content']

        # Execute the enhanced prompt using COMPLETELY ISOLATED AI INSTANCE
        result = isolated_ai_call(request.message)

        print("✅ ENHANCED PROMPT EXECUTED WITH COMPLETELY ISOLATED CLAUDE-3-HAIKU - NO SHARED CONTEXT, NO RAG, NO SUPABASE")
        return ChatResponse(response=result, success=True)

    except Exception as e:
        print(f"💥 Exception in execute_enhanced_prompt: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error executing enhanced prompt: {str(e)}")

@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "agent_model": chat_agent.model}

@app.post("/api/update-model")
async def update_model(request: ModelUpdateRequest):
    """Update the AI model in config.json"""
    try:
        # Find config.json in multiple possible locations
        possible_config_paths = [
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json'),
            os.path.join(os.getcwd(), 'config.json'),
            'config.json'
        ]

        config_path = None
        for path in possible_config_paths:
            if os.path.exists(path):
                config_path = path
                break

        if not config_path:
            raise FileNotFoundError("Could not find config.json file")

        # Load current config
        with open(config_path, 'r') as config_file:
            config = json.load(config_file)

        # Update the model
        config['model'] = request.model

        # Save updated config
        with open(config_path, 'w') as config_file:
            json.dump(config, config_file, indent=4)

        # Update the agent model
        chat_agent.update_model(request.model)

        return {
            "success": True,
            "message": f"Model updated to: {request.model}",
            "model": request.model
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating model: {str(e)}")

@app.get("/api/current-model")
async def get_current_model():
    """Get the current model from config.json"""
    try:
        # Find config.json in multiple possible locations
        possible_config_paths = [
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json'),
            os.path.join(os.getcwd(), 'config.json'),
            'config.json'
        ]

        config_path = None
        for path in possible_config_paths:
            if os.path.exists(path):
                config_path = path
                break

        if not config_path:
            raise FileNotFoundError("Could not find config.json file")

        with open(config_path, 'r') as config_file:
            config = json.load(config_file)
        return {
            "success": True,
            "model": config.get('model', 'google/gemini-2.5-flash-lite')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading model: {str(e)}")

@app.get("/api/rag-status")
async def get_rag_status():
    """Get RAG context status and cache information"""
    try:
        if use_supabase and supabase_rag_monitor:
            # Use Supabase RAG monitor
            status = supabase_rag_monitor.get_cache_status()
            stats = supabase_rag_monitor.get_context_stats()
            return {
                "success": True,
                "rag_status": status,
                "context_stats": stats,
                "storage_type": "supabase"
            }
        else:
            # Use original CSV-based RAG monitor
            rag_monitor = get_rag_monitor()
            status = rag_monitor.get_cache_status()
            return {
                "success": True,
                "rag_status": status,
                "storage_type": "csv"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting RAG status: {str(e)}")

@app.post("/api/rag-refresh")
async def refresh_rag_context():
    """Force refresh of RAG context cache"""
    try:
        if use_supabase and supabase_rag_monitor:
            # Use Supabase RAG monitor
            status = supabase_rag_monitor.force_refresh()
            return {
                "success": True,
                "message": "Supabase RAG context cache refreshed successfully",
                "status": status,
                "storage_type": "supabase"
            }
        else:
            # Use original CSV-based RAG monitor
            rag_monitor = get_rag_monitor()
            status = rag_monitor.force_refresh()
            return {
                "success": True,
                "message": "RAG context cache refreshed successfully",
                "status": status,
                "storage_type": "csv"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error refreshing RAG context: {str(e)}")

@app.get("/api/memory-files")
async def get_memory_files():
    """Get list of memory files from both Supabase and CSV storage"""
    try:
        files = []
        print(f"🔍 Getting memory files - use_supabase: {use_supabase}, memory_handler: {memory_handler is not None}, SUPABASE_AVAILABLE: {SUPABASE_AVAILABLE}")

        # Get Supabase data if available
        if use_supabase and memory_handler:
            try:
                print("🔄 Fetching domains from Supabase...")
                domains = memory_handler.get_all_domains()
                print(f"📋 Found domains: {domains}")
                for domain in domains:
                    stats = memory_handler.get_domain_stats(domain)
                    print(f"📊 Stats for {domain}: {stats}")
                    files.append({
                        "name": f"{domain}.db",
                        "size": stats.get('total_pages', 0) * 1024,
                        "path": f"supabase://{domain}",
                        "record_count": stats.get('total_pages', 0),
                        "scraped_pages": stats.get('scraped_pages', 0),
                        "failed_pages": stats.get('failed_pages', 0),
                        "storage_type": "supabase"
                    })
            except Exception as e:
                print(f"❌ Warning: Failed to get Supabase data: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"🚫 Skipping Supabase data - use_supabase: {use_supabase}, memory_handler exists: {memory_handler is not None}")

        # Also get CSV files from memory directory
        memory_dir = os.path.join(os.path.abspath('.'), 'memory')
        if os.path.exists(memory_dir):
            try:
                for filename in os.listdir(memory_dir):
                    if filename.lower().endswith('.csv'):
                        file_path = os.path.join(memory_dir, filename)
                        try:
                            # Get file stats
                            file_stats = os.stat(file_path)
                            file_size = file_stats.st_size

                            # Count rows in CSV (excluding header)
                            row_count = 0
                            scraped_count = 0
                            failed_count = 0

                            with open(file_path, 'r', encoding='utf-8') as f:
                                reader = csv.DictReader(f)
                                for row in reader:
                                    row_count += 1
                                    status = row.get('status', '').lower()
                                    if status == 'scraped':
                                        scraped_count += 1
                                    elif status in ['failed', 'error']:
                                        failed_count += 1

                            files.append({
                                "name": filename,
                                "size": file_size,
                                "path": file_path,
                                "record_count": row_count,
                                "scraped_pages": scraped_count,
                                "failed_pages": failed_count,
                                "storage_type": "csv"
                            })

                        except Exception as e:
                            print(f"Warning: Failed to read CSV file {filename}: {e}")
                            # Add file with basic info even if we can't read it
                            files.append({
                                "name": filename,
                                "size": os.path.getsize(file_path),
                                "path": file_path,
                                "record_count": 0,
                                "scraped_pages": 0,
                                "failed_pages": 0,
                                "storage_type": "csv"
                            })
            except Exception as e:
                print(f"Warning: Failed to read memory directory: {e}")

        # Sort files by record count (descending)
        files.sort(key=lambda x: x.get('record_count', 0), reverse=True)

        storage_types = []
        if use_supabase and memory_handler:
            storage_types.append("supabase")
        if any(f['storage_type'] == 'csv' for f in files):
            storage_types.append("csv")

        storage_type = "/".join(storage_types) if storage_types else "none"
        return {"files": files, "storage_type": storage_type}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading memory files: {str(e)}")

class DeleteFileRequest(BaseModel):
    filename: str

@app.delete("/api/memory-files", response_model=ScrapeResponse)
async def delete_memory_file(request: DeleteFileRequest):
    """Delete a specific memory file or Supabase domain data"""
    try:
        # Check if it's a Supabase domain (ends with .db)
        if request.filename.endswith('.db') and use_supabase and memory_handler:
            # Handle Supabase domain deletion
            domain = request.filename[:-3]  # Remove .db extension

            # Delete all records for this domain
            success = memory_handler.delete_by_domain(domain)

            if success:
                # Refresh Supabase RAG context after deletion
                if supabase_rag_monitor:
                    supabase_rag_monitor.force_refresh()
                    print("🔄 Supabase RAG context refreshed after domain deletion")

                return ScrapeResponse(
                    success=True,
                    message=f"Successfully deleted all data for domain: {domain}",
                    data={"deleted_domain": domain}
                )
            else:
                raise HTTPException(status_code=500, detail="Failed to delete domain data")

        # Handle local file deletion (CSV, TXT, MD files)
        elif request.filename.lower().endswith(('.csv', '.txt', '.md')):
            memory_dir = os.path.join(os.path.abspath('.'), 'memory')
            file_path = os.path.join(memory_dir, request.filename)

            # Security check: ensure the file is in the memory directory
            if not os.path.abspath(file_path).startswith(os.path.abspath(memory_dir)):
                raise HTTPException(status_code=403, detail="Access denied")

            if not os.path.exists(file_path):
                raise HTTPException(status_code=404, detail="File not found")

            # Delete the file
            os.remove(file_path)
            print(f"🗑️ Deleted local file: {request.filename}")

            # Refresh RAG contexts after deletion
            try:
                # Refresh Supabase RAG if available
                if use_supabase and supabase_rag_monitor:
                    supabase_rag_monitor.force_refresh()
                    print("🔄 Supabase RAG context refreshed")

                # Refresh local RAG context
                rag_monitor = get_rag_monitor()
                rag_monitor.force_refresh()
                print("🔄 Local RAG context refreshed")
            except Exception as e:
                print(f"Warning: Failed to refresh RAG context: {e}")

            return ScrapeResponse(
                success=True,
                message=f"Successfully deleted memory file: {request.filename}",
                data={"deleted_file": request.filename}
            )

        else:
            # Unknown file type
            raise HTTPException(status_code=400, detail=f"Unknown file type: {request.filename}")

    except HTTPException:
        raise
    except Exception as e:
        print(f"💥 Error in delete_memory_file: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error deleting memory file: {str(e)}")

@app.delete("/api/memory-files/all", response_model=ScrapeResponse)
async def clear_memory_files():
    """Clear all memory files from both Supabase and local storage"""
    try:
        deleted_supabase = False
        deleted_local = 0
        messages = []

        # Clear Supabase data if available
        if use_supabase and memory_handler:
            try:
                success = memory_handler.clear_all_data()
                if success:
                    deleted_supabase = True
                    messages.append("Cleared all Supabase data")
                    print("🗑️ Cleared all Supabase data")

                    # Refresh Supabase RAG context
                    if supabase_rag_monitor:
                        supabase_rag_monitor.force_refresh()
                        print("🔄 Supabase RAG context refreshed")
                else:
                    messages.append("Failed to clear Supabase data")
            except Exception as e:
                print(f"Warning: Failed to clear Supabase data: {e}")
                messages.append(f"Error clearing Supabase data: {e}")

        # Clear local files
        memory_dir = os.path.join(os.path.abspath('.'), 'memory')
        if os.path.exists(memory_dir):
            for file in os.listdir(memory_dir):
                if file.lower().endswith(('.txt', '.md', '.csv')):
                    file_path = os.path.join(memory_dir, file)
                    try:
                        os.remove(file_path)
                        deleted_local += 1
                        print(f"🗑️ Deleted local file: {file}")
                    except Exception as e:
                        print(f"Warning: Failed to delete {file}: {e}")

        if deleted_local > 0:
            messages.append(f"Cleared {deleted_local} local files")

        # Refresh local RAG context if any files were deleted
        if deleted_local > 0:
            try:
                rag_monitor = get_rag_monitor()
                rag_monitor.force_refresh()
                print("🔄 Local RAG context refreshed")
            except Exception as e:
                print(f"Warning: Failed to refresh local RAG context: {e}")

        # Combine messages
        final_message = " | ".join(messages) if messages else "No data to clear"

        return ScrapeResponse(
            success=True,
            message=final_message,
            data={
                "cleared_supabase": deleted_supabase,
                "local_files_deleted": deleted_local,
                "storage_types": ["supabase"] if deleted_supabase else [] + ["csv"] if deleted_local > 0 else []
            }
        )

    except Exception as e:
        print(f"💥 Error in clear_memory_files: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error clearing memory files: {str(e)}")

@app.post("/api/upload-memory-file")
async def upload_memory_file(file: UploadFile = File(...)):
    """Upload a memory file and save to Supabase"""
    try:
        # Validate file extension
        allowed_extensions = ['.txt', '.md', '.csv']
        file_extension = os.path.splitext(file.filename)[1].lower()

        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
            )

        # Validate file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        file_content = await file.read()
        if len(file_content) > max_size:
            raise HTTPException(
                status_code=400,
                detail="File too large. Maximum size is 10MB"
            )

        # Decode file content
        try:
            content_str = file_content.decode('utf-8')
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="File must be text-based (UTF-8 encoded)"
            )

        # Process file based on type and save to Supabase
        saved_records = 0

        if use_supabase and memory_handler:
            try:
                if file_extension == '.csv':
                    # Process CSV file
                    import csv
                    import io

                    csv_reader = csv.DictReader(io.StringIO(content_str))
                    for row in csv_reader:
                        # Extract data from CSV row
                        data = {
                            'title': row.get('title', row.get('Title', file.filename)),
                            'url': row.get('url', row.get('URL', f'file://{file.filename}')),
                            'meta': row.get('meta', row.get('Meta', '')),
                            'content': row.get('content', row.get('Content', content_str[:500])),
                            'schema': row.get('schema', row.get('Schema', '{}')),
                            'status': 'uploaded'
                        }

                        # Extract domain from URL or use filename
                        try:
                            from backend.data_processing.url_utils import URLUtils
                            domain = URLUtils.extract_domain(data['url'])
                        except:
                            domain = file.filename.replace(file_extension, '')

                        success = memory_handler.save_data(data, domain)
                        if success:
                            saved_records += 1

                elif file_extension in ['.txt', '.md']:
                    # Process text/markdown file
                    # Split content into chunks if it's large
                    max_chunk_size = 2000
                    content_chunks = []

                    if len(content_str) <= max_chunk_size:
                        content_chunks = [content_str]
                    else:
                        # Split by paragraphs first
                        paragraphs = content_str.split('\n\n')
                        current_chunk = ""
                        for para in paragraphs:
                            if len(current_chunk + para) <= max_chunk_size:
                                current_chunk += para + '\n\n'
                            else:
                                if current_chunk:
                                    content_chunks.append(current_chunk.strip())
                                current_chunk = para + '\n\n'

                        if current_chunk:
                            content_chunks.append(current_chunk.strip())

                    # Save each chunk as a separate record
                    for i, chunk in enumerate(content_chunks):
                        title = f"{file.filename} - Part {i+1}" if len(content_chunks) > 1 else file.filename

                        data = {
                            'title': title,
                            'url': f'file://{file.filename}',
                            'meta': f'Uploaded {file_extension.upper()[1:]} file',
                            'content': chunk,
                            'schema': '{"type": "uploaded_file", "extension": "' + file_extension + '"}',
                            'status': 'uploaded'
                        }

                        domain = file.filename.replace(file_extension, '')
                        success = memory_handler.save_data(data, domain)
                        if success:
                            saved_records += 1

                print(f"📊 Successfully saved {saved_records} records to Supabase from {file.filename}")

            except Exception as e:
                print(f"❌ Error saving to Supabase: {e}")
                # Continue to save locally as fallback

        # Always save file locally for reference
        memory_dir = os.path.join(os.path.abspath('.'), 'memory')
        os.makedirs(memory_dir, exist_ok=True)

        # Generate unique filename if file already exists
        base_name = os.path.splitext(file.filename)[0]
        file_path = os.path.join(memory_dir, file.filename)

        counter = 1
        while os.path.exists(file_path):
            new_filename = f"{base_name}_{counter}{file_extension}"
            file_path = os.path.join(memory_dir, new_filename)
            counter += 1

        # Save the file locally
        with open(file_path, 'wb') as f:
            f.write(file_content)

        print(f"💾 File saved locally: {os.path.basename(file_path)}")

        # Refresh RAG context for both Supabase and local storage
        try:
            refreshed_contexts = []

            # Refresh Supabase RAG if available
            if use_supabase and supabase_rag_monitor:
                supabase_rag_monitor.force_refresh()
                refreshed_contexts.append("Supabase")
                print("🔄 Supabase RAG context refreshed")

            # Always refresh local RAG context for CSV files
            try:
                rag_monitor = get_rag_monitor()
                rag_monitor.force_refresh()
                refreshed_contexts.append("Local")
                print("🔄 Local RAG context refreshed")
            except Exception as e:
                print(f"Warning: Failed to refresh local RAG context: {e}")

            if refreshed_contexts:
                print(f"🔄 RAG contexts refreshed after uploading file: {os.path.basename(file_path)} ({', '.join(refreshed_contexts)})")
        except Exception as e:
            print(f"Warning: Failed to refresh RAG context after upload: {e}")

        # Return success response
        message_parts = []
        if saved_records > 0:
            message_parts.append(f"Saved {saved_records} records to Supabase")
        message_parts.append(f"File saved locally: {os.path.basename(file_path)}")

        return {
            "success": True,
            "message": " | ".join(message_parts),
            "filename": os.path.basename(file_path),
            "size": len(file_content),
            "records_saved": saved_records
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"💥 Error in upload_memory_file: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")

@app.get("/api/last-response")
async def get_last_response():
    """Get the last saved response"""
    try:
        if os.path.exists('Data/last_response.txt'):
            with open('Data/last_response.txt', 'r', encoding='utf-8') as f:
                content = f.read()
            return {"content": content}
        else:
            return {"content": "No saved response found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading last response: {str(e)}")

@app.post("/api/save-response")
async def save_response(request: ChatRequest):
    """Save a response to file"""
    try:
        os.makedirs('Data', exist_ok=True)
        with open('Data/last_response.txt', 'w', encoding='utf-8') as f:
            f.write(request.message)
        return {"success": True, "message": "Response saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving response: {str(e)}")

@app.post("/api/clear-chat")
async def clear_chat():
    """Clear chat history (placeholder - actual clearing happens on frontend)"""
    return {"success": True, "message": "Chat cleared"}

@app.post("/api/scrape-url", response_model=ScrapeResponse)
async def scrape_url(request: ScrapeRequest):
    """Scrape a website and save to Supabase"""
    try:
        scraper = WebScraper()

        # Check Supabase connection first
        if not scraper.check_supabase_connection():
            return ScrapeResponse(
                success=False,
                message="Supabase connection not available. Cannot save scraped data.",
                data=None
            )

        result = scraper.scrape_and_save(request.url)

        # Refresh RAG context if scraping was successful
        if result['success'] and result.get('saved', False):
            try:
                # Refresh Supabase RAG context
                if use_supabase and supabase_rag_monitor:
                    supabase_rag_monitor.force_refresh()
                    print("🔄 Supabase RAG context refreshed after successful scraping")
            except Exception as e:
                print(f"Warning: Failed to refresh RAG context: {e}")

            return ScrapeResponse(
                success=True,
                message=f"Successfully scraped and saved content to Supabase from {request.url}",
                data=result
            )
        elif result['success'] and not result.get('saved', False):
            return ScrapeResponse(
                success=False,
                message="Scraping succeeded but failed to save to Supabase",
                data=result
            )
        else:
            return ScrapeResponse(
                success=False,
                message=f"Failed to scrape {request.url}: {result.get('error', 'Unknown error')}",
                data=result
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scraping URL: {str(e)}")

class SitemapScrapeRequest(BaseModel):
    url: str
    scrape_collections: List[str] = None  # Optional: specific collections to scrape

class PromptRequest(BaseModel):
    title: str
    content: str
    tags: List[str] = []

class PromptResponse(BaseModel):
    success: bool
    message: str
    prompt: dict = None

@app.post("/api/discover-sitemap-collections", response_model=ScrapeResponse)
async def discover_sitemap_collections(request: ScrapeRequest):
    """Discover available collections in a sitemap"""
    try:
        scraper = WebScraper()
        result = scraper.discover_sitemap_collections(request.url)

        if result['success']:
            return ScrapeResponse(
                success=True,
                message=f"Found {result['total_collections']} collections in sitemap from {request.url}",
                data=result
            )
        else:
            return ScrapeResponse(
                success=False,
                message=f"Failed to discover collections from {request.url}: {result.get('error', 'Unknown error')}",
                data=result
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error discovering sitemap collections: {str(e)}")

@app.post("/api/scrape-sitemap", response_model=ScrapeResponse)
async def scrape_sitemap(request: SitemapScrapeRequest):
    """Scrape entire sitemap with collection selection"""
    try:
        scraper = WebScraper()

        # Check Supabase connection first
        if not scraper.check_supabase_connection():
            return ScrapeResponse(
                success=False,
                message="Supabase connection not available. Cannot save scraped data.",
                data=None
            )

        result = scraper.scrape_sitemap(request.url, request.scrape_collections)

        # Refresh RAG context if scraping was successful
        if result['success'] and result.get('total_urls_found', 0) > 0:
            try:
                # Refresh Supabase RAG context
                if use_supabase and supabase_rag_monitor:
                    supabase_rag_monitor.force_refresh()
                    print(f"🔄 Supabase RAG context refreshed after successful sitemap scraping ({result.get('total_urls_found', 0)} URLs found)")
            except Exception as e:
                print(f"Warning: Failed to refresh RAG context: {e}")

        if result['success']:
            return ScrapeResponse(
                success=True,
                message=f"Successfully scraped sitemap from {request.url}. Found {result.get('total_urls_found', 0)} URLs, scraped {result['total_scraped']} pages, saved {result['total_saved']} pages to Supabase.",
                data=result
            )
        else:
            return ScrapeResponse(
                success=False,
                message=f"Failed to scrape sitemap {request.url}: {result.get('error', 'Unknown error')}",
                data=result
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scraping sitemap: {str(e)}")

class DiscoverUrlsFromCollectionsRequest(BaseModel):
    sitemap_url: str
    collection_urls: List[str]

@app.post("/api/discover-urls-from-collections")
async def discover_urls_from_collections(request: DiscoverUrlsFromCollectionsRequest):
    """Scrape URLs from selected collections"""
    try:
        print(f"🔍 Scraping collections for URLs: {request}")
        scraper = WebScraper()
        sitemap_url = request.sitemap_url
        collection_urls = request.collection_urls

        print(f"Sitemap URL: {sitemap_url}")
        print(f"Collection URLs: {collection_urls}")

        if not sitemap_url or not collection_urls:
            raise HTTPException(status_code=400, detail="Missing sitemap_url or collection_urls")

        all_urls = []

        # Scrape URLs from each selected collection
        for collection_url in collection_urls:
            try:
                print(f"📖 Scraping collection: {collection_url}")
                urls = scraper.sitemap_handler.parse_sitemap_collection(collection_url, scraper.excluded_patterns)
                print(f"📄 Found {len(urls)} URLs in collection")
                all_urls.extend(urls)
            except Exception as e:
                print(f"❌ Error scraping collection {collection_url}: {e}")
                continue

        print(f"🎯 Total URLs scraped: {len(all_urls)}")

        # Convert to the expected format
        discovered_urls = []
        for url in all_urls:
            discovered_urls.append({
                'url': url,
                'title': 'DISCOVERED - Not yet scraped',
                'status': 'discovered',
                'domain': scraper.url_utils.extract_domain(url)
            })

        print(f"📋 Returning {len(discovered_urls)} scraped URLs")

        return {
            "success": True,
            "urls": discovered_urls
        }

    except Exception as e:
        print(f"💥 Error scraping URLs from collections: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error scraping URLs from collections: {str(e)}")

class ScrapeSelectedUrlsRequest(BaseModel):
    urls: List[str]

class SyncDomainRequest(BaseModel):
    domain: str

@app.post("/api/scrape-selected-urls")
async def scrape_selected_urls(request: ScrapeSelectedUrlsRequest):
    """Scrape selected URLs individually and save to Supabase"""
    try:
        scraper = WebScraper()
        urls = request.urls

        if not urls:
            raise HTTPException(status_code=400, detail="No URLs provided")

        # Check Supabase connection first
        if not scraper.check_supabase_connection():
            return {
                "success": False,
                "error": "Supabase connection not available. Cannot save scraped data.",
                "total_scraped": 0,
                "total_saved": 0,
                "total_urls": len(urls)
            }

        total_scraped = 0
        total_saved = 0

        # Save each URL to Supabase first
        for url in urls:
            result = scraper.save_discovered_url(url)
            if result:
                print(f"Saved discovered URL to Supabase: {url}")
            else:
                print(f"Failed to save discovered URL to Supabase: {url}")

        # Then scrape each URL individually
        for url in urls:
            try:
                result = scraper.scrape_website(url)
                if result['success']:
                    success = scraper.update_scraped_content(url, result)
                    if success:
                        total_saved += 1
                        print(f"Successfully scraped and updated in Supabase: {url}")
                    total_scraped += 1
                else:
                    print(f"Failed to scrape: {url}")
                    # Mark as failed in Supabase
                    failed_data = {
                        'title': 'SCRAPE FAILED',
                        'meta': 'FAILED',
                        'content': f'Error scraping: {result.get("error", "Unknown error")}',
                        'schema': '{}',
                        'success': False
                    }
                    scraper.update_scraped_content(url, failed_data)
            except Exception as e:
                print(f"Error scraping {url}: {e}")
                failed_data = {
                    'title': 'SCRAPE FAILED',
                    'meta': 'FAILED',
                    'content': f'Error scraping: {str(e)}',
                    'schema': '{}',
                    'success': False
                }
                scraper.update_scraped_content(url, failed_data)

        # Refresh Supabase RAG context if any URLs were saved
        if total_saved > 0:
            try:
                if use_supabase and supabase_rag_monitor:
                    supabase_rag_monitor.force_refresh()
                    print(f"🔄 Supabase RAG context refreshed after scraping selected URLs ({total_saved} URLs saved)")
            except Exception as e:
                print(f"Warning: Failed to refresh RAG context: {e}")

        return {
            "success": True,
            "total_scraped": total_scraped,
            "total_saved": total_saved,
            "total_urls": len(urls),
            "message": f"Saved {total_saved} URLs to Supabase out of {total_scraped} scraped"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scraping selected URLs: {str(e)}")

@app.post("/api/sync-csv-to-supabase")
async def sync_csv_to_supabase():
    """Sync CSV data to Supabase"""
    try:
        scraper = WebScraper()
        result = scraper.sync_csv_to_supabase()

        return {
            "success": True,
            "message": result['message'],
            "synced": result['synced'],
            "skipped": result['skipped'],
            "errors": result['errors']
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error syncing CSV to Supabase: {str(e)}")

@app.post("/api/sync-supabase-to-csv")
async def sync_supabase_to_csv():
    """Sync Supabase data to CSV files"""
    try:
        scraper = WebScraper()
        result = scraper.sync_supabase_to_csv()

        return {
            "success": True,
            "message": result['message'],
            "synced": result['synced'],
            "skipped": result['skipped'],
            "errors": result['errors']
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error syncing Supabase to CSV: {str(e)}")

@app.post("/api/sync-domain")
async def sync_domain(request: SyncDomainRequest):
    """Sync a specific domain between cache and Supabase"""
    try:
        domain = request.domain
        if not domain:
            raise HTTPException(status_code=400, detail="Domain parameter is required")

        if not use_supabase or not memory_handler:
            raise HTTPException(status_code=400, detail="Supabase not configured")

        # Import sync system
        from backend.utilities.bidirectional_sync import BidirectionalSync
        sync_system = BidirectionalSync(memory_handler)

        # Sync domain data
        result = sync_system.bidirectional_sync()

        return {
            "success": True,
            "domain": domain,
            "sync_result": result
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error syncing domain: {str(e)}")

@app.post("/api/bidirectional-sync")
async def bidirectional_sync():
    """Perform bidirectional sync between Supabase and local cache"""
    try:
        if not use_supabase or not memory_handler:
            raise HTTPException(status_code=400, detail="Supabase not configured")

        # Import sync system
        from backend.utilities.bidirectional_sync import BidirectionalSync
        sync_system = BidirectionalSync(memory_handler)

        # Perform bidirectional sync
        result = sync_system.bidirectional_sync()

        # Refresh RAG context after sync
        if result.get('success', False):
            if supabase_rag_monitor:
                supabase_rag_monitor.force_refresh()
                print("🔄 RAG context refreshed after bidirectional sync")

        return result

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Bidirectional sync error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error in bidirectional sync: {str(e)}")

@app.post("/api/auto-sync")
async def auto_sync():
    """Automatic sync - called by frontend on startup and periodically"""
    try:
        if not use_supabase or not memory_handler:
            return {"success": False, "message": "Supabase not configured"}

        # Import sync system
        from backend.utilities.bidirectional_sync import BidirectionalSync
        sync_system = BidirectionalSync(memory_handler)

        # Check if sync is needed
        status = sync_system.get_sync_status()
        if not status.get('needs_sync', True):
            return {"success": True, "message": "No sync needed", "synced": 0, "skipped": 0}

        # Perform sync only if needed
        result = sync_system.bidirectional_sync()

        # Refresh RAG context after sync
        if result.get('success', False):
            if supabase_rag_monitor:
                supabase_rag_monitor.force_refresh()
                print("🔄 RAG context refreshed after auto sync")

        return result

    except Exception as e:
        print(f"⚠️ Auto sync failed (non-critical): {str(e)}")
        return {"success": False, "message": f"Auto sync failed: {str(e)}", "synced": 0, "skipped": 0}

@app.get("/api/sync-status")
async def get_sync_status():
    """Get current sync status"""
    try:
        if not use_supabase or not memory_handler:
            return {
                "success": False,
                "error": "Supabase not configured",
                "cache_records": 0,
                "supabase_records": 0
            }

        # Import sync system
        from backend.utilities.bidirectional_sync import BidirectionalSync
        sync_system = BidirectionalSync(memory_handler)

        # Get sync status
        status = sync_system.get_sync_status()

        return {
            "success": True,
            "status": status
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting sync status: {str(e)}")

@app.post("/api/clear-cache")
async def clear_cache():
    """Clear local cache"""
    try:
        if not use_supabase or not memory_handler:
            raise HTTPException(status_code=400, detail="Supabase not configured")

        # Import sync system
        from backend.utilities.bidirectional_sync import BidirectionalSync
        sync_system = BidirectionalSync(memory_handler)

        # Clear cache
        success = sync_system.clear_cache()

        if success:
            return {
                "success": True,
                "message": "Local cache cleared successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to clear cache")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing cache: {str(e)}")

@app.get("/api/discovered-urls")
async def get_discovered_urls(domain: str = None):
    """Get discovered URLs from Supabase ONLY - NO CSV DATA"""
    try:
        discovered_urls = []

        # ONLY get data from Supabase - NO CSV files
        if use_supabase and memory_handler:
            # Get all data from Supabase
            if domain:
                # Get data for specific domain
                domain_data = memory_handler.get_data_by_domain(domain)
                for record in domain_data:
                    discovered_urls.append({
                        'url': record.get('url', ''),
                        'title': record.get('title', ''),
                        'status': 'scraped',  # All Supabase data is scraped
                        'domain': record.get('domain', domain)
                    })
            else:
                # Get all data
                all_data = memory_handler.get_recent_data(100)  # Limit to recent 100
                for record in all_data:
                    discovered_urls.append({
                        'url': record.get('url', ''),
                        'title': record.get('title', ''),
                        'status': 'scraped',
                        'domain': record.get('domain', '')
                    })

        # NO CSV FALLBACK - Return only Supabase data
        return {"discovered_urls": discovered_urls}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting discovered URLs: {str(e)}")

# Prompt management endpoints
def get_all_prompts():
    """Get all saved prompts from Supabase or fallback to file system"""
    if use_supabase and memory_handler:
        try:
            prompts = memory_handler.get_all_prompts()
            # Convert Supabase format to frontend format and ensure tags field exists
            formatted_prompts = []
            for prompt in prompts:
                formatted_prompt = {
                    'id': prompt['id'],
                    'title': prompt['title'],
                    'content': prompt['content'],
                    'tags': prompt.get('tags', []),  # Will be empty array until schema cache is fixed
                    'createdAt': prompt['created_at']
                }
                formatted_prompts.append(formatted_prompt)
            return formatted_prompts
        except Exception as e:
            print(f"Error getting prompts from Supabase: {e}")
            return []

    # Fallback to file-based storage
    PROMPTS_FOLDER = "Prompts"
    folder_path = os.path.join(os.path.abspath('.'), PROMPTS_FOLDER)
    os.makedirs(folder_path, exist_ok=True)
    prompts = []

    try:
        for filename in os.listdir(folder_path):
            if filename.endswith('.json'):
                file_path = os.path.join(folder_path, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        prompt_data = json.load(f)
                        # Ensure tags field exists for backward compatibility
                        if 'tags' not in prompt_data:
                            prompt_data['tags'] = []
                        prompts.append(prompt_data)
                except Exception as e:
                    print(f"Error reading prompt file {filename}: {e}")
                    continue
    except Exception as e:
        print(f"Error accessing prompts folder: {e}")

    # Sort by creation date (newest first)
    prompts.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
    return prompts

def save_prompt_to_supabase_or_file(prompt_data):
    """Save a prompt to Supabase or fallback to file system"""
    # Ensure tags field exists for compatibility
    if 'tags' not in prompt_data:
        prompt_data['tags'] = []

    if use_supabase and memory_handler:
        try:
            return memory_handler.save_prompt(prompt_data)
        except Exception as e:
            print(f"Error saving prompt to Supabase: {e}")
            return False

    # Fallback to file-based storage
    PROMPTS_FOLDER = "Prompts"
    folder_path = os.path.join(os.path.abspath('.'), PROMPTS_FOLDER)
    os.makedirs(folder_path, exist_ok=True)
    prompt_id = prompt_data.get('id', str(datetime.now().timestamp()))
    filename = f"prompt_{prompt_id}.json"
    file_path = os.path.join(folder_path, filename)

    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(prompt_data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving prompt to file: {e}")
        return False

@app.get("/api/prompts")
async def get_prompts():
    """Get all saved prompts"""
    try:
        prompts = get_all_prompts()
        return {
            "success": True,
            "prompts": prompts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading prompts: {str(e)}")

@app.post("/api/prompts", response_model=PromptResponse)
async def save_prompt(request: PromptRequest):
    """Save a new prompt"""
    try:
        prompt_data = {
            "id": str(datetime.now().timestamp()),
            "title": request.title,
            "content": request.content,
            "tags": request.tags,
            "createdAt": datetime.now().isoformat()
        }

        if save_prompt_to_supabase_or_file(prompt_data):
            return PromptResponse(
                success=True,
                message="Prompt saved successfully",
                prompt=prompt_data
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to save prompt")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving prompt: {str(e)}")

@app.put("/api/prompts/{prompt_id}", response_model=PromptResponse)
async def update_prompt(prompt_id: str, request: PromptRequest):
    """Update an existing prompt"""
    try:
        if use_supabase and memory_handler:
            # Update in Supabase
            update_data = {
                'title': request.title,
                'content': request.content,
                'tags': request.tags,
                'updatedAt': datetime.now().isoformat()
            }

            if memory_handler.update_prompt(prompt_id, update_data):
                updated_prompt = {
                    "id": prompt_id,
                    "title": request.title,
                    "content": request.content,
                    "createdAt": datetime.now().isoformat()  # Will be overridden by actual created_at from DB
                }
                return PromptResponse(
                    success=True,
                    message="Prompt updated successfully",
                    prompt=updated_prompt
                )
            else:
                raise HTTPException(status_code=500, detail="Failed to update prompt")

        # Fallback to file-based storage
        PROMPTS_FOLDER = "Prompts"
        folder_path = os.path.join(os.path.abspath('.'), PROMPTS_FOLDER)
        filename = f"prompt_{prompt_id}.json"
        file_path = os.path.join(folder_path, filename)

        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Prompt not found")

        # Load existing prompt to preserve creation date
        with open(file_path, 'r', encoding='utf-8') as f:
            existing_prompt = json.load(f)

        # Update with new data
        updated_prompt = {
            "id": prompt_id,
            "title": request.title,
            "content": request.content,
            "tags": request.tags,
            "createdAt": existing_prompt.get('createdAt', datetime.now().isoformat())
        }

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(updated_prompt, f, indent=2, ensure_ascii=False)
            return PromptResponse(
                success=True,
                message="Prompt updated successfully",
                prompt=updated_prompt
            )
        except Exception as e:
            print(f"Error saving updated prompt to file: {e}")
            raise HTTPException(status_code=500, detail="Failed to update prompt")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating prompt: {str(e)}")

@app.delete("/api/prompts/{prompt_id}", response_model=PromptResponse)
async def delete_prompt(prompt_id: str):
    """Delete a prompt"""
    try:
        if use_supabase and memory_handler:
            # Delete from Supabase
            if memory_handler.delete_prompt(prompt_id):
                return PromptResponse(
                    success=True,
                    message="Prompt deleted successfully",
                    prompt={"id": prompt_id}
                )
            else:
                raise HTTPException(status_code=404, detail="Prompt not found")

        # Fallback to file-based storage
        PROMPTS_FOLDER = "Prompts"
        folder_path = os.path.join(os.path.abspath('.'), PROMPTS_FOLDER)
        filename = f"prompt_{prompt_id}.json"
        file_path = os.path.join(folder_path, filename)

        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Prompt not found")

        # Delete the file
        os.remove(file_path)

        return PromptResponse(
            success=True,
            message="Prompt deleted successfully",
            prompt={"id": prompt_id}
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting prompt: {str(e)}")

# Settings management endpoints
class SettingsUpdateRequest(BaseModel):
    api_key: str = None
    model: str = None
    supabase_url: str = None
    supabase_key: str = None
    use_supabase_memory: bool = None
    max_rag_context_length: int = None
    token_limit: int = None

class SettingsResponse(BaseModel):
    success: bool
    message: str
    settings: dict = None

@app.get("/api/settings")
async def get_settings():
    """Get current settings from config.json"""
    try:
        # Find config.json in multiple possible locations
        possible_config_paths = [
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json'),
            os.path.join(os.getcwd(), 'config.json'),
            'config.json'
        ]

        config_path = None
        for path in possible_config_paths:
            if os.path.exists(path):
                config_path = path
                break

        if not config_path:
            raise FileNotFoundError("Could not find config.json file")

        with open(config_path, 'r') as config_file:
            config = json.load(config_file)

        # Don't return sensitive information like API keys
        safe_settings = {
            "model": config.get('model', 'google/gemini-2.5-flash-lite'),
            "use_supabase_memory": config.get('use_supabase_memory', True),
            "max_rag_context_length": config.get('max_rag_context_length', 100000),
            "has_api_key": bool(config.get('api_key')),
            "has_supabase_url": bool(config.get('supabase', {}).get('url')),
            "has_supabase_key": bool(config.get('supabase', {}).get('service_role_key'))
        }

        return {
            "success": True,
            "message": "Settings retrieved successfully",
            "settings": safe_settings
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading settings: {str(e)}")

@app.post("/api/settings")
async def update_settings(request: SettingsUpdateRequest):
    """Update settings in config.json"""
    try:
        # Find config.json in multiple possible locations
        possible_config_paths = [
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json'),
            os.path.join(os.getcwd(), 'config.json'),
            'config.json'
        ]

        config_path = None
        for path in possible_config_paths:
            if os.path.exists(path):
                config_path = path
                break

        if not config_path:
            raise FileNotFoundError("Could not find config.json file")

        with open(config_path, 'r') as config_file:
            config = json.load(config_file)

        # Update provided settings
        if request.api_key is not None:
            config['api_key'] = request.api_key

        if request.model is not None:
            config['model'] = request.model

        if request.supabase_url is not None:
            if 'supabase' not in config:
                config['supabase'] = {}
            config['supabase']['url'] = request.supabase_url

        if request.supabase_key is not None:
            if 'supabase' not in config:
                config['supabase'] = {}
            config['supabase']['service_role_key'] = request.supabase_key

        if request.use_supabase_memory is not None:
            config['use_supabase_memory'] = request.use_supabase_memory

        if request.max_rag_context_length is not None:
            config['max_rag_context_length'] = request.max_rag_context_length

        if request.token_limit is not None:
            config['token_limit'] = request.token_limit

        # Save updated config
        with open(config_path, 'w') as config_file:
            json.dump(config, config_file, indent=4)

        # Update the chat agent if model was changed
        if request.model is not None:
            chat_agent.update_model(request.model)

        return {
            "success": True,
            "message": "Settings updated successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating settings: {str(e)}")

if __name__ == "__main__":
    # Skip initial sync for faster startup during development/testing
    print("🚀 Starting Neon Chatbot API (sync disabled for faster startup)...")
    # try:
    #     if use_supabase and memory_handler:
    #         print("🔄 Performing startup auto-sync...")
    #         from backend.utilities.bidirectional_sync import BidirectionalSync
    #         sync_system = BidirectionalSync(memory_handler)
    #         result = sync_system.bidirectional_sync()
    #         if result.get('success', False):
    #             print(f"✅ Startup sync completed: {result.get('total_synced', 0)} records synced")
    #         else:
    #             print("⚠️ Startup sync failed - continuing with existing data")
    # except Exception as e:
    #     print(f"⚠️ Startup sync error: {e} - continuing without sync")

    uvicorn.run(app, host="0.0.0.0", port=8000)
