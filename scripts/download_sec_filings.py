import requests
from pathlib import Path

# Replace with your actual email
USER_AGENT = "enterprise-rag-learning-project pavantejareddy2003@gmail.com"

TICKERS = [
    "AAPL",
    "MSFT",
    "META",
    "NVDA",
    "AMZN",
    "GOOGL",
    "TSLA",
    "NFLX",
    "CRM",
    "ORCL",
]

FILING_TYPE = "10-K"
NUM_FILINGS_PER_COMPANY = 3
OUTPUT_DIR = Path("data/raw/sec_filings")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": USER_AGENT
}


def get_company_tickers():
    url = "https://www.sec.gov/files/company_tickers.json"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.json()


def find_cik_for_ticker(ticker, company_data):
    ticker = ticker.upper()

    for company in company_data.values():
        if company["ticker"].upper() == ticker:
            return str(company["cik_str"]).zfill(10)

    raise ValueError(f"Could not find CIK for ticker: {ticker}")


def get_recent_filings(cik, filing_type, limit=3):
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"

    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()

    data = response.json()
    recent_filings = data["filings"]["recent"]

    filings = []

    for i, form in enumerate(recent_filings["form"]):
        if form == filing_type:
            filings.append({
                "accession_number": recent_filings["accessionNumber"][i],
                "primary_document": recent_filings["primaryDocument"][i],
                "filing_date": recent_filings["filingDate"][i],
            })

        if len(filings) >= limit:
            break

    return filings


def download_filing(ticker, cik, filing):
    accession_no_dashes = filing["accession_number"].replace("-", "")

    filing_url = (
        f"https://www.sec.gov/Archives/edgar/data/"
        f"{int(cik)}/{accession_no_dashes}/{filing['primary_document']}"
    )

    response = requests.get(filing_url, headers=HEADERS)
    response.raise_for_status()

    filename = f"{ticker}_{FILING_TYPE}_{filing['filing_date']}.html"

    file_path = OUTPUT_DIR / filename

    file_path.write_text(response.text, encoding="utf-8")

    print(f"✓ Downloaded {filename}")


def main():
    print("Starting SEC filing download...\n")

    company_data = get_company_tickers()

    for ticker in TICKERS:
        try:
            print(f"Processing {ticker}...")

            cik = find_cik_for_ticker(ticker, company_data)

            filings = get_recent_filings(
                cik=cik,
                filing_type=FILING_TYPE,
                limit=NUM_FILINGS_PER_COMPANY
            )

            for filing in filings:
                download_filing(ticker, cik, filing)

        except Exception as e:
            print(f"✗ Error processing {ticker}: {e}")

    print("\nDownload complete.")

if __name__ == "__main__":
    main()