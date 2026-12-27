from agent import plan_instruction
import pytest

def test_local_plan(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    plan, mode = plan_instruction("Add Travel Mug to the cart and verify")
    assert mode == "local parser"
    assert [s.action for s in plan.steps] == ["enter","search","add","cart","verify"]

def test_unknown_product(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(ValueError):
        plan_instruction("Add a bicycle")

