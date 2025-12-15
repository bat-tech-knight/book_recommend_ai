"""
Main recommendation engine that orchestrates collaborative filtering,
content-based filtering, and LLM enhancement.
"""
from typing import List, Optional
from src.models import Book, Recommendation, RecommendationRequest
from src.collaborative_filtering import CollaborativeFiltering
from src.content_based import ContentBasedFiltering
from src.llm_enhancement import LLMEnhancementService
from src.data_processor import DataProcessor


class RecommendationEngine:
    """Main recommendation engine combining multiple approaches."""
    
    def __init__(self, data_processor: DataProcessor, 
                 llm_service: Optional[LLMEnhancementService] = None,
                 cf_weight: float = 0.4,
                 cb_weight: float = 0.3,
                 llm_weight: float = 0.3):
        """
        Initialize the recommendation engine.
        
        Args:
            data_processor: DataProcessor instance with loaded data
            llm_service: Optional LLM enhancement service
            cf_weight: Weight for collaborative filtering scores
            cb_weight: Weight for content-based scores
            llm_weight: Weight for LLM semantic matching (currently not used separately)
        """
        self.data_processor = data_processor
        self.llm_service = llm_service or LLMEnhancementService()
        
        # Initialize recommendation modules
        if data_processor.user_item_matrix is not None and len(data_processor.user_item_matrix) > 0:
            self.cf_engine = CollaborativeFiltering(data_processor.user_item_matrix)
        else:
            self.cf_engine = None
        
        if data_processor.book_embeddings and len(data_processor.book_embeddings) > 0:
            self.cb_engine = ContentBasedFiltering(
                data_processor.books,
                data_processor.book_embeddings
            )
        else:
            self.cb_engine = None
        
        self.cf_weight = cf_weight
        self.cb_weight = cb_weight
        self.llm_weight = llm_weight
    
    def recommend(self, request: RecommendationRequest) -> List[Recommendation]:
        """
        Generate recommendations for a student.
        
        Args:
            request: RecommendationRequest with student_id and filters
            
        Returns:
            List of Recommendation objects
        """
        student_id = request.student_id
        num_recs = request.num_recommendations
        
        # Get student's reading history
        book_ids_read = self.data_processor.get_student_history(student_id)
        books_read = [
            self.data_processor.get_book(bid) 
            for bid in book_ids_read 
            if self.data_processor.get_book(bid)
        ]
        
        # Get recommendations from each engine
        cf_recommendations = []
        cb_recommendations = []
        
        if self.cf_engine:
            cf_scores = self.cf_engine.recommend(
                student_id,
                book_ids_read,
                num_recs * 2  # Get more candidates for hybrid scoring
            )
            cf_recommendations = cf_scores
        
        if self.cb_engine:
            cb_scores = self.cb_engine.recommend(
                book_ids_read,
                num_recs * 2
            )
            cb_recommendations = cb_scores
        
        # Combine scores using hybrid approach
        combined_scores = self._combine_scores(
            cf_recommendations,
            cb_recommendations,
            book_ids_read
        )
        
        # Apply filters
        filtered_scores = self._apply_filters(
            combined_scores,
            request.genre_filter,
            request.reading_level_filter
        )
        
        # Get top N
        top_recommendations = filtered_scores[:num_recs]
        
        # Convert to Recommendation objects
        recommendations = []
        for book_id, score, rec_type in top_recommendations:
            book = self.data_processor.get_book(book_id)
            if book:
                recommendations.append(Recommendation(
                    book=book,
                    score=score,
                    explanation="",  # Will be filled by LLM enhancement
                    recommendation_type=rec_type
                ))
        
        # Enhance with LLM explanations
        preferences = self.llm_service.extract_preferences(books_read)
        enhanced_recommendations = self.llm_service.enhance_recommendations(
            recommendations,
            books_read,
            preferences
        )
        
        return enhanced_recommendations
    
    def _combine_scores(self, cf_scores: List[tuple], cb_scores: List[tuple],
                       exclude_books: List[str]) -> List[tuple]:
        """
        Combine scores from different recommendation engines.
        
        Args:
            cf_scores: List of (book_id, score) from collaborative filtering
            cb_scores: List of (book_id, score) from content-based
            exclude_books: Books to exclude
            
        Returns:
            List of (book_id, combined_score, recommendation_type) tuples
        """
        # Normalize scores to 0-1 range
        def normalize_scores(scores):
            if not scores:
                return {}
            max_score = max(score for _, score in scores) if scores else 1.0
            if max_score == 0:
                return {bid: 0.0 for bid, _ in scores}
            return {bid: score / max_score for bid, score in scores}
        
        cf_normalized = normalize_scores(cf_scores)
        cb_normalized = normalize_scores(cb_scores)
        
        # Combine scores
        combined = {}
        all_book_ids = set(cf_normalized.keys()) | set(cb_normalized.keys())
        
        for book_id in all_book_ids:
            if book_id in exclude_books:
                continue
            
            cf_score = cf_normalized.get(book_id, 0.0)
            cb_score = cb_normalized.get(book_id, 0.0)
            
            combined_score = (
                self.cf_weight * cf_score +
                self.cb_weight * cb_score
            )
            
            # Determine recommendation type
            if cf_score > 0 and cb_score > 0:
                rec_type = "hybrid"
            elif cf_score > 0:
                rec_type = "collaborative"
            elif cb_score > 0:
                rec_type = "content-based"
            else:
                rec_type = "popular"
            
            combined[book_id] = (combined_score, rec_type)
        
        # Sort by combined score
        sorted_recommendations = sorted(
            [(bid, score, rec_type) for bid, (score, rec_type) in combined.items()],
            key=lambda x: x[1],
            reverse=True
        )
        
        return sorted_recommendations
    
    def _apply_filters(self, recommendations: List[tuple],
                      genre_filter: Optional[str],
                      reading_level_filter: Optional[str]) -> List[tuple]:
        """Apply genre and reading level filters."""
        filtered = []
        
        for book_id, score, rec_type in recommendations:
            book = self.data_processor.get_book(book_id)
            if not book:
                continue
            
            # Apply genre filter
            if genre_filter and book.genre.lower() != genre_filter.lower():
                continue
            
            # Apply reading level filter
            if reading_level_filter and book.reading_level:
                if book.reading_level.lower() != reading_level_filter.lower():
                    continue
            
            filtered.append((book_id, score, rec_type))
        
        return filtered

