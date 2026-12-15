# AgentLens

A learning project exploring how people can inspect and supervise automated invoice processing. The first milestone is a simulated agent using fictional invoices.

## Local setup

From the repository root, create a virtual environment once with `python3 -m venv .venv`. Activate it in each new shell with `source .venv/bin/activate`. This milestone uses only the Python standard library.

Run tests with `PYTHONPATH=src python -m unittest discover -s tests -v`. The command scopes the import path to this run.

## First milestone

Implement agent registration and archiving in `src/agentlens/agent.py`. The initial tests describe the public interface and will fail until you implement it. Task assignment is a later exercise.
