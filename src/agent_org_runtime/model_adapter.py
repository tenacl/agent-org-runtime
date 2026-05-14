from __future__ import annotations

import subprocess
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ModelResponse:
    text: str
    provider: str
    model: str


class ModelAdapter(Protocol):
    """Boundary between AgentRunner and a model backend.

    The runner should not know whether the response came from a deterministic
    local fallback, Hermes, an OpenAI-compatible endpoint, or a local model.
    """

    def generate(self, prompt: str) -> ModelResponse:
        raise NotImplementedError


class LocalModelAdapter:
    """Offline deterministic fallback used for tests and no-key smoke runs."""

    provider = "local"
    model = "deterministic"

    def generate(self, prompt: str) -> ModelResponse:
        task_line = next((line for line in reversed(prompt.splitlines()) if line.startswith("Task: ")), "Task: unknown")
        return ModelResponse(
            text=(
                f"{task_line}\n"
                "Mode: local-deterministic-runner\n"
                "Result: Task packet prepared from Agent Card. "
                "A real Model Adapter can now replace this local runner.\n"
                "Next required check: send this output to a Verifier Runner before promotion evidence is trusted."
            ),
            provider=self.provider,
            model=self.model,
        )


class FakeModelAdapter:
    """Test helper adapter that captures the prompt and returns a fixed answer."""

    def __init__(self, output: str, provider: str = "fake", model: str = "fake-model") -> None:
        self.output = output
        self.provider = provider
        self.model = model
        self.last_prompt: str | None = None

    def generate(self, prompt: str) -> ModelResponse:
        self.last_prompt = prompt
        return ModelResponse(text=self.output, provider=self.provider, model=self.model)


class CommandModelAdapter:
    """Model adapter backed by a local command.

    The prompt is sent to stdin and stdout becomes the model response. This keeps
    the runtime provider-agnostic: the command can be `hermes ...`, `ollama run`,
    `llm`, or any local wrapper, while tests stay offline and deterministic.
    """

    provider = "command"

    def __init__(self, command: list[str], timeout_seconds: int = 120) -> None:
        if not command:
            raise ValueError("command must not be empty")
        self.command = command
        self.timeout_seconds = timeout_seconds

    @property
    def model(self) -> str:
        return " ".join(self.command)

    def generate(self, prompt: str) -> ModelResponse:
        completed = subprocess.run(
            self.command,
            input=prompt,
            text=True,
            capture_output=True,
            timeout=self.timeout_seconds,
            check=False,
        )
        if completed.returncode != 0:
            stderr = completed.stderr.strip()
            raise RuntimeError(f"model command failed with exit code {completed.returncode}: {stderr}")
        return ModelResponse(text=completed.stdout.strip(), provider=self.provider, model=self.model)


def build_model_adapter(kind: str, command: str | None = None) -> ModelAdapter:
    if kind == "local":
        return LocalModelAdapter()
    if kind == "command":
        if command is None or not command.strip():
            raise ValueError("--model-command is required when --model-adapter=command")
        return CommandModelAdapter(command=["/bin/zsh", "-lc", command])
    raise ValueError(f"unknown model adapter: {kind}")
