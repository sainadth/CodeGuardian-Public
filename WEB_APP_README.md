# CodeGuardian Web Application

## 🌐 FastAPI + React Web Interface

A modern, full-stack web application for CodeGuardian's multi-agent code analysis system.

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- Groq API Key (free at [console.groq.com](https://console.groq.com/keys))

### Installation

1. **Clone and setup Python environment**
```bash
cd CodeGuardian
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

2. **Install frontend dependencies**
```bash
cd frontend
npm install
cd ..
```

3. **Configure environment**
```bash
# Create .env file
echo "GROQ_API_KEY=your_key_here" > .env
```

### Running the Application

**Option 1: Use startup script (Recommended)**

```bash
# Windows
start.bat

# Linux/Mac
chmod +x start.sh
./start.sh
```

**Option 2: Manual start**

Terminal 1 - Backend:
```bash
source venv/bin/activate  # or venv\Scripts\activate
python app.py
```

Terminal 2 - Frontend:
```bash
cd frontend
npm run dev
```

### Access the Application

- **Web Interface**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **Alternative API Docs**: http://localhost:8000/redoc

---

## 📁 Project Structure

```
CodeGuardian/
├── app.py                      # FastAPI backend server
├── main.py                     # CLI interface (original)
├── requirements.txt            # Python dependencies
├── start.bat / start.sh        # Startup scripts
│
├── frontend/                   # React application
│   ├── src/
│   │   ├── pages/
│   │   │   ├── HomePage.jsx    # Landing page
│   │   │   ├── AnalyzePage.jsx # Analysis submission
│   │   │   ├── ResultsPage.jsx # Analysis results
│   │   │   └── JobsPage.jsx    # Job management
│   │   ├── App.jsx             # Main app component
│   │   ├── App.css             # Styles
│   │   └── main.jsx            # Entry point
│   ├── package.json
│   └── vite.config.js
│
├── agents/                     # Analysis agents
├── analyzers/                  # Code analysis tools
├── core/                       # Core classes
├── llm/                        # LLM integration
└── utils/                      # Utilities
```

---

## 🎯 Features

### Web Interface

1. **GitHub Repository Analysis**
   - Paste any public GitHub URL
   - Automatic cloning and analysis
   - Real-time progress tracking

2. **File Upload Analysis**
   - Upload Python files directly
   - Drag-and-drop support
   - Instant analysis

3. **Real-time Progress**
   - Live status updates
   - Progress percentage
   - Current analysis step

4. **Interactive Results**
   - Filter by severity (Critical, High, Medium, Low)
   - Detailed issue breakdowns
   - Code snippets and recommendations
   - Category-based organization

5. **Job Management**
   - View all analysis jobs
   - Track job status
   - Delete completed jobs

### API Endpoints

#### Analysis
- `POST /api/analyze/github` - Analyze GitHub repository
- `POST /api/analyze/upload` - Analyze uploaded files

#### Jobs
- `GET /api/jobs` - List all jobs
- `GET /api/jobs/{job_id}` - Get job status
- `DELETE /api/jobs/{job_id}` - Delete job

#### Reports
- `GET /api/report/{job_id}` - Get analysis report

---

## 🔧 API Usage Examples

### Analyze GitHub Repository

```bash
curl -X POST "http://localhost:8000/api/analyze/github" \
  -H "Content-Type: application/json" \
  -d '{
    "repo_url": "https://github.com/username/repo",
    "groq_api_key": "optional_key_here"
  }'
```

### Check Job Status

```bash
curl "http://localhost:8000/api/jobs/{job_id}"
```

### Get Results

```bash
curl "http://localhost:8000/api/report/{job_id}"
```

---

## 🛠️ Development

### Frontend Development

```bash
cd frontend
npm run dev        # Start dev server
npm run build      # Build for production
npm run preview    # Preview production build
```

### Backend Development

```bash
# Run with auto-reload
uvicorn app:app --reload --port 8000

# Or use Python directly
python app.py
```

---

## 🏗️ Architecture

```
┌─────────────┐      HTTP/REST      ┌──────────────┐
│   React     │ ◄─────────────────► │   FastAPI    │
│  Frontend   │    JSON/FormData    │   Backend    │
└─────────────┘                     └──────────────┘
                                           │
                                           ▼
                                    ┌──────────────┐
                                    │   Agents     │
                                    ├──────────────┤
                                    │ • Security   │
                                    │ • Quality    │
                                    │ • Performance│
                                    │ • Coverage   │
                                    └──────────────┘
                                           │
                                           ▼
                                    ┌──────────────┐
                                    │  Analyzers   │
                                    ├──────────────┤
                                    │ • Bandit     │
                                    │ • Semgrep    │
                                    │ • Pylint     │
                                    │ • Radon      │
                                    └──────────────┘
```

---

## 🎨 Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Uvicorn** - ASGI server with WebSocket support
- **Pydantic** - Data validation
- **Background Tasks** - Async job processing

### Frontend
- **React 18** - UI library
- **Vite** - Build tool and dev server
- **Axios** - HTTP client
- **React Router** - Client-side routing
- **Lucide React** - Icon library

### Analysis Tools
- **Bandit** - Security vulnerability detection
- **Semgrep** - Pattern-based security analysis
- **Pylint** - Code quality checker
- **Radon** - Complexity metrics
- **Coverage.py** - Test coverage analysis

### AI
- **Groq API** - Fast LLM inference (FREE tier available)
- **LLaMA 3.1** - Advanced code understanding

---

## 📊 Production Deployment

### Build Frontend

```bash
cd frontend
npm run build
```

The built files will be in `frontend/dist` and will be automatically served by FastAPI.

### Run Production Server

```bash
# Using Gunicorn
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Or uvicorn directly
uvicorn app:app --host 0.0.0.0 --port 8000
```

### Environment Variables

```bash
# Required
GROQ_API_KEY=your_groq_api_key

# Optional
PORT=8000
HOST=0.0.0.0
```

---

## 🔒 Security Notes

1. **API Keys**: Never commit `.env` files
2. **CORS**: Configure `allow_origins` in `app.py` for production
3. **Rate Limiting**: Consider adding rate limiting for production
4. **Authentication**: Add auth middleware for multi-user deployments

---

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check if port 8000 is available
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Linux/Mac

# Kill process if needed
taskkill /PID <pid> /F        # Windows
kill -9 <pid>                 # Linux/Mac
```

### Frontend won't start
```bash
# Clear node_modules and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### API connection issues
- Ensure backend is running on port 8000
- Check CORS settings in `app.py`
- Verify proxy settings in `vite.config.js`

---

## 📝 License

MIT License - See LICENSE file for details

---

## 👥 Team

**Agent³ Team** - Graduate Capstone Project

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

---

**Happy Analyzing! 🔍**
