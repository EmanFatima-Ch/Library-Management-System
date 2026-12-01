from datetime import datetime, timedelta, timezone

from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="member")  # member | admin
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    loans = db.relationship("Loan", back_populates="user", lazy="dynamic")

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)
    isbn = db.Column(db.String(20), unique=True, nullable=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    author = db.Column(db.String(150), nullable=False, index=True)
    category = db.Column(db.String(80), nullable=False, default="General")
    total_copies = db.Column(db.Integer, nullable=False, default=1)
    available_copies = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, default=utcnow)

    loans = db.relationship("Loan", back_populates="book", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "isbn": self.isbn,
            "title": self.title,
            "author": self.author,
            "category": self.category,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies,
        }


class Loan(db.Model):
    __tablename__ = "loans"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
    borrowed_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    due_date = db.Column(db.DateTime, nullable=False)
    returned_at = db.Column(db.DateTime, nullable=True)
    fine = db.Column(db.Integer, nullable=False, default=0)  # final fine, set on return

    user = db.relationship("User", back_populates="loans")
    book = db.relationship("Book", back_populates="loans")

    @staticmethod
    def new_due_date():
        return utcnow() + timedelta(days=current_app.config["LOAN_DAYS"])

    @property
    def overdue_days(self):
        end = self.returned_at or utcnow()
        return max(0, (end - self.due_date).days)

    @property
    def current_fine(self):
        if self.returned_at:
            return self.fine
        return self.overdue_days * current_app.config["FINE_PER_DAY"]

    @property
    def status(self):
        if self.returned_at:
            return "returned"
        return "overdue" if utcnow() > self.due_date else "active"

    def to_dict(self):
        return {
            "id": self.id,
            "user": {"id": self.user.id, "name": self.user.name, "email": self.user.email},
            "book": {"id": self.book.id, "title": self.book.title, "author": self.book.author},
            "borrowed_at": self.borrowed_at.isoformat(),
            "due_date": self.due_date.isoformat(),
            "returned_at": self.returned_at.isoformat() if self.returned_at else None,
            "status": self.status,
            "fine": self.current_fine,
        }
