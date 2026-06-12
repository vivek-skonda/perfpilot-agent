"""Render a PerfPilot JSON test plan as a human-readable report."""


def render_report(spec: dict, plan: dict) -> str:
    lines: list[str] = []
    add = lines.append

    add("=" * 70)
    add("PERFPILOT AGENT — PERFORMANCE TEST PLAN")
    add("=" * 70)
    add("")
    add(f"Objective: {plan.get('test_objective', '-')}")
    add("")

    lp = plan.get("load_profile", {})
    add("LOAD PROFILE")
    add(f"  Virtual users : {lp.get('virtual_users', '-')}")
    add(f"  Ramp-up       : {lp.get('ramp_up', '-')}")
    add(f"  Steady state  : {lp.get('steady_state', '-')}")
    add(f"  Ramp-down     : {lp.get('ramp_down', '-')}")
    add(f"  Total duration: {lp.get('total_duration', '-')}")
    add("")

    add("WORKLOAD MODEL")
    for t in plan.get("workload_model", []):
        add(f"  • {t.get('transaction', '-'):<32} "
            f"weight {t.get('weight_pct', '-')}%  "
            f"think {t.get('think_time', '-')}  "
            f"~{t.get('expected_tps', '-')} tps")
    add("")

    add("THRESHOLDS")
    for th in plan.get("thresholds", []):
        flag = " (default — confirm with stakeholders)" if th.get("is_default") else ""
        add(f"  • {th.get('metric', '-')}: {th.get('target', '-')}{flag}")
    add("")

    add("BOTTLENECK WATCHPOINTS")
    for b in plan.get("bottleneck_watchpoints", []):
        add(f"  • [{b.get('area', '-')}] {b.get('hypothesis', '-')}")
        add(f"      signal: {b.get('signal', '-')}")
    add("")

    sk = plan.get("script_skeleton", {})
    add(f"SCRIPT SKELETON  (tool hint: {sk.get('tool_hint', '-')})")
    for s in sk.get("structure", []):
        add(f"  {s}")
    if sk.get("parameterization"):
        add("  Parameterize: " + ", ".join(sk["parameterization"]))
    if sk.get("correlations"):
        add("  Correlate:    " + ", ".join(sk["correlations"]))
    add("")

    add("MONITORING PLAN")
    for m in plan.get("monitoring_plan", []):
        add(f"  • {m}")
    add("")

    gaps = plan.get("assumptions_and_gaps", [])
    if gaps:
        add("ASSUMPTIONS & OPEN QUESTIONS")
        for g in gaps:
            add(f"  ⚠ {g}")
        add("")

    missing = spec.get("missing_info") or []
    if missing:
        add("INFO NOT PROVIDED BY REQUESTER (agent used expert defaults)")
        for m in missing:
            add(f"  ⚠ {m}")
        add("")

    add("=" * 70)
    return "\n".join(lines)
