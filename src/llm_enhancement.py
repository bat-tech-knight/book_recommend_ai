"""
LLM enhancement service for recommendations.
Uses LLMs to understand preferences and generate explanations.
"""
import os
from typing import List, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage
import json

from src.models import Book, Recommendation


class LLMEnhancementService:
    """Service for enhancing recommendations with LLM-generated explanations."""
    
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gpt-3.5-turbo"):
        """
        Initialize LLM enhancement service.
        
        Args:
            api_key: OpenAI API key (if None, will try to get from environment)
            model_name: Name of the LLM model to use
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            # For demo purposes, we'll allow running without API key
            # but explanations will be generic
            self.llm = None
            print("Warning: No OpenAI API key found. LLM explanations will be generic.")
        else:
            self.llm = ChatOpenAI(
                model_name=model_name,
                temperature=0.7,
                openai_api_key=self.api_key
            )
        self.model_name = model_name
    
    def extract_preferences(self, student_history: List[Book]) -> Dict:
        """
        Extract student preferences from their reading history using LLM.
        
        Args:
            student_history: List of books the student has read
            
        Returns:
            Dictionary with inferred preferences
        """
        if not self.llm or not student_history:
            # Fallback: simple preference extraction
            genres = {}
            for book in student_history:
                if book.genre:
                    genres[book.genre] = genres.get(book.genre, 0) + 1
            
            return {
                "preferred_genres": list(genres.keys())[:3] if genres else [],
                "reading_level": student_history[0].reading_level if student_history else None,
                "method": "simple_fallback"
            }
        
        # Prepare book list for LLM
        book_summaries = []
        for book in student_history[:10]:  # Limit to recent 10 books
            summary = f"- {book.title} by {book.author}"
            if book.genre:
                summary += f" ({book.genre})"
            book_summaries.append(summary)
        
        prompt = f"""Analyze the following reading history and extract the student's preferences.

Books read:
{chr(10).join(book_summaries)}

Extract preferences in JSON format with these fields:
- preferred_genres: list of genres they seem to enjoy
- themes: list of themes or topics they're interested in
- reading_level: their approximate reading level
- reading_style: brief description of their reading preferences

Return only valid JSON, no additional text."""

        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            preferences = json.loads(response.content)
            preferences["method"] = "llm_extraction"
            return preferences
        except Exception as e:
            print(f"Error extracting preferences with LLM: {e}")
            # Fallback to simple extraction
            return self._simple_preference_extraction(student_history)
    
    def _simple_preference_extraction(self, student_history: List[Book]) -> Dict:
        """Simple preference extraction without LLM."""
        genres = {}
        for book in student_history:
            if book.genre:
                genres[book.genre] = genres.get(book.genre, 0) + 1
        
        return {
            "preferred_genres": [g for g, _ in sorted(genres.items(), key=lambda x: x[1], reverse=True)[:3]],
            "reading_level": student_history[0].reading_level if student_history else None,
            "method": "simple_fallback"
        }
    
    def generate_explanation(self, book: Book, student_history: List[Book], 
                           preferences: Dict, recommendation_type: str) -> str:
        """
        Generate a personalized explanation for why a book is recommended.
        
        Args:
            book: The recommended book
            student_history: Student's reading history
            preferences: Extracted preferences
            recommendation_type: Type of recommendation (collaborative, content-based, etc.)
            
        Returns:
            Personalized explanation string
        """
        if not self.llm:
            # Generate generic explanation
            return self._generate_generic_explanation(book, preferences, recommendation_type)
        
        # Prepare context
        recent_books = [f"{b.title} by {b.author}" for b in student_history[:5]]
        book_info = f"{book.title} by {book.author}"
        if book.genre:
            book_info += f" ({book.genre})"
        if book.description:
            book_info += f"\nDescription: {book.description[:200]}"
        
        prompt = f"""Generate a personalized, engaging explanation for why a student would enjoy a book.

Student's recent reading:
{chr(10).join(recent_books) if recent_books else "New student - no reading history"}

Student's preferences:
- Genres: {', '.join(preferences.get('preferred_genres', []))}
- Themes: {', '.join(preferences.get('themes', []))}

Recommended book:
{book_info}

Write 2-3 sentences explaining why this student would enjoy this book. Be specific and engaging. 
Focus on connections to their reading history and preferences. Write in a friendly, encouraging tone."""

        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            return response.content.strip()
        except Exception as e:
            print(f"Error generating explanation with LLM: {e}")
            return self._generate_generic_explanation(book, preferences, recommendation_type)
    
    def _generate_generic_explanation(self, book: Book, preferences: Dict, 
                                     recommendation_type: str) -> str:
        """Generate a generic explanation without LLM."""
        parts = []
        
        if preferences.get('preferred_genres') and book.genre:
            if book.genre in preferences['preferred_genres']:
                parts.append(f"You've enjoyed {book.genre} books before, and this is a great example of the genre.")
        
        if book.description:
            # Use first sentence of description
            desc_snippet = book.description.split('.')[0][:100]
            if desc_snippet:
                parts.append(f"This book features {desc_snippet.lower()}.")
        
        if recommendation_type == "collaborative":
            parts.append("Other students with similar reading tastes have enjoyed this book.")
        elif recommendation_type == "content-based":
            parts.append("This book is similar in style and content to books you've read before.")
        
        if not parts:
            return f"You might enjoy '{book.title}' by {book.author}. It's a {book.genre or 'great'} book that could be a good fit for your reading interests."
        
        return " ".join(parts)
    
    def enhance_recommendations(self, recommendations: List[Recommendation],
                               student_history: List[Book],
                               preferences: Dict) -> List[Recommendation]:
        """
        Enhance a list of recommendations with LLM-generated explanations.
        
        Args:
            recommendations: List of recommendations to enhance
            student_history: Student's reading history
            preferences: Extracted preferences
            
        Returns:
            List of enhanced recommendations
        """
        enhanced = []
        for rec in recommendations:
            explanation = self.generate_explanation(
                rec.book,
                student_history,
                preferences,
                rec.recommendation_type
            )
            
            enhanced_rec = Recommendation(
                book=rec.book,
                score=rec.score,
                explanation=explanation,
                recommendation_type="llm-enhanced"
            )
            enhanced.append(enhanced_rec)
        
        return enhanced

