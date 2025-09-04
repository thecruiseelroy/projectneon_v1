# 🤖 Neon Chatbot

A modern chatbot application with web interface, desktop GUI, and Supabase integration.

## 🚀 LATEST FIXES - Scraping & Sync Issues Resolved!

### ✅ **FIXED: Scraping now saves to BOTH CSV AND Supabase**
- **Before**: Scraping only saved to one location (CSV OR Supabase)
- **After**: Scraping saves to BOTH simultaneously
- **Result**: Your scraped data appears in both CSV files AND Supabase database

### ✅ **FIXED: Memory files display both CSV and Supabase data**
- **Before**: Only showed Supabase data, ignored CSV files
- **After**: Shows ALL data from both sources
- **Result**: You can see all your scraped content in the sidebar

### ✅ **ADDED: Bidirectional Sync System**
- **CSV → Supabase**: Sync existing CSV data to Supabase
- **Supabase → CSV**: Sync Supabase data to CSV files
- **Domain Sync**: Sync specific domains between both systems

### 🔧 **How to Use the Sync Features:**

#### **API Endpoints for Sync:**
```bash
# Sync all CSV data to Supabase
POST /api/sync-csv-to-supabase

# Sync all Supabase data to CSV
POST /api/sync-supabase-to-csv

# Sync specific domain
POST /api/sync-domain
{
  "domain": "example.com"
}
```

#### **Test the Sync:**
```bash
python test_sync.py
```

### 📊 **What Happens Now When You Scrape:**
1. **Scrape URL** → Saves to CSV ✅
2. **Scrape URL** → Saves to Supabase ✅
3. **View in Sidebar** → Shows both CSV and Supabase data ✅
4. **Search/Ask** → Uses data from both sources ✅

### 🔄 **Sync Workflow:**
```
CSV Files ←→ Supabase Database
     ↑              ↑
  Local Storage   Cloud Storage
```

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)
1. **Configure your database automatically:**
   ```bash
   # Run this to initialize all database tables
   python auto_db_init.py
   # Or use the batch file on Windows
   init_database.bat
   ```

2. **Start the application:**
   ```bash
   python main.py
   ```

### Option 2: Manual Setup
If you prefer to set up the database manually:
1. Go to your Supabase SQL Editor
2. Run the contents of `supabase_schema.sql`
3. Then start the application with `python main.py`

## 📋 Features

- **🤖 AI Chat Interface** - Powered by OpenRouter.ai
- **🌐 Web Interface** - Modern React-based frontend
- **🖥️ Desktop GUI** - Tkinter-based desktop application
- **🗄️ Supabase Integration** - Cloud database with automatic schema management
- **📄 Document Processing** - Upload and process various file types
- **🔍 Web Scraping** - Extract content from websites and sitemaps
- **💾 Memory Management** - Store and retrieve conversation context
- **🎯 Prompt Enhancement** - AI-powered prompt optimization

## 🗄️ Database Management

### Automatic Database Initialization
The application now automatically creates all necessary database tables when you start the API server. You no longer need to manually run SQL commands!

**What gets created automatically:**
- `scraped_content` table - Stores web scraping data
- `prompts` table - Stores AI prompts
- Indexes for performance optimization
- Row Level Security (RLS) policies
- Database triggers and functions
- Views for analytics

### Manual Database Initialization
If you need to initialize the database manually:

**From the main menu:**
1. Run `python main.py`
2. Choose option "5. 🗄️ Initialize Database Tables"

**From command line:**
```bash
python auto_db_init.py
```

**Using batch file (Windows):**
```bash
init_database.bat
```

## 🏗️ Architecture

### Backend Components
- **api.py** - FastAPI server with REST endpoints
- **agent.py** - AI agent with OpenRouter integration
- **supabase_memory_handler.py** - Database operations
- **web_scraper.py** - Web content extraction
- **prompt_enhancer.py** - AI prompt optimization

### Frontend Components
- **React-based web interface** in `/frontend`
- **Tkinter desktop GUI** in `gui.py`

### Database Schema
- **scraped_content** - Web scraping data and metadata
- **prompts** - AI conversation prompts
- Automatic indexing and optimization

## 🔧 Configuration

1. **Supabase Setup:**
   ```json
   {
     "supabase": {
       "url": "YOUR_SUPABASE_URL",
       "service_role_key": "YOUR_SERVICE_ROLE_KEY"
     },
     "use_supabase_memory": true
   }
   ```

2. **API Keys:**
   - Configure your OpenRouter API key in the config
   - Set up Supabase project credentials

## 🚀 Usage

### Starting the Application
```bash
python main.py
```

Choose from:
1. **Desktop GUI** - Local Tkinter interface
2. **Web Interface** - Browser-based interface
3. **Manual Servers** - Start backend/frontend separately
4. **Documentation** - View help files
5. **Initialize Database** - Set up database tables
6. **Exit** - Close the application

### Web Interface
```bash
# Start both servers
python run_web_servers.py

# Or manually:
# Terminal 1: python api.py
# Terminal 2: cd frontend && npm start
```

Then open http://localhost:3000

## 📁 Project Structure

```
├── api.py                 # FastAPI backend server
├── main.py                # Main application entry point
├── gui.py                 # Desktop GUI interface
├── auto_db_init.py        # Automated database setup
├── supabase_schema.sql    # Database schema definition
├── frontend/              # React web interface
├── memory/                # Local file storage
├── Prompts/               # Saved prompts
└── config.json            # Application configuration
```

## 🔄 Migration & Updates

The application automatically handles database migrations and updates. When you start the API server, it will:

1. Check if database tables exist
2. Create any missing tables, indexes, or policies
3. Update schema as needed
4. Provide clear feedback on what was created/modified

## 🐛 Troubleshooting

### Database Issues
- Run `python auto_db_init.py --verify-only` to check table status
- Check your Supabase credentials in `config.json`
- Ensure your Supabase project has the necessary permissions

### Web Interface Issues
- Check that both backend (port 8000) and frontend are running
- Verify CORS settings in `api.py`
- Check browser console for JavaScript errors

### Performance Issues
- The application automatically creates database indexes
- RAG context is cached for better performance
- Check Supabase query performance in your dashboard

## 📚 Documentation

- [Web Interface Guide](WEB_INTERFACE_README.md)
- [Supabase Memory System](SUPABASE_MEMORY_README.md)
- [Prompt Enhancer](PROFESSIONAL_PROMPT_ENHANCER_README.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test database initialization: `python auto_db_init.py`
5. Submit a pull request

## 📄 License

This project is open source. Feel free to use and modify as needed.
