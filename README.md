# WikiQuiz AI

A web app that scrapes Wikipedia articles and uses AI to generate quizzes automatically.

## What it does

Paste any Wikipedia URL, and the app will:
- Scrape the article content
- Use Google's Gemini AI to create a quiz (5-8 questions)
- Save everything to a database
- Let you view past quizzes anytime

## Tech Stack

**Backend:**
- FastAPI (Python web framework)
- PostgreSQL (database)
- SQLAlchemy (ORM)
- LangChain + Google Gemini (AI)
- BeautifulSoup (web scraping)

**Frontend:**
- HTML + CSS
- JavaScript

## Setup

### 1. Install PostgreSQL

Make sure you have PostgreSQL installed and running on your system.

### 2. Create the database

```bash
createdb wiki_quiz
```

If you're using a different database name or credentials, update the `DATABASE_URL` in `db.py`.

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Get a Gemini API key

1. Go to https://ai.google.dev/
2. Create a free API key
3. Create a `.env` file in the project root:

```
GOOGLE_API_KEY=your_api_key_here
```

### 5. Update database credentials (if needed)

Open `db.py` and change this line if your PostgreSQL setup is different:

```python
DATABASE_URL = "postgresql://postgres:bapu1438@localhost:5432/wiki_quiz"
```

Replace `postgres`, `bapu1438`, and `wiki_quiz` with your username, password, and database name.

## Running the app

### Start the backend

```bash
uvicorn main:app --reload
```

The API will run at `http://127.0.0.1:8000`

### Open the frontend

Just open `index.html` in your browser. That's it.

## How to use

### Tab 1: Generate Quiz

1. Paste a Wikipedia URL (example: `https://en.wikipedia.org/wiki/Python_(programming_language)`)
2. Click "Generate"
3. Wait a few seconds while the AI processes the article
4. View the quiz with questions, options, answers, and explanations

### Tab 2: History

- See all previously generated quizzes
- Click "View Details" to see the full quiz again

## API Endpoints

### `POST /generate-quiz`

Generate a new quiz from a Wikipedia URL.

**Request:**
```json
{
  "url": "https://en.wikipedia.org/wiki/Alan_Turing"
}
```

**Response:**
```json
{
  "id": 1,
  "url": "https://en.wikipedia.org/wiki/Alan_Turing",
  "title": "Alan Turing",
  "summary": "Brief overview...",
  "key_entities": {
    "people": ["Alan Turing"],
    "organizations": ["Bletchley Park"],
    "locations": ["United Kingdom"]
  },
  "quiz_data": [
    {
      "question": "What did Alan Turing work on during WWII?",
      "options": ["...", "...", "...", "..."],
      "answer": "Breaking the Enigma code",
      "difficulty": "medium",
      "explanation": "He worked at Bletchley Park..."
    }
  ],
  "related_topics": ["Cryptography", "Computer Science"]
}
```

### `GET /quizzes`

Get all quizzes from the database.

### `GET /quizzes/{id}`

Get a specific quiz by ID.

## Project Structure

```
.
├── main.py              # FastAPI app and endpoints
├── db.py                # Database connection setup
├── models.py            # SQLAlchemy models
├── scraper.py           # Wikipedia scraping logic
├── llm.py               # AI quiz generation
├── index.html           # Frontend UI
├── requirements.txt     # Python dependencies
├── prompt_templates.md  # LLM prompt documentation
└── .env                 # API keys (create this yourself)
```

## Testing

I've tested it with these Wikipedia articles:
- Alan Turing
- Python (programming language)
- World War II
- Quantum Computing
- Tokyo

Check the `sample_data/` folder for example outputs.

## Known Issues

- Sometimes the AI returns questions that are too similar
- Scraping very long articles might take 5-10 seconds
- If you use the same URL twice, it returns the cached version (this is intentional)

## Future Improvements

Things I'd add if I had more time:
- A "Take Quiz" mode where answers are hidden
- Better error messages on the frontend
- Support for non-English Wikipedia
- Export quiz as PDF

## Troubleshooting

**"Backend Error" when generating quiz:**
- Check if the backend is running (`uvicorn main:app --reload`)
- Make sure your Gemini API key is valid
- Try a different Wikipedia URL

**Database connection errors:**
- Verify PostgreSQL is running
- Check your credentials in `db.py`
- Make sure the database exists

**Questions aren't showing up:**
- Open browser console (F12) and check for JavaScript errors
- Verify the API is returning data at `http://127.0.0.1:8000/quizzes`
