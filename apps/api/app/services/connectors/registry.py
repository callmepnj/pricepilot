from app.services.connectors.mock_connector import MockConnector


CONNECTOR_NAMES = [
    "amazon",
    "flipkart",
    "myntra",
    "ajio",
    "tatacliq",
    "croma",
    "reliance_digital",
    "nykaa",
    "meesho",
    "jiomart",
    "bigbasket",
    "blinkit",
    "zepto",
    "swiggy_instamart",
    "local_store",
]


def get_connectors() -> dict[str, MockConnector]:
    return {name: MockConnector(name) for name in CONNECTOR_NAMES}
