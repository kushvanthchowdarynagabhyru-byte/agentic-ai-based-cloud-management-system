# Agentic AI-Based Cloud Management System

An agent that manages cloud services: it observes metrics, plans actions,
carries them out, verifies the result and logs its decisions.

## Run
Requires Python 3.8+. No extra libraries or cloud account.

    python main.py                  # asks approval for large changes
    python main.py --auto           # fully automatic
    python main.py --seed 5         # repeatable demo
    python -m unittest              # tests

## Files
| File | Purpose |
|---|---|
| cloud.py | Simulated cloud: servers, traffic, failures, costs |
| agent.py | Agent: goals, planning, actions, approval, memory |
| main.py | Runs the cycles and shows results |
| test_project.py | Unit tests |

## Agent behaviour
- Restarts failed servers
- Adds servers when CPU is above 80%
- Removes servers after 3 checks below 35%
- Asks a human before changing 3 or more servers at once

## Notes
The cloud is **simulated** and the planner is algorithmic, with no language model.
Possible extensions: LLM-based planner, real cloud SDK, web dashboard, load forecasting.
