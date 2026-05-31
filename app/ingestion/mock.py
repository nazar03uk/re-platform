from dataclasses import dataclass


@dataclass
class MockListingData:
    external_id: str
    title: str
    description: str
    price: int
    city: str


def get_mock_listings() -> list[MockListingData]:
    """Three fake OLX-style listings for MVP testing."""
    return [
        MockListingData(
            external_id="mock-001",
            title="2-кімнатна квартира, 55 м²",
            description="Ремонт 2022, поруч метро.",
            price=45000,
            city="Київ",
        ),
        MockListingData(
            external_id="mock-002",
            title="Будинок 120 м² з ділянкою",
            description="Тихий район, гараж, сад.",
            price=95000,
            city="Львів",
        ),
        MockListingData(
            external_id="mock-003",
            title="Ділянка 10 соток",
            description="Комунікації поруч, документи в порядку.",
            price=18000,
            city="Одеса",
        ),
    ]
