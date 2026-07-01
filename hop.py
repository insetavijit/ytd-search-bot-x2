import argparse
import json
import os
import sys
import time

# Ensure we can import ytd_search if hop.py is run directly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ytd_search.database import get_connection, setup_db
from ytd_search.youtube import search_youtube

def main():
    parser = argparse.ArgumentParser(description="Hop through a list of books and search YouTube for them.")
    parser.add_argument("--limit", type=str, default="1", help="Limit the number of entries to process (e.g., 5 or 'all')")
    parser.add_argument("--prefix", type=str, help="Prefix for the DuckDB file to isolate batch results")
    parser.add_argument("--show", action="store_true", help="Print search results table and progress messages")
    parser.add_argument("--file", type=str, default="list.json", help="Path to the JSON list file")
    parser.add_argument("--max", type=int, default=10, help="Maximum number of results to fetch per search")
    parser.add_argument("--cookies", type=str, metavar="FILE", help="Path to a cookies.txt file")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.file):
        print(f"Error: File '{args.file}' not found.")
        return
        
    with open(args.file, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            print(f"Error: Failed to parse '{args.file}'. Ensure it is valid JSON.")
            return
            
    if args.limit.lower() != "all":
        try:
            limit_val = int(args.limit)
            data = data[:limit_val]
        except ValueError:
            print(f"Error: Invalid limit '{args.limit}'. Must be a number or 'all'.")
            return
        
    query_prefix = args.prefix
    if not args.prefix:
        args.prefix = f"hop_{int(time.time())}"
        print(f"Notice: No prefix provided. Database isolated as store/{args.prefix}_ytd_results.duckdb")
        
    conn = get_connection(prefix=args.prefix)
    setup_db(conn)
    
    total = len(data)
    for index, item in enumerate(data, start=1):
        if "title" in item and "author" in item:
            query = f"{item['title']} by {item['author']}"
            if query_prefix:
                query = f"{query_prefix} {query}"
                
            if args.show:
                print(f"\n[{index}/{total}] Hopping to: {query}")
            count, source = search_youtube(query, conn, max_results=args.max, cookies_file=args.cookies, show=args.show)
            print(f"( {query} | {count} | from {source} )")
        else:
            if args.show:
                print(f"\n[{index}/{total}] Skipping invalid entry: {item}")
            
    conn.close()
    if args.show:
        print("\nFinished hopping through the list!")

if __name__ == "__main__":
    main()
