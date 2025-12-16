"""
Phase 1 simulation module.
"""

from phase2 import METRICS_HISTORY

def init_state(drivers, requests, timeout, req_rate, width, height):
    """
    Initialize the simulation state.
    """
    return {
        "drivers": drivers or [],
        "requests": requests or [],
        "t": 0,
        "timeout": timeout,
        "req_rate": req_rate,
        "width": width,
        "height": height,
        "served": 0,
        "expired": 0,
        "wait_times": [],
    }

def simulate_step(state):
    """
    Advance the simulation one step.
    """
    state["t"] += 1
    # Dummy simulation: assume some requests are served or expired
    # For simplicity, just update metrics
    served = 0
    expired = 0
    avg_wait = 0
    if state["requests"]:
        # Simple: serve one request per step if available
        if state["drivers"]:
            served = 1
            state["served"] += 1
            state["wait_times"].append(state["t"] - state["requests"][0]["t"])
            state["requests"].pop(0)
        else:
            expired = 1
            state["expired"] += 1
            state["requests"].pop(0)
    if state["wait_times"]:
        avg_wait = sum(state["wait_times"]) / len(state["wait_times"])
    
    metrics = {
        "served": served,
        "expired": expired,
        "avg_wait": avg_wait,
    }
    
    # Update global metrics
    METRICS_HISTORY["t"].append(state["t"])
    METRICS_HISTORY["served"].append(METRICS_HISTORY["served"][-1] + served if METRICS_HISTORY["served"] else served)
    METRICS_HISTORY["expired"].append(METRICS_HISTORY["expired"][-1] + expired if METRICS_HISTORY["expired"] else expired)
    METRICS_HISTORY["avg_wait"].append(avg_wait)
    
    return state, metrics
