"""Analyst agent: finds contradictions, gaps and key insights across all findings."""
from agents.base import BaseAgent
from schemas import ResearchResult


class AnalystAgent(BaseAgent):
    name = "analyst"

    def __init__(self):
        super().__init__()

    def analyze(self, topic: str, research_results: list[ResearchResult]) -> dict:
        findings_text = ""
        for rr in research_results:
            for f in rr.findings:
                findings_text += f"- {f.text} (source: {f.source_url})\n"

        raw = self.run(
            f"Topic: {topic}\n\nAll findings:\n{findings_text}\n\nAnalyze. JSON only.",
            temperature=0.2)
        try:
            import llm
            data = llm.parse_json(raw)
            return {
                "contradictions": data.get("contradictions", []),
                "gaps": data.get("gaps", []),
                "insights": data.get("insights", []),
            }
        except Exception as e:
            print(f"   [analyst parse error] {type(e).__name__}: {str(e)[:100]}")
            return {"contradictions": [], "gaps": [], "insights": []}
