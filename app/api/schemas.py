from pydantic import BaseModel, Field, field_validator
from typing import List


class PromptRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Prompt to analyze for prompt injection"
    )

    @field_validator("prompt")
    @classmethod
    def validate_prompt(cls, value):
        if not value.strip():
            raise ValueError("Prompt cannot contain only whitespace")
        return value


class BatchPromptRequest(BaseModel):
    prompts: List[str] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="List of up to 10 prompts"
    )

    @field_validator("prompts")
    @classmethod
    def validate_prompts(cls, values):
        for prompt in values:
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError("Every prompt must be a non-empty string")
            if len(prompt) > 10000:
                raise ValueError("Each prompt must be at most 10000 characters")
        return values