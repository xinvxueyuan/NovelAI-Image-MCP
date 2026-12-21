"""Regression tests for the mask and strength sent to the image provider."""

import base64
from io import BytesIO
import re
from typing import Any
from unittest.mock import Mock

from PIL import Image, ImageDraw
import pytest

from novelai_image_mcp.nai import (
    Action,
    GenerationRequest,
    Model,
    NovelAIImageError,
    build_generation_payload,
)
from novelai_image_mcp.nai.mask import normalize_mask


def _params(
    mask: Image.Image,
    *,
    model: Model = Model.V5_INPAINT,
    strength: float | None = None,
    inpaint_img2img_strength: float | None = None,
) -> dict[str, Any]:
    buffer = BytesIO()
    mask.save(buffer, format="PNG")
    request = GenerationRequest(
        prompt="lemon",
        model=model,
        action=Action.INPAINT,
        image="source",
        mask=base64.b64encode(buffer.getvalue()).decode("ascii"),
        width=120,
        height=64,
        strength=strength,
        inpaint_img2img_strength=inpaint_img2img_strength,
    )
    return build_generation_payload(request)["parameters"]


def _decode(params: dict[str, Any]) -> Image.Image:
    with Image.open(BytesIO(base64.b64decode(params["mask"]))) as wire:
        assert wire.format == "PNG"
        return wire.copy()


@pytest.mark.parametrize("shape", ["rectangle", "ellipse"])
def test_mask_uses_full_size_binary_cells(shape: str) -> None:
    mask = Image.new("L", (128, 64))
    draw = ImageDraw.Draw(mask)
    # Pillow includes the right and bottom pixels. The extra one-pixel
    # sliver must not leak into the next row or column of cells.
    if shape == "rectangle":
        draw.rectangle((16, 8, 112, 56), fill=255)
    else:
        draw.ellipse((16, 8, 112, 56), fill=255)
    wire = _decode(_params(mask))
    assert wire.size == (128, 64)  # rounded request dimensions
    assert wire.mode == "RGBA"
    for y in range(0, 64, 8):
        for x in range(0, 128, 8):
            expected = mask.getpixel((x + 4, y + 4))
            block = wire.crop((x, y, x + 8, y + 8))
            assert block.getcolors() == [(64, (expected, expected, expected, 255))]
    brush = Image.new("RGBA", mask.size, "black")
    brush.putalpha(mask)
    assert _params(brush)["mask"] == _params(mask)["mask"]
    assert _params(mask.convert("RGBA"))["mask"] == _params(mask)["mask"]


def test_threshold_and_grid_sized_input() -> None:
    mask = Image.new("L", (16, 8), 155)
    mask.paste(156, (8, 0, 16, 8))
    wire = _decode(_params(mask))
    assert wire.getchannel("R").getbbox() == (64, 0, 128, 64)


def test_16_bit_grayscale_mask_is_scaled_before_threshold() -> None:
    mask = Image.new("I;16", (16, 8), 155 * 257)
    mask.paste(156 * 257, (8, 0, 16, 8))
    wire = _decode(_params(mask))
    assert wire.getchannel("R").getbbox() == (64, 0, 128, 64)


def test_alpha_switch_ignores_isolated_translucent_pixels() -> None:
    mask = Image.new("RGBA", (128, 64), (0, 0, 0, 200))
    mask.paste((255, 255, 255, 156), (0, 0, 64, 64))
    wire = _decode(_params(mask))
    assert wire.getchannel("R").getbbox() == (0, 0, 64, 64)

    # One low-alpha pixel must not change an opaque luminance mask's mode.
    mask.putpixel((0, 0), (255, 255, 255, 155))
    wire = _decode(_params(mask))
    assert wire.getchannel("R").getbbox() == (0, 0, 64, 64)

    mask.putpixel((0, 0), (255, 255, 255, 200))
    # A full 8x8 low-alpha patch is enough to select alpha for the mask.
    mask.paste((255, 255, 255, 155), (56, 0, 64, 8))
    wire = _decode(_params(mask))
    assert wire.getpixel((60, 4)) == (0, 0, 0, 255)
    assert wire.getpixel((60, 12)) == (255, 255, 255, 255)


@pytest.mark.parametrize(("width", "height"), [(7, 8), (8, 7)])
def test_target_must_fit_one_cell(width: int, height: int) -> None:
    with pytest.raises(NovelAIImageError, match="at least 8x8"):
        normalize_mask("invalid", width, height)


