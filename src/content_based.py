"""
Content-based recommendation module.
Uses book embeddings to find similar books based on content.
"""
import numpy as np
from typing import List, Dict, Tuple
from sklearn.metrics.pairwise import cosine_similarity

from src.models import Book


class ContentBasedFiltering:
    """Content-based recommendation engine using book embeddings."""
    
    def __init__(self, books: Dict[str, Book], book_embeddings: Dict[str, np.ndarray]):
        """
        Initialize content-based filtering engine.
        
        Args:
            books: Dictionary mapping book_id to Book objects
            book_embeddings: Dictionary mapping book_id to embedding vector
        """
        self.books = books
        self.book_embeddings = book_embeddings
        self._build_embedding_matrix()
    
    def _build_embedding_matrix(self):
        """Build matrix of all book embeddings for efficient similarity computation."""
        if not self.book_embeddings:
            self.embedding_matrix = None
            self.book_ids = []
            return
        
        self.book_ids = list(self.book_embeddings.keys())
        self.embedding_matrix = np.array([
            self.book_embeddings[book_id] for book_id in self.book_ids
        ])
    
    def recommend(self, books_read: List[str], 
                  num_recommendations: int = 10,
                  exclude_books: List[str] = None) -> List[Tuple[str, float]]:
        """
        Generate recommendations based on content similarity.
        
        Args:
            books_read: List of book IDs the student has read
            num_recommendations: Number of recommendations to return
            exclude_books: Books to exclude from recommendations
            
        Returns:
            List of (book_id, score) tuples, sorted by score descending
        """
        if exclude_books is None:
            exclude_books = []
        
        if not books_read or self.embedding_matrix is None or len(self.embedding_matrix) == 0:
            return []
        
        # Get embeddings for books the student has read
        read_embeddings = []
        valid_read_books = []
        for book_id in books_read:
            if book_id in self.book_embeddings:
                read_embeddings.append(self.book_embeddings[book_id])
                valid_read_books.append(book_id)
        
        if not read_embeddings:
            return []
        
        # Compute average embedding of read books (user profile)
        user_profile = np.mean(read_embeddings, axis=0)
        user_profile = user_profile.reshape(1, -1)
        
        # Compute similarity with all books
        similarities = cosine_similarity(user_profile, self.embedding_matrix)[0]
        
        # Create list of (book_id, score) tuples
        recommendations = []
        for idx, book_id in enumerate(self.book_ids):
            if book_id not in books_read and book_id not in exclude_books:
                recommendations.append((book_id, float(similarities[idx])))
        
        # Sort by score and return top N
        recommendations.sort(key=lambda x: x[1], reverse=True)
        return recommendations[:num_recommendations]
    
    def find_similar_books(self, book_id: str, num_similar: int = 5) -> List[Tuple[str, float]]:
        """
        Find books similar to a given book.
        
        Args:
            book_id: Book to find similar books for
            num_similar: Number of similar books to return
            
        Returns:
            List of (book_id, score) tuples
        """
        if book_id not in self.book_embeddings:
            return []
        
        book_embedding = self.book_embeddings[book_id].reshape(1, -1)
        similarities = cosine_similarity(book_embedding, self.embedding_matrix)[0]
        
        # Get indices sorted by similarity
        similar_indices = np.argsort(similarities)[::-1]
        
        recommendations = []
        for idx in similar_indices:
            similar_book_id = self.book_ids[idx]
            if similar_book_id != book_id:
                recommendations.append((similar_book_id, float(similarities[idx])))
                if len(recommendations) >= num_similar:
                    break
        
        return recommendations

