"""
Haighlighter API - AI-powered text editor feedback service.

This application analyzes text using OpenAI's GPT models and returns
character positions for highlighting areas that need improvement.

How it works:
1. Numbers each word in the submitted text (e.g., [1]Hello [2]world)
2. Sends numbered text to OpenAI for analysis
3. Receives structured feedback with word ranges
4. Converts word ranges to character positions
5. Returns positions for frontend highlighting

Environment variables (see .env.example):
- OPENAI_API_KEY: Required OpenAI API key
- OPENAI_MODEL: AI model to use (default: gpt-4o-mini)
- CORS_ORIGINS: Allowed CORS origins (default: *)
- MAX_FEEDBACK_PERCENTAGE: Max % of text to highlight (default: 10)
"""

import json
import logging
import os
import re
from typing import Any, Dict, List, Tuple

import openai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ============================================================================
# CONFIGURATION
# ============================================================================

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Environment variables with defaults
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_MAX_TOKENS = int(os.getenv("OPENAI_MAX_TOKENS", "1500"))
OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
MAX_FEEDBACK_PERCENTAGE = int(os.getenv("MAX_FEEDBACK_PERCENTAGE", "10"))
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# Validate required configuration
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is required. See .env.example")

# Configure OpenAI
openai.api_key = OPENAI_API_KEY

# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title="Haighlighter API",
    version="1.0.0",
    description="AI-powered text feedback API for highlighting improvements",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Log application startup."""
    logger.info("🚀 Starting Haighlighter API v1.0.0")
    logger.info(f"   Using OpenAI model: {OPENAI_MODEL}")
    logger.info(f"   CORS origins: {CORS_ORIGINS}")


# ============================================================================
# DATA MODELS
# ============================================================================


class DraftRequest(BaseModel):
    """Request model for text submission."""

    text: str = Field(..., min_length=1, description="Text to analyze")


class WordRange(BaseModel):
    """Word range in the text (1-indexed)."""

    start: int = Field(..., ge=1)
    end: int = Field(..., ge=1)


class FeedbackItem(BaseModel):
    """Single piece of feedback with category and word range."""

    category: str
    word_range: WordRange
    comments: str


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================


def number_words(text: str) -> Tuple[str, int]:
    """
    Number each word in the text: "Hello world" -> "[1]Hello [2]world"

    Returns:
        (numbered_text, word_count)
    """
    words = re.findall(r"\S+|\s+", text)
    numbered_words = []
    word_count = 0

    for item in words:
        if re.match(r"\S+", item):  # Word (not whitespace)
            word_count += 1
            numbered_words.append(f"[{word_count}]{item}")
        else:
            numbered_words.append(item)  # Preserve whitespace

    return "".join(numbered_words), word_count


def convert_word_ranges_to_char_positions(
    text: str, feedback_items: List[FeedbackItem]
) -> List[Tuple[int, int]]:
    """
    Convert word ranges to character positions for highlighting.

    Args:
        text: Original text (unnumbered)
        feedback_items: List of feedback with word ranges

    Returns:
        List of (start_index, length) tuples
    """
    words = re.findall(r"\S+|\s+", text)

    # Map word number -> (char_position, length)
    word_to_char: Dict[int, Tuple[int, int]] = {}
    char_pos = 0
    word_num = 0

    for item in words:
        if re.match(r"\S+", item):
            word_num += 1
            word_to_char[word_num] = (char_pos, len(item))
            char_pos += len(item)
        else:
            char_pos += len(item)

    # Convert word ranges to character positions
    char_positions: List[Tuple[int, int]] = []

    for feedback in feedback_items:
        start_word = feedback.word_range.start
        end_word = feedback.word_range.end

        if start_word in word_to_char and end_word in word_to_char:
            start_char, start_length = word_to_char[start_word]

            if end_word == start_word:
                # Single word
                char_positions.append((start_char, start_length))
            else:
                # Multiple words
                end_char, end_length = word_to_char[end_word]
                total_length = (end_char + end_length) - start_char
                char_positions.append((start_char, total_length))

    return char_positions


# ============================================================================
# AI SERVICE
# ============================================================================


async def get_ai_feedback(numbered_text: str, word_count: int) -> List[Dict[str, Any]]:
    """
    Get AI feedback on numbered text.

    Returns:
        List of feedback dicts with category, word_range, and comments.
        Returns fallback feedback if AI service fails.
    """
    prompt = f"""
