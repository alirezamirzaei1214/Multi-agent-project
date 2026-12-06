"""Stage 4 tests: planner, analyst, calculator, memory.
Run:  python -m tests.test_stage4
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    print("== Stage 4 tests ==")

    # 1) calculator (no LLM needed)
    import tools.calculator  # noqa: F401
    from tools.registry import run_tool
    r = run_tool("calculate", expression="(120/1500)*100")
    assert r["ok"] and abs(r["result"] - 8.0) < 0.001, f"calculator broken: {r}"
    r2 = run_tool("calculate", expression="__import__('os')")
    assert not r2["ok"], "calculator must reject non-math input"
    print("[1] calculator OK  (120/1500)*100 =", r["result"])

    # 2) memory (no LLM needed)
    import memory
    memory.save_report("Test Topic XYZ", {"topic": "Test Topic XYZ", "content": "hello", "sources": [], "version": 1})
    found = memory.find_similar("test topic xyz!")
    assert found and found["report"]["content"] == "hello", "memory lookup failed"
    print("[2] memory OK  saved and found a test report")

    # 3) planner (LLM call)
    from agents.planner import PlannerAgent
    subs = PlannerAgent().plan("Retrieval-Augmented Generation")
    assert len(subs) >= 2, f"planner returned {len(subs)} sub-questions"
    print(f"[3] planner OK  {len(subs)} sub-questions:")
    for sq in subs:
        print(f"    {sq.id}. {sq.question}")

    # 4) analyst (LLM call) with fake findings
    from agents.analyst import AnalystAgent
    from schemas import ResearchResult, Finding
    fake = ResearchResult(subquestion_id=1, subquestion="test", findings=[
        Finding(text="RAG reduces hallucination", source_url="https://a.com"),
        Finding(text="RAG has no effect on hallucination", source_url="https://b.com"),
    ])
    analysis = AnalystAgent().analyze("RAG", [fake])
    print(f"[4] analyst OK  contradictions: {len(analysis['contradictions'])} "
          f"gaps: {len(analysis['gaps'])} insights: {len(analysis['insights'])}")

    print("\nStage 4 components are healthy.")


if __name__ == "__main__":
    main()
