from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from db import engine, get_db, init_db
from models import Quiz
from scraper import scrape_wikipedia
from llm import generate_quiz_llm


init_db()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuizRequest(BaseModel):
    url: str



@app.post("/generate-quiz")
async def create_quiz(request: QuizRequest, db: Session = Depends(get_db)):
    """
    1. Checks if quiz exists (Cache)
    2. Scrapes Wikipedia
    3. Generates Quiz via LLM
    4. Stores and Returns data
    """
    # 1. Check for existing quiz (Bonus: Caching)
    existing_quiz = db.query(Quiz).filter(Quiz.url == request.url).first()
    if existing_quiz:
        return existing_quiz

    # 2. Scrape
    scraped_data = scrape_wikipedia(request.url)
    if not scraped_data:
        raise HTTPException(status_code=400, detail="Could not scrape Wikipedia article.")

    # 3. LLM Generation
    # Passing scraped_data['title'] and scraped_data['text']
    llm_output = generate_quiz_llm(scraped_data['title'], scraped_data['text'])

    # 4. Save to PostgreSQL
    new_quiz = Quiz(
        url=request.url,
        title=scraped_data['title'],
        summary=llm_output.get("summary"),
        key_entities=llm_output.get("key_entities"),
        sections=scraped_data['sections'],
        quiz_data=llm_output.get("quiz"),
        related_topics=llm_output.get("related_topics")
    )
    
    db.add(new_quiz)
    db.commit()
    db.refresh(new_quiz)
    
    return new_quiz

@app.get("/quizzes")
async def get_history(db: Session = Depends(get_db)):
    """Returns a list of all past quizzes for Tab 2."""
    return db.query(Quiz).order_by(Quiz.created_at.desc()).all()

@app.get("/quizzes/{quiz_id}")
async def get_quiz_details(quiz_id: int, db: Session = Depends(get_db)):
    """Returns full details for a specific quiz (for the Modal)."""
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz