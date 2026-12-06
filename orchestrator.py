"""Orchestrator v2: full 5-agent pipeline with memory.
memory check -> planner -> research -> analyst -> writer -> review loop -> save."""
import json
import os
import time

from agents.planner import PlannerAgent
from agents.researcher import ResearcherAgent
from agents.analyst import AnalystAgent
from agents.writer import WriterAgent
from agents.reviewer import ReviewerAgent

import tools.web_search   # noqa: F401 - registers tools
import tools.page_reader  # noqa: F401
import tools.calculator   # noqa: F401

import memory
import config


class Orchestrator:
    def __init__(self):
        self.planner = PlannerAgent()
        self.researcher = ResearcherAgent()
        self.analyst = AnalystAgent()
        self.writer = WriterAgent()
        self.reviewer = ReviewerAgent()

    def run(self, topic: str) -> dict:
        print(f"\n{'='*50}\nTOPIC: {topic}\n{'='*50}")

        # ---------- stage 0: memory check ----------
        cached = memory.find_similar(topic)
        # only trust cache if it looks like a healthy report
        if cached:
            c = cached["report"].get("content", "")
            bad_cache = (not c.strip()
                         or c.strip().startswith("{")
                         or "http" not in c)
            if bad_cache:
                print("   (cached report was broken -> re-researching)")
                cached = None
        if cached:
            print("\n[STAGE 0] found a previous report for this topic in memory!")
            report = cached["report"]
            report["content"] += (
                f"\n\n> (from memory, researched on {cached['created_at']})")
            print(f"   reused saved report ({cached['created_at']})")
            return report

        # ---------- stage 1: planner ----------
        print("\n[STAGE 1] planner is breaking the topic into sub-questions...")
        subquestions = self.planner.plan(topic)
        for sq in subquestions:
            print(f"   {sq.id}. {sq.question}")

        # ---------- stage 2: research ----------
        print("\n[STAGE 2] researcher started...")
        research_results = []
        for sq in subquestions:
            print(f"   -> sub-question {sq.id}: {sq.question}")
            rr = self.researcher.research(sq.id, sq.question)
            status = f"{len(rr.findings)} findings" if not rr.failed else f"failed: {rr.error_message}"
            print(f"   OK: {status}")
            research_results.append(rr)

        # ---------- stage 3: analyst ----------
        print("\n[STAGE 3] analyst is analyzing findings...")
        analysis = self.analyst.analyze(topic, research_results)
        print(f"   contradictions: {len(analysis['contradictions'])} | "
              f"gaps: {len(analysis['gaps'])} | insights: {len(analysis['insights'])}")

        # ---------- stage 4: writer ----------
        print("\n[STAGE 4] writer wrote the report...")
        report = self.writer.write(topic, research_results, analysis)
        print(f"   version 1 done ({len(report.content)} chars)")

        # ---------- stage 5: review loop ----------
        for round_num in range(1, config.MAX_REVIEW_ROUNDS + 1):
            print(f"\n[STAGE 5] reviewer - round {round_num}...")
            review = self.reviewer.review(report, research_results)
            ok = "YES" if review.approved else "NO"
            print(f"   approved: {ok} | issues: {len(review.issues)}")
            if review.summary:
                print(f"   summary: {review.summary[:100]}")

            if review.approved:
                break

            print("\n   writer is revising the report...")
            report = self.writer.revise(report, review)
            print(f"   version {report.version} done")

        # ---------- save ----------
        report.version = round_num
        path = self._save_report(report)
        memory.save_report(topic, {
            "topic": report.topic,
            "content": report.content,
            "sources": report.sources,
            "version": report.version,
        })
        print(f"\n{'='*50}")
        print(f"DONE! final report ({report.version} review rounds)")
        print(f"saved to: {path}")
        print(f"memory: {memory.stats()}")
        print(f"{'='*50}")
        return {"topic": report.topic, "content": report.content,
                "sources": report.sources, "version": report.version}

    def _save_report(self, report) -> str:
        safe = "".join(c for c in report.topic if c.isalnum() or c in " _-").strip()[:40]
        stamp = time.strftime("%Y%m%d_%H%M%S")
        path = os.path.join(config.OUTPUTS_DIR, f"report_{safe}_{stamp}.md")

        with open(path, "w", encoding="utf-8") as f:
            f.write(report.content)
            if report.sources:
                f.write("\n\n---\n\n## Sources\n")
                for s in report.sources:
                    f.write(f"- {s}\n")
        return path