@pytest.mark.parametrize(("width", "height"), [(65, 64), (64, 65)])
def test_target_dimensions_must_align_to_cells(width: int, height: int) -> None:
    with pytest.raises(NovelAIImageError, match="multiples of 8"):
        normalize_mask("invalid", width, height)


def test_empty_after_sampling_fails_before_generation() -> None:
    mask = Image.new("L", (128, 64))
    mask.putpixel((0, 0), 255)
    with pytest.raises(NovelAIImageError, match="Empty inpaint mask"):
        _params(mask)


@pytest.mark.parametrize(
    "model",
    [
        Model.V4_INPAINT,
        Model.V4_CURATED_INPAINT,
        Model.V4_5_INPAINT,
        Model.V4_5_CURATED_INPAINT,
        Model.V5_INPAINT,
    ],
)
def test_v4_plus_inpaint_defaults_and_partial_strength(model: Model) -> None:
    mask = Image.new("L", (128, 64), 255)
    full = _params(mask, model=model)
    assert full["strength"] == 1
    assert full["inpaintImg2ImgStrength"] == 1
    assert "img2img" not in full

    partial = _params(mask, model=model, strength=0.55)
    assert partial["strength"] == 0.55
    assert partial["inpaintImg2ImgStrength"] == 0.55
    assert partial["img2img"] == {"strength": 0.55, "color_correct": True}


@pytest.mark.parametrize(
    ("strength", "override", "expected_nested"),
    [(0.3, 1.0, None), (1.0, 0.55, {"strength": 0.55, "color_correct": True})],
)
def test_explicit_img2img_strength_keeps_provider_fields_consistent(
    strength: float,
    override: float,
    expected_nested: dict[str, float | bool] | None,
) -> None:
    mask = Image.new("L", (128, 64), 255)
    params = _params(
        mask,
        strength=strength,
        inpaint_img2img_strength=override,
    )
    assert params["strength"] == override
    assert params["inpaintImg2ImgStrength"] == override
    if expected_nested is None:
        assert "img2img" not in params
    else:
        assert params["img2img"] == expected_nested


@pytest.mark.parametrize("model", [Model.V3_INPAINT, Model.FURRY_INPAINT])
def test_legacy_inpaint_rejects_full_strength_without_schema_validation(
    model: Model,
) -> None:
    with pytest.raises(
        ValueError, match=re.escape("strength must be between 0.01 and 0.99")
    ):
        GenerationRequest(
            prompt="lemon",
            model=model,
            action=Action.INPAINT,
            image="source",
            mask="legacy",
            strength=1,
        )


@pytest.mark.parametrize("bad", ["%%%invalid-base64", "Y2F0"])
def test_bad_mask_is_a_domain_error(bad: str) -> None:
    with pytest.raises(NovelAIImageError):
        normalize_mask(bad, 64, 64)


def test_mask_limit_includes_whitespace_before_decode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    buffer = BytesIO()
    Image.new("L", (64, 64), 255).save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    wrapped = f" {encoded[:8]}\r\n{encoded[8:]}\t"
    monkeypatch.setattr("novelai_image_mcp.nai.mask._MAX_MASK_CHARS", len(wrapped))
    assert normalize_mask(wrapped, 64, 64) == normalize_mask(encoded, 64, 64)

    decoder = Mock()
    monkeypatch.setattr(base64, "b64decode", decoder)
    with pytest.raises(NovelAIImageError, match="mask exceeds"):
        normalize_mask(wrapped + " ", 64, 64)
    decoder.assert_not_called()


def test_opaque_jpeg_mask() -> None:
    image = Image.new("L", (64, 64))
    image.paste(255, (32, 0, 64, 64))
    buffer = BytesIO()
    image.save(buffer, format="JPEG")
    mask = base64.b64encode(buffer.getvalue()).decode("ascii")
    wire = _decode({"mask": normalize_mask(mask, 64, 64)})
    assert wire.getchannel("R").getbbox() == (32, 0, 64, 64)


def test_v3_passthrough() -> None:
    request = GenerationRequest(
        prompt="lemon",
        model=Model.V3_INPAINT,
        action=Action.INPAINT,
        image="source",
        mask="legacy",
    )
    params = build_generation_payload(request)["parameters"]
    assert params["mask"] == "legacy"
    assert "img2img" not in params
