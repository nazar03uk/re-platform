import uuid

from app.core.db import async_session_factory
from app.services.analysis_service import AnalysisService
from app.services.listing_service import ListingService
from app.tasks.broker import broker


@broker.task
async def analyze_listing_task(listing_id: str) -> dict:
    lid = uuid.UUID(listing_id)
    async with async_session_factory() as session:
        svc = AnalysisService(session)
        analysis = await svc.analyze_listing(lid)
        await session.commit()

    return {
        "listing_id": listing_id,
        "analysis_id": str(analysis.id) if analysis else None,
        "status": "created" if analysis else "skipped",
    }


@broker.task
async def ingest_listings() -> dict:
    async with async_session_factory() as session:
        listing_svc = ListingService(session)
        new_ids, created, skipped = await listing_svc.ingest_mock_listings()
        await session.commit()

    for listing_id in new_ids:
        task = await analyze_listing_task.kiq(str(listing_id))
        await task.wait_result(timeout=60)

    return {"created": created, "skipped": skipped, "enqueued": len(new_ids)}
