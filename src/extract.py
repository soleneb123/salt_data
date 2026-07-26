"""
extract.py

Stage 1: Read a PDF and print its raw text.
Stage 2: Pull specific fields out of that text using regex.
Stage 3: Store those fields in a structured Invoice object.

Run it either way:
    python extract.py (uses DEFAULT_PDF below)
    python extract.py data/raw/some-other-invoice.pdf (uses that file instead)

"""

import re
import sys
from pathlib import Path
import pdfplumber

DEFAULT_PDF = Path("data/raw/26030001580900.pdf")

# --- Stage 3: define the shape of the data we want to end up with -------

class Invoice:
    def __init__(self, invoice_number, invoice_date, amount_due, due_date, 
                 internet_ch, internet_foreign, 
                 calls_ch_duration, calls_foreign_duration, calls_foreign_cost):
        self.invoice_number = invoice_number
        self.invoice_date = invoice_date
        self.amount_due = amount_due
        self.due_date = due_date
        self.internet_ch = internet_ch
        self.internet_foreign = internet_foreign
        self.calls_ch_duration = calls_ch_duration
        self.calls_foreign_duration = calls_foreign_duration
        self.calls_foreign_cost = calls_foreign_cost

    def __repr__(self):
        # Controls how the object prints, e.g. when you do print(invoice)
        return (
            f"Invoice(invoice_number={self.invoice_number!r}, "
            f"invoice_date={self.invoice_date!r}, "
            f"amount_due={self.amount_due!r}, "
            f"due_date={self.due_date!r}, "
            f"internet_ch={self.internet_ch!r}, "
            f"internet_foreign={self.internet_foreign!r}, "
            f"calls_ch_duration={self.calls_ch_duration!r}, "
            f"calls_foreign_duration={self.calls_foreign_duration!r}, "
            f"calls_foreign_cost={self.calls_foreign_cost!r})"
        )

    def to_dict(self) -> dict:
        # Turns the object into a plain dict, ready for json.dump
        return {
            "invoice_number": self.invoice_number,
            "invoice_date": self.invoice_date,
            "amount_due": self.amount_due,
            "due_date": self.due_date,
            "internet_ch": self.internet_ch,
            "internet_foreign": self.internet_foreign,
            "calls_ch_duration": self.calls_ch_duration,
            "calls_foreign_duration": self.calls_foreign_duration,
            "calls_foreign_cost": self.calls_foreign_cost,
        }
    
# --- Stage 1: get raw text out of the PDF --------------------------------

def extract_text(pdf_path: Path) -> str:
    full_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            full_text += page_text + "\n"
    return full_text.replace("’", "'")  # normalize curly apostrophes to straight ones


# --- Stage 2: pull specific fields out of that text -----------------------

def find_invoice_number(text: str) -> float | None:
    # Looks for "Numéro de facture" followed by digits
    match = re.search(r"Num[ée]ro de facture\s+(\d+)", text)
    return float(match.group(1)) if match else None

def find_invoice_date(text: str) -> str | None:
    # Looks for "Date de facturation" followed by a date like 02.04.2026
    match = re.search(r"Date de facturation\s+(\d{2}\.\d{2}\.\d{4})", text)
    return match.group(1) if match else None

def find_amount_due(text: str) -> float | None:
    # Looks for "Montant à régler" followed by "CHF" and a number
    match = re.search(r"Montant [àa] r[ée]gler.*?CHF\s+([\d.]+)", text)
    return float(match.group(1)) if match else None

def find_due_date(text: str) -> str | None:
    # Looks for "jusqu'au" followed by a date
    match = re.search(r"jusqu.{1,3}au\s+(\d{2}\.\d{2}\.\d{4})", text)
    return match.group(1) if match else None

def find_internet_ch(text: str) -> float | None:
    # Looks for "Internet en Suisse" followed by a number and "GB"
    match = re.search(r"Internet en Suisse\s+([\d.]+)\s*GB", text)
    return float(match.group(1)) if match else None

def find_internet_foreign(text: str) -> float | None:
    # Looks for "Internet depuis l'étranger" followed by a number and "MB"
    match = re.search(r"Internet depuis l'étranger\s+([\d.]+)\s*MB", text)
    return float(match.group(1)) if match else None

def find_calls_ch_duration(text: str) -> float | None:
    # Looks for "Appels en Suisse" followed by a duration
    match = re.search(r"Appels en Suisse\s+([\d:]+)", text)
    return match.group(1) if match else None

def find_calls_foreign(text: str):
    # Looks for "Appels vers l'étranger" followed by duration AND cost on the same line
    match = re.search(r"Appels vers l'étranger\s+([\d:]+)\s+([\d.]+)", text)
    if match:
        return match.group(1), match.group(2)  # (duration, cost)
    return None, None


def parse_invoice(text: str) -> Invoice:
    # Take raw PDF text and turn it into a structured Invoice.
    # Use the path given on the command line if there is one, otherwise fall back to DEFAULT_PDF

    return Invoice(
        invoice_number=find_invoice_number(text),
        invoice_date=find_invoice_date(text),
        amount_due=find_amount_due(text),
        due_date=find_due_date(text),
        internet_ch=find_internet_ch(text),
        internet_foreign=find_internet_foreign(text),
        calls_ch_duration=find_calls_ch_duration(text),
        calls_foreign_duration=find_calls_foreign(text)[0],
        calls_foreign_cost=find_calls_foreign(text)[1]
    )


# --- Entry point: run this file directly to test it ------------------------
 
def main():
    # Use the path given on the command line if there is one,
    # otherwise fall back to DEFAULT_PDF
    if len(sys.argv) == 2:
        pdf_path = Path(sys.argv[1])
    else:
        pdf_path = DEFAULT_PDF
 
    if not pdf_path.exists():
        print(f"File not found: {pdf_path}")
        sys.exit(1)
 
    text = extract_text(pdf_path)
    invoice = parse_invoice(text)
 
    print(invoice)
    print()
    print("Invoice Number:", invoice.invoice_number)
    print("Invoice Date:", invoice.invoice_date)
    print("Amount Due:", invoice.amount_due, "CHF")
    print("Due Date:", invoice.due_date)
    print("Internet in Switzerland:", invoice.internet_ch, "GB")
    print("Internet from Abroad:", invoice.internet_foreign, "MB")
    print("Calls in Switzerland Duration:", invoice.calls_ch_duration)
    print("Calls from Abroad Duration:", invoice.calls_foreign_duration)
    print("Calls from Abroad Cost:", invoice.calls_foreign_cost, "CHF")


if __name__ == "__main__":
    main()
