import json, sys
import yt_dlp

url = sys.argv[1] if len(sys.argv) > 1 else "https://www.youtube.com/watch?v=d_EN0bg3KBc"
cookies = sys.argv[2] if len(sys.argv) > 2 else None

ydl_opts = {"quiet": True, "no_warnings": True}
if cookies:
    ydl_opts["cookiefile"] = cookies

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    info = ydl.extract_info(url, download=False)

lang = info.get("language") or info.get("original_language") or "N/A"
print(f"URL: {url}")
print(f"Title: {info.get('title', 'N/A')}")
print(f"Language: {lang}")
print(f"Duration: {info.get('duration_string', info.get('duration', 'N/A'))}")
print(f"Uploader: {info.get('uploader', 'N/A')}")
print(f"Categories: {info.get('categories', 'N/A')}")
print(f"Tags: {info.get('tags', 'N/A')}")
