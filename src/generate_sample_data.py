"""
Generate sample data for demonstration purposes.
Creates a catalog of books and borrowing history.
"""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

# Sample book catalog
BOOKS = [
    {
        "book_id": "book_001",
        "title": "The Magic Tree House: Dinosaurs Before Dark",
        "author": "Mary Pope Osborne",
        "genre": "Adventure",
        "description": "Jack and Annie discover a magic tree house filled with books that transport them to different times and places.",
        "reading_level": "Elementary",
        "isbn": "978-0679824114"
    },
    {
        "book_id": "book_002",
        "title": "Harry Potter and the Sorcerer's Stone",
        "author": "J.K. Rowling",
        "genre": "Fantasy",
        "description": "A young wizard discovers his magical heritage and attends Hogwarts School of Witchcraft and Wizardry.",
        "reading_level": "Middle",
        "isbn": "978-0439708180"
    },
    {
        "book_id": "book_003",
        "title": "The Giver",
        "author": "Lois Lowry",
        "genre": "Science Fiction",
        "description": "In a seemingly perfect community without war, pain, or suffering, a young boy discovers the dark truth behind his utopian world.",
        "reading_level": "Middle",
        "isbn": "978-0544336261"
    },
    {
        "book_id": "book_004",
        "title": "Charlotte's Web",
        "author": "E.B. White",
        "genre": "Fiction",
        "description": "A pig named Wilbur and his friendship with a spider named Charlotte who saves his life.",
        "reading_level": "Elementary",
        "isbn": "978-0064400558"
    },
    {
        "book_id": "book_005",
        "title": "The Hunger Games",
        "author": "Suzanne Collins",
        "genre": "Science Fiction",
        "description": "In a dystopian future, teenagers fight to the death in televised games.",
        "reading_level": "High",
        "isbn": "978-0439023481"
    },
    {
        "book_id": "book_006",
        "title": "Percy Jackson and the Lightning Thief",
        "author": "Rick Riordan",
        "genre": "Fantasy",
        "description": "A modern-day demigod discovers he's the son of Poseidon and embarks on a quest to prevent a war among the gods.",
        "reading_level": "Middle",
        "isbn": "978-0786838653"
    },
    {
        "book_id": "book_007",
        "title": "The One and Only Ivan",
        "author": "Katherine Applegate",
        "genre": "Fiction",
        "description": "A gorilla named Ivan tells his story of life in captivity and his journey to freedom.",
        "reading_level": "Elementary",
        "isbn": "978-0061992278"
    },
    {
        "book_id": "book_008",
        "title": "Divergent",
        "author": "Veronica Roth",
        "genre": "Science Fiction",
        "description": "In a future Chicago, society is divided into factions, and a young woman must choose her path.",
        "reading_level": "High",
        "isbn": "978-0062024022"
    },
    {
        "book_id": "book_009",
        "title": "Wonder",
        "author": "R.J. Palacio",
        "genre": "Fiction",
        "description": "A boy with facial differences navigates his first year at a mainstream school.",
        "reading_level": "Middle",
        "isbn": "978-0375869020"
    },
    {
        "book_id": "book_010",
        "title": "The Maze Runner",
        "author": "James Dashner",
        "genre": "Science Fiction",
        "description": "A group of teenagers wake up in a mysterious maze with no memory of their past.",
        "reading_level": "High",
        "isbn": "978-0385737951"
    },
    {
        "book_id": "book_011",
        "title": "Matilda",
        "author": "Roald Dahl",
        "genre": "Fiction",
        "description": "A brilliant young girl with telekinetic powers uses them to stand up to her cruel parents and headmistress.",
        "reading_level": "Elementary",
        "isbn": "978-0142410370"
    },
    {
        "book_id": "book_012",
        "title": "The Chronicles of Narnia: The Lion, the Witch and the Wardrobe",
        "author": "C.S. Lewis",
        "genre": "Fantasy",
        "description": "Four siblings discover a magical world through an old wardrobe.",
        "reading_level": "Elementary",
        "isbn": "978-0064471046"
    },
    {
        "book_id": "book_013",
        "title": "The Fault in Our Stars",
        "author": "John Green",
        "genre": "Fiction",
        "description": "Two teenagers with cancer meet and fall in love at a support group.",
        "reading_level": "High",
        "isbn": "978-0525478812"
    },
    {
        "book_id": "book_014",
        "title": "Eragon",
        "author": "Christopher Paolini",
        "genre": "Fantasy",
        "description": "A farm boy discovers a dragon egg and becomes a Dragon Rider.",
        "reading_level": "Middle",
        "isbn": "978-0375826689"
    },
    {
        "book_id": "book_015",
        "title": "The Book Thief",
        "author": "Markus Zusak",
        "genre": "Fiction",
        "description": "A young girl in Nazi Germany steals books and shares them with others, including a Jewish man hiding in her basement.",
        "reading_level": "High",
        "isbn": "978-0375831003"
    },
    {
        "book_id": "book_016",
        "title": "A Wrinkle in Time",
        "author": "Madeleine L'Engle",
        "genre": "Science Fiction",
        "description": "A young girl travels through space and time to rescue her father from an evil force.",
        "reading_level": "Middle",
        "isbn": "978-0312367541"
    },
    {
        "book_id": "book_017",
        "title": "The Secret Garden",
        "author": "Frances Hodgson Burnett",
        "genre": "Fiction",
        "description": "A spoiled orphan discovers a hidden garden and learns about friendship and growth.",
        "reading_level": "Elementary",
        "isbn": "978-0486407842"
    },
    {
        "book_id": "book_018",
        "title": "The Hobbit",
        "author": "J.R.R. Tolkien",
        "genre": "Fantasy",
        "description": "A hobbit goes on an unexpected journey to help dwarves reclaim their homeland from a dragon.",
        "reading_level": "Middle",
        "isbn": "978-0547928227"
    },
    {
        "book_id": "book_019",
        "title": "Hatchet",
        "author": "Gary Paulsen",
        "genre": "Adventure",
        "description": "A boy survives a plane crash and must learn to survive in the Canadian wilderness with only a hatchet.",
        "reading_level": "Middle",
        "isbn": "978-1416936473"
    },
    {
        "book_id": "book_020",
        "title": "The Lightning Thief",
        "author": "Rick Riordan",
        "genre": "Fantasy",
        "description": "A modern-day demigod discovers he's the son of Poseidon and embarks on a quest.",
        "reading_level": "Middle",
        "isbn": "978-0786838653"
    }
]


