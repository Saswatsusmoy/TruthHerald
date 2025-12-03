# Truth Herald Fact-Checking Backend

A robust Python-based backend system for AI-powered fact-checking using Google Generative AI and RAG (Retrieval-Augmented Generation) architecture.

## Features

- **LLM-Based Fact-Checking**: Uses Google Generative AI (Gemini) for intelligent analysis
- **RAG Architecture**: Retrieval-Augmented Generation for real-time news analysis
- **RSS Feed Integration**: Fetches latest news from 10+ major news sources
- **Vector Database**: Uses ChromaDB for efficient news article storage and retrieval
- **Comprehensive Analysis**: Provides detailed verdicts with supporting evidence
- **FastAPI Backend**: Modern, fast, and well-documented REST API

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   FastAPI       │    │   RSS Feeds     │
│   (Next.js)     │◄──►│   Backend       │◄──►│   (10+ Sources) │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   RAG System    │
                       │  (ChromaDB +    │
                       │  Embeddings)    │
                       └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   LLM Service   │
                       │ (Google Gemini) │
                       └─────────────────┘
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- Google Generative AI API key
- Git

### 2. Installation

```bash
# Clone the repository (if not already done)
cd /Users/saswatsusmoy/Development/TruthHerald

# Navigate to backend directory
cd backend

# Run the startup script
python start.py
```

The startup script will:
- Check Python version compatibility
- Create a `.env` file if it doesn't exist
- Install all required dependencies
- Start the FastAPI server

### 3. Configuration

Edit the `.env` file and add your Google API key:

```env
GOOGLE_API_KEY=your_actual_google_api_key_here
```

### 4. Getting Google API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Create a new API key
4. Copy the key and add it to your `.env` file

### 5. Running the Backend

```bash
# Option 1: Use the startup script
python start.py

# Option 2: Manual start
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:
- **API Base**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Core Endpoints

- `POST /fact-check` - Main fact-checking endpoint
- `GET /status` - Service status and health
- `GET /sources` - Available news sources
- `POST /refresh-news` - Manually refresh news cache
- `GET /metrics` - Service performance metrics

### Example Usage

```bash
# Fact-check a claim
curl -X POST "http://localhost:8000/fact-check" \
     -H "Content-Type: application/json" \
     -d '{"claim": "The unemployment rate dropped to 3.5% last month"}'

# Check service status
curl "http://localhost:8000/status"

# Get available news sources
curl "http://localhost:8000/sources"
```

## News Sources

The system monitors the following RSS feeds:

- BBC News
- CNN
- Reuters
- NPR
- Washington Post
- NBC News
- ABC News
- CBS News
- Fox News

## Fact-Checking Process

1. **Input Processing**: User submits a claim for fact-checking
2. **News Retrieval**: System fetches latest news from RSS feeds
3. **RAG Processing**: Relevant articles are identified using vector similarity
4. **LLM Analysis**: Google Gemini analyzes the claim against news sources
5. **Evidence Extraction**: Supporting and contradicting evidence is identified
6. **Result Generation**: Comprehensive fact-check report is created

## Response Format

```json
{
  "success": true,
  "result": {
    "id": "uuid",
    "claim": "The claim being verified",
    "verdict": "TRUE|FALSE|MISLEADING|UNVERIFIABLE",
    "confidence": "HIGH|MEDIUM|LOW",
    "truth_score": 0.85,
    "reasoning": "Detailed analysis...",
    "methodology": "Fact-checking process used...",
    "sources": [...],
    "supporting_evidence": [...],
    "contradicting_evidence": [...],
    "limitations": [...],
    "fact_checker": "Truth Herald AI Fact-Checker",
    "created_at": "2024-12-15T00:00:00Z",
    "processing_time": 3.45
  }
}
```

## Performance

- **Average Processing Time**: 3-5 seconds per fact-check
- **News Update Frequency**: Every hour
- **Concurrent Requests**: Supports multiple simultaneous fact-checks
- **Cache Efficiency**: Vector database provides fast article retrieval

## Troubleshooting

### Common Issues

1. **Google API Key Error**
   ```
   Error: GOOGLE_API_KEY not found
   ```
   Solution: Add your Google API key to the `.env` file

2. **Port Already in Use**
   ```
   Error: [Errno 48] Address already in use
   ```
   Solution: Kill the process using port 8000 or change the port in `.env`

3. **Dependencies Installation Failed**
   ```
   Error installing dependencies
   ```
   Solution: Ensure you have Python 3.8+ and pip installed

### Logs

The application logs important events to the console. Look for:
- `INFO`: Normal operations
- `WARNING`: Non-critical issues
- `ERROR`: Critical errors that need attention

## Development

### Project Structure

```
backend/
├── main.py                 # FastAPI application
├── config.py              # Configuration settings
├── models.py              # Pydantic data models
├── rss_service.py         # RSS feed fetching
├── rag_system.py          # RAG implementation
├── llm_service.py         # Google Gemini integration
├── fact_check_service.py  # Main fact-checking logic
├── requirements.txt       # Python dependencies
├── start.py              # Startup script
└── README.md             # This file
```

### Adding New Features

1. **New News Sources**: Add RSS URLs to `config.py`
2. **Enhanced Analysis**: Modify prompts in `llm_service.py`
3. **Additional Endpoints**: Add routes in `main.py`
4. **Custom Models**: Extend `models.py`

## Security Considerations

- API keys are stored in environment variables
- CORS is configured for specific origins
- Input validation prevents malicious requests
- Rate limiting can be added for production use

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Use a production WSGI server (e.g., Gunicorn)
3. Set up proper logging
4. Configure HTTPS
5. Add rate limiting
6. Set up monitoring and alerting

## License

This project is part of the Truth Herald newspaper application.
