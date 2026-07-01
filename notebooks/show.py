from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
import csv, os
import duckdb

DB = "/mnt/code/wrkSpec-2/Code/search.Ytd/store/audiobook_ytd_results.duckdb"
con = duckdb.connect(DB)

console = Console()

total = con.execute("SELECT COUNT(*) FROM youtube_search").fetchone()[0]
queries = con.execute("""
    SELECT query, COUNT(*) as cnt,
           MIN(search_time) as first_seen, MAX(search_time) as last_seen
    FROM youtube_search GROUP BY query ORDER BY cnt DESC
""").fetchall()
distinct_queries = len(queries)
last_updated = con.execute("SELECT MAX(search_time) FROM youtube_search").fetchone()[0]

# top-level summary
console.print(Panel(
    f"[bold cyan]Audiobook YTD Search Report[/]\n\n"
    f"Database: [yellow]{DB}[/]\n"
    f"Total results: [bold]{total}[/]\n"
    f"Distinct searches: [bold]{distinct_queries}[/]\n"
    f"Last updated: [bold]{last_updated}[/]",
    box=box.ROUNDED,
    title="Summary",
))

# per-query table
table = Table(title="Results per Query", box=box.SIMPLE)
table.add_column("Query", style="cyan")
table.add_column("Results", justify="right", style="green")
table.add_column("First Seen", style="")
table.add_column("Last Seen", style="")

for q, cnt, first, last in queries:
    table.add_row(q, str(cnt), str(first), str(last))

console.print(table)

# long vs short results
long = con.execute("SELECT COUNT(*) FROM youtube_search WHERE length != 'N/A'").fetchone()[0]
console.print(f"\nResults with duration info: [bold]{long}[/] / {total}")

# files above 2 hours — save to CSV (duration, title)
over2h = con.execute("""
    SELECT length, title
    FROM youtube_search
    WHERE length != 'N/A' AND length > '02:00:00'
    ORDER BY length DESC
""").fetchall()

os.makedirs("/mnt/code/wrkSpec-2/Code/search.Ytd/output", exist_ok=True)
csv_path = "/mnt/code/wrkSpec-2/Code/search.Ytd/output/out.csv"
with open(csv_path, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["duration", "title"])
    w.writerows(over2h)

console.print(f"\nSaved [bold]{len(over2h)}[/] files over 2 hours to [yellow]{csv_path}[/]")
