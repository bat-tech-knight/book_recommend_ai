"""
FastAPI application for the book recommendation system.
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from typing import List
from contextlib import asynccontextmanager
import os

from src.models import RecommendationRequest, RecommendationResponse, Recommendation
from src.data_processor import DataProcessor
from src.recommendation_engine import RecommendationEngine
from src.llm_enhancement import LLMEnhancementService

# Global variables (in production, use dependency injection)
data_processor: DataProcessor = None
recommendation_engine: RecommendationEngine = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown."""
    # Startup
    global data_processor, recommendation_engine
    
    # Initialize data processor
    data_processor = DataProcessor()
    
    # Load data (expects data/ directory with catalog and history files)
    catalog_path = os.getenv("CATALOG_PATH", "data/catalog.json")
    history_path = os.getenv("HISTORY_PATH", "data/borrowing_history.json")
    
    try:
        if os.path.exists(catalog_path):
            data_processor.load_catalog(catalog_path)
        else:
            print(f"Warning: Catalog file not found at {catalog_path}")
        
        if os.path.exists(history_path):
            data_processor.load_borrowing_history(history_path)
        else:
            print(f"Warning: History file not found at {history_path}")
        
        # Generate embeddings and build matrices
        if data_processor.books:
            data_processor.generate_book_embeddings()
        
        if data_processor.borrowing_records:
            data_processor.build_user_item_matrix()
        
        # Initialize LLM service
        llm_service = LLMEnhancementService()
        
        # Initialize recommendation engine
        recommendation_engine = RecommendationEngine(data_processor, llm_service)
        
        print("Recommendation system initialized successfully!")
    except Exception as e:
        print(f"Error initializing system: {e}")
        raise
    
    yield
    
    # Shutdown (if needed)
    pass


