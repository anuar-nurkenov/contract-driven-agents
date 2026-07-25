"""Capability comes from a typed contract — never from a prompt.

A prompt is a request, not a grant. If an agent's abilities are described in
its system prompt, three things drift apart the moment anyone edits
anything: what the prompt claims, what tools are actually wired to the
agent's turn, and what the interface tells the user the agent is. This
module makes that drift structurally impossible: a single registry is the
only source of truth, and the runtime enforces it in code, not in
instructions.

The rule: no registry entry, no tool — regardless of what any prompt asks for.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Status(str, Enum):
    LIVE = "live"
    COMING = "coming"


class Tier(str, Enum):
    FREE = "free"
    PAID = "paid"


@dataclass(frozen=True)
class AgentContract:
    """A data entry, not a prose description. The interface renders the
    agent FROM this — it cannot show a tool, a model, or a "live" status
    that isn't declared here."""

    name: str
    status: Status
    tier: Tier
    tools: frozenset[str]
    writes: frozenset[str]
    brain: str  # a real, pinned model id — never a label that silently
    # falls through to a cheaper model.


class CapabilityDenied(Exception):
    pass


class AgentRuntime:
    """Enforces the contract on every entry point. A prompt asking an agent
    to use an ungranted tool changes nothing here — the guard is in the
    runtime, not in the instructions the model was given."""

    def __init__(self, contract: AgentContract):
        self.contract = contract

    def invoke(self, requesting_tier: Tier) -> None:
        if self.contract.status is not Status.LIVE:
            raise CapabilityDenied(
                f'"{self.contract.name}" is status={self.contract.status.value} — '
                f"not invokable, regardless of what the UI or a prompt implies."
            )
        if self.contract.tier is Tier.PAID and requesting_tier is Tier.FREE:
            raise CapabilityDenied(
                f'"{self.contract.name}" requires tier=paid; '
                f"refused server-side, not by the client's own claim about its tier."
            )

    def call_tool(self, tool_name: str) -> str:
        """No registry entry, no tool. This is checked here — the one place
        every tool call passes through — not trusted to prompt wording."""
        if tool_name not in self.contract.tools:
            raise CapabilityDenied(
                f'"{self.contract.name}" has no tool "{tool_name}" in its contract. '
                f"A prompt asking for it grants nothing."
            )
        return f'"{self.contract.name}" called "{tool_name}" (declared, permitted)'

    def write_to(self, store: str) -> str:
        if store not in self.contract.writes:
            raise CapabilityDenied(
                f'"{self.contract.name}" is not permitted to write to "{store}".'
            )
        return f'"{self.contract.name}" wrote to "{store}" (declared, permitted)'
