import yt_dlp
from datetime import datetime
from rich.console import Console
from rich.table import Table

from ytd_search.utils import format_duration, format_date, format_number
from ytd_search.database import save_result

def search_youtube(query, conn, max_results=10, cookies_file=None, show=False):
    ydl_opts = {
        'quiet': True,
        'extract_flat': False if cookies_file else True,
        'ignoreerrors': True,
    }
    
    if cookies_file:
        ydl_opts['cookiefile'] = cookies_file
    
    console = Console(width=160)
    
    try:
        cached_results = conn.execute(
            "SELECT length, title, upload_date, comments, url FROM youtube_search WHERE query = ? LIMIT ?",
            (query, max_results)
        ).fetchall()
    except Exception:
        cached_results = []
        
    if cached_results and len(cached_results) > 0:
        if show:
            console.print(f"\n[bold green]Loaded from DuckDB cache for '{query}'...[/bold green]\n")
            table = Table(box=None, header_style="bold magenta", padding=(0, 2))
            
            table.add_column("Length", justify="right", style="cyan", no_wrap=True)
            table.add_column("Title", style="white", no_wrap=True)
            table.add_column("Upload Date", style="green", no_wrap=True)
            table.add_column("Comments", justify="right", style="yellow", no_wrap=True)
            table.add_column("URL", style="blue", no_wrap=True)
            
            for row in cached_results:
                title = row[1]
                if len(title) > 40:
                    title = title[:37] + "..."
                table.add_row(str(row[0]), title, str(row[2]), str(row[3]), str(row[4]))
                
            console.print(table)
            console.print()
        return len(cached_results), 'cache'
    
    result_count = 0
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        if show:
            console.print(f"\n[bold cyan]Searching YouTube for '{query}'...[/bold cyan]\n")
        result = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)
        
        if result and 'entries' in result:
            table = Table(box=None, header_style="bold magenta", padding=(0, 2))
            
            table.add_column("Length", justify="right", style="cyan", no_wrap=True)
            table.add_column("Title", style="white", no_wrap=True)
            table.add_column("Upload Date", style="green", no_wrap=True)
            table.add_column("Comments", justify="right", style="yellow", no_wrap=True)
            table.add_column("URL", style="blue", no_wrap=True)
            
            search_time = datetime.now()
            
            for entry in result['entries']:
                if not entry:
                    continue
                
                raw_duration = entry.get('duration')
                if raw_duration is not None:
                    length = format_duration(raw_duration)
                else:
                    length_str = entry.get('duration_string', 'N/A')
                    if ":" in length_str and length_str.count(":") == 1:
                        length = f"00:{length_str}"
                    else:
                        length = length_str
                
                upload_date = format_date(entry.get('upload_date', 'N/A'))
                comments = format_number(entry.get('comment_count', 'N/A'))
                title = entry.get('title', 'N/A')
                url = entry.get('url', entry.get('webpage_url', 'N/A'))
                
                save_result(conn, url, title, length, upload_date, comments, query, search_time)
                
                if show:
                    if len(title) > 40:
                        title = title[:37] + "..."
                        
                    table.add_row(length, title, upload_date, comments, url)
                result_count += 1
                
            if show:
                console.print(table)
                console.print()
            
    return result_count, 'live'
