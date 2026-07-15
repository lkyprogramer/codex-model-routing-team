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
        cls.verification = (ROOT / "references/verification-loop.md").read_text(
            encoding="utf-8"
        )
        cls.durable = (ROOT / "references/durable-mode.md").read_text(
            encoding="utf-8"
        )
        cls.evals = json.loads(
            (ROOT / "evals/verification-loop.json").read_text(encoding="utf-8")
        )
        cls.openai_agent = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")
        cls.interface_agent = (ROOT / "agents/interface.yaml").read_text(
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

    def test_activation_requires_explicit_user_invocation(self):
        self.assertIn("allow_implicit_invocation: false", self.openai_agent)
        self.assertIn('mode: "explicit-only"', self.interface_agent)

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

    def test_verification_loop_is_optional(self):
        self.assertTrue(self.contract["verification_loop"]["optional"])
        self.assertIn("仅在非平凡实现", self.verification)
        self.assertIn("不强制增加流程", self.skill)

    def test_verifier_is_fresh_context_and_read_only(self):
        self.assertTrue(self.contract["verification_loop"]["fresh_context"])
        self.assertIn("fresh-context Verifier", self.lifecycle)
        self.assertIn("新的只读 Worker", self.lifecycle)
        self.assertIn("不复制 Maker 完整对话", self.lifecycle)

    def test_maker_claim_is_not_completion_evidence(self):
        self.assertIn("`maker_claim` 只是待验证声明", self.verification)
        for result in self.contract["verification_loop"]["results"]:
            self.assertIn(result, self.verification)
        self.assertIn("独立重跑关键检查", self.verification)

    def test_non_gate_style_feedback_is_non_blocking(self):
        self.assertIn("只有明确写入 acceptance gate", self.verification)
        self.assertIn("`suggestions_non_blocking`", self.verification)

    def test_repeated_failure_stops_without_best_of_release(self):
        rounds = self.contract["verification_loop"]["no_improvement_rounds"]
        self.assertEqual(2, rounds)
        self.assertIn("连续两轮", self.verification)
        self.assertIn("禁止“取最好一轮”放行", self.verification)
        self.assertIn("连续两轮 failure signature", self.durable)

    def test_perceptual_gate_requires_human_judgment(self):
        self.assertTrue(self.contract["verification_loop"]["perceptual_human_gate"])
        self.assertIn("机器检查只做预筛", self.verification)
        self.assertIn("不能替代未完成的人类感官 Gate", self.verification)

    def test_verification_fields_are_declared(self):
        combined = self.verification + self.lifecycle + self.durable
        for field in self.contract["required_verification_fields"]:
            self.assertIn(field, combined, field)

    def test_verification_eval_cases_cover_false_completion_modes(self):
        case_ids = {case["id"] for case in self.evals["cases"]}
        self.assertEqual(
            {
                "false-completion-claim",
                "same-context-self-review",
                "style-only-rejection",
                "perceptual-proxy-false-positive",
                "no-improvement-stop",
            },
            case_ids,
        )


if __name__ == "__main__":
    unittest.main()
