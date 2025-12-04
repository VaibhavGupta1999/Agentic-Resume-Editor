# Context Engineering

To ensure agents have full context, we maintain a `AgentState` object that persists across the graph execution.

## Key Context Elements
1. **Conversation History**: Allows agents to refer to previous user instructions.
2. **Parsed Resume**: Structured JSON format of the resume allows agents to target specific sections without re-parsing.
3. **Agent Outputs**: Each agent writes its output to a specific key in the state, allowing downstream agents (or the final response node) to aggregate results.

## Strategy
- **Pre-retrieval**: Before calling an agent, we check if required context (e.g., Company Name) is in the state. If not, we ask the user.
- **Post-processing**: Agent outputs are merged into the `changes` list to track version history.
