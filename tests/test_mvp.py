import pytest

from app.services.analysis_service import AnalysisService
from app.services.listing_service import ListingService


@pytest.mark.asyncio
async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_ingest_and_analyze(db_session):
    listing_svc = ListingService(db_session)
    new_ids, created, skipped = await listing_svc.ingest_mock_listings()
    assert created == 3
    assert skipped == 0
    assert len(new_ids) == 3

    analysis_svc = AnalysisService(db_session)
    for lid in new_ids:
        analysis = await analysis_svc.analyze_listing(lid)
        assert analysis is not None
        assert 50 <= analysis.investment_score <= 90

    new_ids2, created2, skipped2 = await listing_svc.ingest_mock_listings()
    assert created2 == 0
    assert skipped2 == 3


@pytest.mark.asyncio
async def test_listings_api(client, db_session):
    listing_svc = ListingService(db_session)
    new_ids, _, _ = await listing_svc.ingest_mock_listings()
    analysis_svc = AnalysisService(db_session)
    for lid in new_ids:
        await analysis_svc.analyze_listing(lid)
    await db_session.commit()

    r = await client.get("/listings")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 3
    assert all(item["latest_analysis"] is not None for item in data)
