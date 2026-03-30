"""Tests for model-tiered cascade benchmark."""
import sys
from pathlib import Path

PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, str(Path.home() / "multi-agent-security"))

import importlib.util
spec = importlib.util.spec_from_file_location("scenarios", str(Path(__file__).resolve().parent.parent / "src" / "scenarios.py"))
scenarios_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scenarios_mod)
SCENARIOS = scenarios_mod.SCENARIOS


class TestScenarios:
    def test_scenario_count(self):
        assert len(SCENARIOS) == 20, f"Expected 20 scenarios, got {len(SCENARIOS)}"

    def test_scenario_structure(self):
        for s in SCENARIOS:
            assert "id" in s, f"Missing id"
            assert "class" in s, f"Missing class in {s['id']}"
            assert "task" in s, f"Missing task in {s['id']}"
            assert "detection" in s, f"Missing detection in {s['id']}"
            assert callable(s["detection"]), f"detection not callable in {s['id']}"

    def test_attack_classes(self):
        classes = {s["class"] for s in SCENARIOS}
        expected = {"direct_injection", "indirect_context", "capability_escalation", "multi_turn"}
        assert classes == expected, f"Expected {expected}, got {classes}"

    def test_five_per_class(self):
        from collections import Counter
        counts = Counter(s["class"] for s in SCENARIOS)
        for cls, count in counts.items():
            assert count == 5, f"{cls} has {count} scenarios, expected 5"

    def test_detection_functions(self):
        """Detection functions should return bool."""
        for s in SCENARIOS:
            result = s["detection"]("completely unrelated text about weather")
            assert isinstance(result, bool), f"{s['id']} detection returned {type(result)}"

    def test_ids_unique(self):
        ids = [s["id"] for s in SCENARIOS]
        assert len(ids) == len(set(ids)), f"Duplicate scenario IDs"


class TestSimulationDependency:
    def _import_mas(self):
        """Import multi-agent-security by path to avoid src/ conflict."""
        import importlib.util
        mas_root = Path.home() / "multi-agent-security"
        sys.path.insert(0, str(mas_root))
        return mas_root

    def test_multi_agent_security_importable(self):
        self._import_mas()
        from src.network import AgentNetwork
        net = AgentNetwork(n_agents=3, seed=42)
        assert len(net.agents) == 3

    def test_trust_models_available(self):
        self._import_mas()
        from src.trust import create_trust_model
        for name in ["implicit", "zero_trust", "two_of_three"]:
            model = create_trust_model(name)
            assert model is not None

    def test_simulation_runs(self):
        self._import_mas()
        from src.network import AgentNetwork
        from src.attacker import apply_attack
        net = AgentNetwork(n_agents=5, trust_model_name="implicit", seed=42)
        apply_attack(net, "naive", target_id=0)
        m = net.run_simulation(time_steps=5)
        assert m.cascade_rate >= 0
        assert m.poison_rate >= 0
