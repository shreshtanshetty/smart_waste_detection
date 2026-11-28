import os
from pathlib import Path
from uuid import uuid4

from flask import Flask, jsonify, request
from werkzeug.utils import secure_filename


app = Flask(__name__)
UPLOAD_FOLDER = Path(__file__).parent / "uploads"
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)


@app.get("/")
def index():
    return jsonify(
        service="SmartBridge dummy upload API",
        endpoints={
            "health": "GET /health",
            "upload": "POST /upload (multipart/form-data, field: file)",
        },
    )


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/upload")
def upload():
    uploaded_file = request.files.get("file")
    if uploaded_file is None:
        return jsonify(error="Missing file. Send it as multipart/form-data in the 'file' field."), 400

    filename = secure_filename(uploaded_file.filename or "")
    if not filename:
        return jsonify(error="The uploaded file must have a filename."), 400

    stored_filename = f"{uuid4().hex}_{filename}"
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    uploaded_file.save(UPLOAD_FOLDER / stored_filename)

    return jsonify(
        message="File uploaded successfully",
        filename=filename,
        stored_filename=stored_filename,
    ), 201


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
