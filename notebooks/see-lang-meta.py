import sys
import os
import httpx
import re

# Simple function to load .env without external dependencies
def load_env(filepath=".env"):
    if os.path.exists(filepath):
        with open(filepath) as f:
            for line in f:
                if "=" in line and not line.strip().startswith("#"):
                    key, val = line.strip().split("=", 1)
                    os.environ[key.strip()] = val.strip()

def extract_video_id(url):
    # Extracts the 11-character video ID from common YouTube URL formats
    match = re.search(r"(?:v=|\/|youtu\.be\/)([0-9A-Za-z_-]{11})", url)
    return match.group(1) if match else url

def main():
    # Look for .env in the parent directory (project root)
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    load_env(env_path)
    
    api_key = os.environ.get("YOUTUBE_API_KEY")
    if not api_key:
        print("Error: YOUTUBE_API_KEY not found in .env file")
        sys.exit(1)
        
    url = sys.argv[1] if len(sys.argv) > 1 else "https://www.youtube.com/watch?v=d_EN0bg3KBc"
    video_id = extract_video_id(url)
    
    # EFFICIENT API CALL: We only request the parts we strictly need (snippet, contentDetails)
    # snippet: contains title, channelTitle, defaultAudioLanguage, defaultLanguage, tags, categoryId
    # contentDetails: contains duration
    api_url = f"https://www.googleapis.com/youtube/v3/videos"
    params = {
        "part": "snippet,contentDetails",
        "id": video_id,
        "key": api_key
    }
    
    print(f"Fetching metadata for Video ID: {video_id} via YouTube Data API...")
    with httpx.Client() as client:
        response = client.get(api_url, params=params)
        
    if response.status_code != 200:
        print(f"API Error: {response.status_code} - {response.text}")
        sys.exit(1)
        
    data = response.json()
    if not data.get("items"):
        print(f"No video found for ID: {video_id}")
        sys.exit(1)
        
    item = data["items"][0]
    snippet = item.get("snippet", {})
    content_details = item.get("contentDetails", {})
    
    # YouTube API provides defaultLanguage and/or defaultAudioLanguage
    lang = snippet.get("defaultAudioLanguage") or snippet.get("defaultLanguage") or "N/A"
    
    print("-" * 40)
    print(f"URL: {url}")
    print(f"Title: {snippet.get('title', 'N/A')}")
    print(f"Language: {lang}")
    print(f"Duration (ISO 8601): {content_details.get('duration', 'N/A')}")
    print(f"Channel Name: {snippet.get('channelTitle', 'N/A')}")
    print(f"Category ID: {snippet.get('categoryId', 'N/A')}")
    # Print the first 5 tags to save space
    tags = snippet.get('tags', [])
    print(f"Tags: {tags[:5]} {'...' if len(tags) > 5 else ''}")

if __name__ == "__main__":
    main()
