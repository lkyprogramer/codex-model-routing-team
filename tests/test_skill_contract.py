from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SkillContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = json.loads(
            (ROOT / "tests/expected-contract.json").read_text(encoding="utf-8")
        )
        cls.skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        cls.routing = (ROOT / "references/routing-policy.md").read_text(
            encoding="utf-8"
        )
        cls.lifecycle = (ROOT / "references/thread-lifecycle.md").read_text(
            encoding="utf-8"
        )

    def test_exact_profile_contract_is_documented(self):
        for name, profile in self.contract["profiles"].items():
            self.assertIn(f"`{name}`", self.routing)
            self.assertIn(f"`{profile['model']}`", self.routing)
            for thinking in profile["thinking"]:
                self.assertIn(thinking, self.routing)

    def test_specialized_agents_are_preferred_over_base_profiles(self):
        self.assertIn("优先选择 `~/.codex/agents/*.toml`", self.skill)
        self.assertIn("基础 profile 不是封闭白名单", self.routing)

    def test_task_name_is_not_treated_as_profile_binding(self):
        self.assertIn("`task_name` 只描述任务，不代表 profile", self.skill)
        self.assertIn("不得把任务标签当成 profile 绑定", self.lifecycle)

    def test_worker_count_is_dynamic(self):
        self.assertTrue(self.contract["dynamic_worker_count"])
        self.assertIn("不设置固定累计上限", self.routing)
        self.assertIn("预期收益低于协调成本时立即停止", self.routing)

    def test_read_only_requires_runtime_enforcement(self):
        self.assertIn("`read-only` 是硬权限要求", self.routing)
        self.assertIn("不是硬隔离", self.lifecycle)

    def test_all_execution_surfaces_are_documented(self):
        for surface in ["原生 custom agent", "Codex App 独立 Thread", "纯 CLI 独立 Worker"]:
            self.assertIn(surface, self.lifecycle)

    def test_audit_fields_are_declared(self):
        combined = self.skill + self.lifecycle
        for field in self.contract["required_audit_fields"]:
            self.assertIn(field, combined, field)


if __name__ == "__main__":
    unittest.main()
