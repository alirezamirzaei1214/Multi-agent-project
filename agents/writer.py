"""Writer agent: turns research findings + analysis into a Markdown report (no JSON)."""
import re

from schemas import ResearchResult, Report
from agents.base import BaseAgent


class WriterAgent(BaseAgent):
    name = "writer"

    def __init__(self):
        super().__init__()

    def _clean_markdown(self, text: str) -> str:
        GRAVE = chr(96) * 3
        text = text.replace(GRAVE + "markdown", "").replace(GRAVE, "")
        return text.strip()

    def _extract_links(self, text: str) -> list:
        seen, links = set(), []
        for m in re.findall(r"\((https?://[^)\s]+)\)", text):
            if m not in seen:
                seen.add(m)
                links.append(m)
        return links

    def _analysis_text(self, analysis: dict) -> str:
        parts = []
        for c in analysis.get("contradictions", []):
            if isinstance(c, dict):
                parts.append(f"CONTRADICTION: {c.get('finding_a', '')} vs {c.get('finding_b', '')} - {c.get('explanation', '')}")
        for g in analysis.get("gaps", []):
            parts.append(f"GAP: {g}")
        for ins in analysis.get("insights", []):
            if isinstance(ins, dict):
                parts.append(f"INSIGHT: {ins.get('text', '')} (sources: {', '.join(ins.get('sources', []))})")
        return "\n".join(parts) if parts else "(no analysis available)"

    def write(self, topic: str, research_results: list[ResearchResult],
              analysis: dict | None = None) -> Report:
        findings_text = ""
        for rr in research_results:
            findings_text += f"\n\n### Sub-question {rr.subquestion_id}: {rr.subquestion}\n"
            if rr.failed:
                findings_text += f"(research failed: {rr.error_message})\n"
            for f in rr.findings:
                findings_text += f"- {f.text}\n  source: [{f.source_title or 'no title'}]({f.source_url})\n"

        analysis_block = self._analysis_text(analysis or {})

        user_prompt = (
            f"Report topic: {topic}\n\nFindings:{findings_text}\n\n"
            f"### Analyst notes (use them in a dedicated section):\n{analysis_block}\n\n"
            "Now write the full report following your instructions. "
            "Remember: output ONLY the Markdown report itself, no JSON, no code fences."
        )
        raw = self.run(user_prompt, temperature=0.3)
        content = self._clean_markdown(raw)
        return Report(topic=topic, content=content, sources=self._extract_links(content))

    def revise(self, report: Report, review) -> Report:
        issues_text = ""
        for i, issue in enumerate(review.issues, 1):
            if isinstance(issue, dict):
                issues_text += f"\n{i}. location: {issue.get('location', '?')}\n"
                issues_text += f"   problem: {issue.get('problem', '?')}\n"
                issues_text += f"   suggestion: {issue.get('suggestion', '?')}\n"
            else:
                issues_text += f"\n{i}. {issue}\n"
        if not review.issues:
            issues_text = "(no specific issues listed - improve structure and completeness)"

        prompt = (
            f"Topic: {report.topic}\n\n"
            f"### Current report:\n{report.content}\n\n"
            f"### Reviewer issues:\n{issues_text}\n\n"
            "Rewrite the full report fixing all issues. "
            "Output ONLY the Markdown report itself, no JSON, no code fences."
        )
        raw = self.run(prompt, temperature=0.3)
        content = self._clean_markdown(raw)
        return Report(topic=report.topic, content=content,
                      sources=self._extract_links(content), version=report.version + 1)
