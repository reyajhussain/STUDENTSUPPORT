from flask import Blueprint, jsonify, request

from models import db
from models.feedback import Feedback


feedback_bp = Blueprint("feedback", __name__)


@feedback_bp.post("/api/feedback")
def feedback():
    data = request.get_json(silent=True) or {} # type: ignore
    session_id = (data.get("session_id") or "").strip() # type: ignore
    rating = data.get("rating") # type: ignore
    comment = (data.get("comment") or "").strip() or None # type: ignore

    if not session_id:
        return jsonify({"error": "Session ID is required."}), 400

    try:
        rating = int(rating) # type: ignore
    except (TypeError, ValueError):
        return jsonify({"error": "Rating must be a number from 1 to 5."}), 400

    if rating < 1 or rating > 5:
        return jsonify({"error": "Rating must be between 1 and 5."}), 400

    feedback_entry = Feedback(
        session_id=session_id, # type: ignore
        rating=rating, # type: ignore
        comment=comment, # type: ignore
    )
    db.session.add(feedback_entry)
    db.session.commit()

    return jsonify({"status": "success"})
