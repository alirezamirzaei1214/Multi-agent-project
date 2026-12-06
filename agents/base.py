"""BaseAgent: common parent class for all agents."""
from pydantic import BaseModel

import llm


class BaseAgent:
    """All agents inherit from this class."""

    name = "base"

    def __init__(self, prompt_file=None):
        # if no prompt file given, use the agent name (writer.md, reviewer.md, ...)
        if prompt_file is None:
            prompt_file = f"{self.name}.md"
        self.system_prompt = llm.load_prompt(prompt_file)

    def run(self, user_prompt, temperature=None):
        return llm.chat(self.system_prompt, user_prompt, temperature)

    def run_structured(self, user_prompt, model: type[BaseModel], temperature=None):
        raw = self.run(user_prompt, temperature)
        try:
            return model.model_validate_json(raw)
        except Exception:
            fix_prompt = (
                user_prompt
                + "\n\nYour previous output was not valid JSON. "
                + "Reply ONLY with valid JSON, no extra text. "
                + f"Expected schema:\n{model.model_json_schema()}"
            )
            raw2 = self.run(fix_prompt, temperature)
            return model.model_validate_json(raw2)
