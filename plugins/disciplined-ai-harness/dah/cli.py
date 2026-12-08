"""Command-line interface: ``python3 -m dah <command>``."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from dah import __version__
from dah.config import find_root, load_config, load_project_config
from dah.runtime import bundled_root

EXIT_SUCCESS = 0
EXIT_FAILURE = 1
EXIT_ERROR = 2


def create_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(prog="dah", description="Disciplined AI Harness toolkit")
    parser.add_argument("--version", action="version", version=f"dah {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("eval", help="score inputs.md, brd.md, or prd.md")
    p.add_argument("paths", nargs="+", type=Path, help="document files or spec folders")
    p.add_argument("--format", choices=["compact", "markdown", "json"], default="compact")
    p.add_argument("--fail-under", type=int, default=None, help="exit 1 when a score is lower")

    p = sub.add_parser("next-id", help="next free ID in a spec")
    p.add_argument("spec", help="spec slug or folder")
    p.add_argument("prefix", help="ID prefix such as BR or FR")

    p = sub.add_parser("judge-pack", help="print the LLM judge pack for a document")
    p.add_argument("path", type=Path)

    p = sub.add_parser("approve", help="human approval bound to the document hash")
    p.add_argument("path", type=Path)
    p.add_argument("--by", required=True, help="approver name")

    p = sub.add_parser("trace", help="trace coverage IN -> BRD -> PRD -> AC -> T -> commits -> RV")
    p.add_argument("spec", help="spec slug or folder")
    p.add_argument("--strict", action="store_true", help="exit 1 on gaps")
    p.add_argument("--matrix", action="store_true", help="print a generated trace matrix")

    sub.add_parser("status", help="status of every spec")

    p = sub.add_parser("check", help="CI gate: document gates, trace gaps, budgets")
    p.add_argument("--strict", action="store_true", help="also fail review docs below ready and unqualified trailers")

    p = sub.add_parser("budget", help="token budgets for harness files and phase loads")
    p.add_argument("--compare", type=Path, default=None, help="path to an hve-core checkout")

    p = sub.add_parser("guidance", help="full or lean skill guidance for the host model")
    p.add_argument("--model", default=None, help="host-reported model ID (default: $DAH_MODEL)")
    p.add_argument("--phase", default=None, help="RPI phase; full_phases always get full guidance")
    p.add_argument("--format", choices=["text", "json"], default="text")

    p = sub.add_parser("new", help="scaffold specs/<slug>/")
    p.add_argument("slug")
    p.add_argument("--title", default="")
    p.add_argument("--with", dest="with_docs", default="", help="comma list: brd,prd")

    p = sub.add_parser("init", help="initialize a project without copying harness code")
    p.add_argument("path", nargs="?", type=Path, default=Path.cwd())

    p = sub.add_parser("watch", help="re-score documents when they change")
    p.add_argument("scope", nargs="?", type=Path, default=None, help="spec folder or document")
    p.add_argument("--interval", type=float, default=1.0)

    p = sub.add_parser("install", help="install the harness into another repository")
    p.add_argument("target", type=Path)
    p.add_argument("--hosts", default="all", help="all or comma list: copilot,claude,codex,gemini,cursor")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--force", action="store_true", help="overwrite copied files (settings still merge)")
    p.add_argument("--claude-skills", action="store_true", help="also copy skills to .claude/skills")

    p = sub.add_parser("hook", help="agent hook adapter (reads the host payload on stdin)")
    p.add_argument("--host", default="auto", choices=["auto", "claude", "copilot", "vscode", "codex", "gemini", "cursor"])

    sub.add_parser("mcp", help="stdio MCP server")

    p = sub.add_parser("shims", help="check or regenerate host launch files (harness source repository only)")
    p.add_argument("--write", action="store_true", help="regenerate host files from dah/launch.py")
    return parser


def _root_or_die(start: Path) -> Path:
    root = find_root(start)
    if root is None:
        raise SystemExit(f"dah: no dah.json found at or above {start}")
    return root


def _spec_path(arg: str, root: Path, config) -> Path:
    candidate = Path(arg)
    if candidate.is_dir():
        return candidate.resolve()
    path = root / config["specs_dir"] / arg
    if not path.is_dir():
        raise SystemExit(f"dah: spec not found: {arg}")
    return path


def _eval_targets(paths: List[Path], config) -> List[Path]:
    targets = []
    for path in paths:
        if path.is_dir():
            targets += [path / config["docs"][k]["file"] for k in config["evaluated"]
                        if (path / config["docs"][k]["file"]).is_file()]
        else:
            targets.append(path)
    return targets


def main(argv: Optional[List[str]] = None) -> int:
    """Run the CLI."""
    args = create_parser().parse_args(argv)
    if args.command == "hook":
        from dah import hook
        return hook.main(args.host)
    if args.command == "mcp":
        from dah import mcp
        return mcp.main()
    if args.command == "shims":
        from dah import launch
        root = find_root(Path.cwd())
        if root is None or not launch.is_harness_source(root):
            print("dah: shims runs only in the harness source repository; update installed repositories "
                  "with `python3 -m dah install <repo>` from a harness checkout", file=sys.stderr)
            return EXIT_ERROR
        if args.write:
            print("\n".join("wrote " + rel for rel in launch.write(root)))
            return EXIT_SUCCESS
        changed = launch.drift(root)
        print("\n".join("drift " + rel for rel in changed) or "host files match dah/launch.py")
        return EXIT_FAILURE if changed else EXIT_SUCCESS
    if args.command == "install":
        from dah import install
        hosts = None if args.hosts == "all" else [h.strip() for h in args.hosts.split(",") if h.strip()]
        try:
            actions = install.install(args.target, hosts, args.dry_run, args.force, args.claude_skills)
        except ValueError as error:
            print(f"dah: {error}", file=sys.stderr)
            return EXIT_ERROR
        print("\n".join(actions))
        return EXIT_SUCCESS
    if args.command == "init":
        from dah.score import EvalError
        from dah.tools import init_project
        try:
            print("\n".join(init_project(args.path)))
        except EvalError as error:
            print(f"dah: {error}", file=sys.stderr)
            return EXIT_ERROR
        return EXIT_SUCCESS

    from dah.score import EvalError, evaluate_path
    start = args.paths[0] if args.command == "eval" else getattr(args, "path", None) or Path.cwd()
    root = _root_or_die(Path(start))
    try:
        config = load_project_config(root) if bundled_root() else load_config(root)
    except ValueError as error:
        print(f"dah: {error}", file=sys.stderr)
        return EXIT_ERROR
    try:
        if args.command == "eval":
            from dah import report
            code = EXIT_SUCCESS
            outputs = []
            for target in _eval_targets(args.paths, config):
                result = evaluate_path(target, root, config)
                if args.format == "json":
                    outputs.append(report.to_dict(result))
                else:
                    print(report.compact(result, max_chars=10_000) if args.format == "compact" else report.markdown(result))
                if not result.gates_ok or (args.fail_under is not None and result.score < args.fail_under):
                    code = EXIT_FAILURE
            if args.format == "json":
                print(json.dumps(outputs[0] if len(outputs) == 1 else outputs, indent=2))
            return code
        if args.command == "next-id":
            from dah.tools import next_id
            print(next_id(_spec_path(args.spec, root, config), args.prefix, root, config))
            return EXIT_SUCCESS
        if args.command == "judge-pack":
            from dah.judge import build_pack
            from dah.spec import doc_kind, load_spec, spec_dir_for
            path = args.path.resolve()
            kind = doc_kind(path, config)
            if kind not in config["evaluated"]:
                raise EvalError(f"{path.name} is not an evaluated document")
            spec = load_spec(spec_dir_for(path, root, config) or path.parent, root, config)
            print(build_pack(spec, kind), end="")
            return EXIT_SUCCESS
        if args.command == "approve":
            from dah import report
            from dah.tools import approve
            print(report.compact(approve(args.path.resolve(), args.by), max_chars=10_000))
            return EXIT_SUCCESS
        if args.command == "trace":
            from dah.spec import load_spec
            from dah.trace import matrix, trace
            spec = load_spec(_spec_path(args.spec, root, config), root, config)
            result = trace(spec, root)
            print(result.summary())
            for gap in result.gaps:
                print("gap: " + gap)
            for warning in result.warnings:
                print("warn: " + warning)
            if args.matrix:
                print()
                print(matrix(spec, result), end="")
            return EXIT_FAILURE if args.strict and result.gaps else EXIT_SUCCESS
        if args.command == "status":
            from dah.tools import status
            print(status(root, config), end="")
            return EXIT_SUCCESS
        if args.command == "check":
            from dah.tools import check
            ok, text = check(root, config, args.strict)
            print(text, end="")
            return EXIT_SUCCESS if ok else EXIT_FAILURE
        if args.command == "budget":
            from dah import budget
            measured = budget.measure(root, config)
            print("| Phase load | Tokens | Limit |\n|---|---|---|")
            for name, used, limit, missing in measured.phases:
                note = f" (missing: {', '.join(missing)})" if missing else ""
                print(f"| {name} | {used} | {limit}{note} |")
            if args.compare:
                print("\n| Load (ceil(chars/4)) | DAH | hve-core | Ratio |\n|---|---|---|---|")
                for name, mine, theirs, missing in budget.compare(root, args.compare.resolve()):
                    ratio = f"{theirs / mine:.1f}x" if mine and theirs else "-"
                    note = f" (missing {len(missing)})" if missing else ""
                    print(f"| {name} | {mine or '-'} | {theirs or '-'}{note} | {ratio} |")
            for violation in measured.violations:
                print("over budget: " + violation)
            return EXIT_FAILURE if measured.violations else EXIT_SUCCESS
        if args.command == "guidance":
            from dah.guidance import resolve
            try:
                chosen = resolve(config, args.model, args.phase)
            except ValueError as error:
                print(f"dah: {error}", file=sys.stderr)
                return EXIT_ERROR
            if args.format == "json":
                print(json.dumps({"mode": chosen.mode, "reason": chosen.reason, "model": chosen.model}))
            else:
                print(f"guidance: {chosen.mode} ({chosen.reason})")
            return EXIT_SUCCESS
        if args.command == "new":
            from dah.tools import new_spec
            with_docs = [d.strip() for d in args.with_docs.split(",") if d.strip()]
            path = new_spec(root, config, args.slug, args.title, with_docs)
            print(f"created {path.relative_to(root).as_posix()}/")
            return EXIT_SUCCESS
        if args.command == "watch":
            from dah.tools import watch
            try:
                watch(root, config, args.scope.resolve() if args.scope else None, args.interval)
            except KeyboardInterrupt:
                return EXIT_SUCCESS
            return EXIT_SUCCESS
    except EvalError as error:
        print(f"dah: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_ERROR
