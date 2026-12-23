"""
Scrapes the official GCP article and writes stories to data.py.
Run: python scrape.py
"""
import requests
from bs4 import BeautifulSoup
import json

URL = "https://cloud.google.com/transform/25-of-my-favorite-roi-customer-stories-gen-ai"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"}

def fetch():
    r = requests.get(URL, headers=HEADERS, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script","style","noscript"]): tag.decompose()
    lines = [l.strip() for l in soup.get_text(separator="\n").splitlines() if l.strip()]
    return lines

if __name__ == "__main__":
    lines = fetch()
    print(f"Fetched {len(lines)} lines from GCP article")
    for i, l in enumerate(lines):
        print(f"{i:3}: {l}")
