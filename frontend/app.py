import os
import requests
from flask import Flask, Response, jsonify

app = Flask(__name__)
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend-service:80")

@app.get("/")
def index():
    try:
        upstream = requests.get(f"{BACKEND_URL}/", timeout=3)
        return Response(
            upstream.content,
            status=upstream.status_code,
            content_type=upstream.headers.get("Content-Type", "application/json")
        )
    except requests.RequestException as exc:
        return jsonify(error="Backend is unavailable", details=str(exc)), 502

@app.get("/health")
def health():
    return jsonify(status="ok", service="frontend"), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
