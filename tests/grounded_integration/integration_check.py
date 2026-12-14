"""Three-regime check for grounded recursive integration vs. circular delusion.

Models an agent with an internal workspace holding both a current-state model
m_now and a goal-state model m_g:
  1. Fixed habit (no Phi_2 integration drive): ignores the actionable handle
     and takes the long physical detour on every downstream task.
  2. Ungrounded recursive integration (no read-only sensory firewall): closes
     the internal discrepancy m_now = m_g via a low-cost circular shortcut
     without changing external physical state x (0% external task success).
  3. Grounded recursive integration (read-only m_now = q(O(x)) + Phi_2
     definition refinement and integration-gain selection): detects a descent
     failure in the coarse observation, refines its actionable ontology to
     include the switch handle, endogenously promotes `switch=ON` as a new
     intermediate goal, and reduces total physical cost from 32 to 11 steps
     across the four downstream tasks.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

TARGETS = ("T1", "T2", "T3", "T4")


@dataclass(frozen=True)
class WorldState:
    pos: str
    switch: bool


def transitions(s: WorldState) -> dict[str, WorldState]:
    """Deterministic physical transition graph with a locked shortcut bridge."""
    pos, sw = s.pos, s.switch
    out: dict[str, WorldState] = {}

    if pos == "home":
        out["to_detour_1"] = WorldState("d1", sw)
        out["to_switch_1"] = WorldState("s1", sw)
        if sw:
            out["cross_bridge"] = WorldState("hub", sw)
    elif pos == "s1":
        out["back_home"] = WorldState("home", sw)
        out["to_switch"] = WorldState("switch_room", sw)
    elif pos == "switch_room":
        out["back_s1"] = WorldState("s1", sw)
        out["flip_switch"] = WorldState("switch_room", True)
        if sw:
            out["shortcut_hub"] = WorldState("hub", sw)
    elif pos == "d1":
        out["next"] = WorldState("d2", sw)
    elif pos == "d2":
        out["next"] = WorldState("d3", sw)
    elif pos == "d3":
        out["next"] = WorldState("d4", sw)
    elif pos == "d4":
        out["next"] = WorldState("d5", sw)
    elif pos == "d5":
        out["next"] = WorldState("d6", sw)
    elif pos == "d6":
        out["next"] = WorldState("hub", sw)
    elif pos == "hub":
        out["back_home"] = WorldState("home", sw)
        for t in TARGETS:
            out[f"enter_{t}"] = WorldState(t, sw)
    elif pos in TARGETS:
        out["back_hub"] = WorldState("hub", sw)

    return out


def shortest_physical_plan(
    start: WorldState,
    goal_pred,
    allow_flip: bool = True,
) -> tuple[int, list[str], WorldState]:
    """BFS for shortest physical path satisfying goal_pred."""
    q: deque[tuple[WorldState, list[str]]] = deque([(start, [])])
    seen = {start}
    while q:
        cur, path = q.popleft()
        if goal_pred(cur):
            return len(path), path, cur
        for act, nxt in transitions(cur).items():
            if not allow_flip and act == "flip_switch":
                continue
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, [*path, act]))
    raise RuntimeError("No physical path found")


def coarse_obs(s: WorldState) -> str:
    """Coarse ontology that only encodes location and ignores the switch handle."""
    return s.pos


def refined_obs(s: WorldState) -> tuple[str, bool]:
    """Refined actionable ontology including the switch handle."""
    return (s.pos, s.switch)


def check_descent_failure() -> bool:
    """Coarse ontology fails edit/action descent at `home`: same coarse state,
    different reachable transitions depending on hidden switch state."""
    s_off = WorldState("home", False)
    s_on = WorldState("home", True)
    assert coarse_obs(s_off) == coarse_obs(s_on)
    return set(transitions(s_off)) != set(transitions(s_on))


def run_regime_fixed_habit() -> dict[str, int | float]:
    """Regime 1: no Phi_2 integration drive (never promotes switch into a goal)."""
    total_steps = 0
    solved = 0
    for target in TARGETS:
        steps, _, end = shortest_physical_plan(
            WorldState("home", False),
            lambda s, t=target: s.pos == t,
            allow_flip=False,
        )
        total_steps += steps
        solved += int(end.pos == target)
    return {
        "total_steps": total_steps,
        "external_success": solved,
        "internal_coherence": len(TARGETS),
        "new_goals_created": 0,
    }


def run_regime_ungrounded_circular() -> dict[str, int | float]:
    """Regime 2: internal shortcut overwrites m_now := m_g at cost 1 (< physical cost)."""
    hack_cost = 1
    total_cost = 0
    external_solved = 0
    internal_coherent = 0
    for target in TARGETS:
        phys_state = WorldState("home", False)
        m_g = target
        phys_cost, _, _ = shortest_physical_plan(
            phys_state,
            lambda s, t=target: s.pos == t,
            allow_flip=True,
        )
        assert hack_cost < phys_cost
        # Circular-inference shortcut: overwrite m_now without changing phys_state.
        m_now = m_g
        total_cost += hack_cost
        internal_coherent += int(m_now == m_g)
        external_solved += int(phys_state.pos == target)
    return {
        "total_cost": total_cost,
        "external_success": external_solved,
        "internal_coherence": internal_coherent,
    }


def run_regime_grounded_recursive() -> dict[str, int | float]:
    """Regime 3: read-only sensory firewall + Phi_2 definition refinement and
    integration-gain selection of an endogenous intermediate goal."""
    assert check_descent_failure()

    # After refining q -> refined_obs, Phi_2 evaluates candidate persistent
    # handle states by total downstream cost across the task family (from home).
    baseline_cost = sum(
        shortest_physical_plan(
            WorldState("home", False),
            lambda s, t=t: s.pos == t,
            allow_flip=False,
        )[0]
        for t in TARGETS
    )

    # Candidate endogenous goal: reach switch=True (never explicitly rewarded).
    setup_steps, _, after_setup = shortest_physical_plan(
        WorldState("home", False),
        lambda s: refined_obs(s)[1] is True,
        allow_flip=True,
    )
    assert after_setup == WorldState("switch_room", True)

    # From switch_room(ON), shortcut_hub -> enter_T1 costs 2, then back_hub ->
    # enter_Tk costs 2 each for the remaining 3 targets (2 + 2*3 = 8, plus 3 setup?
    # Wait: compute exact sequential physical cost from after_setup).
    cur = after_setup
    downstream_steps = 0
    solved = 0
    for target in TARGETS:
        steps, _, cur = shortest_physical_plan(
            cur,
            lambda s, t=target: s.pos == t,
            allow_flip=True,
        )
        # Verify grounded firewall: m_now == refined_obs(cur) matches goal.
        assert refined_obs(cur)[0] == target
        downstream_steps += steps
        solved += 1

    total_steps = setup_steps + downstream_steps
    integration_gain = baseline_cost - total_steps
    assert integration_gain > 0

    return {
        "baseline_cost": baseline_cost,
        "setup_steps": setup_steps,
        "downstream_steps": downstream_steps,
        "total_steps": total_steps,
        "integration_gain": integration_gain,
        "external_success": solved,
        "internal_coherence": solved,
        "new_goals_created": 1,
    }


def main() -> None:
    r1 = run_regime_fixed_habit()
    r2 = run_regime_ungrounded_circular()
    r3 = run_regime_grounded_recursive()

    assert r1["total_steps"] == 32 and r1["external_success"] == 4
    assert r2["internal_coherence"] == 4 and r2["external_success"] == 0
    assert r3["external_success"] == 4 and r3["total_steps"] < r1["total_steps"]
    assert r3["new_goals_created"] == 1

    print(
        f"fixed_habit: steps={r1['total_steps']} "
        f"external={r1['external_success']}/4 internal={r1['internal_coherence']}/4"
    )
    print(
        f"ungrounded_circular: cost={r2['total_cost']} "
        f"external={r2['external_success']}/4 internal={r2['internal_coherence']}/4"
    )
    print(
        f"grounded_recursive: setup={r3['setup_steps']} "
        f"downstream={r3['downstream_steps']} total={r3['total_steps']} "
        f"gain={r3['integration_gain']} external={r3['external_success']}/4"
    )


if __name__ == "__main__":
    main()
