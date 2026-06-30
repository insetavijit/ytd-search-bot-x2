import duckdb
import os

DB_DIR = 'store'
DB_PATH = os.path.join(DB_DIR, 'ytd_results.duckdb')
OUT_DIR = 'output'

def get_connection():
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
    return duckdb.connect(DB_PATH)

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
