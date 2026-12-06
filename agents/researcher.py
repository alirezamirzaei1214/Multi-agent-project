"""Researcher agent: one sub-question -> web search -> read pages -> sourced findings."""
from schemas import Finding, ResearchResult
from agents.base import BaseAgent
from tools.registry import run_tool

import config


class ResearcherAgent(BaseAgent):
    name = "researcher"

    def __init__(self):
        super().__init__()

    def research(self, subquestion_id: int, subquestion: str) -> ResearchResult:
        try:
            # 1) web search
            results = run_tool("web_search", query=subquestion,
                               max_results=config.MAX_SEARCH_RESULTS)[:config.MAX_PAGES_PER_SUBQUESTION]
            if not results:
                return ResearchResult(
                    subquestion_id=subquestion_id, subquestion=subquestion,
                    failed=True, error_message="no search results")

            # 2) read pages
            pages = []
            for r in results:
                try:
                    pages.append(run_tool("read_page", url=r["url"]))
                except Exception:
                    continue

            if not pages:
                return ResearchResult(
                    subquestion_id=subquestion_id, subquestion=subquestion,
                    failed=True, error_message="no page could be read")

            # 3) extract findings with the model
            pages_text = ""
            for i, p in enumerate(pages, 1):
                pages_text += f"\n\n--- Source {i}: {p['title']}\nURL: {p['url']}\n{p['text']}"

            user_prompt = (
                f"Sub-question: {subquestion}\n\nSources text:{pages_text}\n\n"
                "Now extract findings per your instructions. JSON only."
            )
            raw = self.run(user_prompt, temperature=0.1)
            findings = self._parse_findings(raw)

            # retry once with a stronger nudge if empty
            if not findings:
                retry_prompt = (
                    user_prompt
                    + "\n\nYour previous answer was an empty list, but the sources above "
                      "are real. Extract at least 2 findings from this text. JSON only."
                )
                raw = self.run(retry_prompt, temperature=0.1)
                findings = self._parse_findings(raw)

            return ResearchResult(
                subquestion_id=subquestion_id, subquestion=subquestion,
                findings=findings)
        except Exception as e:
            return ResearchResult(
                subquestion_id=subquestion_id, subquestion=subquestion,
                failed=True, error_message=str(e))

    def _parse_findings(self, raw: str) -> list[Finding]:
        try:
            import llm
            data = llm.parse_json(raw)
            if isinstance(data, dict):
                data = data.get("findings", [])
            if not isinstance(data, list):
                print(f"   [parse] JSON is not a list: {type(data).__name__}")
                return []
            findings = []
            for item in data:
                if not isinstance(item, dict):
                    continue
                findings.append(Finding(
                    text=item.get("text", ""),
                    source_url=item.get("source_url", ""),
                    source_title=item.get("source_title", "")))
            return [f for f in findings if f.text]
        except Exception as e:
            print(f"   [parse error] {type(e).__name__}: {str(e)[:120]}")
            return []
