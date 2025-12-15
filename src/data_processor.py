"""
Data processing and ingestion module.
Handles loading and processing borrowing history and catalog data.
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
from pathlib import Path
from sentence_transformers import SentenceTransformer
import json

from src.models import Book, BorrowingRecord


class DataProcessor:
    """Processes and prepares data for the recommendation system."""
    
    def __init__(self, embedding_model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the data processor.
        
        Args:
            embedding_model_name: Name of the sentence transformer model for embeddings
        """
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.books: Dict[str, Book] = {}
        self.borrowing_records: List[BorrowingRecord] = []
        self.book_embeddings: Dict[str, np.ndarray] = {}
        self.user_item_matrix: pd.DataFrame = None
        
    def load_catalog(self, catalog_path: str) -> Dict[str, Book]:
        """
        Load book catalog from file.
        
        Args:
            catalog_path: Path to catalog file (CSV or JSON)
            
        Returns:
            Dictionary mapping book_id to Book objects
        """
        path = Path(catalog_path)
        
        if path.suffix == '.csv':
            df = pd.read_csv(catalog_path)
        elif path.suffix == '.json':
            df = pd.read_json(catalog_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
        
        books = {}
        for _, row in df.iterrows():
            book = Book(
                book_id=str(row.get('book_id', row.get('id', ''))),
                title=row.get('title', ''),
                author=row.get('author', ''),
                genre=row.get('genre', ''),
                description=row.get('description', ''),
                reading_level=row.get('reading_level', row.get('grade_level', None)),
                isbn=row.get('isbn', None)
            )
            books[book.book_id] = book
        
        self.books = books
        return books
    
    def load_borrowing_history(self, history_path: str) -> List[BorrowingRecord]:
        """
        Load borrowing history from file.
        
        Args:
            history_path: Path to borrowing history file (CSV or JSON)
            
        Returns:
            List of BorrowingRecord objects
        """
        path = Path(history_path)
        
        if path.suffix == '.csv':
            df = pd.read_csv(history_path, parse_dates=['borrow_date'])
            if 'return_date' in df.columns:
                df['return_date'] = pd.to_datetime(df['return_date'], errors='coerce')
        elif path.suffix == '.json':
            df = pd.read_json(history_path)
            df['borrow_date'] = pd.to_datetime(df['borrow_date'])
            if 'return_date' in df.columns:
                df['return_date'] = pd.to_datetime(df['return_date'], errors='coerce')
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
        
        records = []
        for _, row in df.iterrows():
            record = BorrowingRecord(
                student_id=str(row['student_id']),
                book_id=str(row['book_id']),
                borrow_date=row['borrow_date'],
                return_date=row.get('return_date')
            )
            records.append(record)
        
        self.borrowing_records = records
        return records
    
    def generate_book_embeddings(self) -> Dict[str, np.ndarray]:
        """
        Generate embeddings for all books using their metadata.
        
        Returns:
            Dictionary mapping book_id to embedding vector
        """
        embeddings = {}
        
        for book_id, book in self.books.items():
            # Create text representation of book
            text_parts = [
                book.title,
                book.author,
                book.genre,
            ]
            if book.description:
                text_parts.append(book.description)
            
            text = " ".join(text_parts)
            embedding = self.embedding_model.encode(text, normalize_embeddings=True)
            embeddings[book_id] = embedding
        
        self.book_embeddings = embeddings
        return embeddings
    
    def build_user_item_matrix(self) -> pd.DataFrame:
        """
        Build user-item interaction matrix from borrowing history.
        
        Returns:
            DataFrame with students as rows and books as columns
        """
        if not self.borrowing_records:
            raise ValueError("No borrowing records loaded")
        
        # Create DataFrame from records
        df = pd.DataFrame([
            {
                'student_id': r.student_id,
                'book_id': r.book_id,
                'count': 1
            }
            for r in self.borrowing_records
        ])
        
        # Aggregate (in case of multiple borrowings)
        df = df.groupby(['student_id', 'book_id']).sum().reset_index()
        
        # Pivot to create user-item matrix
        matrix = df.pivot_table(
            index='student_id',
            columns='book_id',
            values='count',
            fill_value=0
        )
        
        self.user_item_matrix = matrix
        return matrix
    
    def get_student_history(self, student_id: str) -> List[str]:
        """
        Get list of book IDs that a student has borrowed.
        
        Args:
            student_id: Student identifier
            
        Returns:
            List of book IDs
        """
        return [
            r.book_id for r in self.borrowing_records
            if r.student_id == student_id
        ]
    
    def get_book(self, book_id: str) -> Optional[Book]:
        """Get book by ID."""
        return self.books.get(book_id)
    
    def get_all_books(self) -> List[Book]:
        """Get all books."""
        return list(self.books.values())

