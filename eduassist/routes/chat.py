from uuid import uuid4

from flask import Blueprint, jsonify, request

from chatbot.bot import get_bot_response # type: ignore
from models import db
from models.conversation import Conversation


chat_bp = Blueprint("chat", __name__)


@chat_bp.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {} # type: ignore
    message = (data.get("message") or "").strip() # type: ignore
    session_id = (data.get("session_id") or str(uuid4())).strip() # type: ignore

    if not message:
        return jsonify({"error": "Message is required."}), 400

    bot_response = get_bot_response(message) # type: ignore
    conversation = Conversation(
        session_id=session_id, # type: ignore
        user_message=message, # type: ignore
        bot_response=bot_response, # type: ignore
    )
    db.session.add(conversation)
    db.session.commit()

    return jsonify({"response": bot_response, "session_id": session_id})
