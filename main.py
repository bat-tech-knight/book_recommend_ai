"""
Main entry point for the book recommendation system.
Can be used to run the API server or as a command-line demo.
"""
import argparse
import uvicorn
from pathlib import Path

from src.data_processor import DataProcessor
from src.recommendation_engine import RecommendationEngine
from src.llm_enhancement import LLMEnhancementService
from src.models import RecommendationRequest


def demo_cli():
    """Run a command-line demo of the recommendation system."""
    print("=" * 60)
    print("Book Recommendation System - CLI Demo")
    print("=" * 60)
    print()
    
    # Initialize system
    print("Initializing recommendation system...")
    data_processor = DataProcessor()
    
    # Load data
    catalog_path = Path("data/catalog.json")
    history_path = Path("data/borrowing_history.json")
    
    if not catalog_path.exists() or not history_path.exists():
        print("\nError: Sample data not found!")
        print("Please run: python src/generate_sample_data.py")
        return
    
    print(f"Loading catalog from {catalog_path}...")
    data_processor.load_catalog(str(catalog_path))
    print(f"Loaded {len(data_processor.books)} books")
    
    print(f"Loading borrowing history from {history_path}...")
    data_processor.load_borrowing_history(str(history_path))
    print(f"Loaded {len(data_processor.borrowing_records)} borrowing records")
    
    print("Generating book embeddings...")
    data_processor.generate_book_embeddings()
    print("Building user-item matrix...")
    data_processor.build_user_item_matrix()
    
    # Initialize recommendation engine
    print("Initializing recommendation engine...")
    llm_service = LLMEnhancementService()
    engine = RecommendationEngine(data_processor, llm_service)
    
    print("\n" + "=" * 60)
    print("System ready! Generating sample recommendations...")
    print("=" * 60)
    print()
    
    # Get list of students
    students = list(set(r.student_id for r in data_processor.borrowing_records))
    
    # Demo with a few students
    for student_id in students[:3]:
        print(f"\n{'='*60}")
        print(f"Recommendations for: {student_id}")
        print(f"{'='*60}")
        
        # Get student history
        history = data_processor.get_student_history(student_id)
        books_read = [data_processor.get_book(bid) for bid in history if data_processor.get_book(bid)]
        
        print(f"\nBooks read ({len(books_read)}):")
        for book in books_read[:5]:
            print(f"  - {book.title} by {book.author} ({book.genre})")
        if len(books_read) > 5:
            print(f"  ... and {len(books_read) - 5} more")
        
        # Get recommendations
        request = RecommendationRequest(
            student_id=student_id,
            num_recommendations=5
        )
        
        recommendations = engine.recommend(request)
        
        print(f"\nTop {len(recommendations)} Recommendations:")
        print()
        
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec.book.title}")
            print(f"   Author: {rec.book.author}")
            print(f"   Genre: {rec.book.genre}")
            print(f"   Score: {rec.score:.3f} ({rec.recommendation_type})")
            print(f"   Explanation: {rec.explanation}")
            print()
    
    print("\n" + "=" * 60)
    print("Demo complete!")
    print("=" * 60)
    print("\nTo start the API server, run: python main.py --server")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Book Recommendation System")
    parser.add_argument(
        "--server",
        action="store_true",
        help="Start the FastAPI server"
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host to bind the server to (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind the server to (default: 8000)"
    )
    
    args = parser.parse_args()
    
    if args.server:
        print("Starting FastAPI server...")
        print(f"Server will be available at http://{args.host}:{args.port}")
        print(f"API docs: http://{args.host}:{args.port}/docs")
        print(f"Demo page: http://{args.host}:{args.port}/demo")
        uvicorn.run("src.api:app", host=args.host, port=args.port, reload=True)
    else:
        demo_cli()


if __name__ == "__main__":
    main()

