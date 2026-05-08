from flask import Flask, render_template

from config import Config
from models import db
from models.conversation import Conversation # type: ignore
from models.feedback import Feedback # type: ignore
from routes.chat import chat_bp
from routes.feedback import feedback_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    app.register_blueprint(chat_bp)
    app.register_blueprint(feedback_bp)

    @app.route("/")
    def index(): # type: ignore
        return render_template("index.html")

    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
