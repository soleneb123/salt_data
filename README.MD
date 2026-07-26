# Invoice Tracker

A small Python project to extract structured data from PDF invoices (starting
with Salt Mobile phone bills), store it, and eventually analyze/graph trends
over time (monthly cost, data usage, etc).

## Project structure

```
invoice-tracker/
├── data/
│   ├── raw/              # original PDF invoices (untouched)
│   └── processed/        # extracted data (JSON/CSV), regenerated from raw/
├── src/
│   ├── extract.py         # PDF -> structured Invoice data
│   ├── storage.py         # save/load extracted data
│   └── analyze.py         # load all invoices, compute stats, plot graphs
├── tests/
│   └── test_extract.py
├── requirements.txt
└── README.md
```

## Setup

1. Clone/download this project and move into it:
   ```bash
   cd invoice-tracker
   ```

2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   ```

3. Activate it:
   - macOS/Linux: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate`

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. When you're done working, deactivate it:
   ```bash
   deactivate
   ```

## Usage

Put a PDF invoice in `data/raw/`, then run:

```bash
python src/extract.py data/raw/your-invoice.pdf
```

Or run with no argument to use the default invoice set in `extract.py`:

```bash
python src/extract.py
```

This prints the extracted fields (invoice number, dates, amount due, data usage, etc.).

## Goals

- Extract raw text from PDF (pdfplumber)
- Extract key fields with regex (invoice number, dates, amount due)
- Extract usage fields (data in Switzerland / abroad)
- Save extracted data to JSON/CSV
- Handle multiple invoices in a folder
- Analyze and graph trends over time
- Unit tests (pytest)