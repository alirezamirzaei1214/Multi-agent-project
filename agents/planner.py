"""Planner agent: breaks a big topic into 3-6 sub-questions."""
import json

from agents.base import BaseAgent
from schemas import SubQuestion


class PlannerAgent(BaseAgent):
    name = "planner"

    def __init__(self):
        super().__init__()

    def plan(self, topic: str) -> list[SubQuestion]:
        raw = self.run(
            f"Topic: {topic}\n\nBreak it into sub-questions. JSON only.",
            temperature=0.2)
        try:
            import llm
            data = llm.parse_json(raw)
            items = data.get("subquestions", []) if isinstance(data, dict) else data
            subs = []
            for item in items:
                q = (item.get("question") or "") if isinstance(item, dict) else str(item)
                if q:
                    subs.append(SubQuestion(id=len(subs) + 1, question=q))
            if subs:
                return subs
        except Exception as e:
            print(f"   [planner parse error] {type(e).__name__}: {str(e)[:100]}")

        # fallback: safe generic sub-questions so the pipeline never dies
        print("   [planner] fallback to default sub-questions")
        return [
            SubQuestion(id=1, question=f"What is {topic}"),
            SubQuestion(id=2, question=f"{topic} applications"),
        ]
