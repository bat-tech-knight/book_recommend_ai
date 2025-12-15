# Book Recommendation System for School Districts

An AI-powered book recommendation system designed to increase student reading engagement through personalized, explainable recommendations. This system combines collaborative filtering, content-based filtering, and Large Language Model (LLM) enhancements to provide librarians with intelligent book recommendations for students.

## 🎯 Overview

This system addresses the challenge of helping librarians recommend books to students by:
- **Leveraging borrowing history** to understand reading patterns
- **Using book metadata** to find similar content
- **Employing LLMs** to generate personalized explanations and understand context
- **Providing a hybrid approach** that combines multiple recommendation strategies

## 🏗️ Architecture

The system uses a modular architecture with the following components:

1. **Data Processing Layer**: Ingests and processes borrowing history and catalog data
2. **Collaborative Filtering Module**: Finds books liked by similar students
3. **Content-Based Module**: Finds books similar to what the student has read
4. **LLM Enhancement Service**: Generates explanations and understands preferences
5. **Hybrid Orchestrator**: Combines multiple signals for final recommendations
6. **API Layer**: RESTful API and web interface for librarians

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed architectural diagrams.

## 📋 Requirements

- Python 3.10 or higher
- OpenAI API key (optional - system works without it but with generic explanations)

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment (Optional)

If you want to use OpenAI for enhanced explanations, create a `.env` file:

```bash
OPENAI_API_KEY=your_api_key_here
```

The system will work without an API key, but explanations will be more generic.

### 3. Generate Sample Data

```bash
python src/generate_sample_data.py
```

This creates:
- `data/catalog.json`: 20 sample books
- `data/borrowing_history.json`: Sample borrowing records for 50 students

### 4. Run the Demo

#### Option A: Command-Line Demo

```bash
python main.py
```

This will show recommendations for a few sample students.

#### Option B: Start the API Server

```bash
python main.py --server
```

Then visit:
- **API Documentation**: http://127.0.0.1:8000/docs
- **Interactive Demo**: http://127.0.0.1:8000/demo
- **Health Check**: http://127.0.0.1:8000/health

## 📖 Usage

### Using the API

#### Get Recommendations

```bash
curl -X POST "http://127.0.0.1:8000/recommend" \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "student_001",
    "num_recommendations": 10,
    "genre_filter": null,
    "reading_level_filter": null
  }'
```

#### List All Books

```bash
curl http://127.0.0.1:8000/books
```

### Using the Web Interface

1. Start the server: `python main.py --server`
2. Open http://127.0.0.1:8000/demo in your browser
3. Enter a student ID (e.g., `student_001`)
4. Click "Get Recommendations"
5. View personalized recommendations with explanations

## 🔧 How It Works

### Recommendation Process

1. **Data Ingestion**: System loads borrowing history and book catalog
2. **Feature Extraction**: 
   - Generates embeddings for all books (using sentence transformers)
   - Builds user-item interaction matrix
3. **Recommendation Generation**:
   - **Collaborative Filtering**: Finds books liked by students with similar reading patterns
   - **Content-Based**: Finds books similar in content to what the student has read
   - **Hybrid Scoring**: Combines both approaches with weighted scores
4. **LLM Enhancement**:
   - Extracts student preferences from reading history
   - Generates personalized explanations for each recommendation
   - Understands context and themes
5. **Final Ranking**: Returns top N recommendations with explanations

### Example Recommendation Output

```json
{
  "student_id": "student_001",
  "recommendations": [
    {
      "book": {
        "book_id": "book_002",
        "title": "Harry Potter and the Sorcerer's Stone",
        "author": "J.K. Rowling",
        "genre": "Fantasy"
      },
      "score": 0.856,
      "explanation": "You've enjoyed fantasy books before, and this is a great example of the genre. Other students with similar reading tastes have enjoyed this book. This book features a young wizard discovering his magical heritage, which aligns with your interest in stories about discovery and adventure.",
      "recommendation_type": "llm-enhanced"
    }
  ],
  "inferred_preferences": {
    "preferred_genres": ["Fantasy", "Adventure"],
    "themes": ["magic", "adventure", "discovery"],
    "reading_level": "Middle"
  }
}
```

## 📊 Key Features

### 1. Hybrid Recommendation Approach
- Combines collaborative and content-based filtering
- Weighted scoring for optimal results
- Handles cold-start problem (new students/books)

### 2. LLM-Enhanced Explanations
- Natural language explanations for each recommendation
- Context-aware understanding of preferences
- Personalized "why you'll love this" messages

### 3. Flexible Filtering
- Filter by genre
- Filter by reading level
- Customizable number of recommendations

### 4. Privacy-Focused
- Student data can be anonymized
- No PII sent to LLM APIs
- Designed for FERPA compliance

## 🎓 Technical Details

### Algorithms Used

