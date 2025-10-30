# Haighlighter Backend

FastAPI-based backend that provides AI-powered text analysis using OpenAI GPT models.

## Overview

This backend receives text submissions, analyzes them using OpenAI's API, and returns character positions for highlighting areas that need improvement.

## Architecture

The backend is intentionally kept as a **single file** (`main.py`) for simplicity and ease of understanding. It's organized into clear sections:

1. **Configuration**: Environment variables, logging setup
2. **Data Models**: Pydantic models for validation
3. **Utility Functions**: Text processing (word numbering, position conversion)
4. **AI Service**: OpenAI API integration
5. **API Endpoints**: FastAPI routes

## Setup

### 1. Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
```

Required environment variables:
- `OPENAI_API_KEY`: Your OpenAI API key

Optional environment variables (with defaults):
- `OPENAI_MODEL=gpt-4o-mini`: AI model to use
- `OPENAI_MAX_TOKENS=1500`: Maximum tokens for AI response
- `OPENAI_TEMPERATURE=0.7`: Temperature for AI responses
- `CORS_ORIGINS=*`: Allowed CORS origins (comma-separated)
- `MAX_FEEDBACK_PERCENTAGE=10`: Max % of text to highlight
- `API_HOST=0.0.0.0`: Server host
- `API_PORT=8000`: Server port
- `DEBUG=False`: Debug mode

### 3. Run the Server

```bash
# Direct execution
python main.py

# Or with uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## API Endpoints

### POST `/submit-draft`

Analyzes text and returns character positions for highlighting.

**Request:**
```json
{
  "text": "Your text to analyze here."
}
```

**Response:**
```json
[
  [0, 5],     // (start_index, length)
  [10, 8],    // Character positions to highlight
  [20, 12]
]
```

### GET `/`

Root endpoint with API information.

### GET `/health`

Health check endpoint for monitoring.

## How It Works

1. **Word Numbering**: Text is converted to `[1]Hello [2]world`
2. **AI Analysis**: Numbered text sent to OpenAI
3. **Position Conversion**: Word ranges → character positions
4. **Response**: Character positions returned for highlighting

## Testing

### Using curl

```bash
curl -X POST http://localhost:8000/submit-draft \
  -H "Content-Type: application/json" \
  -d '{"text":"This is a test. It have grammar errors."}'
```

### Using the REST Client

Open `requests/testing.rest` in VS Code with the REST Client extension.

## Production Deployment

1. Set `CORS_ORIGINS` to your frontend domain
2. Set `DEBUG=False`
3. Use multiple workers: `uvicorn main:app --workers 4`
4. Configure HTTPS with reverse proxy (nginx)
5. Monitor with `/health` endpoint

## Troubleshooting

**"OPENAI_API_KEY required"**
- Create `.env` from `.env.example` and add your API key

**CORS errors**
- Add frontend URL to `CORS_ORIGINS`

## License

MIT License
