"""Goal-driven agent: observe -> plan -> act -> verify -> remember.

Goals: keep CPU near the target and avoid paying for idle servers.
The planner is a transparent algorithm, not a language model.
"""
from math import ceil

from cloud import SERVER_CAPACITY

TARGET_CPU = 60
LOW_CPU, HIGH_CPU = 35, 80
MIN_SERVERS, MAX_SERVERS = 2, 10
APPROVAL_SIZE = 3       # adding or removing this many servers needs approval


class CloudAgent:
    def __init__(self, cloud, approve):
        self.cloud = cloud
        self.approve = approve      # function(question) -> True/False
        self.memory = []            # history of decisions and results
        self.calm = {}              # service -> consecutive low-load checks

    def plan(self, m):
        """Return a list of (action, count, reason)."""
        steps = []
        if m["failed"]:
            steps.append(("restart_failed", 0, f"{m['failed']} server(s) down"))

        # Plan as if the failed servers are back after the restart.
        servers = m["servers"]
        cpu = 100 * m["demand"] / (servers * SERVER_CAPACITY)
        needed = ceil(m["demand"] / (SERVER_CAPACITY * TARGET_CPU / 100))
        needed = min(MAX_SERVERS, max(MIN_SERVERS, needed))
        name = m["service"]
        self.calm[name] = self.calm.get(name, 0) + 1 if cpu < LOW_CPU else 0

        if cpu > HIGH_CPU and needed > servers:
            steps.append(("add_servers", needed - servers, f"CPU would be {cpu:.0f}%"))
        elif self.calm[name] >= 3 and needed < servers:
            # Wait for 3 calm checks so the agent does not flip back and forth.
            steps.append(("remove_servers", servers - needed, "load stayed low"))
        return steps

    def act(self, name, action, count):
        if count >= APPROVAL_SIZE:
            verb = action.replace("_servers", "")
            if not self.approve(f"Approve: {verb} {count} servers for '{name}'?"):
                return False
        tool = getattr(self.cloud, action)
        if action == "restart_failed":
            tool(name)
        else:
            tool(name, count)
        return True

    def run_cycle(self):
        for name in self.cloud.services:
            before = self.cloud.metrics(name)                    # observe
            for action, count, reason in self.plan(before):      # plan
                done = self.act(name, action, count)             # act
                after = self.cloud.metrics(name)                 # verify
                result = "done" if done else "rejected"
                self.memory.append({"service": name, "action": action, "count": count,
                                    "reason": reason, "result": result})
                print(f"  AGENT {name}: {action} {count or ''} ({reason}) -> "
                      f"{result}, CPU {after['cpu']:.0f}%")
