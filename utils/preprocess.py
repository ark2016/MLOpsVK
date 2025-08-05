import re, requests
from bs4 import BeautifulSoup 

TAG_RE = re.compile(r"\s+")

def fetch_html(url: str, timeout: float = 8) -> str:
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r.text

def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "html5lib")
    [s.extract() for s in soup(["script", "style", "noscript"])]
    text = soup.get_text(" ", strip=True)        # BS уже даёт «видимый» текст :contentReference[oaicite:0]{index=0}
    return TAG_RE.sub(" ", text)

def process_url(url: str) -> str:
    return extract_text(fetch_html(url))

