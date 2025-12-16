"""
Phase 1 IO module.
"""

import csv
import random
from typing import List, Dict, Any

# ------------------------- 
# Driver functions
# -------------------------

def load_drivers(path: str) -> List[Dict[str, Any]]:
    drivers = []
    with open(path, 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if row and not row[0].startswith('#'):
                px, py = map(int, row)
                drivers.append({"id": len(drivers), "x": px, "y": py})
    return drivers

def save_drivers(drivers: List[Dict[str, Any]], path: str) -> None:
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["#id,x,y"])
        for d in drivers:
            writer.writerow([d["id"], d["x"], d["y"]])

def generate_drivers(n: int, width: int, height: int) -> List[Dict[str, Any]]:
    drivers = []
    for i in range(n):
        x = random.randint(0, width)
        y = random.randint(0, height)
        drivers.append({"id": i, "x": x, "y": y})
    return drivers


# -------------------------
# Request functions
# -------------------------

def load_requests(path: str) -> List[Dict[str, Any]]:
    requests = []
    with open(path, 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if row and not row[0].startswith('#'):
                t, px, py, dx, dy = map(int, row)
                requests.append({"id": len(requests), "t": t, "pickup": {"x": px, "y": py}, "dropoff": {"x": dx, "y": dy}})
    return requests

def save_requests(requests: List[Dict[str, Any]], path: str) -> None:
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["#id,t,px,py,dx,dy"])
        for r in requests:
            writer.writerow([r["id"], r["t"], r["pickup"]["x"], r["pickup"]["y"], r["dropoff"]["x"], r["dropoff"]["y"]])

def generate_requests(start_t: int, out_list: List[Dict[str, Any]], req_rate: float, width: int, height: int) -> None:
    # Simple generation: add some requests
    for i in range(int(req_rate * 10)):  # arbitrary
        t = start_t + i
        px = random.randint(0, width)
        py = random.randint(0, height)
        dx = random.randint(0, width)
        dy = random.randint(0, height)
        out_list.append({"id": len(out_list), "t": t, "pickup": {"x": px, "y": py}, "dropoff": {"x": dx, "y": dy}})


# -------------------------
# Generic IO stubs
# -------------------------

def load_data(*args, **kwargs):
    return None

def save_data(*args, **kwargs):
    return None
