# Workflow: [Name]

## Objective
What does this workflow accomplish? One or two sentences max.

## Inputs Required
- `input_1` — description and where to get it
- `input_2` — description and where to get it

## Steps

### 1. [First step name]
**Tool:** `tools/tool_name.py`
**Command:**
```bash
python tools/tool_name.py <arg1> <arg2>
```
**What to do with the output:** Describe what you're looking for and how to use it in the next step.

### 2. [Second step name]
**Tool:** `tools/another_tool.py`
**Command:**
```bash
python tools/another_tool.py <input>
```
**What to do with the output:** Describe next action.

### 3. [Final step]
**Destination:** Where does the final output go? (e.g., Google Sheet, Slides deck, file in `.tmp/`)

## Expected Output
- What the deliverable looks like
- Where it lives when done

## Edge Cases & Known Issues
- **Rate limits:** If you hit a rate limit on X, wait N seconds and retry. Prefer batch endpoint Y.
- **Empty results:** If step 2 returns nothing, check that input_1 is correctly formatted.
- **Auth errors:** Re-run `python tools/refresh_google_token.py` and retry.

## Notes
Any other context, gotchas, or lessons learned while running this workflow.