app = FastAPI(
    title="Book Recommendation System",
    description="AI-powered book recommendation system for school districts",
    version="0.1.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Book Recommendation System API",
        "version": "0.1.0",
        "endpoints": {
            "/recommend": "POST - Get recommendations for a student",
            "/health": "GET - Health check",
            "/books": "GET - List all books",
            "/demo": "GET - Interactive demo page"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "books_loaded": len(data_processor.books) if data_processor else 0,
        "records_loaded": len(data_processor.borrowing_records) if data_processor else 0
    }


@app.get("/books", response_model=List[dict])
async def list_books():
    """List all books in the catalog."""
    if not data_processor:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    books = data_processor.get_all_books()
    return [book.dict() for book in books]


@app.post("/recommend", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """
    Get book recommendations for a student.
    
    Args:
        request: RecommendationRequest with student_id and optional filters
        
    Returns:
        RecommendationResponse with recommendations and explanations
    """
    if not recommendation_engine:
        raise HTTPException(status_code=503, detail="Recommendation engine not initialized")
    
    try:
        recommendations = recommendation_engine.recommend(request)
        
        # Get student history for preference extraction
        student_history = recommendation_engine.data_processor.get_student_history(request.student_id)
        books_read = [
            recommendation_engine.data_processor.get_book(bid)
            for bid in student_history
            if recommendation_engine.data_processor.get_book(bid)
        ]
        
        preferences = recommendation_engine.llm_service.extract_preferences(books_read)
        
        return RecommendationResponse(
            student_id=request.student_id,
            recommendations=recommendations,
            inferred_preferences=preferences
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")


@app.get("/demo", response_class=HTMLResponse)
async def demo_page():
    """Simple HTML demo page for testing recommendations."""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Book Recommendation System - Demo</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            .container {
                background: white;
                padding: 30px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            h1 {
                color: #333;
            }
            .form-group {
                margin-bottom: 20px;
            }
            label {
                display: block;
                margin-bottom: 5px;
                font-weight: bold;
                color: #555;
            }
            input, select {
                width: 100%;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 4px;
                font-size: 14px;
            }
            button {
                background-color: #4CAF50;
                color: white;
                padding: 12px 24px;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                font-size: 16px;
            }
            button:hover {
                background-color: #45a049;
            }
            .recommendations {
                margin-top: 30px;
            }
            .recommendation {
                background: #f9f9f9;
                padding: 20px;
                margin-bottom: 15px;
                border-left: 4px solid #4CAF50;
                border-radius: 4px;
            }
            .recommendation h3 {
                margin-top: 0;
                color: #333;
            }
            .recommendation .meta {
                color: #666;
                font-size: 14px;
                margin: 10px 0;
            }
            .recommendation .explanation {
                color: #555;
                font-style: italic;
                margin-top: 10px;
            }
            .score {
                display: inline-block;
                background: #e3f2fd;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 12px;
                margin-left: 10px;
            }
            .loading {
                display: none;
                text-align: center;
                padding: 20px;
            }
            .error {
                background: #ffebee;
                color: #c62828;
                padding: 15px;
                border-radius: 4px;
                margin-top: 20px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📚 Book Recommendation System</h1>
            <p>Enter a student ID to get personalized book recommendations powered by AI.</p>
            
            <form id="recommendForm">
                <div class="form-group">
                    <label for="studentId">Student ID:</label>
                    <input type="text" id="studentId" name="studentId" required 
                           placeholder="e.g., student_001" value="student_001">
                </div>
                
                <div class="form-group">
                    <label for="numRecs">Number of Recommendations:</label>
                    <input type="number" id="numRecs" name="numRecs" min="1" max="20" value="10">
                </div>
                
                <div class="form-group">
                    <label for="genreFilter">Genre Filter (optional):</label>
                    <select id="genreFilter" name="genreFilter">
                        <option value="">All Genres</option>
                        <option value="Fiction">Fiction</option>
                        <option value="Non-Fiction">Non-Fiction</option>
                        <option value="Fantasy">Fantasy</option>
                        <option value="Mystery">Mystery</option>
                        <option value="Science Fiction">Science Fiction</option>
                        <option value="Adventure">Adventure</option>
                    </select>
                </div>
                
                <button type="submit">Get Recommendations</button>
            </form>
            
            <div class="loading" id="loading">
                <p>Generating recommendations...</p>
            </div>
            
            <div id="error" class="error" style="display: none;"></div>
            
            <div id="recommendations" class="recommendations"></div>
        </div>
        
        <script>
            document.getElementById('recommendForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                
                const studentId = document.getElementById('studentId').value;
                const numRecs = document.getElementById('numRecs').value;
                const genreFilter = document.getElementById('genreFilter').value;
                
                const loading = document.getElementById('loading');
                const errorDiv = document.getElementById('error');
                const recommendationsDiv = document.getElementById('recommendations');
                
                loading.style.display = 'block';
                errorDiv.style.display = 'none';
                recommendationsDiv.innerHTML = '';
                
                try {
                    const requestBody = {
                        student_id: studentId,
                        num_recommendations: parseInt(numRecs),
                        genre_filter: genreFilter || null,
                        reading_level_filter: null
                    };
                    
                    const response = await fetch('/recommend', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify(requestBody)
                    });
                    
                    if (!response.ok) {
                        throw new Error(`Error: ${response.statusText}`);
                    }
                    
                    const data = await response.json();
                    
                    if (data.recommendations && data.recommendations.length > 0) {
                        let html = '<h2>Recommendations</h2>';
                        
                        if (data.inferred_preferences) {
                            html += '<p><strong>Inferred Preferences:</strong> ';
                            if (data.inferred_preferences.preferred_genres) {
                                html += data.inferred_preferences.preferred_genres.join(', ');
                            }
                            html += '</p>';
                        }
                        
                        data.recommendations.forEach((rec, index) => {
                            html += `
                                <div class="recommendation">
                                    <h3>${index + 1}. ${rec.book.title} 
                                        <span class="score">Score: ${rec.score.toFixed(3)}</span>
                                    </h3>
                                    <div class="meta">
                                        <strong>Author:</strong> ${rec.book.author} | 
                                        <strong>Genre:</strong> ${rec.book.genre || 'N/A'} |
                                        <strong>Type:</strong> ${rec.recommendation_type}
                                    </div>
                                    ${rec.book.description ? `<p>${rec.book.description}</p>` : ''}
                                    <div class="explanation">
                                        <strong>Why you'll love this:</strong> ${rec.explanation}
                                    </div>
                                </div>
                            `;
                        });
                        
                        recommendationsDiv.innerHTML = html;
                    } else {
                        recommendationsDiv.innerHTML = '<p>No recommendations found. Try a different student ID.</p>';
                    }
                } catch (error) {
                    errorDiv.textContent = `Error: ${error.message}`;
                    errorDiv.style.display = 'block';
                } finally {
                    loading.style.display = 'none';
                }
            });
        </script>
    </body>
    </html>
    """
    return html_content

