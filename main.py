"""Main entry point: run the full multi-agent pipeline for a topic.
Usage:  python main.py "topic"
        python main.py            (default topic)
"""
import sys

from orchestrator import Orchestrator


def main():
    topic = " ".join(sys.argv[1:]).strip() or "Retrieval-Augmented Generation (RAG)"

    print("Multi-agent research and reporting system")
    orch = Orchestrator()
    result = orch.run(topic)

    # orchestrator returns a dict (from memory or a fresh run)
    if isinstance(result, dict):
        content = result.get("content", "")
    else:
        content = result.content

    print("\nReport preview:")
    print("-" * 50)
    print(content[:800])
    print("...(full report saved in outputs/)")


if __name__ == "__main__":
    main()
