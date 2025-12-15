"""
Data models for the book recommendation system.
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class Book(BaseModel):
    """Book model with metadata."""
    book_id: str
    title: str
    author: str
    genre: str
    description: Optional[str] = None
    reading_level: Optional[str] = None
    isbn: Optional[str] = None


class BorrowingRecord(BaseModel):
    """Record of a book borrowing."""
    student_id: str
    book_id: str
    borrow_date: datetime
    return_date: Optional[datetime] = None


class Recommendation(BaseModel):
    """A book recommendation with explanation."""
    book: Book
    score: float
    explanation: str
    recommendation_type: str  # "collaborative", "content-based", "hybrid", "llm-enhanced"


class RecommendationRequest(BaseModel):
    """Request for recommendations."""
    student_id: str
    num_recommendations: int = 10
    genre_filter: Optional[str] = None
    reading_level_filter: Optional[str] = None


class RecommendationResponse(BaseModel):
    """Response containing recommendations."""
    student_id: str
    recommendations: List[Recommendation]
    inferred_preferences: Optional[dict] = None

