"""ASGI entrypoint for the GeoIP Service."""

from app.core.config import get_settings
from app.factory import create_app

# Create FastAPI application instance
app = create_app(get_settings())