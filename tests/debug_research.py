"""Step-by-step diagnosis of the researcher pipeline.
Run:  python -m tests.debug_research
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    print("== DEBUG: researcher pipeline ==")

    import tools.web_search   # noqa: F401
    import tools.page_reader  # noqa: F401
    from tools.registry import run_tool

    print("\n1 web_search...")
    results = run_tool("web_search", query="Retrieval-Augmented Generation", max_results=3)
    print(f"    got {len(results)} results")
    for r in results:
        print(f"    - {r['title'][:50]} | {r['url'][:60]}")

    print("\n2 read pages...")
    pages = []
    for r in results:
        try:
            p = run_tool("read_page", url=r["url"])
            pages.append(p)
            print(f"    OK {len(p['text'])} chars: {p['title'][:40]}")
        except Exception as e:
            print(f"    FAIL {r['url'][:50]} -> {type(e).__name__}: {str(e)[:60]}")

    if not pages:
        print("STOP: no pages readable")
        return

    print("\n3 researcher agent (LLM call)...")
    from agents.researcher import ResearcherAgent
    agent = ResearcherAgent()
    rr = agent.research(1, "What is Retrieval-Augmented Generation")
    print(f"    failed={rr.failed} err={rr.error_message}")
    print(f"    findings={len(rr.findings)}")
    for f in rr.findings:
        print(f"    * {f.text[:80]} <- {f.source_url[:50]}")

    print("\n4 raw LLM response check...")
    pages_text = ""
    for i, p in enumerate(pages, 1):
        pages_text += f"\n\n--- Source {i}: {p['title']}\nURL: {p['url']}\n{p['text']}"
    user_prompt = (
        f"Sub-question: What is Retrieval-Augmented Generation\n\nSources text:{pages_text}\n\n"
        "Now extract findings per your instructions. JSON only."
    )
    import llm
    raw = llm.chat(agent.system_prompt, user_prompt, 0.1)
    print(f"    raw length={len(raw)}")
    print("    raw first 400 chars:")
    print("    " + raw[:400].replace("\n", "\n    "))


if __name__ == "__main__":
    main()