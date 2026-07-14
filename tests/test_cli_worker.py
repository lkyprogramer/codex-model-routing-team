from __future__ import annotations

import argparse
import importlib.util
import sys
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "run_cli_worker", ROOT / "scripts/run_cli_worker.py"
)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def args_for(profile: str, **overrides):
    values = {
        "profile": profile,
        "thinking": None,
        "sandbox": None,
    }
    values.update(overrides)
    return argparse.Namespace(**values)


class CliWorkerProfileTests(unittest.TestCase):
    def test_exact_default_profiles(self):
        self.assertEqual(
            MODULE.resolve_profile(args_for("explorer")),
            MODULE.WorkerProfile("gpt-5.6-terra", "high", "read-only"),
        )
        self.assertEqual(
            MODULE.resolve_profile(args_for("worker")),
            MODULE.WorkerProfile("gpt-5.6-terra", "xhigh", "workspace-write"),
        )
        self.assertEqual(
            MODULE.resolve_profile(args_for("deep-worker")),
            MODULE.WorkerProfile("gpt-5.6-sol", "high", "workspace-write"),
        )
        self.assertEqual(
            MODULE.resolve_profile(args_for("default")),
            MODULE.WorkerProfile("gpt-5.6-terra", "high", "workspace-write"),
        )

    def test_deep_worker_may_use_xhigh_and_read_only(self):
        self.assertEqual(
            MODULE.resolve_profile(
                args_for("deep-worker", thinking="xhigh", sandbox="read-only")
            ),
            MODULE.WorkerProfile("gpt-5.6-sol", "xhigh", "read-only"),
        )

    def test_other_profiles_cannot_override_thinking(self):
        with self.assertRaisesRegex(ValueError, "only valid for deep-worker"):
            MODULE.resolve_profile(args_for("worker", thinking="high"))

    def test_fixed_permission_profiles_cannot_override_sandbox(self):
        with self.assertRaisesRegex(ValueError, "deep-worker or default"):
            MODULE.resolve_profile(args_for("explorer", sandbox="workspace-write"))

    def test_command_passes_model_thinking_sandbox_and_prompt_via_stdin(self):
        command_args = argparse.Namespace(
            codex_bin="codex-test",
            cwd=ROOT,
            last_message=ROOT / "result.md",
        )
        profile = MODULE.WorkerProfile("gpt-5.6-terra", "xhigh", "workspace-write")
        command = MODULE.build_command(command_args, profile)

        self.assertEqual(command[:4], ["codex-test", "exec", "--json", "--model"])
        self.assertIn("gpt-5.6-terra", command)
        self.assertIn('model_reasoning_effort="xhigh"', command)
        self.assertIn("workspace-write", command)
        self.assertEqual(command[-1], "-")

        with mock.patch.object(MODULE.subprocess, "run") as run:
            run.return_value.returncode = 0
            completed = MODULE.subprocess.run(
                command,
                input="task packet",
                text=True,
                stdout=None,
                check=False,
            )
        self.assertEqual(completed.returncode, 0)
        run.assert_called_once_with(
            command,
            input="task packet",
            text=True,
            stdout=None,
            check=False,
        )


if __name__ == "__main__":
    unittest.main()
