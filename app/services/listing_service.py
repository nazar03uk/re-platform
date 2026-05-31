import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.ingestion.mock import MockListingData, get_mock_listings
from app.models.entities import Listing


class ListingService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, listing_id: uuid.UUID) -> Listing | None:
        result = await self.session.execute(
            select(Listing)
            .where(Listing.id == listing_id)
            .options(selectinload(Listing.analyses))
        )
        return result.scalar_one_or_none()

    async def list_all(self) -> list[Listing]:
        result = await self.session.execute(
            select(Listing).options(selectinload(Listing.analyses)).order_by(Listing.created_at.desc())
        )
        return list(result.scalars().unique().all())

    async def upsert_mock(self, data: MockListingData) -> tuple[Listing, bool]:
        """Insert listing if external_id is new. Returns (listing, is_new)."""
        result = await self.session.execute(
            select(Listing).where(Listing.external_id == data.external_id)
        )
        existing = result.scalar_one_or_none()
        if existing:
            return existing, False

        listing = Listing(
            external_id=data.external_id,
            title=data.title,
            description=data.description,
            price=data.price,
            city=data.city,
        )
        self.session.add(listing)
        await self.session.flush()
        return listing, True

    async def ingest_mock_listings(self) -> tuple[list[uuid.UUID], int, int]:
        """Returns (new_listing_ids, created_count, skipped_count)."""
        new_ids: list[uuid.UUID] = []
        created = 0
        skipped = 0
        for item in get_mock_listings():
            listing, is_new = await self.upsert_mock(item)
            if is_new:
                new_ids.append(listing.id)
                created += 1
            else:
                skipped += 1
        return new_ids, created, skipped
