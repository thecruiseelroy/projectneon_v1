# Neon Chatbot Web Interface

A modern, responsive TypeScript/React web interface for the Neon Chatbot, built with FastAPI backend and beautiful UI components.

## 🚀 Features

- **Modern UI**: Clean, dark-themed interface with smooth animations
- **Real-time Chat**: Instant messaging with typing indicators
- **Markdown Support**: Full markdown rendering in chat messages
- **Memory Integration**: Displays available memory files for context
- **Responsive Design**: Works on desktop and mobile devices
- **FastAPI Backend**: RESTful API for seamless communication
- **SEO Focused**: Specialized for SEO and content optimization queries

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

## 🛠️ Installation & Setup

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

### 3. Configure API Key

Make sure your `config.json` file contains your OpenRouter API key:

```json
{
  "api_key": "your-openrouter-api-key-here",
  "model": "google/gemini-2.5-flash-lite"
}
```

## 🚀 Running the Application

### Option 1: Python Launcher (Recommended)

```bash
python run_web_servers.py
```

### Option 2: Manual Startup

#### Terminal 1 - Backend:
```bash
python api.py
```

#### Terminal 2 - Frontend:
```bash
cd frontend
npm start
```

### Option 3: Windows Batch File
```batch
run_web_interface.bat
```

## 🌐 Access Points

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🎯 Usage

### Chat Interface
- Type your message in the input field
- Press **Enter** to send, **Shift+Enter** for new lines
- Use markdown formatting in your messages
- View conversation history with timestamps

### Sidebar Features
- **Clear Chat**: Remove all messages from the current session
- **Save Last**: Save the last bot response to `Data/last_response.txt`
- **Help**: Display usage guide and keyboard shortcuts
- **Memory Files**: View available context files

### Keyboard Shortcuts
- **Enter**: Send message
- **Shift+Enter**: New line
- **Ctrl+/**: Show help (future feature)

## 🏗️ Project Structure

```
├── api.py                    # FastAPI backend server
├── gui.py                    # Original Tkinter GUI (preserved)
├── agent.py                  # OpenRouter agent logic
├── frontend/                 # React frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── services/         # API communication
│   │   ├── types/           # TypeScript types
│   │   └── App.tsx          # Main app component
│   ├── public/              # Static assets
│   ├── package.json         # Frontend dependencies
│   └── webpack.config.js    # Build configuration
├── requirements.txt          # Python dependencies
├── config.json              # API configuration
├── run_web_servers.py       # Python launcher script
└── run_web_interface.bat    # Windows batch launcher
```

## 🔧 API Endpoints

### Chat
- `POST /api/chat` - Send a chat message
- `GET /api/health` - Health check
- `GET /api/memory-files` - List memory files
- `GET /api/last-response` - Get last saved response
- `POST /api/save-response` - Save a response
- `POST /api/clear-chat` - Clear chat history

## 🎨 Customization

### Theme Colors
Edit `frontend/src/App.tsx` to modify the color scheme:

```typescript
PRIMARY_COLOR = '#1DB954'    // Green accent
SECONDARY_COLOR = '#1A1A1A'  // Dark gray
TERTIARY_COLOR = '#000000'   // Black
```

### API Configuration
Modify `config.json` to change the AI model or API settings.

## 🔄 Migration from Tkinter GUI

The original Tkinter GUI (`gui.py`) remains fully functional and unchanged. You can:

1. Run the web interface: `python run_web_servers.py`
2. Run the desktop GUI: `python main.py`
3. Both interfaces work independently with the same backend logic

## 🐛 Troubleshooting

### Backend Issues
- Ensure Python dependencies are installed
- Check that `config.json` exists and contains a valid API key
- Verify port 8000 is not in use

### Frontend Issues
- Clear node_modules: `rm -rf frontend/node_modules && npm install`
- Check Node.js version: `node --version`
- Ensure port 3000 is available

### CORS Issues
- The backend includes CORS middleware for frontend communication
- If issues persist, check browser console for CORS errors

## 📈 Future Enhancements

- [ ] Voice input/output
- [ ] File upload for context
- [ ] Chat export functionality
- [ ] User authentication
- [ ] Chat history persistence
- [ ] Dark/light theme toggle
- [ ] Mobile app versions

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test both backend and frontend
5. Submit a pull request

## 📄 License

This project maintains the same license as the original codebase.

---

**Built with ❤️ using FastAPI, React, TypeScript, and modern web technologies**
