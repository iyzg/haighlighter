# Haighlighter

AI-powered text editor that provides real-time writing feedback using OpenAI's GPT models. Haighlighter analyzes your text and highlights areas that need improvement, offering suggestions for grammar, style, content, structure, and clarity.

## Features

- **AI-Powered Feedback**: Uses OpenAI GPT models to analyze text
- **Visual Highlights**: Yellow highlights show areas needing improvement
- **Interactive Editor**: Rich text editing with Quill.js
- **Click-to-Dismiss**: Remove highlights by clicking on them
- **Keyboard Shortcuts**: Press `Ctrl+Enter` to analyze text
- **Clean Architecture**: Single-file backend, modular frontend
- **Production-Ready**: Environment configuration, logging, error handling

## Architecture

```
haighlighter/
├── backend/          # FastAPI backend (Python)
│   ├── main.py      # Single-file API server
│   ├── .env         # Environment variables (create from .env.example)
│   └── .env.example # Environment template
│
└── frontend/        # React frontend (JavaScript)
    ├── src/
    │   ├── App.jsx     # Main app component
    │   ├── Editor.jsx  # Quill editor wrapper
    │   └── config.js   # Configuration
    ├── .env         # Environment variables (create from .env.example)
    └── .env.example # Environment template
```

## How It Works

1. **Word Numbering**: Text is numbered word-by-word (e.g., `[1]Hello [2]world`)
2. **AI Analysis**: Numbered text is sent to OpenAI for analysis
3. **Structured Feedback**: AI returns feedback with word ranges and categories
4. **Position Mapping**: Word ranges are converted to character positions
5. **Visual Highlighting**: Character positions are highlighted in the editor

## Quick Start

### Prerequisites

- Python 3.8+ with pip
- Node.js 18+ with npm
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### 1. Backend Setup

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run the server
python main.py
# Or with uvicorn:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env if needed (default points to localhost:8000)

# Run development server
npm run dev
```

The frontend will be available at `http://localhost:5173` (or the port Vite assigns)

### 3. Usage

1. Open the frontend in your browser
2. Type or paste your text into the editor
3. Press `Ctrl+Enter` to submit for analysis
4. Yellow highlights will appear on areas needing improvement
5. Click on any highlight to dismiss it

## Configuration

### Backend Environment Variables

Edit `backend/.env`:

```bash
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional (with defaults)
OPENAI_MODEL=gpt-4o-mini
OPENAI_MAX_TOKENS=1500
OPENAI_TEMPERATURE=0.7
CORS_ORIGINS=*  # In production: https://yourdomain.com
MAX_FEEDBACK_PERCENTAGE=10
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False
```

### Frontend Environment Variables

Edit `frontend/.env`:

```bash
# Backend API URL
VITE_API_URL=http://localhost:8000
```

## Development

### Backend

The backend is intentionally kept as a single file (`main.py`) for simplicity. It includes:

- **Configuration Section**: Environment variables and logging
- **Data Models**: Pydantic models for validation
- **Utility Functions**: Text processing and position conversion
- **AI Service**: OpenAI integration
- **API Endpoints**: FastAPI routes

To modify the AI behavior, edit the prompt in the `get_ai_feedback()` function.

### Frontend

Key files:
- `src/App.jsx`: Main component with API integration and state management
- `src/Editor.jsx`: Quill editor wrapper with highlight functionality
- `src/config.js`: Centralized configuration

To modify the editor behavior, edit the Quill configuration in `Editor.jsx`.

## Testing

### Backend Testing

```bash
cd backend

# Using the REST client file
# Open requests/testing.rest in VS Code with REST Client extension

# Or with curl
curl -X POST http://localhost:8000/submit-draft \
  -H "Content-Type: application/json" \
  -d '{"text":"This is a test. It have grammar errors."}'
```

### Frontend Testing

1. Run both backend and frontend
2. Type text and press `Ctrl+Enter`
3. Check browser console for logs
4. Verify highlights appear

## Production Deployment

### Backend

1. Set environment variables properly (especially `CORS_ORIGINS`)
2. Use a production ASGI server (uvicorn with workers)
3. Set `DEBUG=False`
4. Use a reverse proxy (nginx) for HTTPS
5. Implement rate limiting
6. Monitor logs

```bash
# Example production command
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend

```bash
# Build for production
npm run build

# Deploy the dist/ folder to your static hosting
# (Netlify, Vercel, AWS S3, etc.)
```

Update `VITE_API_URL` in `.env` to point to your production backend.

## API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI).

### Main Endpoint

**POST `/submit-draft`**

Request:
```json
{
  "text": "Your text to analyze"
}
```

Response:
```json
[
  [0, 5],     // (start_index, length) tuples
  [10, 8]     // for highlighting
]
```

## Troubleshooting

### Backend Issues

**"OPENAI_API_KEY environment variable is required"**
- Make sure you've created `.env` from `.env.example`
- Add your OpenAI API key to the `.env` file

**CORS errors**
- Check that `CORS_ORIGINS` includes your frontend URL
- In development, `*` allows all origins

### Frontend Issues

**"Failed to get feedback"**
- Check that the backend is running on the correct port
- Verify `VITE_API_URL` in `.env` matches your backend URL
- Check browser console for detailed error messages

**No highlights appearing**
- Open browser console to see API response
- Verify the API is returning an array of tuples
- Check for JavaScript errors

## License

MIT License - feel free to use for personal or commercial projects.

## Contributing

This is an experimental project. Feel free to fork and modify for your needs.

## Credits

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Frontend powered by [React](https://react.dev/) and [Vite](https://vitejs.dev/)
- Editor powered by [Quill](https://quilljs.com/)
- AI analysis by [OpenAI](https://openai.com/)
