#!/usr/bin/env python3
"""
Simple API server for Neon Chatbot - Minimal dependencies
"""
import sys
import os
import json
from pathlib import Path

# Add backend to path
backend_path = str(Path(__file__).parent / 'backend')
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

# Also add current directory to ensure all imports work
current_path = str(Path(__file__).parent)
if current_path not in sys.path:
    sys.path.insert(0, current_path)

# Simple FastAPI server without complex dependencies
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Import our core modules
from core_agent.agent import OpenRouterAgent
from scraping.web_scraper import WebScraper

app = FastAPI(title="Neon Simple API", description="Minimal Neon Chatbot API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core components
try:
    chat_agent = OpenRouterAgent()
    scraper = WebScraper()
    print("✅ Core components initialized")
except Exception as e:
    print(f"❌ Error initializing components: {e}")
    chat_agent = None
    scraper = None

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    success: bool

class ScrapeRequest(BaseModel):
    url: str

class ScrapeResponse(BaseModel):
    success: bool
    message: str
    data: dict = None

@app.get("/")
async def root():
    return {"message": "Neon Simple API is running", "status": "healthy"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        if not chat_agent:
            raise HTTPException(status_code=500, detail="Chat agent not initialized")

        response = chat_agent.route_query(request.message)
        return ChatResponse(response=response, success=True)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@app.post("/api/scrape-url", response_model=ScrapeResponse)
async def scrape_url(request: ScrapeRequest):
    try:
        if not scraper:
            raise HTTPException(status_code=500, detail="Web scraper not initialized")

        result = scraper.scrape_and_save(request.url)

        if result['success']:
            return ScrapeResponse(
                success=True,
                message=f"Successfully scraped {request.url}",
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

@app.post("/api/discover-sitemap-collections", response_model=ScrapeResponse)
async def discover_sitemap_collections(request: ScrapeRequest):
    try:
        if not scraper:
            raise HTTPException(status_code=500, detail="Web scraper not initialized")

        result = scraper.discover_sitemap_collections(request.url)

        if result['success']:
            return ScrapeResponse(
                success=True,
                message=f"Found {result.get('total_collections', 0)} collections",
                data=result
            )
        else:
            return ScrapeResponse(
                success=False,
                message=f"Failed to discover collections: {result.get('error', 'Unknown error')}",
                data=result
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error discovering collections: {str(e)}")

@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "agent_model": "x-ai/grok-code-fast-1"}

@app.get("/api/memory-files")
async def get_memory_files():
    """Get list of memory files"""
    try:
        import os
        memory_dir = "memory"
        files = []

        if os.path.exists(memory_dir):
            for filename in os.listdir(memory_dir):
                if filename.endswith('.csv'):
                    file_path = os.path.join(memory_dir, filename)
                    stat = os.stat(file_path)
                    files.append({
                        "name": filename,
                        "size": stat.st_size,
                        "path": file_path,
                        "record_count": 0,  # Simplified
                        "scraped_pages": 0,
                        "failed_pages": 0,
                        "storage_type": "csv"
                    })

        return {"files": files, "storage_type": "csv"}
    except Exception as e:
        return {"files": [], "storage_type": "csv"}

@app.get("/api/prompts")
async def get_prompts():
    """Get saved prompts"""
    return {"success": True, "prompts": []}

@app.get("/api/current-model")
async def get_current_model():
    """Get current model"""
    return {"success": True, "model": "x-ai/grok-code-fast-1"}

if __name__ == "__main__":
    print("🚀 Starting Neon Simple API on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
