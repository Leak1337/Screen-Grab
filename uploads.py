"""Upload a single image to the selected host."""

from dataclasses import dataclass
from urllib.parse import urlsplit

import requests


@dataclass(frozen=True)
class Provider:
    endpoint: str
    file_field: str
    response_field: str = ""
    key_name: str = ""
    lifetime: str = ""


PROVIDERS = {
    "Catbox": Provider("https://catbox.moe/user/api.php", "fileToUpload"),
    "Uguu": Provider("https://uguu.se/upload", "files[]", "files", lifetime="3h"),
    "Litterbox": Provider(
        "https://litterbox.catbox.moe/resources/internals/api.php",
        "fileToUpload",
        lifetime="24h",
    ),
    "ImgBB": Provider(
        "https://api.imgbb.com/1/upload", "image", "data", "imgbb_api_key"
    ),
    "Freeimage.host": Provider(
        "https://freeimage.host/api/1/upload/", "source", "image", "freeimage_api_key"
    ),
}

IMAGE_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".bmp": "image/bmp",
    ".gif": "image/gif",
    ".webp": "image/webp",
}


def valid_link(value: object) -> bool:
    if not isinstance(value, str) or any(c.isspace() or ord(c) < 32 for c in value):
        return False
    try:
        parts = urlsplit(value)
        return bool(
            parts.scheme in ("https", "http")
            and parts.hostname
            and parts.username is None
            and parts.port != 0
            and "\\" not in value
        )
    except ValueError:
        return False


def upload(provider: str, key: str, suffix: str, content: bytes) -> str:
    host = PROVIDERS[provider]
    if host.key_name and not key.strip():
        raise ValueError(f"Enter a {provider} API key first.")
    if suffix not in IMAGE_TYPES or not content:
        raise ValueError("Choose a supported, non-empty image file.")

    fields = {"key": key.strip()} if host.key_name else {}
    if provider in ("Catbox", "Litterbox"):
        fields["reqtype"] = "fileupload"
    if provider == "Litterbox":
        fields["time"] = host.lifetime
    if provider == "Freeimage.host":
        fields.update(action="upload", format="json")

    # Avoid exposing the original filename or forwarding uploads on redirects.
    files = {host.file_field: ("image" + suffix, content, IMAGE_TYPES[suffix])}
    try:
        response = requests.post(
            host.endpoint,
            data=fields,
            files=files,
            timeout=(10, 30),
            allow_redirects=False,
        )
    except requests.Timeout as exc:
        raise RuntimeError(f"{provider} timed out. Check before retrying.") from exc
    except requests.RequestException as exc:
        raise RuntimeError(f"Could not connect to {provider}.") from exc

    if not 200 <= response.status_code < 300:
        raise RuntimeError(
            f"{provider} rejected the upload (HTTP {response.status_code})."
        )
    try:
        if host.response_field:
            result = response.json()[host.response_field]
            if provider == "Uguu":
                result = result[0]
            url = result["url"]
        else:
            url = response.text.strip()
    except (ValueError, KeyError, TypeError, IndexError) as exc:
        raise RuntimeError(f"Unexpected response from {provider}.") from exc
    if not valid_link(url):
        raise RuntimeError(f"{provider} returned no valid image link.")
    return url
