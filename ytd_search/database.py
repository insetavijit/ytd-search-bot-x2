import duckdb
import os

DB_DIR = 'store'
OUT_DIR = 'output'

def get_connection(prefix=None):
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        
    db_filename = f"{prefix}_ytd_results.duckdb" if prefix else "ytd_results.duckdb"
    db_path = os.path.join(DB_DIR, db_filename)
    return duckdb.connect(db_path)

def setup_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS youtube_search (
            url VARCHAR PRIMARY KEY,
            title VARCHAR,
            length VARCHAR,
            upload_date VARCHAR,
            comments VARCHAR,
            query VARCHAR,
            search_time TIMESTAMP
        )
    """)

def clean_db(conn):
    conn.execute("DROP TABLE IF EXISTS youtube_search")
    print("Cleaned the DuckDB storage.")

def save_result(conn, url, title, length, upload_date, comments, query, search_time):
    conn.execute("""
        INSERT INTO youtube_search (url, title, length, upload_date, comments, query, search_time)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (url) DO UPDATE SET
            title = excluded.title,
            length = excluded.length,
            upload_date = excluded.upload_date,
            comments = excluded.comments,
            query = excluded.query,
            search_time = excluded.search_time
    """, (url, title, length, upload_date, comments, query, search_time))

def export_csv(conn, filename="results.csv"):
    if not os.path.exists(OUT_DIR):
        os.makedirs(OUT_DIR)
        
    csv_path = os.path.join(OUT_DIR, os.path.basename(filename))
    conn.execute(f"COPY youtube_search TO '{csv_path}' (HEADER, DELIMITER ',')")
    print(f"Exported all database results to {csv_path}")

def print_status(conn):
    from rich.console import Console
    from rich.table import Table
    
    try:
        total = conn.execute("SELECT COUNT(*) FROM youtube_search").fetchone()[0]
        results = conn.execute("SELECT query, COUNT(*) FROM youtube_search GROUP BY query ORDER BY COUNT(*) DESC").fetchall()
    except duckdb.CatalogException:
        # Table doesn't exist yet
        print("Database is empty or not initialized.")
        return

    console = Console()
    console.print(f"\n[bold cyan]Database Status[/bold cyan]")
    console.print(f"Total items stored: [bold green]{total}[/bold green]\n")
    
    if total > 0:
        table = Table(box=None, header_style="bold magenta", padding=(0, 2))
        table.add_column("Keyword", style="white")
        table.add_column("Items Count", justify="right", style="cyan")
        
        for query, count in results:
            table.add_row(str(query), str(count))
            
        console.print(table)
        console.print()
