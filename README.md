# Contract-driven AI agents

A reference implementation of the rule that makes one class of AI-agent bug
structurally impossible: an agent claiming a capability it doesn't have.
Backs the case study on
[anuarnurkenov.com](https://anuarnurkenov.com/case-studies/contract-driven-agents/).

## The core idea

A multi-agent product has a failure mode that's easy to ship and hard to
notice: the interface advertises an agent that can do X, the prompt *asks*
it to do X, but nothing actually grants X. The demo works. Then a user hits
the gap.

**A single registry is the only source of truth, and capability comes from
a typed contract — never from a prompt.** No registry entry, no tool. A
prompt asking for an ungranted power changes nothing.

## Why prompts can't be the source of truth

If an agent's abilities are described in its system prompt, three things
drift apart the moment anyone edits anything: what the prompt *claims*, what
tools are *actually wired* to the agent's turn, and what the interface
*tells the user* the agent is. Each is edited by different people at
different times. They will disagree.

## What's here

- `src/registry.py` — a typed `AgentContract` (status, tier, declared tools,
  declared write targets, a real pinned model id) and an `AgentRuntime` that
  enforces it on every entry point: tool calls, write targets, tier gating,
  and a "coming soon" status that genuinely cannot be invoked.
- `src/guarded_tools.py` — the honesty guard lives in the tool, not the
  prompt: `save_fact` rejects any write with no evidence reference,
  `market_demand` describes a small sample as thin rather than letting a
  model call it a trend.
- `tests/test_registry.py` — 11 tests, including simulating a prompt that
  asks for an ungranted tool and confirming it's refused anyway.

## Run it

```bash
python3 -m unittest discover -s tests -v
```

## Example

```python
from registry import AgentContract, AgentRuntime, Status, Tier

contract = AgentContract(
    name="research-agent", status=Status.LIVE, tier=Tier.FREE,
    tools=frozenset({"web_search"}), writes=frozenset({"scratch_notes"}),
    brain="claude-sonnet-5",
)
runtime = AgentRuntime(contract)
runtime.call_tool("web_search")   # ok — declared
runtime.call_tool("send_email")   # CapabilityDenied — not declared, no matter what asked for it
```

## License

MIT — see `LICENSE`.

## Author

**Anuar Nurkenov** — Industrial operations leader building applied AI for
heavy-asset industry.
[Website](https://anuarnurkenov.com) · [LinkedIn](https://www.linkedin.com/in/anuar-nurkenov-29420232/)