def generate_borrowing_history(num_students=50, num_borrowings=200):
    """
    Generate sample borrowing history.
    
    Args:
        num_students: Number of unique students
        num_borrowings: Total number of borrowing records
    """
    students = [f"student_{i:03d}" for i in range(1, num_students + 1)]
    book_ids = [book["book_id"] for book in BOOKS]
    
    # Create some reading patterns
    # Some students prefer fantasy, others prefer sci-fi, etc.
    student_preferences = {}
    for student in students:
        genre_pref = random.choice(["Fantasy", "Science Fiction", "Fiction", "Adventure"])
        student_preferences[student] = genre_pref
    
    borrowings = []
    start_date = datetime.now() - timedelta(days=365)
    
    for _ in range(num_borrowings):
        student = random.choice(students)
        # Bias book selection based on student preference
        preferred_books = [b for b in BOOKS if b["genre"] == student_preferences[student]]
        if preferred_books and random.random() < 0.6:
            book = random.choice(preferred_books)
        else:
            book = random.choice(BOOKS)
        
        borrow_date = start_date + timedelta(
            days=random.randint(0, 365),
            hours=random.randint(0, 23)
        )
        
        # Most books are returned
        if random.random() < 0.9:
            return_date = borrow_date + timedelta(days=random.randint(7, 30))
        else:
            return_date = None
        
        borrowings.append({
            "student_id": student,
            "book_id": book["book_id"],
            "borrow_date": borrow_date.isoformat(),
            "return_date": return_date.isoformat() if return_date else None
        })
    
    return borrowings


def main():
    """Generate sample data files."""
    # Create data directory
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    # Write catalog
    catalog_path = data_dir / "catalog.json"
    with open(catalog_path, "w") as f:
        json.dump(BOOKS, f, indent=2)
    print(f"Generated catalog with {len(BOOKS)} books: {catalog_path}")
    
    # Generate and write borrowing history
    history = generate_borrowing_history()
    history_path = data_dir / "borrowing_history.json"
    with open(history_path, "w") as f:
        json.dump(history, f, indent=2)
    print(f"Generated borrowing history with {len(history)} records: {history_path}")
    
    print("\nSample data generated successfully!")
    print(f"Students: {len(set(r['student_id'] for r in history))}")
    print(f"Books borrowed: {len(set(r['book_id'] for r in history))}")


if __name__ == "__main__":
    main()

