"""قالب‌های داده (Schemas) — زبان مشترک ایجنت‌ها.
هر ایجنت خروجی‌اش را در یکی از این قالب‌ها می‌دهد تا بقیه بفهمند."""
from pydantic import BaseModel, Field
from typing import Optional


class Finding(BaseModel):
    """یک یافته واحد از پژوهشگر — همیشه با منبع."""
    text: str = Field(description="متن یافته (یک ادعا یا اطلاعات کوتاه)")
    source_url: str = Field(description="لینک دقیق منبع این یافته")
    source_title: str = Field(default="", description="عنوان صفحه منبع")
    confidence: str = Field(default="medium", description="کم/متوسط/زیاد — پژوهشگر چقدر مطمئنه")


class SubQuestion(BaseModel):
    """یک زیرسوال که Planner از موضوع اصلی می‌سازد."""
    id: int = Field(description="شماره ترتیبی از ۱")
    question: str = Field(description="متن زیرسوال")


class ResearchResult(BaseModel):
    """خروجی کامل پژوهشگر برای یک زیرسوال."""
    subquestion_id: int
    subquestion: str
    findings: list[Finding] = Field(default_factory=list)
    failed: bool = Field(default=False, description="اگر جستجو کلاً شکست خورد True می‌شود")
    error_message: str = Field(default="", description="علت شکست، اگر شکست خورد")


class Issue(BaseModel):
    """یک ایراد که بازبین روی گزارش پیدا می‌کند."""
    location: str = Field(description="کجای گزارش (مثلاً بخش ۲، بند سوم)")
    problem: str = Field(description="مشکل چیست")
    suggestion: str = Field(description="پیشنهاد اصلاح")


class ReviewResult(BaseModel):
    """خروجی بازبین."""
    approved: bool = Field(description="True = گزارش تایید شده، False = باید اصلاح شود")
    issues: list[Issue] = Field(default_factory=list)
    summary: str = Field(default="", description="جمع‌بندی کلی بازبین")


class Report(BaseModel):
    """گزارش نهایی یا در حال بازبینی."""
    topic: str
    content: str = Field(description="متن کامل گزارش (Markdown)")
    version: int = Field(default=1, description="دور چندم بازبینی")
    sources: list[str] = Field(default_factory=list, description="لیست همه منابع استفاده‌شده")
