import os
import tempfile
from flask import Flask, render_template, request, jsonify, send_file, after_this_request
import imageio_ffmpeg
import yt_dlp

app = Flask(__name__)

def format_duration(seconds):
    if not seconds:
        return "0:00"
    mins, secs = divmod(int(seconds), 60)
    hours, mins = divmod(mins, 60)
    if hours:
        return f"{hours}:{mins:02d}:{secs:02d}"
    return f"{mins}:{secs:02d}"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/info", methods=["POST"])
def get_info():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()

    if not url:
        return jsonify({"error": "Please provide a valid URL."}), 400

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        return jsonify({"error": f"Could not fetch video info: {str(e)}"}), 400

    formats = []
    seen_labels = set()

    # Add best combined video+audio presets
    formats.append({
        "format_id": "bestvideo+bestaudio/best",
        "label": "Best Quality (Video + Audio)"
    })
    formats.append({
        "format_id": "bestaudio/best",
        "label": "Audio Only (Best)"
    })

    # Add specific resolution options
    for f in info.get("formats", []):
        height = f.get("height")
        ext = f.get("ext")
        vcodec = f.get("vcodec")
        acodec = f.get("acodec")

        if vcodec != "none" and height and ext in ("mp4", "webm"):
            has_audio = acodec != "none"
            label = f"{height}p ({ext})" if has_audio else f"{height}p ({ext}, video+bestaudio)"
            if label not in seen_labels:
                seen_labels.add(label)
                fmt_id = f["format_id"] if has_audio else f"{f['format_id']}+bestaudio/best"
                formats.append({
                    "format_id": fmt_id,
                    "label": label,
                    "height": height
                })

    # Sort specific resolutions descending while keeping presets at the top
    presets = formats[:2]
    resolutions = sorted(formats[2:], key=lambda x: x["height"], reverse=True)

    return jsonify({
        "title": info.get("title", "Untitled Video"),
        "channel": info.get("uploader") or info.get("channel") or "Unknown Channel",
        "thumbnail": info.get("thumbnail", ""),
        "duration": format_duration(info.get("duration")),
        "formats": presets + [{"format_id": r["format_id"], "label": r["label"]} for r in resolutions]
    })

@app.route("/api/download")
def download_video():
    url = request.args.get("url", "").strip()
    format_id = request.args.get("format_id", "best").strip()

    if not url:
        return jsonify({"error": "Missing URL parameter."}), 400

    temp_dir = tempfile.mkdtemp()
    output_template = os.path.join(temp_dir, "%(title)s.%(ext)s")
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    ydl_opts = {
        "format": format_id,
        "outtmpl": output_template,
        "merge_output_format": "mp4",
        "ffmpeg_location": ffmpeg_exe,
        "quiet": True,
        "no_warnings": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filepath = ydl.prepare_filename(info)

            # Handle merged extension fallback
            if not os.path.exists(filepath):
                base, _ = os.path.splitext(filepath)
                mp4_path = f"{base}.mp4"
                if os.path.exists(mp4_path):
                    filepath = mp4_path

        @after_this_request
        def cleanup(response):
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
                os.rmdir(temp_dir)
            except OSError:
                pass
            return response

        return send_file(filepath, as_attachment=True)

    except Exception as e:
        return jsonify({"error": f"Download failed: {str(e)}"}), 500


# if __name__ == "__main__":
#     app.run(debug=True, port=5000)