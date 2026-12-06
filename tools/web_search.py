"""Web search tool — three engines in order: Wikipedia (accurate) -> Bing -> DuckDuckGo."""
import base64
import re
import requests
from urllib.parse import urlparse, parse_qs, unquote
from bs4 import BeautifulSoup

from tools.registry import register_tool

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

WIKI_HEADERS = {
    "User-Agent": "MultiAgentResearchBot/1.0 (educational project; contact: student@example.com)"
}


def _clean_link(href: str) -> str:
    """Convert search-engine redirect links to the real target URL."""
    if "uddg=" in href:
        return unquote(parse_qs(urlparse(href).query).get("uddg", [href])[0])
    if "bing.com/ck/a" in href:
        u = parse_qs(urlparse(href).query).get("u", [""])[0]
        if u.startswith("a1"):
            try:
                padded = u[2:] + "=" * (-len(u[2:]) % 4)
                return base64.urlsafe_b64decode(padded).decode("utf-8", "ignore")
            except Exception:
                return href
    return href


def _search_wikipedia(query: str, max_results: int) -> list[dict]:
    """Official Wikipedia API — accurate and stable."""
    resp = requests.get(
        "https://en.wikipedia.org/w/api.php",
        params={"action": "query", "list": "search", "srsearch": query,
                "format": "json", "srlimit": max_results},
        headers=WIKI_HEADERS, timeout=20)
    resp.raise_for_status()
    results = []
    for item in resp.json().get("query", {}).get("search", []):
        snippet = re.sub(r"<[^>]+>", "", item.get("snippet", ""))
        results.append({
            "title": item.get("title", ""),
            "url": f"https://en.wikipedia.org/?curid={item['pageid']}",
            "snippet": snippet,
        })
    return results


def _search_bing(query: str, max_results: int) -> list[dict]:
    resp = requests.post("https://www.bing.com/search", data={"q": query},
                         headers=HEADERS, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")
    results = []
    for item in soup.select("li.b_algo"):
        a = item.select_one("h2 a")
        if not a or not a.get("href"):
            continue
        snippet = item.select_one(".b_caption p")
        results.append({
            "title": a.get_text(strip=True),
            "url": _clean_link(a["href"]),
            "snippet": snippet.get_text(strip=True) if snippet else "",
        })
        if len(results) >= max_results:
            break
    return results


def _search_ddg(query: str, max_results: int) -> list[dict]:
    resp = requests.post("https://html.duckduckgo.com/html/", data={"q": query},
                         headers=HEADERS, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")
    results = []
    for item in soup.select("div.result"):
        a = item.select_one("a.result__a")
        if not a or not a.get("href"):
            continue
        snippet = item.select_one("a.result__snippet")
        results.append({
            "title": a.get_text(strip=True),
            "url": _clean_link(a["href"]),
            "snippet": snippet.get_text(strip=True) if snippet else "",
        })
        if len(results) >= max_results:
            break
    return results


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """Try engines in order: Wikipedia -> Bing -> DuckDuckGo; return first that works."""
    for engine in (_search_wikipedia, _search_bing, _search_ddg):
        try:
            results = engine(query, max_results)
            if results:
                return results
        except Exception:
            continue
    return []


register_tool(
    "web_search",
    "web search; input: query, output: list of results with title and url",
    web_search,
)
