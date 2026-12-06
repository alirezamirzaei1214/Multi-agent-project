"""Reviewer agent: checks the report against the findings."""
from schemas import Report, ReviewResult, ResearchResult
from agents.base import BaseAgent


class ReviewerAgent(BaseAgent):
    name = "reviewer"

    def __init__(self):
        super().__init__()

    def review(self, report: Report, research_results: list[ResearchResult]) -> ReviewResult:
        findings_text = ""
        for rr in research_results:
            for f in rr.findings:
                findings_text += f"- {f.text} (source: {f.source_url})\n"

        user_prompt = (
            f"Topic: {report.topic}\n\n"
            f"### Report:\n{report.content}\n\n"
            f"### Documented findings (only allowed sources):\n{findings_text}\n\n"
            "Review the report following your instructions. JSON only."
        )
        raw = self.run(user_prompt, temperature=0.1)
        return self._parse_review(raw)

    def _parse_review(self, raw: str) -> ReviewResult:
        try:
            import llm
            data = llm.parse_json(raw)
            return ReviewResult(
                approved=bool(data.get("approved", False)),
                issues=data.get("issues", []),
                summary=data.get("summary", ""))
        except Exception as e:
            print(f"   [review parse error] {type(e).__name__}: {str(e)[:120]}")
            return ReviewResult(approved=False, issues=[],
                                summary="Reviewer output was not parseable; revision needed")
