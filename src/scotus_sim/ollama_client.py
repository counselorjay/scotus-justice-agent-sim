from __future__ import annotations

import json
import os
from typing import Any

import requests

DEFAULT_OLLAMA_URL = os.environ.get("OLLAMA_BASE_URL", "http://georges-macbook-pro:11434")
DEFAULT_EMBED_MODEL = os.environ.get("SCOTUS_EMBED_MODEL", "bge-m3:latest")
DEFAULT_GENERATE_MODEL = os.environ.get("SCOTUS_GENERATE_MODEL", "llama3.3:70b-instruct-q4_K_M")
DEFAULT_TIMEOUT = int(os.environ.get("SCOTUS_OLLAMA_TIMEOUT", "600"))
DEFAULT_NUM_PREDICT = int(os.environ.get("SCOTUS_NUM_PREDICT", "384"))
DEFAULT_TEMPERATURE = float(os.environ.get("SCOTUS_TEMPERATURE", "0.2"))
DEFAULT_SEED = os.environ.get("SCOTUS_SEED")


class OllamaClient:
    def __init__(self, base_url: str = DEFAULT_OLLAMA_URL, timeout: int = DEFAULT_TIMEOUT) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def embed(self, text: str, model: str = DEFAULT_EMBED_MODEL) -> list[float]:
        response = requests.post(
            f"{self.base_url}/api/embeddings",
            json={"model": model, "prompt": text},
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()
        return data["embedding"]

    def generate(
        self,
        prompt: str,
        model: str = DEFAULT_GENERATE_MODEL,
        temperature: float = DEFAULT_TEMPERATURE,
        seed: int | None = int(DEFAULT_SEED) if DEFAULT_SEED not in {None, ""} else None,
    ) -> str:
        options: dict[str, Any] = {"temperature": temperature, "num_predict": DEFAULT_NUM_PREDICT}
        if seed is not None:
            options["seed"] = seed
        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": options,
        }
        if model.startswith(("qwen3", "gemma4")):
            payload["think"] = False
        response = requests.post(
            f"{self.base_url}/api/generate",
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"},
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()
        return (data.get("response") or data.get("thinking") or "").strip()
