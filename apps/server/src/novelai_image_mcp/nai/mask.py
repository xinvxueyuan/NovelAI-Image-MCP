"""Prepare user-supplied inpaint masks for the NovelAI wire format."""

import base64
from binascii import Error as Base64Error
from io import BytesIO
from string import whitespace

from PIL import Image

from .exceptions import NovelAIImageError

_CELL = 8
_THRESHOLD = 155
_MAX_INPUT_PIXELS = 4096 * 4096
_MAX_MASK_CHARS = 16 * 1024 * 1024
_REMOVE_WHITESPACE = str.maketrans("", "", whitespace)


def normalize_mask(mask: str, width: int, height: int) -> str:
    """Sample one coverage value per cell and send a full-size binary PNG."""
    if width < _CELL or height < _CELL:
        raise NovelAIImageError("Inpaint target must be at least 8x8 pixels")
    # Bound the raw input, including whitespace, before making any copies.
    if len(mask) > _MAX_MASK_CHARS:
        raise NovelAIImageError("Base64 inpaint mask exceeds 16 MiB")
    try:
        data = base64.b64decode(mask.translate(_REMOVE_WHITESPACE), validate=True)
    except (Base64Error, ValueError) as exc:
        raise NovelAIImageError("Invalid base64 inpaint mask") from exc

    try:
        with Image.open(BytesIO(data), formats=("PNG", "JPEG")) as image:
            if image.width * image.height > _MAX_INPUT_PIXELS:
                raise NovelAIImageError("Inpaint mask exceeds 16 megapixels")
            # Use alpha only if it can mark at least one pixel as unselected.
            # Otherwise use luminance, even for a slightly translucent mask.
            alpha = (
                image.convert("RGBA").getchannel("A")
                if image.has_transparency_data
                else None
            )
            coverage = (
                alpha
                if alpha is not None and any(alpha.histogram()[: _THRESHOLD + 1])
                else image.convert("L")
            )
            cells = coverage.resize(
                (width // _CELL, height // _CELL), Image.Resampling.NEAREST
            )
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        raise NovelAIImageError("Expected a valid PNG or JPEG inpaint mask") from exc

    binary = cells.point([255 if value > _THRESHOLD else 0 for value in range(256)])
    if binary.getbbox() is None:
        raise NovelAIImageError(
            "Empty inpaint mask after 8x8 sampling. Enlarge the selection."
        )
    # Sending just the small grid still produces outlines at the mask boundary.
    wire = binary.resize((width, height), Image.Resampling.NEAREST).convert("RGBA")
    output = BytesIO()
    wire.save(output, format="PNG")
    return base64.b64encode(output.getvalue()).decode("ascii")
