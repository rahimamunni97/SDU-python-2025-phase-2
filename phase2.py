# main module

import numpy as np
import matplotlib.pyplot as plt


# =========================
# METRICS (global, simple)
# =========================
METRICS_HISTORY = {
    "t": [],
    "served": [],
    "expired": [],
    "avg_wait": []
}

def plot_metrics():
    """Call this AFTER simulation window closes."""
    t = METRICS_HISTORY["t"]
    if not t:
        print("No metrics recorded, nothing to plot.")
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ax1.plot(t, METRICS_HISTORY["served"], label="Served")
    ax1.plot(t, METRICS_HISTORY["expired"], label="Expired")
    ax1.set_xlabel("Time (tick)")
    ax1.set_ylabel("Count")
    ax1.set_title("Served vs Expired Requests")
    ax1.legend()

    ax2.plot(t, METRICS_HISTORY["avg_wait"], label="Average wait (delivered)")
    ax2.set_xlabel("Time (tick)")
    ax2.set_ylabel("Time (ticks)")
    ax2.set_title("Average Waiting Time")
    ax2.legend()

    plt.tight_layout()
    plt.show()


# =========================
# CORE CLASSES
# =========================

class Point:  # Janek
    """
    Value class representing a position on the map.

    Attributes:
        x: float
        y: float
    """
    x: float
    y: float

    def __init__(self, x: float, y: float) -> None:
        """Initializes a point with x and y coordinates."""
        self.x = float(x)
        self.y = float(y)

    def distance_to(self, other: "Point") -> float:
        """Returns the Euclidean distance between this point and other."""
        x_dist = self.x - other.x
        y_dist = self.y - other.y
        return float(np.sqrt(x_dist**2 + y_dist**2))

    def __add__(self, other: "Point"):
        if not isinstance(other, Point):
            raise TypeError("not a point")
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Point"):
        if not isinstance(other, Point):
            raise TypeError("not a point")
        return Point(self.x - other.x, self.y - other.y)

    def __iadd__(self, other: "Point"):
        if not isinstance(other, Point):
            raise TypeError("not a point")
        self.x += other.x
        self.y += other.y
        return self

    def __isub__(self, other: "Point"):
        if not isinstance(other, Point):
            raise TypeError("not a point")
        self.x -= other.x
        self.y -= other.y
        return self

    # ✅ FIXED: correct signature + isinstance usage
    def __mul__(self, scalar: float | int):
        """Multiply point by scalar."""
        if not isinstance(scalar, (int, float)):
            raise TypeError("not a scalar")
        return Point(self.x * scalar, self.y * scalar)

    # ✅ FIXED: correct signature + isinstance usage
    def __rmul__(self, scalar: float | int):
        """Right-multiply point by scalar."""
        return self.__mul__(scalar)


class Request:  # Janek
    """
    Represents a single food-delivery request with pickup and drop-off locations.
    """

    def __init__(self, id: int, pickup: Point, dropoff: Point, creation_time: int) -> None:
        self.id = int(id)
        self.pickup = pickup
        self.dropoff = dropoff
        self.creation_time = int(creation_time)
        self.status = "WAITING"
        self.assigned_driver_id = None
        self.wait_time = 0

    def is_active(self) -> bool:
        return self.status in ("WAITING", "ASSIGNED", "PICKED")

    def mark_assigned(self, driver_id: int) -> None:
        if self.status == "WAITING" and self.assigned_driver_id is None:
            self.status = "ASSIGNED"
            self.assigned_driver_id = int(driver_id)

    def mark_picked(self, t: int) -> None:
        if self.status == "ASSIGNED" and self.assigned_driver_id is not None:
            self.status = "PICKED"

    def mark_delivered(self, t: int) -> None:
        if self.status == "PICKED" and self.assigned_driver_id is not None:
            self.status = "DELIVERED"

    def mark_expired(self, t: int, max_wait: int) -> None:
        if self.is_active() and (t - self.creation_time) >= max_wait:
            self.status = "EXPIRED"

    def update_wait(self, current_time: int) -> None:
        self.wait_time = int(current_time - self.creation_time)


class Offer:  # Janek
    """A data object describing a proposal from the dispatcher to a driver."""

    def __init__(self, driver: "Driver", request: Request):
        self.driver = driver
        self.request = request
        self.estimated_reward = 0.0

        dist_to_pickup = driver.position.distance_to(request.pickup)
        trip_dist = request.pickup.distance_to(request.dropoff)
        total_dist = dist_to_pickup + trip_dist

        if driver.speed <= 0:
            self.estimated_travel_time = float("inf")
        else:
            self.estimated_travel_time = total_dist / driver.speed


