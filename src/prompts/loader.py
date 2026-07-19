"""Safe prompt-file loading."""
from pathlib import Path
PROMPTS_DIRECTORY = Path(__file__).parent
def load_prompt(agent_name: str) -> str:
    if not agent_name.isidentifier(): raise ValueError("Agent prompt names must be valid Python identifiers.")
    path = PROMPTS_DIRECTORY / f"{agent_name}.md"
    if not path.is_file(): raise FileNotFoundError(f"Prompt file not found for agent: {agent_name}")
    return path.read_text(encoding="utf-8").strip()
