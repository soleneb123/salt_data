"""
storage.py

Pipeline: find every PDF in data/raw, extract + parse each one using
extract.py, and write all the resulting invoices to a single JSON file.

Run it with:
    python storage.py
"""

import json
from pathlib import Path

from extract import extract_text, parse_invoice

RAW_DIR = Path("data/raw")
OUTPUT_PATH = Path("data/processed/invoices.json")


def process_all_invoices(raw_dir: Path) -> list[dict]:
    invoices = []

    pdf_paths = sorted(raw_dir.glob("*.pdf"))
    if not pdf_paths:
        print(f"No PDF files found in {raw_dir}")
        return invoices

    for pdf_path in pdf_paths:
        print(f"Processing {pdf_path.name}...")
        try:
            text = extract_text(pdf_path)
            invoice = parse_invoice(text)
            record = invoice.to_dict()
            record["source_file"] = pdf_path.name  # handy for tracing back to the PDF
            invoices.append(record)
        except Exception as e:
            # Don't let one bad PDF kill the whole batch
            print(f"  Failed to process {pdf_path.name}: {e}")

    return invoices


def save_to_json(invoices: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(invoices, f, indent=2, ensure_ascii=False)
    print(f"\nSaved {len(invoices)} invoice(s) to {output_path}")


def main():
    invoices = process_all_invoices(RAW_DIR)
    save_to_json(invoices, OUTPUT_PATH)


if __name__ == "__main__":
    main()