1. **Collaborative Filtering**: Item-based collaborative filtering using cosine similarity
2. **Content-Based Filtering**: Cosine similarity in embedding space
3. **Hybrid Scoring**: Weighted combination (default: 40% CF, 30% CB, 30% LLM)
4. **Embeddings**: Sentence Transformers (`all-MiniLM-L6-v2`)

### Technology Stack

- **Python 3.10+**: Core language
- **FastAPI**: Web framework
- **LangChain**: LLM orchestration
- **Sentence Transformers**: Book embeddings
- **scikit-learn**: Similarity computations
- **pandas**: Data processing

## 📈 Project Timeline

As outlined in the proposal:

- **Phase 1: POC** (4 weeks): Core engine, LLM integration, basic API
- **Phase 2: Pilot** (4 weeks): Web interface, real data integration
- **Phase 3: Rollout** (8 weeks): Production infrastructure, training
- **Phase 4: Enhancement** (Ongoing): Continuous improvement

**Total Initial Development**: ~16 weeks (4 months)

## 🔍 Testing the System

### Test with Sample Data

The included sample data includes:
- 20 books across multiple genres
- 50 students with varying reading patterns
- 200+ borrowing records

### Test Scenarios

1. **Student with History**: Use `student_001` through `student_050`
2. **New Student**: System will use popular books and grade-level defaults
3. **Genre Filtering**: Try filtering by "Fantasy", "Science Fiction", etc.
4. **Multiple Recommendations**: Request 5, 10, or 20 recommendations

## 🛠️ Customization

### Adjusting Recommendation Weights

Edit `src/recommendation_engine.py`:

```python
engine = RecommendationEngine(
    data_processor,
    llm_service,
    cf_weight=0.4,  # Collaborative filtering weight
    cb_weight=0.3,  # Content-based weight
    llm_weight=0.3  # LLM enhancement weight
)
```

### Using Different LLM Models

Edit `src/llm_enhancement.py`:

```python
llm_service = LLMEnhancementService(
    model_name="gpt-4"  # or "gpt-3.5-turbo", "claude-3", etc.
)
```

### Using Your Own Data

1. Prepare your catalog as JSON or CSV:
   ```json
   [
     {
       "book_id": "unique_id",
       "title": "Book Title",
       "author": "Author Name",
       "genre": "Genre",
       "description": "Book description...",
       "reading_level": "Elementary|Middle|High"
     }
   ]
   ```

2. Prepare borrowing history:
   ```json
   [
     {
       "student_id": "student_id",
       "book_id": "book_id",
       "borrow_date": "2024-01-15T10:00:00",
       "return_date": "2024-01-30T10:00:00"
     }
   ]
   ```

3. Update paths in `src/api.py` or set environment variables:
   ```bash
   export CATALOG_PATH=path/to/catalog.json
   export HISTORY_PATH=path/to/history.json
   ```

## 📝 Project Structure

```
.
├── src/
│   ├── __init__.py
│   ├── models.py              # Data models
│   ├── data_processor.py      # Data ingestion and processing
│   ├── collaborative_filtering.py  # CF recommendation engine
│   ├── content_based.py       # Content-based recommendation engine
│   ├── llm_enhancement.py     # LLM service for explanations
│   ├── recommendation_engine.py  # Main orchestrator
│   ├── api.py                 # FastAPI application
│   └── generate_sample_data.py   # Sample data generator
├── data/                      # Data directory (created by script)
│   ├── catalog.json
│   └── borrowing_history.json
├── main.py                    # Entry point
├── requirements.txt           # Python dependencies
├── PROPOSAL.md               # Comprehensive proposal document
├── ARCHITECTURE.md           # Architecture diagrams
└── README.md                 # This file
```

## 🎯 Success Metrics

The system is designed to achieve:
- **20-30% increase** in books borrowed per student
- **40%+ checkout rate** from recommendations
- **4+ out of 5** librarian satisfaction rating
- **<2 seconds** response time for recommendations

## 🔒 Privacy & Compliance

- Student IDs can be anonymized/hashed
- No PII sent to external LLM APIs
- Designed for FERPA compliance
- Can run on-premises for sensitive data

## 🤝 Contributing

This is a proof-of-concept demonstration. For production use, consider:
- Adding authentication/authorization
- Implementing caching for LLM responses
- Adding monitoring and analytics
- Scaling infrastructure
- Adding more sophisticated recommendation algorithms

## 📄 License

This is a demonstration project created for assessment purposes.

## 🙏 Acknowledgments

Built using:
- FastAPI for the web framework
- LangChain for LLM orchestration
- Sentence Transformers for embeddings
- OpenAI (optional) for LLM capabilities

---

## 📞 Questions?

For questions about the implementation, architecture, or approach, please refer to:
- [PROPOSAL.md](PROPOSAL.md) - Comprehensive proposal with rationale and trade-offs
- [ARCHITECTURE.md](ARCHITECTURE.md) - Detailed architecture diagrams

---

**Note**: This is a proof-of-concept demonstration. Production deployment would require additional considerations for security, scalability, and operational management.

