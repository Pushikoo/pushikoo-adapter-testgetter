"""An offline data source. All live posts can be reconstructed after a restart."""

from base64 import b64decode
from urllib.parse import quote

# An original 2x2 RGB swatch; tests never rely on an external image server.
SWATCH = b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEklEQVR4nGNQWrX7/xlj"
    "BggFADBVBwuMtizCAAAAAElFTkSuQmCC"
)


def post_text(source_id: str) -> str:
    if source_id == "drop":
        return "DONOT send this post"
    return f"A mock post: {source_id} *literal*"


def post_url(source_id: str) -> str:
    return "https://example.org/posts/" + quote(source_id, safe="")
