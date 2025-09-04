# Supabase Memory System Setup Guide

This guide will help you migrate your memory storage from local CSV files to Supabase database.

## 🚀 Quick Start

### 1. Install Dependencies

First, install the Supabase Python client:

```bash
pip install supabase
```

### 2. Set Up Supabase Project

1. Go to [supabase.com](https://supabase.com) and create a new project
2. Wait for your project to be fully initialized
3. Go to your project's SQL Editor
4. Copy and paste the contents of `supabase_schema.sql` and run it
5. This will create the necessary `scraped_content` table and indexes

### 3. Configure Your Credentials

Update your `config.json` file with your Supabase credentials:

```json
{
    "api_key": "your-openrouter-api-key",
    "model": "x-ai/grok-code-fast-1",
    "supabase": {
        "url": "https://your-project-id.supabase.co",
        "service_role_key": "your-service-role-key"
    },
    "use_supabase_memory": false
}
```

**To get your Supabase credentials:**
1. Go to your Supabase project dashboard
2. Click on "Settings" → "API"
3. Copy the "Project URL" and "service_role" key (keep this secret!)

### 4. Migrate Existing Data (Optional)

If you have existing CSV files in your `memory/` directory, you can migrate them to Supabase:

```bash
python migrate_csv_to_supabase.py
```

This script will:
- Read all CSV files from the `memory/` directory
- Upload the data to your Supabase database
- Provide a summary of the migration

### 5. Enable Supabase Memory

Once everything is set up and tested, enable Supabase memory in your `config.json`:

```json
{
    "use_supabase_memory": true
}
```

### 6. Test the Setup

Run the test script to verify everything is working:

```bash
python test_supabase_memory.py
```

## 📊 Database Schema

The `scraped_content` table includes these fields:

- `id` (UUID, Primary Key) - Auto-generated unique identifier
- `title` (Text) - Page title
- `url` (Text) - Full URL of the scraped page
- `meta` (Text) - Meta description or other metadata
- `content` (Text) - Full page content
- `schema` (JSONB) - Structured data/schema information
- `domain` (Text) - Extracted domain from URL
- `status` (Text) - Status: 'discovered', 'scraped', or 'failed'
- `created_at` (Timestamp) - When the record was created
- `updated_at` (Timestamp) - When the record was last updated

## 🔧 Features

### Automatic Fallback
The system automatically falls back to CSV storage if:
- Supabase is not configured
- Supabase credentials are invalid
- Supabase service is unavailable

### Dual System Support
All API endpoints work with both storage systems:
- Memory file listing/deletion
- RAG context management
- Web scraping and saving

### Real-time RAG Updates
The Supabase RAG monitor automatically:
- Detects new data in the database
- Updates the cached RAG context
- Provides real-time status information

## 📈 Benefits of Supabase Memory

### Scalability
- Handle millions of records without performance degradation
- Automatic indexing and query optimization
- Built-in backup and replication

### Collaboration
- Share memory across multiple instances
- Access memory from different machines
- Centralized data management

### Search & Analytics
- Full-text search capabilities
- Advanced querying and filtering
- Domain-based analytics and reporting

### Reliability
- Automatic backups and point-in-time recovery
- Built-in redundancy and failover
- Data validation and integrity constraints

## 🔍 Monitoring & Management

### API Endpoints

All existing API endpoints work with Supabase:

- `GET /api/memory-files` - List domains (instead of CSV files)
- `DELETE /api/memory-files` - Delete domain data
- `DELETE /api/memory-files/all` - Clear all data
- `GET /api/rag-status` - RAG cache status
- `POST /api/rag-refresh` - Force RAG cache refresh

### Database Views

The schema includes a `domain_stats` view for easy analytics:

```sql
SELECT * FROM domain_stats;
```

This provides:
- Total pages per domain
- Scraped vs failed page counts
- Last updated timestamps

## 🛠 Troubleshooting

### Common Issues

1. **"Supabase not configured"**
   - Check your `config.json` file
   - Ensure URL and service_role_key are correct
   - Verify `use_supabase_memory` is set to `true`

2. **"Failed to initialize Supabase"**
   - Check your internet connection
   - Verify Supabase project is active
   - Ensure service role key has proper permissions

3. **Migration fails**
   - Check CSV files are not corrupted
   - Ensure Supabase table was created correctly
   - Verify you have write permissions

### Logs & Debugging

Enable detailed logging by checking the console output when starting your application. The system will show:
- Which storage system is being used
- Connection status
- Error messages with details

### Rolling Back

To switch back to CSV storage:
1. Set `"use_supabase_memory": false` in `config.json`
2. Restart your application
3. Your CSV files will still be available

## 📝 Migration Checklist

- [ ] Install Supabase Python client
- [ ] Create Supabase project
- [ ] Run `supabase_schema.sql` in SQL Editor
- [ ] Update `config.json` with credentials
- [ ] Test connection with `test_supabase_memory.py`
- [ ] (Optional) Run migration script
- [ ] Enable Supabase memory in config
- [ ] Restart application and verify

## 🎯 Next Steps

Once Supabase memory is working:
1. Delete local CSV files if desired
2. Set up automated backups in Supabase
3. Configure monitoring alerts
4. Explore advanced querying features

The system will automatically handle all memory operations through Supabase while maintaining full compatibility with your existing workflow.