# =========================
# BEHAVIOUR + MUTATION
# =========================

class DriverBehaviour:  # Bipasha
    def decide(self, driver: "Driver", offer: Offer, time: int) -> bool:
        """Return True if the driver accepts the offer, False otherwise."""
        raise NotImplementedError


class EarningsMaxBehaviour(DriverBehaviour):
    """
    Minimal behaviour: accept if offer is not too long.
    (Simple rule so the simulation actually assigns.)
    """
    def __init__(self, max_travel_time: float = 25.0):
        self.max_travel_time = float(max_travel_time)

    def decide(self, driver: "Driver", offer: Offer, time: int) -> bool:
        return offer.estimated_travel_time <= self.max_travel_time


class MutationRule:  # Bipasha
    def maybe_mutate(self, driver: "Driver", time: int) -> None:
        raise NotImplementedError


class SimpleMutationRule(MutationRule):
    """
    Minimal mutation:
    If driver has delivered 3 trips, become a bit more selective (lower max_travel_time).
    """
    def maybe_mutate(self, driver: "Driver", time: int) -> None:
        delivered = sum(1 for h in driver.history if h[0] == "DELIVERED")
        if isinstance(driver.behaviour, EarningsMaxBehaviour) and delivered >= 3:
            driver.behaviour.max_travel_time = 18.0


# =========================
# DRIVER
# =========================

class Driver:  # Janek
    """Represents a driver agent."""

    def __init__(self, id: int, position: Point, speed: float):
        self.id = int(id)
        self.position = position
        self.speed = float(speed)
        self.status = "IDLE"
        self.current_request = None
        self.behaviour = EarningsMaxBehaviour()
        self.history = []

    def assign_request(self, request: Request, current_time: int) -> None:
        if self.status == "IDLE" and self.current_request is None:
            self.current_request = request
            self.status = "TO_PICKUP"
            request.mark_assigned(self.id)

    def target_point(self) -> Point | None:
        if self.current_request is None:
            return None
        if self.status == "TO_PICKUP":
            return self.current_request.pickup
        if self.status == "TO_DROPOFF":
            return self.current_request.dropoff
        return None

    def step(self, dt: float) -> None:
        target = self.target_point()
        if target is None:
            return

        distance_can_move = self.speed * dt
        distance = self.position.distance_to(target)

        if distance <= 0:
            return

        if distance_can_move >= distance:
            self.position = Point(target.x, target.y)
        else:
            dx = target.x - self.position.x
            dy = target.y - self.position.y
            factor = distance_can_move / distance
            self.position = Point(self.position.x + dx * factor, self.position.y + dy * factor)

    def complete_pickup(self, time: int) -> None:
        if self.current_request is None:
            return
        if self.status == "TO_PICKUP" and self.position.distance_to(self.current_request.pickup) < 1e-6:
            self.status = "TO_DROPOFF"
            self.current_request.mark_picked(time)

    def complete_dropoff(self, time: int) -> None:
        if self.current_request is None:
            return
        if self.status == "TO_DROPOFF" and self.position.distance_to(self.current_request.dropoff) < 1e-6:
            self.current_request.mark_delivered(time)
            self.history.append(("DELIVERED", self.current_request.id, time))
            self.current_request = None
            self.status = "IDLE"


# =========================
# POLICIES
# =========================

class DispatchPolicy:  # Bipasha
    def assign(self, drivers: list[Driver], requests: list[Request], time: int) -> list[tuple[Driver, Request]]:
        raise NotImplementedError


class NearestNeighborPolicy(DispatchPolicy):
    """Assign each idle driver the nearest waiting request (greedy)."""

    def assign(self, drivers: list[Driver], requests: list[Request], time: int) -> list[tuple[Driver, Request]]:
        waiting = [r for r in requests if r.status == "WAITING"]
        pairs: list[tuple[Driver, Request]] = []

        used_requests = set()
        for d in drivers:
            if d.status != "IDLE":
                continue

            best_r = None
            best_dist = float("inf")
            for r in waiting:
                if r.id in used_requests:
                    continue
                dist = d.position.distance_to(r.pickup)
                if dist < best_dist:
                    best_dist = dist
                    best_r = r

            if best_r is not None:
                used_requests.add(best_r.id)
                pairs.append((d, best_r))

        return pairs


