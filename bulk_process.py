# FILE: bulk_process.py

import subprocess
from pathlib import Path
import typer
import json
from datetime import datetime
from rich import print
from parse_json_to_txt import convert_json_to_txt  # ✅ Direct import

app = typer.Typer()

def timestamp() -> str:
    """Return a formatted timestamp string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@app.command()
def run(urls_file: str = "input/urls.txt"):
    input_path = Path(urls_file)
    json_dir = Path("output/json")
    txt_dir = Path("output/txt")
    logs_dir = Path("output/logs")
    failed_log = logs_dir / "failed_links.log"        # ✅ .log extension
    error_log = logs_dir / "terminal_anomaly.log"     # ✅ .log extension

    json_dir.mkdir(parents=True, exist_ok=True)
    txt_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    failed_log.touch()
    error_log.touch()

    with open(input_path, "r", encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]

    for url in urls:
        print(f"\n🌐 Scraping: {url}")
        try:
            result = subprocess.run(
                ["node", "scraper/scrapeThread.js", url],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
            )
        except Exception as e:
            print(f"[red]❌ Subprocess failed:[/red] {e}")
            with failed_log.open("a", encoding="utf-8") as log:
                log.write(f"[{timestamp()}] {url} — Subprocess error\n")
            with error_log.open("a", encoding="utf-8") as elog:
                elog.write(f"\n[{timestamp()}] --- Subprocess ERROR for {url} ---\n{e}\n")
                elog.write("------------------------\n")
            continue

        print(result.stdout)

        json_path = None
        scraper_failed = False

        # 🔎 Parse scraper output
        for line in result.stdout.splitlines():
            if "Saved thread to" in line:
                json_path = line.split("Saved thread to")[-1].strip()
                break
            if "❌ Failed to scrape" in line:
                scraper_failed = True

        if scraper_failed:
            print("[red]❌ Scraper reported a failure.[/red]")
            with failed_log.open("a", encoding="utf-8") as log:
                log.write(f"[{timestamp()}] {url} — Scraper failure\n")
            with error_log.open("a", encoding="utf-8") as elog:
                elog.write(f"\n[{timestamp()}] --- SCRAPER FAILURE for {url} ---\n")
                elog.write(result.stdout or "")
                if result.stderr:
                    elog.write("\n[stderr]\n")
                    elog.write(result.stderr)
                elog.write("\n------------------------\n")
            continue

        if not json_path:
            print("[yellow]⚠️  Scraper did not return a saved JSON path. Likely scraper or network issue.[/yellow]")
            with failed_log.open("a", encoding="utf-8") as log:
                log.write(f"[{timestamp()}] {url} — No JSON path in scraper output\n")
            with error_log.open("a", encoding="utf-8") as elog:
                elog.write(f"\n[{timestamp()}] --- UNKNOWN SCRAPER OUTPUT for {url} ---\n")
                elog.write(result.stdout or "")
                if result.stderr:
                    elog.write("\n[stderr]\n")
                    elog.write(result.stderr)
                elog.write("\n------------------------\n")
            continue

        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                title = data.get("title", "untitled")
                count = len(data.get("messages", []))
                print(f"🧠 Thread title: {title}")
                print(f"💬 Messages extracted: {count}")
        except Exception as e:
            print(f"[red]❌ Failed to read JSON:[/red] {e}")
            with failed_log.open("a", encoding="utf-8") as log:
                log.write(f"[{timestamp()}] {url} — JSON read error\n")
            with error_log.open("a", encoding="utf-8") as elog:
                elog.write(f"\n[{timestamp()}] --- JSON READ ERROR for {url} ---\n{e}\n")
                elog.write("------------------------\n")
            continue

        print(f"📄 Converting to TXT: {json_path}")
        try:
            success = convert_json_to_txt(json_path)
            if not success:
                print("[yellow]⚠️ TXT conversion had issues[/yellow]")
                with failed_log.open("a", encoding="utf-8") as log:
                    log.write(f"[{timestamp()}] {url} — TXT conversion failed\n")
                with error_log.open("a", encoding="utf-8") as elog:
                    elog.write(f"\n[{timestamp()}] --- TXT CONVERSION FAILED for {url} ---\n")
                    elog.write(f"File: {json_path}\n")
                    elog.write("------------------------\n")
        except Exception as e:
            print(f"[red]❌ TXT conversion error:[/red] {e}")
            with failed_log.open("a", encoding="utf-8") as log:
                log.write(f"[{timestamp()}] {url} — TXT conversion error: {e}\n")
            with error_log.open("a", encoding="utf-8") as elog:
                elog.write(f"\n[{timestamp()}] --- TXT CONVERSION ERROR for {url} ---\n{e}\n")
                elog.write("------------------------\n")

    print("\n✅ All threads processed.")

if __name__ == "__main__":
    app()
