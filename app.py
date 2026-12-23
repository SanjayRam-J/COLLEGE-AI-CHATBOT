import logging

from flask import Flask, jsonify, render_template, request

from config import DEBUG, HOST, PORT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder="Templates", static_folder="static")
chatbot = None

try:
    from src.chatbot import CollegeChatbot

    logger.info("Initializing chatbot...")

    chatbot_instance = CollegeChatbot()

    if chatbot_instance is None:
        raise RuntimeError("CollegeChatbot returned None")

    chatbot = chatbot_instance

    logger.info("Chatbot ready successfully.")

except Exception:
    chatbot = None
    logger.exception("Chatbot could not be initialized")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    question = (data.get("message") or data.get("question") or "").strip()

    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    if len(question) > 1000:
        return jsonify({"error": "Please keep your question under 1000 characters."}), 400

    if chatbot is None:
        return jsonify({
            "error": "The assistant is unavailable because its configuration could not be loaded."
        }), 503

    try:
        answer = chatbot.get_answer(question)
        if not isinstance(answer, str) or not answer.strip():
            return jsonify({"error": "No answer was returned. Please try again."}), 502
        return jsonify({"answer": answer.strip()})
    except Exception:
        logger.exception("Error while answering question")
        return jsonify({"error": "Something went wrong. Please try again."}), 500

@app.route("/health")
def health():

    if chatbot is not None:
        return jsonify({
            "status": "ok",
            "chatbot_ready": True
        })

    return jsonify({
        "status": "degraded",
        "chatbot_ready": False
    }), 503

if __name__ == "__main__":
    app.run(host=HOST, port=PORT, debug=DEBUG)