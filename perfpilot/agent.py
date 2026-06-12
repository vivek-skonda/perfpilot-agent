"""PerfPilot Agent core pipeline.

Pipeline: plain English -> Foundry IQ intent extraction -> expert reasoning
          -> validated JSON test plan.
"""

import json

from .foundry_client import FoundryClient, parse_json_reply
from .prompts import INTENT_EXTRACTION_PROMPT, PLAN_SYNTHESIS_PROMPT

REQUIRED_PLAN_KEYS = [
    "test_objective", "load_profile", "workload_model", "thresholds",
    "bottleneck_watchpoints", "script_skeleton", "monitoring_plan",
    "assumptions_and_gaps",
]


class PerfPilotAgent:
    def __init__(self, client: FoundryClient | None = None):
        self.client = client or FoundryClient()

    def extract_intent(self, description: str) -> dict:
        """Stage 1 — Foundry IQ parses free text into a workload spec."""
        reply = self.client.chat(INTENT_EXTRACTION_PROMPT, description)
        return parse_json_reply(reply)

    def synthesize_plan(self, spec: dict) -> dict:
        """Stage 2 — expert reasoning over the spec produces the test plan."""
        reply = self.client.chat(
            PLAN_SYNTHESIS_PROMPT,
            "Workload specification:\n" + json.dumps(spec, indent=2),
            max_tokens=3000,
        )
        plan = parse_json_reply(reply)
        self._validate(plan)
        return plan

    def run(self, description: str) -> tuple[dict, dict]:
        """Full pipeline. Returns (spec, plan)."""
        spec = self.extract_intent(description)
        plan = self.synthesize_plan(spec)
        return spec, plan

    @staticmethod
    def _validate(plan: dict) -> None:
        missing = [k for k in REQUIRED_PLAN_KEYS if k not in plan]
        if missing:
            raise ValueError(f"Plan failed validation, missing keys: {missing}")
