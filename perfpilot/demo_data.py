"""Recorded expert run used by --demo mode (no Azure credentials required).

This is a genuine plan of the kind PerfPilot produces, included so the
agent can be demonstrated end-to-end without a live Foundry endpoint.
"""

DEMO_INPUT = (
    "I need to load test SAP IBP planning module. 500 concurrent users, "
    "ramp up over 10 minutes, key transactions are plan refresh, data "
    "upload, and forecast calculation. OData APIs in the backend."
)

DEMO_SPEC = {
    "application": "SAP IBP planning module",
    "protocol": "OData",
    "concurrent_users": 500,
    "ramp_up_minutes": 10,
    "steady_state_minutes": None,
    "transactions": ["plan refresh", "data upload", "forecast calculation"],
    "environment_notes": "OData APIs in the backend",
    "explicit_slas": None,
    "missing_info": [
        "steady state duration",
        "response time / error rate SLAs",
        "data volume per upload",
        "test environment sizing vs production",
    ],
}

DEMO_PLAN = {
    "test_objective": (
        "Validate SAP IBP planning module stability and responsiveness at "
        "500 concurrent users across plan refresh, data upload, and "
        "forecast calculation workflows over OData."
    ),
    "load_profile": {
        "virtual_users": 500,
        "ramp_up": "10 min (50 VU/min, linear)",
        "steady_state": "30 min (default for reliable p95/p99)",
        "ramp_down": "5 min",
        "total_duration": "45 min",
    },
    "workload_model": [
        {"transaction": "Plan refresh", "weight_pct": 50,
         "think_time": "5-8s", "expected_tps": "35-45"},
        {"transaction": "Forecast calculation", "weight_pct": 30,
         "think_time": "8-12s (compute-heavy)", "expected_tps": "12-18"},
        {"transaction": "Data upload", "weight_pct": 20,
         "think_time": "3-5s", "expected_tps": "15-22"},
    ],
    "thresholds": [
        {"metric": "p95 response time (interactive)", "target": "< 3s",
         "is_default": True},
        {"metric": "p95 response time (forecast calc)", "target": "< 5s",
         "is_default": True},
        {"metric": "Error rate", "target": "< 1%", "is_default": True},
        {"metric": "App server CPU", "target": "< 80%", "is_default": True},
        {"metric": "OData gateway thread pool", "target": "< 80% utilization",
         "is_default": True},
    ],
    "bottleneck_watchpoints": [
        {"area": "OData $batch",
         "hypothesis": "Large $batch payloads on data upload serialize at the "
                       "gateway and inflate p99 under concurrency",
         "signal": "Gateway queue depth and per-$batch processing time"},
        {"area": "Connection pool",
         "hypothesis": "Backend connection pool exhaustion near full load — "
                       "watch for p99 cliff around 80-90% of 500 VU",
         "signal": "Pool wait time > 0, active connections at max"},
        {"area": "Forecast engine",
         "hypothesis": "Forecast calculation is CPU/memory bound; concurrent "
                       "runs trigger GC pressure or job queuing",
         "signal": "GC pause frequency, job queue length, heap utilization"},
        {"area": "Session handling",
         "hypothesis": "Session timeout storms during long steady state cause "
                       "re-auth spikes",
         "signal": "Auth endpoint TPS spikes mid-test"},
    ],
    "script_skeleton": {
        "tool_hint": "NeoLoad (OData/HTTP) — JMeter equivalent noted",
        "structure": [
            "init:    authenticate, capture session + CSRF token",
            "actions: weighted loop { plan_refresh | forecast_calc | data_upload }",
            "         each transaction wrapped with start/stop timers + checkpoints",
            "end:     logout, release session",
        ],
        "parameterization": [
            "user credentials (per-VU)",
            "planning area / version IDs",
            "upload payload variants (small/medium/large)",
        ],
        "correlations": [
            "session token", "CSRF token", "batch job ID from forecast submit",
        ],
    },
    "monitoring_plan": [
        "Dynatrace/AppInsights: service p95/p99 split by transaction",
        "DB time vs total response time ratio per transaction",
        "JVM/ABAP work process utilization and GC pauses",
        "OData gateway thread pool + queue depth",
        "Error rate by HTTP status class (4xx vs 5xx) over time",
    ],
    "assumptions_and_gaps": [
        "30 min steady state assumed — confirm business window requirements",
        "Default SLAs applied — validate p95 targets with product owner",
        "Upload payload sizes unknown — request representative data volumes",
        "Assumed test environment is production-like — confirm sizing ratio",
    ],
}
