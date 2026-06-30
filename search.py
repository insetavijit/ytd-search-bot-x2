import yt_dlp
from datetime import datetime
from rich.console import Console
from rich.table import Table

def format_number(num):
    if num == 'N/A' or num is None:
        return 'N/A'
    try:
        num = int(num)
        if num >= 1_000_000:
            return f"{num / 1_000_000:.1f}M"
        elif num >= 1_000:
            return f"{num / 1_000:.1f}K"
        return str(num)
    except:
        return str(num)

def format_duration(seconds):
    if seconds is None or seconds == 'N/A':
        return 'N/A'
    try:
        seconds = int(float(seconds))
        m, s = divmod(seconds, 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d}"
    except (ValueError, TypeError):
        return str(seconds)

def format_date(date_str):
    if not date_str or date_str == 'N/A':
        return 'N/A'
    try:
        # yt-dlp usually returns upload_date as YYYYMMDD
        if len(date_str) == 8 and date_str.isdigit():
            dt = datetime.strptime(date_str, "%Y%m%d")
            return dt.strftime("%Y-%m-%d")
        return date_str
    except Exception:
        return str(date_str)

def search_youtube(query, max_results=10):
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,
        'ignoreerrors': True,
    }
    
    console = Console(width=160)
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        console.print(f"\n[bold cyan]Searching YouTube for '{query}'...[/bold cyan]\n")
        result = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)
        
        if result and 'entries' in result:
            # Create a completely borderless table
            table = Table(box=None, header_style="bold magenta", padding=(0, 2))
            
            table.add_column("Length", justify="right", style="cyan", no_wrap=True)
            table.add_column("Title", style="white", no_wrap=True)
            table.add_column("Upload Date", style="green", no_wrap=True)
            table.add_column("Comments", justify="right", style="yellow", no_wrap=True)
            table.add_column("URL", style="blue", no_wrap=True)
            
            for entry in result['entries']:
                if not entry:
                    continue
                
                raw_duration = entry.get('duration')
                # Try getting numeric duration, else fallback to string, else N/A
                if raw_duration is not None:
                    length = format_duration(raw_duration)
                else:
                    length_str = entry.get('duration_string', 'N/A')
                    # if length_str is something like M:SS, we could parse it, but format_duration handles raw seconds.
                    # If it's already a string, we might just leave it or prepend 00: if it's MM:SS.
                    if ":" in length_str and length_str.count(":") == 1:
                        length = f"00:{length_str}"
                    else:
                        length = length_str
                
                upload_date = format_date(entry.get('upload_date', 'N/A'))
                subs = format_number(entry.get('channel_follower_count', 'N/A'))
                comments = format_number(entry.get('comment_count', 'N/A'))
                title = entry.get('title', 'N/A')
                url = entry.get('url', entry.get('webpage_url', 'N/A'))
                
                # Truncate title to keep the table clean
                if len(title) > 40:
                    title = title[:37] + "..."
                    
                table.add_row(length, title, upload_date, comments, url)
                
            console.print(table)
            console.print()

if __name__ == "__main__":
    search_youtube("gannam Style", max_results=5)
