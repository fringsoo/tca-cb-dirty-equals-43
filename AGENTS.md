# TCA repository workflow

This repository uses Team Code Agent (TCA). A normal user request is the product goal; do not ask the user to assign an A/M role. Before changing shared code, publish a Claim and wait for C to allow execution.

Minimum workflow:

1. Read `.tca/protocol.md`.
2. Read `.tca/project.yaml` for the project ID, TCA MCP URL, and token environment variable.
3. Read the stable `TCA_AGENT_ID` from the workspace `.env`. The shared `TCA_API_TOKEN` must already be available to the MCP client from the machine-level environment or secret store. Never generate, request, or print it.
4. Create a new claim ID for each user request, preferably `<TCA_AGENT_ID>-<task-slug>`.
5. Before editing shared code, publish `.tca/claim.yaml` on `tca/claim/<TCA_AGENT_ID>/<claim-id>`.
6. The Claim `author` must equal `TCA_AGENT_ID`; use `feature/<TCA_AGENT_ID>/<claim-id>` for the work branch.
7. Query the Claim through TCA MCP using both `project_id` and `claim_id`.
8. Start editing only when `allowed_actions` contains `start_execution`, and call `start_execution` first.
9. Commit and push the work branch, then call `complete_claim(project_id, claim_id)`.

C is the only authority for Claim state. If TCA MCP tools are unavailable, stop before modifying shared code and report that the workspace is not connected.

M is an external coordination Agent with its own read-only checkout. M continuously calls `wait_for_coordination_task`, evaluates conflicts and dependencies, and submits recommendations through MCP. M does not edit this repository or the TCA database.
