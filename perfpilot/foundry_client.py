"""Microsoft Foundry IQ client wrapper for PerfPilot Agent.

Uses the Azure AI Foundry (Azure OpenAI-compatible) chat completions API.
Configuration comes from environment variables:

  FOUNDRY_ENDPOINT    e.g. https://<your-project>.openai.azure.com/
  FOUNDRY_API_KEY     your Azure AI Foundry key
  FOUNDRY_DEPLOYMENT  deployed model name, e.g. gpt-4o
  FOUNDRY_API_VERSION optional, defaults to 2024-10-21
"""

import json
import os
import urllib.request
import urllib.error


class FoundryClient:
    def __init__(self):
        self.endpoint = os.getenv("FOUNDRY_ENDPOINT", "").rstrip("/")
        self.api_key = os.getenv("FOUNDRY_API_KEY", "")
        self.deployment = os.getenv("FOUNDRY_DEPLOYMENT", "gpt-4o")
        self.api_version = os.getenv("FOUNDRY_API_VERSION", "2024-10-21")

    def is_configured(self) -> bool:
        return bool(self.endpoint and self.api_key)

    def chat(self, system_prompt: str, user_content: str,
             temperature: float = 0.2, max_tokens: int = 2000) -> str:
        """Single chat completion against the Foundry-deployed model."""
        if not self.is_configured():
            raise RuntimeError(
                "Foundry IQ is not configured. Set FOUNDRY_ENDPOINT and "
                "FOUNDRY_API_KEY in your .env, or run with --demo."
            )

        url = (f"{self.endpoint}/openai/deployments/{self.deployment}"
               f"/chat/completions?api-version={self.api_version}")

        body = json.dumps({
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "api-key": self.api_key,
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Foundry IQ call failed ({e.code}): {detail}") from e

        return payload["choices"][0]["message"]["content"]


def parse_json_reply(text: str) -> dict:
    """Parse a model reply that should be JSON, tolerating accidental fences."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
    return json.loads(cleaned.strip())
