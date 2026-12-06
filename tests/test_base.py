"""تست دودی مرحله ۱: آیا پایه پروژه درست نصب و وصل شده؟
اجرا:  python -m tests.test_base
"""
import sys
import os

# تا پایتون پوشه پروژه را ببیند
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    print("== تست دودی پایه مشترک ==")

    # 1) config
    import config
    print(f"[1] config ✓  مدل: {config.MODEL_NAME}")

    # 2) schemas
    from schemas import Finding, ReviewResult
    f = Finding(text="تست", source_url="https://example.com")
    r = ReviewResult(approved=True)
    assert f.confidence == "medium" and r.issues == []
    print("[2] schemas ✓")

    # 3) registry
    from tools.registry import register_tool, run_tool
    register_tool("echo", "برمی‌گرداند همان متن", lambda text="": text)
    assert run_tool("echo", text="سلام") == "سلام"
    print("[3] registry ✓")

    # 4) llm — یک درخواست واقعی به مدل
    import llm
    answer = llm.chat("فقط یک کلمه جواب بده.", "۲+۲ چند است؟ فقط عدد.", temperature=0)
    print(f"[4] llm ✓  پاسخ مدل: {answer.strip()[:50]!r}")

    print("\n✅ همه چیز وصل است — مرحله ۱ سالم است.")


if __name__ == "__main__":
    main()
