
from flask import Flask, request, jsonify
from pymongo import MongoClient
from datetime import datetime, timezone
from pymongo.errors import PyMongoError
import os

app = Flask(__name__)

# MongoDB connection configuration
MONGODB_URI = os.environ.get("MONGODB_URI")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI environment variable is missing")

client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

db = client["flask_db"]
collection = db["data"]


@app.route("/", methods=["GET"])
def index():
    return (
        f"Welcome to the Flask app! "
        f"The current time is: "
        f"{datetime.now(timezone.utc).isoformat()}"
    )


@app.route("/health", methods=["GET"])
def health():
    try:
        db.command("ping")

        return jsonify({
            "status": "healthy",
            "database": "connected"
        }), 200

    except PyMongoError:
        app.logger.exception("MongoDB health check failed")

        return jsonify({
            "status": "unhealthy",
            "database": "disconnected"
        }), 503


@app.route("/data", methods=["GET", "POST"])
def data():
    try:
        if request.method == "POST":

            payload = request.get_json(silent=True)

            if not isinstance(payload, dict) or not payload:
                return jsonify({
                    "error": "A non-empty JSON object is required"
                }), 400

            payload["created_at"] = datetime.now(
                timezone.utc
            ).isoformat()

            collection.insert_one(payload)

            return jsonify({
                "status": "Data inserted"
            }), 201

        documents = list(
            collection.find({}, {"_id": 0})
        )

        return jsonify(documents), 200

    except PyMongoError:
        app.logger.exception("MongoDB operation failed")

        return jsonify({
            "error": "Database operation failed"
        }), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
