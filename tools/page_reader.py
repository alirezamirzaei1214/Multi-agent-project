"""Page reader tool — fetches a URL and returns its clean main text."""
import requests
from bs4 import BeautifulSoup

import config
from tools.registry import register_tool

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}

WIKI_HEADERS = {
    "User-Agent": "MultiAgentResearchBot/1.0 (educational project; contact: student@example.com)"
}


def read_page(url: str) -> dict:
    """Open a page and return title + main text. Retries with a bot-friendly UA."""
    last_error = None
    resp = None
    for headers in (HEADERS, WIKI_HEADERS):
        try:
            resp = requests.get(url, headers=headers, timeout=20)
            resp.raise_for_status()
            break
        except Exception as e:
            last_error = e
    if resp is None:
        raise last_error

    soup = BeautifulSoup(resp.text, "lxml")

    # remove irrelevant tags
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
        tag.decompose()

    title = soup.title.get_text(strip=True) if soup.title else url
    paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    text = "\n".join(p for p in paragraphs if len(p) > 40)

    if len(text) > config.PAGE_MAX_CHARS:
        text = text[:config.PAGE_MAX_CHARS] + "\n...(text truncated)"

    return {"title": title, "url": url, "text": text}


register_tool(
    "read_page",
    "read one web page; input: url, output: page title and text",
    read_page,
)