Please analyze the following text and provide feedback in JSON format. The text has numbered words like [1]word [2]another [3]word.

Text to analyze:
{numbered_text}

Provide feedback as a JSON array where each item has:
- "category": one of "Grammar", "Style", "Content", "Structure", "Clarity"
- "word_range": object with "start" and "end" numbers (word numbers in brackets)
- "comments": detailed feedback

Guidelines:
- Make feedback targeted (highlight sentences/words, not entire paragraphs)
- Each feedback should be non-overlapping
- Highlights should not exceed {MAX_FEEDBACK_PERCENTAGE}% of total text
- Focus on specific, actionable improvements

Example format:
[
  {{
    "category": "Grammar",
    "word_range": {{"start": 5, "end": 7}},
    "comments": "Consider revising this phrase for better clarity."
  }}
]

Return only the JSON array, no additional text.
"""

    try:
        logger.info(f"Requesting AI feedback ({word_count} words)")
        response = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful writing assistant. Always respond with valid JSON.",
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=OPENAI_MAX_TOKENS,
            temperature=OPENAI_TEMPERATURE,
        )

        feedback_text = response.choices[0].message.content.strip()

        # Parse JSON response
        try:
            return json.loads(feedback_text)
        except json.JSONDecodeError:
            # Try to extract JSON array from response
            json_match = re.search(r"\[.*\]", feedback_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            raise ValueError("Could not parse JSON from AI response")

    except Exception as e:
        logger.error(f"AI service error: {e}", exc_info=DEBUG)
        # Graceful degradation: return minimal feedback
        return [
            {
                "category": "Content",
                "word_range": {"start": 1, "end": min(5, word_count)},
                "comments": "Consider expanding on your main points.",
            }
        ]


# ============================================================================
# API ENDPOINTS
# ============================================================================


@app.post(
    "/submit-draft",
    response_model=List[Tuple[int, int]],
    summary="Submit text for AI feedback",
)
async def submit_draft(request: DraftRequest) -> List[Tuple[int, int]]:
    """
    Analyze text and return character positions for highlighting.

    Process:
    1. Number words in text
    2. Get AI feedback with word ranges
    3. Validate feedback
    4. Convert to character positions

    Returns:
        List of (start_index, length) tuples for highlighting
    """
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    try:
        # Number words
        numbered_text, word_count = number_words(request.text)

        # Get AI feedback
        feedback_data = await get_ai_feedback(numbered_text, word_count)
        logger.info(f"Received {len(feedback_data)} feedback items")

        # Validate and structure feedback
        feedback_items: List[FeedbackItem] = []
        for item in feedback_data:
            try:
                feedback_item = FeedbackItem(
                    category=item.get("category", "General"),
                    word_range=WordRange(
                        start=item.get("word_range", {}).get("start", 1),
                        end=item.get("word_range", {}).get("end", 1),
                    ),
                    comments=item.get("comments", "No comment provided"),
                )

                # Validate word range is within bounds
                if (
                    1 <= feedback_item.word_range.start <= word_count
                    and 1 <= feedback_item.word_range.end <= word_count
                    and feedback_item.word_range.start <= feedback_item.word_range.end
                ):
                    feedback_items.append(feedback_item)
                else:
                    logger.warning(f"Skipping invalid word range: {feedback_item.word_range}")

            except Exception as e:
                logger.error(f"Error processing feedback item: {e}")
                continue

        # Convert to character positions
        char_positions = convert_word_ranges_to_char_positions(request.text, feedback_items)
        logger.info(f"Returning {len(char_positions)} highlights")

        return char_positions

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing draft: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Error processing draft")


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "message": "Haighlighter API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Haighlighter API"}


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    logger.info(f"Starting server on {API_HOST}:{API_PORT}")
    uvicorn.run("main:app", host=API_HOST, port=API_PORT, reload=DEBUG)
