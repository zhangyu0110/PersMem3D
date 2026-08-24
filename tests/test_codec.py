import base64
from io import BytesIO

import numpy as np
from PIL import Image

from persmem3d.codec import encode_image_array, extract_json


def test_encode_image_array_returns_jpeg():
    array = np.zeros((12, 16, 3), dtype=np.uint8)
    encoded = encode_image_array(array)

    assert encoded is not None
    image = Image.open(BytesIO(base64.b64decode(encoded)))
    assert image.format == "JPEG"
    assert image.size == (16, 12)


def test_extract_json_from_fenced_text():
    value = extract_json('prefix\n```json\n{"ok": true}\n```\nsuffix')
    assert value == {"ok": True}


def test_extract_json_from_embedded_text():
    value = extract_json('answer: [1, 2, 3] trailing text')
    assert value == [1, 2, 3]
