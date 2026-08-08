from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROMPT = (ROOT / "mcp" / "agent" / "system_prompt.txt").read_text(encoding="utf-8").lower()


def test_agent_prompt_has_no_guess_guardrail():
    assert "never invent" in PROMPT


def test_agent_prompt_rejects_causal_overclaim():
    assert "climate causation" in PROMPT
    assert "not a probability" in PROMPT


def test_agent_prompt_has_write_safety():
    assert "write safety" in PROMPT
    assert "auditable rationale" in PROMPT
