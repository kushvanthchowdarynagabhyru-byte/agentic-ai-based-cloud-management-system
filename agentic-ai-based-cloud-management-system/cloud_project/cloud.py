"""Simulated cloud environment.

To manage a real cloud, replace this class with one that has the same
methods and calls your provider's SDK (AWS, Azure or Google Cloud).
"""
import random

SERVER_CAPACITY = 100   # requests per second one server can handle
SERVER_COST = 0.10      # cost per server per hour


class Cloud:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.services = {"web": {"servers": 3, "demand": 180, "failed": 0},
                         "api": {"servers": 2, "demand": 120, "failed": 0},
                         "worker": {"servers": 4, "demand": 100, "failed": 0}}

    def tick(self):
        """Move time forward: traffic changes and servers may fail."""
        for s in self.services.values():
            s["demand"] = max(20, s["demand"] * self.rng.uniform(0.85, 1.18))
            if self.rng.random() < 0.01:
                s["demand"] *= 2                     # traffic spike
            if s["servers"] > s["failed"] and self.rng.random() < 0.05:
                s["failed"] += 1                     # server crash

    def metrics(self, name):
        s = self.services[name]
        healthy = s["servers"] - s["failed"]
        cpu = 100 * s["demand"] / (healthy * SERVER_CAPACITY) if healthy else 999
        return {"service": name, "servers": s["servers"], "healthy": healthy,
                "failed": s["failed"], "demand": s["demand"], "cpu": cpu,
                "cost": s["servers"] * SERVER_COST}

    # --- actions the agent may use ---
    def add_servers(self, name, count):
        self.services[name]["servers"] += count

    def remove_servers(self, name, count):
        self.services[name]["servers"] -= count

    def restart_failed(self, name):
        self.services[name]["failed"] = 0
