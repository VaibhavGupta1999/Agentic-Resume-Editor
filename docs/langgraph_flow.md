# LangGraph Flow

The orchestration is handled by a `StateGraph` with the following structure:

## Nodes
- **Router**: Determines intent based on user input.
- **Company Agent**: Executed if intent is company optimization.
- **JD Agent**: Executed if intent is job description matching.
- **Translation Agent**: Executed if intent is translation.
- **Section Agent**: Executed if intent is section enhancement.
- **Final Response**: Formats the output for the user.

## Edges
- `Start` -> `Router`
- `Router` -> `[Agent Node]` (Conditional)
- `[Agent Node]` -> `Final Response`
- `Final Response` -> `End`

## State
The shared state includes:
- `resume_text`: Current resume content.
- `conversation_history`: Chat context.
- `changes`: List of modifications made.
