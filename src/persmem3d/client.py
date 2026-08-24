"""Minimal client for an OpenAI-compatible multimodal endpoint."""

from __future__ import annotations

import os
import time
from typing import Any, Dict, List, Optional, Sequence

import requests

from .codec import encode_image_file


class CompatibleAPIClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout_s: int = 120,
        max_retries: int = 2,
        session: Optional[requests.Session] = None,
    ):
        self.base_url = (
            base_url or os.environ.get("API_BASE_URL", "https://api.example.com/v1")
        ).rstrip("/")
        self.api_key = api_key or os.environ.get("API_KEY")
        self.model = model or os.environ.get("API_MODEL", "example-model")
        self.timeout_s = timeout_s
        self.max_retries = max_retries
        self.session = session or requests.Session()

    @property
    def headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = "Bearer " + self.api_key
        return headers

    @staticmethod
    def build_messages(prompt: str, images_base64: Sequence[str]) -> List[Dict]:
        if not images_base64:
            return [{"role": "user", "content": prompt}]
        content: List[Dict[str, Any]] = [{"type": "text", "text": prompt}]
        content.extend(
            {
                "type": "image_url",
                "image_url": {"url": "data:image/jpeg;base64," + encoded},
            }
            for encoded in images_base64
        )
        return [{"role": "user", "content": content}]

    def request(
        self,
        prompt: str,
        image_paths: Optional[Sequence[str]] = None,
        generation: Optional[Dict[str, Any]] = None,
    ) -> str:
        encoded_images = [
            encoded
            for encoded in (
                encode_image_file(path) for path in (image_paths or [])
            )
            if encoded
        ]
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": self.build_messages(prompt, encoded_images),
        }
        payload.update(generation or {})

        last_error: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                response = self.session.post(
                    self.base_url + "/chat/completions",
                    headers=self.headers,
                    json=payload,
                    timeout=self.timeout_s,
                )
                response.raise_for_status()
                choices = response.json().get("choices", [])
                if not choices:
                    return ""
                return str(choices[0].get("message", {}).get("content", "")).strip()
            except (requests.RequestException, ValueError, TypeError) as exc:
                last_error = exc
                if attempt < self.max_retries:
                    time.sleep(0.8 * (attempt + 1))
        raise RuntimeError("request failed after retries") from last_error
