# Workflows

Markdown SOPs that tell the agent exactly what to do, step by step. These are the instructions layer of the WAT framework.

## What a Workflow Is

A workflow defines:
- **Objective** — what we're trying to accomplish
- **Inputs** — what's needed before starting
- **Steps** — which tools to run and in what order
- **Expected output** — what done looks like
- **Edge cases** — known failure modes and how to handle them

## How to Use Them

When you give the agent a task, it finds the relevant workflow, reads it, and follows the steps. The agent uses its judgment to handle ambiguity — but the workflow keeps it on track.

## How to Write One

Copy `example_workflow.md` as your starting point. Fill in each section. Be specific about tool commands and what to do with the output. Add edge cases as you discover them.

## Keeping Workflows Current

Workflows should evolve. When you find a better method, hit a rate limit, or discover a constraint, update the workflow. That's how the system gets more reliable over time.

## Available Workflows

| Workflow | Description |
|----------|-------------|
| `example_workflow.md` | Template — copy this to create a new workflow |
