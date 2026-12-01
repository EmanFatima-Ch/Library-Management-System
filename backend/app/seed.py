"""Creates a default admin, a demo member and sample books on first run."""
from .extensions import db
from .models import Book, User

SAMPLE_BOOKS = [
    ("9780132350884", "Clean Code", "Robert C. Martin", "Software Engineering", 3),
    ("9780201633610", "Design Patterns", "Erich Gamma et al.", "Software Engineering", 2),
    ("9780134494166", "Clean Architecture", "Robert C. Martin", "Software Engineering", 2),
    ("9780262033848", "Introduction to Algorithms", "Thomas H. Cormen", "Computer Science", 4),
    ("9780133594140", "Computer Organization and Design", "David Patterson", "Computer Science", 3),
    ("9780134610993", "Digital Design", "M. Morris Mano", "Electronics", 3),
    ("9780393356199", "The Selfish Gene", "Richard Dawkins", "Biology", 2),
    ("9781492041139", "Bioinformatics Data Skills", "Vince Buffalo", "Bioinformatics", 2),
    ("9780743273565", "The Great Gatsby", "F. Scott Fitzgerald", "Fiction", 2),
    ("9780061120084", "To Kill a Mockingbird", "Harper Lee", "Fiction", 2),
]


def seed_defaults():
    if not User.query.first():
        admin = User(name="Library Admin", email="admin@library.com", role="admin")
        admin.set_password("admin123")
        member = User(name="Demo Member", email="member@library.com", role="member")
        member.set_password("member123")
        db.session.add_all([admin, member])

    if not Book.query.first():
        for isbn, title, author, category, copies in SAMPLE_BOOKS:
            db.session.add(Book(isbn=isbn, title=title, author=author, category=category,
                                total_copies=copies, available_copies=copies))
    db.session.commit()
