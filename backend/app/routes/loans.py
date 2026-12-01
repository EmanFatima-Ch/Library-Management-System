
from flask import Blueprint, jsonify, request

from ..extensions import db
from ..models import Book, Loan, User

bp = Blueprint("loans", __name__, url_prefix="/api/loans")


@bp.route("/", methods=["GET"])
def get_loans():
    loans = Loan.query.order_by(Loan.borrowed_at.desc()).all()
    return jsonify([loan.to_dict() for loan in loans]), 200


@bp.route("/", methods=["POST"])
def borrow_book():
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id")
    book_id = data.get("book_id")

    if not user_id or not book_id:
        return jsonify(error="user_id and book_id are required."), 400

    user = db.session.get(User, user_id)
    book = db.session.get(Book, book_id)

    if not user or not user.is_active:
        return jsonify(error="Valid active user not found."), 404

    if not book:
        return jsonify(error="Book not found."), 404

    if book.available_copies <= 0:
        return jsonify(error="No copies available."), 400

    loan = Loan(
        user_id=user.id,
        book_id=book.id,
        due_date=Loan.new_due_date()
    )

    book.available_copies -= 1
    db.session.add(loan)
    db.session.commit()

    return jsonify(loan.to_dict()), 201


@bp.route("/<int:loan_id>/return", methods=["POST"])
def return_book(loan_id):
    loan = db.session.get(Loan, loan_id)

    if not loan:
        return jsonify(error="Loan not found."), 404

    if loan.returned_at:
        return jsonify(error="Book has already been returned."), 400

    from ..models import utcnow

    loan.returned_at = utcnow()
    loan.fine = loan.current_fine
    loan.book.available_copies += 1

    db.session.commit()

    return jsonify(loan.to_dict()), 200
