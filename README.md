# PerfPilot Agent 🚀

**An enterprise AI agent that turns plain-English application descriptions into complete, ready-to-execute performance test plans — powered by Microsoft Foundry IQ.**

> Agents League Hackathon 2026 · Category: **Enterprise Agents** · Microsoft IQ layer: **Foundry IQ**

---

## The Problem

Performance test planning is one of the most expertise-bound bottlenecks in enterprise software delivery. Turning a business requirement like *"we need to load test our SAP planning module for 500 users"* into an actual test plan requires a senior performance engineer to manually derive:

- Load profiles (virtual users, ramp-up, steady state, duration)
- Workload models and think times
- Pass/fail thresholds (p95/p99 latency, error rates, throughput)
- Bottleneck hypotheses to monitor
- Tool-specific script skeletons (NeoLoad, JMeter, k6)

This takes hours per application and is a recurring blocker for teams without dedicated performance engineering expertise.

## The Solution

PerfPilot Agent accepts a **plain-English description** of the application under test and returns a **complete, structured performance test plan** in seconds.

```
INPUT (plain English):
"I need to load test SAP IBP planning module. 500 concurrent users,
ramp up over 10 minutes, key transactions are plan refresh, data
upload, and forecast calculation. OData APIs in the backend."

OUTPUT (structured test plan):
✅ Load Profile      — 500 VU, 10 min ramp, 30 min steady state
✅ Workload Model    — transaction mix with weights and think times
✅ Thresholds        — p95 < 3s, error rate < 1%, throughput targets
✅ Bottleneck Watch  — OData batch sizing, session pool, GC pressure
✅ Script Skeleton   — parameterized NeoLoad/JMeter structure
✅ Monitoring Plan   — what to instrument in APM (Dynatrace/AppInsights)
```

## How Foundry IQ Is Used

PerfPilot uses **Microsoft Foundry IQ** as its intelligence and orchestration layer:

1. **Intent extraction** — Foundry IQ parses the free-form description into a structured workload specification (users, transactions, protocols, constraints).
2. **Expert reasoning** — A grounded agent prompt encodes senior performance-engineering heuristics (Little's Law sizing, ramp design, percentile threshold selection) and reasons over the extracted spec.
3. **Plan synthesis** — The agent emits a validated JSON test plan which is rendered to a human-readable report and a tool-ready script skeleton.

```
┌─────────────┐   ┌──────────────────┐   ┌──────────────────┐   ┌────────────────┐
│ Plain       │ → │ Foundry IQ       │ → │ Reasoning Agent  │ → │ Test Plan +    │
│ English     │   │ Intent Extraction│   │ (PE heuristics)  │   │ Script Skeleton│
└─────────────┘   └──────────────────┘   └──────────────────┘   └────────────────┘
```

## Quick Start

### Prerequisites
- Python 3.10+
- An Azure AI Foundry project with a deployed model (e.g., `gpt-4o`)

### Setup

```bash
git clone https://github.com/<your-username>/perfpilot-agent.git
cd perfpilot-agent
pip install -r requirements.txt
cp .env.example .env   # then fill in your Foundry endpoint + key
```

### Run

```bash
# Interactive CLI
python app.py

# One-shot from a file
python app.py --input examples/sample_input.txt

# Demo mode (no Azure credentials needed — uses a recorded expert plan)
python app.py --demo
```

## Example

See [`examples/sample_input.txt`](examples/sample_input.txt) and the generated
[`examples/sample_output.md`](examples/sample_output.md).

## Architecture

```
perfpilot/
├── agent.py           # Orchestration: intent → reasoning → synthesis pipeline
├── foundry_client.py  # Microsoft Foundry IQ / Azure AI Foundry client wrapper
├── prompts.py         # Grounded expert prompts (performance engineering heuristics)
└── formatter.py       # JSON plan → report + NeoLoad/JMeter skeleton rendering
app.py                 # CLI entry point (interactive, file, and demo modes)
```

## Why This Matters (Enterprise Impact)

- **Hours → seconds** for first-draft test plans
- **Encodes senior expertise** so junior engineers and dev teams self-serve
- **Tool-agnostic output** — NeoLoad, JMeter, k6 skeletons from one plan
- Built by a practicing Lead Performance Engineer with 13+ years of enterprise load testing experience — the heuristics in the prompts are the real ones used on Fortune 500 engagements.

## Roadmap

- Direct NeoLoad `.nlp` project generation
- CI/CD gate mode: agent reviews test results against the plan it generated
- Work IQ integration: pull workload assumptions from requirement docs automatically

## License

MIT
