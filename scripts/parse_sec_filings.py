from pathlib import Path
from bs4 import BeautifulSoup

RAW_DIR = Path("data/raw/sec_filings")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def clean_html_file(file_path):
    html = file_path.read_text(encoding="utf-8", errors="ignore")

    soup = BeautifulSoup(html, "lxml")

    # Remove scripts, styles, hidden XBRL sections
    for tag in soup(["script", "style", "ix:header"]):
        tag.decompose()

    text = soup.get_text(separator="\n")

    # Remove empty lines and extra spaces
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            lines.append(line)

    clean_text = "\n".join(lines)

    return clean_text


def main():
    html_files = list(RAW_DIR.glob("*.html"))

    print(f"Found {len(html_files)} raw SEC filing files.")

    for file_path in html_files:
        print(f"Processing {file_path.name}...")

        clean_text = clean_html_file(file_path)

        output_file = PROCESSED_DIR / file_path.with_suffix(".txt").name
        output_file.write_text(clean_text, encoding="utf-8")

        print(f"Saved: {output_file}")

    print("Parsing complete.")


if __name__ == "__main__":
    main()