import os, tempfile, shutil
from urllib.parse import urlparse
from flask import Flask, request, send_file, send_from_directory
import yt_dlp

BASE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
ALLOWED = ("tiktok.com", "youtube.com", "youtu.be", "instagram.com",
           "facebook.com", "fb.watch", "twitter.com", "x.com")

@app.get("/")
def home():
    return send_from_directory(BASE, "index.html")

@app.get("/download")
def download():
    data = request.args
    url = str(data.get("url", "")).strip()
    host = urlparse(url).hostname or ""
    if not any(host == d or host.endswith("." + d) for d in ALLOWED):
        return "الرابط غير مدعوم", 400

    folder = tempfile.mkdtemp()
    opts = {
        "outtmpl": os.path.join(folder, "%(id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        # استبعاد نسخة تيك توك التي عليها علامة مائية
        "format": "bestaudio" if data.get("type") == "audio"
                  else "b[ext=mp4][format_id!=download]/b[format_id!=download]",
    }
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            y.download([url])
        name = os.listdir(folder)[0]
        res = send_file(os.path.join(folder, name), as_attachment=True, download_name=name)
        res.call_on_close(lambda: shutil.rmtree(folder, ignore_errors=True))
        return res
    except Exception as e:
        app.logger.error(e)
        shutil.rmtree(folder, ignore_errors=True)
        return "تعذر التحميل. تأكد أن الفيديو عام", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
