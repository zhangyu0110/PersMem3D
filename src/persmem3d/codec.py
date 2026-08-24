"""Image encoding and structured-response helpers."""

from __future__ import annotations

import base64
import json
import logging
import re
from io import BytesIO
from pathlib import Path
from typing import Any, Optional, Union

import numpy as np
from PIL import Image


logger = logging.getLogger(__name__)
_LANCZOS = getattr(getattr(Image, "Resampling", Image), "LANCZOS", Image.BICUBIC)


def _pil_to_base64(image: Image.Image, max_size: int = 672) -> Optional[str]:
    try:
        image = image.convert("RGB")
        image.thumbnail((max_size, max_size), _LANCZOS)
        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=95)
        return base64.b64encode(buffer.getvalue()).decode("ascii")
    except Exception as exc:
        logger.warning("image encoding failed: %s", exc)
        return None


def encode_image_file(
    path: Union[str, Path], max_size: int = 672
) -> Optional[str]:
    image_path = Path(path)
    if not image_path.is_file():
        return None
    try:
        with Image.open(image_path) as image:
            return _pil_to_base64(image, max_size=max_size)
    except Exception as exc:
        logger.warning("cannot open image %s: %s", image_path, exc)
        return None


def encode_image_array(array: np.ndarray, max_size: int = 672) -> Optional[str]:
    if array is None or array.size == 0:
        return None
    try:
        if array.dtype != np.uint8:
            if np.issubdtype(array.dtype, np.floating):
                finite = array[np.isfinite(array)]
                max_value = float(finite.max()) if finite.size else 0.0
                scale = 255.0 if max_value <= 1.0 else 1.0
                array = np.nan_to_num(array, nan=0.0, posinf=255.0, neginf=0.0)
                array = np.clip(array * scale, 0, 255).astype(np.uint8)
            else:
                array = np.clip(array, 0, 255).astype(np.uint8)
        if array.ndim != 3 or array.shape[-1] < 3:
            return None
        if array.shape[-1] > 3:
            array = array[..., :3]
        return _pil_to_base64(Image.fromarray(array), max_size=max_size)
    except Exception as exc:
        logger.warning("cannot encode image array: %s", exc)
        return None


def extract_json(text: str) -> Optional[Any]:
    """Extract a JSON object or array from plain or fenced text."""
    if not text:
        return None
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    candidate = fenced.group(1).strip() if fenced else text.strip()

    decoder = json.JSONDecoder()
    for index, character in enumerate(candidate):
        if character not in "[{":
            continue
        try:
            value, _ = decoder.raw_decode(candidate[index:])
            return value
        except json.JSONDecodeError:
            continue
    return None
