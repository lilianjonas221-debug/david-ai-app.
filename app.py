from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    try:
        message = request.json.get("message", "").strip()

        if not message:
            return jsonify({"reply": "Please enter a message."})

        api_key = os.environ.get("GEMINI_API_KEY")

        if not api_key:
            return jsonify({"reply": "GEMINI_API_KEY is missing."}), 500

        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"

        response = requests.post(
            url,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "contents": [
                    {"parts": [{"text": message}]}
                ]
            },
            timeout=60
        )

        data = response.json()

        if response.status_code != 200:
            return jsonify({"reply": data.get("error", {}).get("message", "Gemini error")}), 500

        answer = data["candidates"][0]["content"]["parts"][0]["text"]

        return jsonify({"reply": answer})

    except Exception as e:
        return jsonify({"reply": str(e)}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
