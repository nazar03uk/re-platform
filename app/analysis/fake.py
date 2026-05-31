import random
from dataclasses import dataclass


@dataclass
class FakeAnalysisResult:
    investment_score: int
    summary: str


def run_fake_analysis(title: str, city: str | None) -> FakeAnalysisResult:
    """Stub AI analyzer — no external API calls."""
    score = random.randint(50, 90)
    location = city or "невідоме місто"
    return FakeAnalysisResult(
        investment_score=score,
        summary=f"Mock AI analysis for '{title}' in {location}. Score based on placeholder logic.",
    )
