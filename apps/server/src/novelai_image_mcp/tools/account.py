"""MCP tools: account queries and Anlas cost estimation."""

from __future__ import annotations

from typing import Annotated, Any

from fastmcp.dependencies import Depends
from fastmcp.tools import Tool
from pydantic import Field

from ..deps import get_client
from ..nai import Action, GenerationRequest, Model, NovelAIClient, is_v4_model
from ..schemas import AnlasEstimate
from ..server import mcp
from ._errors import translate_errors
from ._meta import OFFLINE_ANNOTATIONS, READ_ONLY_ANNOTATIONS

#: NovelAI caps a single generation request at 8 samples.
_MAX_SAMPLES = 8
_DEFAULT_ESTIMATE_MODEL = Model.V4_5
#: V5 Opus free generations are limited to normal resolution and 28 steps.
_OPUS_MAX_STEPS = 28
_OPUS_MAX_PIXELS = 1_024 * 1_024
_MIN_PIXELS = 65_536


@mcp.tool(
    title="Get subscription and Anlas balance",
    tags={"novelai", "account"},
    annotations=READ_ONLY_ANNOTATIONS,
)
@translate_errors
async def get_subscription(
    client: NovelAIClient = Depends(get_client),
) -> dict[str, Any]:
    """Return the account subscription details and Anlas balance.

    The shape mirrors NovelAI's ``/user/subscription`` response. The keys
    observed on a live account are ``tier`` (0 = free, 1 = starter, ...),
    ``active``, ``expiresAt``, ``accountType``, ``isGracePeriod``,
    ``isNewCustomer``, ``isPaypal``, ``paymentProcessor``,
    ``paymentProcessorData``, ``perks`` (``maxPriorityActions``,
    ``startPriority``, ``contextTokens``, ``unlimitedMaxPriority``,
    ``moduleTrainingSteps``) and ``trainingStepsLeft``
    (``fixedTrainingStepsLeft``, ``purchasedTrainingSteps``). Use this to
    inspect the active plan before a generation.
    """
    return await client.get_subscription()


@mcp.tool(
    title="Get user data",
    tags={"novelai", "account"},
    annotations=READ_ONLY_ANNOTATIONS,
)
@translate_errors
async def get_user_data(
    client: NovelAIClient = Depends(get_client),
) -> dict[str, Any]:
    """Return the authenticated account's user data.

    Includes ``email``, ``accountChain`` (registration source), and the
    ``priority`` epoch. Useful to confirm which account the server is
    authenticated as before issuing generation commands.
    """
    return await client.get_user_data()


@translate_errors
async def estimate_anlas_cost(
    width: int,
    height: int,
    steps: int,
    n_samples: Annotated[int, Field(ge=1, le=_MAX_SAMPLES)] = 1,
    model: Model = _DEFAULT_ESTIMATE_MODEL,
    action: Action = Action.GENERATE,
    strength: Annotated[float, Field(ge=0.01, le=1)] | None = None,
    smea: bool | None = None,
    smea_dynamic: bool | None = None,
    auto_smea: bool = False,
    opus: bool = False,
) -> AnlasEstimate:
    """Estimate the Anlas cost of a generation without calling the API.

    Mirrors NovelAI's public web-client cost formula. ``action`` is one of
    ``generate``, ``img2img``, ``infill`` (inpaint). For
    ``img2img``, ``strength`` (0.01-0.99) scales the cost proportionally.
    For ``infill``, strength accepts 0.01-1 on V4+ and 0.01-0.99 on V3.
    It does not affect the inpainting price.
    ``smea`` / ``smea_dynamic`` / ``auto_smea`` apply the SMEA
    multiplier. ``opus`` grants a free sample when the request is within
    Opus limits. Returns ``{"anlas": <cost>, "opus_free_sample": <bool>}``.

    This is a pure price calculation. It needs no image or mask, and it does
    not verify that the combination is runnable -- an ``infill`` estimate
    with a non-inpainting model still returns a price. The generation tools
    enforce those requirements.

    Note: on V5 models, Opus free generations are capped by NovelAI's
    refillable "battery" usage limit (normal resolution, <=28 steps); once
    exhausted the API silently bills Anlas instead of erroring. The
    subscription response does not expose how much of that battery is left, so
    this estimate always reports the paid cost.
    """
    normalized_action = Action(action)
    request = GenerationRequest(
        prompt="cost-estimate",
        action=normalized_action,
        model=Model(model),
        width=width,
        height=height,
        steps=steps,
        n_samples=n_samples,
        smea=smea,
        smea_dynamic=smea_dynamic,
        auto_smea=auto_smea,
        strength=(
            strength if normalized_action in {Action.IMG2IMG, Action.INPAINT} else None
        ),
        # Estimation has no image or mask to hand over, and the price does not
        # depend on them; `estimate_only` relaxes exactly those two
        # requirements (see `GenerationRequest.__post_init__`).
        estimate_only=True,
    )
    cost = request.estimate_anlas_cost(opus=opus)
    free_sample = (
        opus
        and steps <= _OPUS_MAX_STEPS
        and max(width * height, _MIN_PIXELS) <= _OPUS_MAX_PIXELS
    )
    return AnlasEstimate(anlas=cost, opus_free_sample=free_sample)


def _estimate_cost_tool(default_model: Model) -> Tool:
    tool = Tool.from_function(
        estimate_anlas_cost,
        title="Estimate Anlas cost",
        tags={"novelai", "account"},
        annotations=OFFLINE_ANNOTATIONS,
    )
    # Omitted model follows the Python default, so require it only for V3 defaults.
    required = ["action"]
    if not is_v4_model(default_model):
        required.append("model")
    tool.parameters["if"] = {
        "required": required,
        "properties": {
            "action": {"const": Action.INPAINT.value},
            "model": {"enum": [model.value for model in Model if is_v4_model(model)]},
        },
    }
    tool.parameters["else"] = {"properties": {"strength": {"maximum": 0.99}}}
    return tool


mcp.add_tool(_estimate_cost_tool(_DEFAULT_ESTIMATE_MODEL))

__all__ = ["estimate_anlas_cost", "get_subscription", "get_user_data"]
