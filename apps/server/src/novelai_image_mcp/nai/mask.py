"""Prepare user-supplied inpaint masks for the NovelAI wire format."""

import base64
from binascii import Error as Base64Error
from io import BytesIO
from string import whitespace

from PIL import Image

from .exceptions import NovelAIImageError

_CELL = 8
_THRESHOLD = 155
_MIN_ALPHA_PIXELS = _CELL * _CELL
_MAX_INPUT_PIXELS = 4096 * 4096
_MAX_MASK_CHARS = 16 * 1024 * 1024
_REMOVE_WHITESPACE = str.maketrans("", "", whitespace)
_LUMINANCE_16BIT = tuple(value // 257 for value in range(65_536))


def _luminance(image: Image.Image) -> Image.Image:
    """Convert grayscale masks to 8-bit luminance without clipping 16-bit data."""
    if image.mode == "I" or image.mode.startswith("I;16"):
        return image.convert("I").point(_LUMINANCE_16BIT, mode="L")
    return image.convert("L")


def normalize_mask(mask: str, width: int, height: int) -> str:
    """Sample one coverage value per cell and send a full-size binary PNG."""
    if width < _CELL or height < _CELL:
        raise NovelAIImageError("Inpaint target must be at least 8x8 pixels")
    if width % _CELL or height % _CELL:
        raise NovelAIImageError("Inpaint target dimensions must be multiples of 8")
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
            alpha = (
                image.convert("RGBA").getchannel("A")
                if image.has_transparency_data
                else None
            )
            low_alpha_pixels = (
                sum(alpha.histogram()[: _THRESHOLD + 1]) if alpha is not None else 0
            )
            # Ignore isolated translucent pixels in otherwise opaque masks.
            if alpha is not None and low_alpha_pixels >= _MIN_ALPHA_PIXELS:
                coverage = alpha
            else:
                coverage = _luminance(image)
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
