#!/usr/bin/env python3
"""Launch an independent Codex CLI worker with an explicit execution profile."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class WorkerProfile:
    model: str
    thinking: str
    sandbox: str


PROFILES = {
    "explorer": WorkerProfile("gpt-5.6-terra", "high", "read-only"),
    "worker": WorkerProfile("gpt-5.6-terra", "xhigh", "workspace-write"),
    "deep-worker": WorkerProfile("gpt-5.6-sol", "high", "workspace-write"),
    "default": WorkerProfile("gpt-5.6-terra", "high", "workspace-write"),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a profile-bound Codex worker without inheriting the parent model."
    )
    parser.add_argument("--profile", choices=PROFILES, required=True)
    parser.add_argument("--cwd", type=Path, required=True)
    prompt = parser.add_mutually_exclusive_group(required=True)
    prompt.add_argument("--prompt")
    prompt.add_argument("--prompt-file", type=Path)
    parser.add_argument("--events", type=Path)
    parser.add_argument("--last-message", type=Path)
    parser.add_argument("--codex-bin", default="codex")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--thinking",
        choices=("high", "xhigh"),
        help="Only deep-worker may override thinking; default is high.",
    )
    parser.add_argument(
        "--sandbox",
        choices=("read-only", "workspace-write"),
        help="Only deep-worker/default may narrow or select task-required permissions.",
    )
    return parser.parse_args()


def resolve_profile(args: argparse.Namespace) -> WorkerProfile:
    base = PROFILES[args.profile]

    if args.thinking is not None and args.profile != "deep-worker":
        raise ValueError("--thinking override is only valid for deep-worker")
    if args.sandbox is not None and args.profile not in {"deep-worker", "default"}:
        raise ValueError("--sandbox override is only valid for deep-worker or default")

    return WorkerProfile(
        model=base.model,
        thinking=args.thinking or base.thinking,
        sandbox=args.sandbox or base.sandbox,
    )


def read_prompt(args: argparse.Namespace) -> str:
    if args.prompt_file is not None:
        return args.prompt_file.read_text(encoding="utf-8")
    assert args.prompt is not None
    return args.prompt


def build_command(args: argparse.Namespace, profile: WorkerProfile) -> list[str]:
    command = [
        args.codex_bin,
        "exec",
        "--json",
        "--model",
        profile.model,
        "--config",
        f'model_reasoning_effort="{profile.thinking}"',
        "--sandbox",
        profile.sandbox,
        "--cd",
        str(args.cwd.resolve()),
    ]
    if args.last_message is not None:
        command.extend(["--output-last-message", str(args.last_message.resolve())])
    command.append("-")
    return command


def validate_paths(args: argparse.Namespace) -> None:
    if not args.cwd.is_dir():
        raise ValueError(f"--cwd is not a directory: {args.cwd}")
    if args.prompt_file is not None and not args.prompt_file.is_file():
        raise ValueError(f"--prompt-file does not exist: {args.prompt_file}")
    for output in (args.events, args.last_message):
        if output is not None:
            output.parent.mkdir(parents=True, exist_ok=True)


def main() -> int:
    args = parse_args()
    try:
        validate_paths(args)
        profile = resolve_profile(args)
        prompt = read_prompt(args)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    command = build_command(args, profile)
    if args.dry_run:
        print(
            json.dumps(
                {
                    "profile": args.profile,
                    **asdict(profile),
                    "cwd": str(args.cwd.resolve()),
                    "command": command[:-1] + ["<stdin>"],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    try:
        event_stream = args.events.open("w", encoding="utf-8") if args.events else None
    except OSError as exc:
        print(f"error: cannot open --events output: {exc}", file=sys.stderr)
        return 2
    stdout_target = event_stream if event_stream is not None else None
    try:
        completed = subprocess.run(
            command,
            input=prompt,
            text=True,
            stdout=stdout_target,
            check=False,
        )
    except OSError as exc:
        print(f"error: failed to launch {args.codex_bin}: {exc}", file=sys.stderr)
        return 127
    finally:
        if event_stream is not None:
            event_stream.close()

    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
