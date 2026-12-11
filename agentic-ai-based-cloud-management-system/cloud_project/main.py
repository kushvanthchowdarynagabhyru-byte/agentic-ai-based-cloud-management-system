"""Agentic AI-Based Cloud Management System - run this file."""
import argparse
import json
import time

from agent import CloudAgent
from cloud import Cloud


def ask(question):
    try:
        return input(f"  {question} [y/N] ").strip().lower() == "y"
    except EOFError:
        return False


def main():
    parser = argparse.ArgumentParser(description="Agentic cloud manager")
    parser.add_argument("--cycles", type=int, default=20)
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--auto", action="store_true", help="approve all actions")
    parser.add_argument("--seed", type=int, help="repeat the same simulation")
    args = parser.parse_args()

    cloud = Cloud(args.seed)
    agent = CloudAgent(cloud, (lambda q: True) if args.auto else ask)
    total_cost = 0.0

    try:
        for cycle in range(1, args.cycles + 1):
            cloud.tick()
            print(f"\nCycle {cycle}")
            for name in cloud.services:
                m = cloud.metrics(name)
                print(f"  {name:7} servers {m['healthy']}/{m['servers']}  "
                      f"demand {m['demand']:5.0f}  CPU {m['cpu']:4.0f}%")
            agent.run_cycle()
            total_cost += sum(cloud.metrics(n)["cost"] for n in cloud.services)
            time.sleep(args.delay)
    except KeyboardInterrupt:
        print("\nStopped by user.")

    with open("agent_log.json", "w") as f:
        json.dump(agent.memory, f, indent=2)
    print(f"\nActions logged: {len(agent.memory)} (agent_log.json)")
    print(f"Estimated cost, counting each cycle as one hour: ${total_cost:.2f}")


if __name__ == "__main__":
    main()
