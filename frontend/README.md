# Haighlighter Frontend

React-based frontend for the Haighlighter text editor with AI-powered feedback.

## Overview

A clean, interactive text editor that integrates with the Haighlighter backend to provide real-time AI-powered writing feedback. Built with React, Vite, and Quill.js.

## Features

- **Rich Text Editing**: Powered by Quill.js
- **AI Feedback Integration**: Submit text with Ctrl+Enter
- **Visual Highlights**: Yellow highlights show areas needing improvement
- **Interactive**: Click highlights to dismiss them
- **Error Handling**: Clear error messages and loading states

## Setup

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env if needed (default is fine for local development)
```

Environment variables:
- `VITE_API_URL`: Backend API URL (default: `http://localhost:8000`)

### 3. Run Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:5173`.

## Usage

1. Type or paste your text into the editor
2. Press `Ctrl+Enter` to submit for AI analysis
3. Wait for the "Analyzing your text..." message
4. Yellow highlights will appear on areas needing improvement
5. Click any highlight to remove it

## Project Structure

```
frontend/
├── src/
│   ├── App.jsx          # Main app component
│   ├── Editor.jsx       # Quill editor wrapper
│   ├── config.js        # Configuration
│   ├── App.css          # App styles
│   └── index.css        # Global styles
├── .env.example         # Environment template
└── package.json         # Dependencies
```

## Development

```bash
# Start dev server
npm run dev

# Build for production
npm run build

# Preview build
npm run preview

# Lint code
npm run lint
```

## Building for Production

```bash
# Build
npm run build

# Deploy dist/ folder to static hosting
```

Update `.env` for production:
```bash
VITE_API_URL=https://api.yourdomain.com
```

## Customization

### Change Highlight Color

Edit `index.css`:
```css
.ql-highlight {
    background-color: #your-color-here;
}
```

### Modify Editor

Edit `Editor.jsx` to add toolbar or change configuration.

## Troubleshooting

**"Failed to get feedback"**
- Check backend is running: `curl http://localhost:8000/health`
- Verify `VITE_API_URL` in `.env`
- Check browser console for errors

**Highlights not appearing**
- Check console for API response
- Verify response is array of tuples

## License

MIT License
