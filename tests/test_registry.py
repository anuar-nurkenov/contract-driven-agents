import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from registry import AgentContract, AgentRuntime, CapabilityDenied, Status, Tier
from guarded_tools import EvidenceRequired, market_demand, save_fact


def make_contract(**overrides) -> AgentContract:
    defaults = dict(
        name="research-agent",
        status=Status.LIVE,
        tier=Tier.FREE,
        tools=frozenset({"web_search"}),
        writes=frozenset({"scratch_notes"}),
        brain="claude-sonnet-5",
    )
    defaults.update(overrides)
    return AgentContract(**defaults)


class RegistryTests(unittest.TestCase):
    def test_declared_tool_is_permitted(self):
        runtime = AgentRuntime(make_contract())
        result = runtime.call_tool("web_search")
        self.assertIn("permitted", result)

    def test_undeclared_tool_is_denied_even_if_a_prompt_would_ask_for_it(self):
        runtime = AgentRuntime(make_contract(tools=frozenset({"web_search"})))
        # Simulates a prompt claiming the agent can send emails — it can't,
        # because "send_email" was never added to the contract.
        with self.assertRaises(CapabilityDenied):
            runtime.call_tool("send_email")

    def test_undeclared_write_target_is_denied(self):
        runtime = AgentRuntime(make_contract(writes=frozenset({"scratch_notes"})))
        with self.assertRaises(CapabilityDenied):
            runtime.write_to("production_database")

    def test_coming_status_agent_cannot_be_invoked(self):
        runtime = AgentRuntime(make_contract(status=Status.COMING))
        with self.assertRaises(CapabilityDenied):
            runtime.invoke(requesting_tier=Tier.FREE)

    def test_free_tier_cannot_invoke_paid_agent(self):
        runtime = AgentRuntime(make_contract(tier=Tier.PAID))
        with self.assertRaises(CapabilityDenied):
            runtime.invoke(requesting_tier=Tier.FREE)

    def test_paid_tier_can_invoke_paid_agent(self):
        runtime = AgentRuntime(make_contract(tier=Tier.PAID, status=Status.LIVE))
        runtime.invoke(requesting_tier=Tier.PAID)  # should not raise

    def test_live_free_agent_is_invokable_by_free_tier(self):
        runtime = AgentRuntime(make_contract())
        runtime.invoke(requesting_tier=Tier.FREE)  # should not raise


class GuardedToolTests(unittest.TestCase):
    def test_save_fact_requires_evidence(self):
        with self.assertRaises(EvidenceRequired):
            save_fact("the sky is blue", evidence_ref=None)

    def test_save_fact_with_evidence_succeeds(self):
        fact = save_fact("65 live roles", evidence_ref="server-log-2026-07-26")
        self.assertEqual(fact.claim, "65 live roles")

    def test_market_demand_flags_small_samples_as_thin(self):
        result = market_demand(count=3)
        self.assertIn("thin", result)
        self.assertIn("n=3", result)

    def test_market_demand_allows_trend_language_above_threshold(self):
        result = market_demand(count=50)
        self.assertIn("trend", result)
        self.assertNotIn("thin", result)


if __name__ == "__main__":
    unittest.main()
