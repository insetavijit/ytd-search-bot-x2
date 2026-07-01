import argparse
from ytd_search.database import get_connection, setup_db, clean_db, export_csv, print_status
from ytd_search.youtube import search_youtube

def main():
    parser = argparse.ArgumentParser(description="YouTube Search CLI tool backed by DuckDB")
    parser.add_argument("query", nargs="?", type=str, help="The search query")
    parser.add_argument("--clear", action="store_true", help="Clear the DuckDB storage for a fresh session")
    parser.add_argument("--status", action="store_true", help="Show database status (total items and counts by keyword)")
    parser.add_argument("--csv", nargs="?", const="results.csv", metavar="FILE", help="Export DuckDB results to a CSV file in output/ (default: results.csv)")
    parser.add_argument("--max", type=int, default=10, help="Maximum number of results to fetch per search")
    parser.add_argument("--cookies", type=str, metavar="FILE", help="Path to a cookies.txt file to bypass YouTube bot detection and fetch full metadata")
    
    args = parser.parse_args()
    
    conn = get_connection()
    
    if args.clear:
        clean_db(conn)
        
    setup_db(conn)
    
    if args.query:
        search_youtube(args.query, conn, max_results=args.max, cookies_file=args.cookies)
        
    if args.status:
        print_status(conn)
        
    if args.csv:
        export_csv(conn, filename=args.csv)
        
    conn.close()
