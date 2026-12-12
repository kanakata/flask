import os
import re
from flask import Flask, render_template, jsonify, request, Response, abort
from werkzeug.utils import secure_filename

app = Flask(__name__)
VIDEO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "videos")
ALLOWED_EXTENSIONS = {".mp4", ".webm", ".ogg"}

# Optional: cap upload size (e.g., 2 GB). Remove or adjust as needed.
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024 * 1024

os.makedirs(VIDEO_DIR, exist_ok=True)


def get_mime_type(filename):
    ext = os.path.splitext(filename)[1].lower()
    return {
        ".mp4": "video/mp4",
        ".webm": "video/webm",
        ".ogg": "video/ogg",
    }.get(ext, "application/octet-stream")


def is_allowed_video(filename):
    return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS


def format_title(filename):
    return os.path.splitext(filename)[0].replace("_", " ").replace("-", " ")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/videos")
def list_videos():
    videos = []
    for fname in sorted(os.listdir(VIDEO_DIR)):
        if is_allowed_video(fname):
            filepath = os.path.join(VIDEO_DIR, fname)
            size_mb = round(os.path.getsize(filepath) / (1024 * 1024), 2)
            videos.append({
                "filename": fname,
                "title": format_title(fname),
                "size_mb": size_mb,
            })
    return jsonify(videos)


@app.route("/api/upload", methods=["POST"])
def upload_video():
    if "video" not in request.files:
        return jsonify({"error": "No video file field in request."}), 400

    file = request.files["video"]
    if not file or not file.filename:
        return jsonify({"error": "No file selected."}), 400

    safe_name = secure_filename(file.filename)
    if not safe_name or not is_allowed_video(safe_name):
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        return jsonify({"error": f"Unsupported file type. Allowed: {allowed}"}), 400

    dest_path = os.path.join(VIDEO_DIR, safe_name)

    # Avoid overwriting an existing file with the same name
    if os.path.exists(dest_path):
        base, ext = os.path.splitext(safe_name)
        counter = 1
        while os.path.exists(os.path.join(VIDEO_DIR, f"{base}_{counter}{ext}")):
            counter += 1
        safe_name = f"{base}_{counter}{ext}"
        dest_path = os.path.join(VIDEO_DIR, safe_name)

    file.save(dest_path)
    size_mb = round(os.path.getsize(dest_path) / (1024 * 1024), 2)

    return jsonify({
        "message": "Video uploaded successfully.",
        "video": {
            "filename": safe_name,
            "title": format_title(safe_name),
            "size_mb": size_mb,
        }
    }), 201


@app.errorhandler(413)
def file_too_large(_err):
    return jsonify({"error": "File exceeds maximum allowed upload size."}), 413


@app.route("/stream/<path:filename>")
def stream_video(filename):
    safe_name = os.path.basename(filename)
    filepath = os.path.join(VIDEO_DIR, safe_name)

    if not os.path.isfile(filepath):
        abort(404)

    file_size = os.path.getsize(filepath)
    range_header = request.headers.get("Range")
    mime_type = get_mime_type(safe_name)

    if not range_header:
        return Response(
            open(filepath, "rb"),
            status=200,
            mimetype=mime_type,
            headers={"Content-Length": str(file_size), "Accept-Ranges": "bytes"},
        )

    match = re.search(r"bytes=(\d+)-(\d*)", range_header)
    if not match:
        abort(416)

    start = int(match.group(1))
    end = int(match.group(2)) if match.group(2) else file_size - 1
    end = min(end, file_size - 1)

    if start > end or start >= file_size:
        abort(416)

    chunk_size = (end - start) + 1

    def generate():
        with open(filepath, "rb") as f:
            f.seek(start)
            remaining = chunk_size
            while remaining > 0:
                data = f.read(min(65536, remaining))
                if not data:
                    break
                remaining -= len(data)
                yield data

    headers = {
        "Content-Range": f"bytes {start}-{end}/{file_size}",
        "Accept-Ranges": "bytes",
        "Content-Length": str(chunk_size),
    }

    return Response(generate(), status=206, mimetype=mime_type, headers=headers)


# if __name__ == "__main__":
#     app.run(host="0.0.0.0", port=5000, debug=True)