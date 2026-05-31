import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.fake import run_fake_analysis
from app.models.entities import AIAnalysis, Listing


class AnalysisService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def analyze_listing(self, listing_id: uuid.UUID) -> AIAnalysis | None:
        result = await self.session.execute(select(Listing).where(Listing.id == listing_id))
        listing = result.scalar_one_or_none()
        if not listing:
            return None

        existing = await self.session.execute(
            select(AIAnalysis).where(AIAnalysis.listing_id == listing_id)
        )
        if existing.scalar_one_or_none():
            return None

        fake = run_fake_analysis(listing.title, listing.city)
        analysis = AIAnalysis(
            listing_id=listing.id,
            investment_score=fake.investment_score,
            summary=fake.summary,
        )
        self.session.add(analysis)
        await self.session.flush()
        return analysis
