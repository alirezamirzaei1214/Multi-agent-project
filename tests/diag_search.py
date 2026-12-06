"""تشخیص اینکه کدام موتور جستجو از شبکه شما کار می‌کند.
اجرا:  python -m tests.diag_search
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    query = "Retrieval-Augmented Generation"

    engines = []
    from tools.web_search import _search_bing, _search_ddg, _search_wikipedia
    engines = [("Bing", _search_bing), ("DuckDuckGo", _search_ddg), ("Wikipedia", _search_wikipedia)]

    for name, func in engines:
        try:
            results = func(query, 3)
            if results:
                print(f"[{name}] ✓ کار می‌کند — {len(results)} نتیجه، اولی: {results[0]['title'][:40]}")
            else:
                print(f"[{name}] ✗ وصل شد ولی ۰ نتیجه داد (احتمالاً کپچا/محدودیت)")
        except Exception as e:
            print(f"[{name}] ✗ ارور: {type(e).__name__}: {str(e)[:80]}")


if __name__ == "__main__":
    main()
