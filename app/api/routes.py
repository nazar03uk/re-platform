import uuid

from fastapi import APIRouter, HTTPException

from app.api.deps import DbSession
from app.api.schemas import AnalysisOut, IngestionResult, ListingOut
from app.services.listing_service import ListingService
from app.tasks.jobs import ingest_listings

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}


def _listing_to_out(listing) -> ListingOut:
    latest = None
    if listing.analyses:
        latest = AnalysisOut.model_validate(
            max(listing.analyses, key=lambda a: a.created_at)
        )
    return ListingOut(
        id=listing.id,
        external_id=listing.external_id,
        title=listing.title,
        description=listing.description,
        price=listing.price,
        city=listing.city,
        created_at=listing.created_at,
        updated_at=listing.updated_at,
        latest_analysis=latest,
    )


@router.get("/listings", response_model=list[ListingOut])
async def list_listings(db: DbSession) -> list[ListingOut]:
    svc = ListingService(db)
    listings = await svc.list_all()
    return [_listing_to_out(lst) for lst in listings]


@router.get("/listings/{listing_id}", response_model=ListingOut)
async def get_listing(listing_id: uuid.UUID, db: DbSession) -> ListingOut:
    svc = ListingService(db)
    listing = await svc.get_by_id(listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return _listing_to_out(listing)


@router.post("/admin/run-ingestion", response_model=IngestionResult)
async def run_ingestion() -> IngestionResult:
    task = await ingest_listings.kiq()
    result = await task.wait_result(timeout=120)
    data = result.return_value
    return IngestionResult(
        message="Mock ingestion completed",
        created=data["created"],
        skipped=data["skipped"],
    )
