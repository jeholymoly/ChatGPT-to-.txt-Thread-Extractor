# FILE: parse_json_to_txt.py

import json
from pathlib import Path
from langdetect import detect
from rich import print
import typer

app = typer.Typer()

def sanitize_filename(name: str) -> str:
    return ''.join(c if c.isalnum() else '_' for c in name).strip('_').lower()

def convert_json_to_txt(json_path: str, verbose: bool = True) -> bool:
    json_file = Path(json_path)

    if not json_file.exists():
        if verbose:
            print(f"[red]❌ JSON file not found:[/red] {json_path}")
        return False

    try:
        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        if verbose:
            print(f"[red]❌ Failed to load JSON:[/red] {e}")
        return False

    title = data.get("title", "untitled")
    messages = data.get("messages", [])

    if not messages:
        if verbose:
            print("[yellow]⚠️ No messages found in JSON.[/yellow]")
        return False

    lines = [f"[Thread Title: {title}]", "---"]
    for msg in messages:
        role = msg.get("role", "unknown").capitalize()
        text = msg.get("text", "").strip()
        if text:
            try:
                lang = detect(text)
                lines.append(f"{role}:\n{text} [{lang}]\n")
            except Exception:
                lines.append(f"{role}:\n{text}\n")

    txt_filename = sanitize_filename(title) + ".txt"
    output_dir = Path("output/txt")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / txt_filename

    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write('\n'.join(lines))
        if verbose:
            print(f"✅ Saved TXT to [bold green]{output_path}[/bold green]")
        return True
    except Exception as e:
        if verbose:
            print(f"[red]❌ Failed to write TXT file:[/red] {e}")
        return False

@app.command()
def cli(json_path: str):
    convert_json_to_txt(json_path)

if __name__ == "__main__":
    app()
