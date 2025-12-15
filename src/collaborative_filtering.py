"""
Collaborative filtering recommendation module.
Uses item-based collaborative filtering to find similar books.
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from sklearn.metrics.pairwise import cosine_similarity

from src.models import Book


class CollaborativeFiltering:
    """Item-based collaborative filtering recommendation engine."""
    
    def __init__(self, user_item_matrix: pd.DataFrame):
        """
        Initialize collaborative filtering engine.
        
        Args:
            user_item_matrix: DataFrame with students as rows, books as columns
        """
        self.user_item_matrix = user_item_matrix
        self.item_similarity_matrix = None
        self._compute_similarity()
    
    def _compute_similarity(self):
        """Compute item-item similarity matrix."""
        # Transpose to get item-item matrix
        item_matrix = self.user_item_matrix.T
        
        # Compute cosine similarity between items
        self.item_similarity_matrix = pd.DataFrame(
            cosine_similarity(item_matrix.values),
            index=item_matrix.index,
            columns=item_matrix.index
        )
    
    def recommend(self, student_id: str, books_read: List[str], 
                  num_recommendations: int = 10,
                  exclude_books: List[str] = None) -> List[Tuple[str, float]]:
        """
        Generate recommendations for a student using collaborative filtering.
        
        Args:
            student_id: Student identifier
            books_read: List of book IDs the student has read
            num_recommendations: Number of recommendations to return
            exclude_books: Books to exclude from recommendations
            
        Returns:
            List of (book_id, score) tuples, sorted by score descending
        """
        if exclude_books is None:
            exclude_books = []
        
        if not books_read:
            # No history - return popular books
            return self._get_popular_books(num_recommendations, exclude_books)
        
        # Get similarity scores for all books based on books read
        recommendation_scores = {}
        
        for book_id in books_read:
            if book_id not in self.item_similarity_matrix.index:
                continue
            
            # Get similar books
            similar_books = self.item_similarity_matrix[book_id].sort_values(ascending=False)
            
            for similar_book_id, similarity_score in similar_books.items():
                if similar_book_id in books_read or similar_book_id in exclude_books:
                    continue
                
                # Aggregate scores (sum similarities from all read books)
                if similar_book_id not in recommendation_scores:
                    recommendation_scores[similar_book_id] = 0.0
                recommendation_scores[similar_book_id] += similarity_score
        
        # Sort by score and return top N
        sorted_recommendations = sorted(
            recommendation_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:num_recommendations]
        
        return sorted_recommendations
    
    def _get_popular_books(self, num_recommendations: int, 
                          exclude_books: List[str]) -> List[Tuple[str, float]]:
        """Get most popular books (by number of borrowings)."""
        book_counts = self.user_item_matrix.sum(axis=0).sort_values(ascending=False)
        
        recommendations = []
        for book_id, count in book_counts.items():
            if book_id not in exclude_books:
                recommendations.append((book_id, float(count)))
                if len(recommendations) >= num_recommendations:
                    break
        
        return recommendations