class GlobalGreedyPolicy(DispatchPolicy):
    """
    Build all (driver, request) candidates with cost and pick globally smallest costs.
    """

    def assign(self, drivers: list[Driver], requests: list[Request], time: int) -> list[tuple[Driver, Request]]:
        idle = [d for d in drivers if d.status == "IDLE"]
        waiting = [r for r in requests if r.status == "WAITING"]

        candidates = []
        for d in idle:
            for r in waiting:
                cost = d.position.distance_to(r.pickup) + r.pickup.distance_to(r.dropoff)
                candidates.append((cost, d, r))

        candidates.sort(key=lambda x: x[0])

        used_d = set()
        used_r = set()
        pairs = []
        for cost, d, r in candidates:
            if d.id in used_d or r.id in used_r:
                continue
            used_d.add(d.id)
            used_r.add(r.id)
            pairs.append((d, r))
        return pairs


# =========================
# GENERATOR
# =========================

class RequestGenerator:  # Janek
    def __init__(self, rate: float, width: float, height: float, seed: int = 0):
        self.rate = float(rate)
        self.width = float(width)
        self.height = float(height)
        self.rng = np.random.default_rng(seed)
        self.next_id = 0

    def _random_point(self) -> Point:
        return Point(self.rng.uniform(0, self.width), self.rng.uniform(0, self.height))

    def maybe_generate(self, time: int) -> list[Request]:
        """
        Simple generation: with probability rate, generate 1 request.
        (rate in [0,1] is easy and stable)
        """
        new_requests = []
        if self.rng.random() < self.rate:
            pickup = self._random_point()
            dropoff = self._random_point()
            self.next_id += 1
            new_requests.append(Request(self.next_id, pickup, dropoff, time))
        return new_requests


# =========================
# SIMULATION
# =========================

class DeliverySimulation:  # Lubaba
    def __init__(
        self,
        drivers: list[Driver],
        dispatch_policy: DispatchPolicy,
        generator: RequestGenerator,
        mutation_rule: MutationRule,
        max_wait: int = 30,
        dt: float = 1.0
    ):
        self.drivers = drivers
        self.dispatch_policy = dispatch_policy
        self.generator = generator
        self.mutation_rule = mutation_rule
        self.max_wait = int(max_wait)
        self.dt = float(dt)

        self.requests: list[Request] = []
        self.time = 0

    def tick(self) -> None:
        """Advance the simulation by one time step."""
        t = self.time

        # 1) Generate new requests
        self.requests.extend(self.generator.maybe_generate(t))

        # 2) Update waiting times and expire
        for r in self.requests:
            if r.is_active():
                r.update_wait(t)
                r.mark_expired(t, self.max_wait)

        # 3) Proposed assignments
        proposals = self.dispatch_policy.assign(self.drivers, self.requests, t)

        # 4) Offers + accept/reject
        accepted: list[tuple[Driver, Request]] = []
        for d, r in proposals:
            if d.status != "IDLE" or r.status != "WAITING":
                continue
            offer = Offer(d, r)
            if d.behaviour.decide(d, offer, t):
                accepted.append((d, r))

        # 5) Finalize assignments (simple conflict-free due to policy selection)
        for d, r in accepted:
            if d.status == "IDLE" and r.status == "WAITING":
                d.assign_request(r, t)

        # 6) Move drivers + pickup/dropoff events
        for d in self.drivers:
            d.step(self.dt)
            d.complete_pickup(t)
            d.complete_dropoff(t)

        # 7) Apply mutation
        for d in self.drivers:
            self.mutation_rule.maybe_mutate(d, t)

        # 8) Metrics record
        served = sum(1 for r in self.requests if r.status == "DELIVERED")
        expired = sum(1 for r in self.requests if r.status == "EXPIRED")
        avg_wait = (
            sum(r.wait_time for r in self.requests if r.status == "DELIVERED")
            / max(1, served)
        )
        METRICS_HISTORY["t"].append(t)
        METRICS_HISTORY["served"].append(served)
        METRICS_HISTORY["expired"].append(expired)
        METRICS_HISTORY["avg_wait"].append(avg_wait)

        # 9) Increment time
        self.time += 1

    def get_snapshot(self) -> dict:
        """
        Dictionary format for GUI adapter.
        """
        drivers_list = [{"x": d.position.x, "y": d.position.y, "heading": 0.0} for d in self.drivers]
        pickups = [(r.pickup.x, r.pickup.y) for r in self.requests if r.status in ("WAITING", "ASSIGNED")]
        dropoffs = [(r.dropoff.x, r.dropoff.y) for r in self.requests if r.status == "PICKED"]

        served = METRICS_HISTORY["served"][-1] if METRICS_HISTORY["served"] else 0
        expired = METRICS_HISTORY["expired"][-1] if METRICS_HISTORY["expired"] else 0

        return {
            "t": self.time,
            "drivers": drivers_list,
            "pickups": pickups,
            "dropoffs": dropoffs,
            "served": served,
            "expired": expired,
        }
