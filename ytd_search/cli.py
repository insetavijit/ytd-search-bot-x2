import argparse
import time
from ytd_search.database import get_connection, setup_db, clean_db, export_csv, print_status
from ytd_search.youtube import search_youtube

def main():
    parser = argparse.ArgumentParser(description="YouTube Search CLI tool backed by DuckDB")
    parser.add_argument("query", nargs="?", type=str, help="The search query")
    parser.add_argument("--prefix", type=str, help="Prefix for the DuckDB file to isolate batch results")
    parser.add_argument("--show", action="store_true", help="Print search results table to stdio")
    parser.add_argument("--clear", action="store_true", help="Clear the DuckDB storage for a fresh session")
    parser.add_argument("--status", action="store_true", help="Show database status (total items and counts by keyword)")
    parser.add_argument("--csv", nargs="?", const="results.csv", metavar="FILE", help="Export DuckDB results to a CSV file in output/ (default: results.csv)")
    parser.add_argument("--max", type=int, default=10, help="Maximum number of results to fetch per search")
    parser.add_argument("--cookies", type=str, metavar="FILE", help="Path to a cookies.txt file to bypass YouTube bot detection and fetch full metadata")
    
    args = parser.parse_args()
    
    if not args.prefix:
        args.prefix = f"search_{int(time.time())}"
        print(f"Notice: No prefix provided. Database isolated as store/{args.prefix}_ytd_results.duckdb")
        
    conn = get_connection(prefix=args.prefix)
    
    if args.clear:
        clean_db(conn)
        
    setup_db(conn)
    
    if args.query:
        search_youtube(args.query, conn, max_results=args.max, cookies_file=args.cookies, show=args.show)
        
    if args.status:
        print_status(conn)
        
    if args.csv:
        csv_filename = args.csv
        if csv_filename == "results.csv" and args.prefix:
            csv_filename = f"{args.prefix}_results.csv"
        export_csv(conn, filename=csv_filename)
        
    conn.close()
