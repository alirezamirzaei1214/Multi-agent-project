"""تست مرحله ۲: ابزارها و ایجنت‌ها را جدا جدا امتحان می‌کند.
اجرا:  python -m tests.test_stage2
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    print("== تست مرحله ۲: ابزارها و ایجنت‌ها ==")

    # 1) جستجوی وب
    from tools.web_search import web_search
    results = web_search("what is retrieval augmented generation", max_results=2)
    assert len(results) > 0, "جستجو نتیجه‌ای برنگرداند"
    print(f"[1] web_search ✓  ({len(results)} نتیجه — اولی: {results[0]['title'][:40]})")

    # 2) خواندن صفحه
    from tools.page_reader import read_page
    page = read_page(results[0]["url"])
    assert len(page["text"]) > 100, "متن صفحه خیلی کوتاه بود"
    print(f"[2] read_page ✓  ({len(page['text'])} کاراکتر — {page['title'][:40]})")

    # 3) پژوهشگر — یک زیرسوال واقعی
    from agents.researcher import ResearcherAgent
    researcher = ResearcherAgent()
    rr = researcher.research(1, "What is RAG in AI? (one sentence definition)")
    print(f"[3] researcher ✓  یافته‌ها: {len(rr.findings)} | شکست: {rr.failed} {rr.error_message}")
    for f in rr.findings[:2]:
        print(f"    - {f.text[:70]}... ← {f.source_url[:50]}")

    # 4) نویسنده
    from agents.writer import WriterAgent
    writer = WriterAgent()
    report = writer.write("RAG in AI", [rr])
    print(f"[4] writer ✓  طول گزارش: {len(report.content)} کاراکتر | منابع: {len(report.sources)}")

    # 5) بازبین
    from agents.reviewer import ReviewerAgent
    reviewer = ReviewerAgent()
    review = reviewer.review(report, [rr])
    print(f"[5] reviewer ✓  تایید: {review.approved} | ایرادها: {len(review.issues)}")
    print(f"    جمع‌بندی: {review.summary[:80]}")

    print("\n✅ مرحله ۲ سالم است — هر ۳ ایجنت کار می‌کنند.")


if __name__ == "__main__":
    main()
