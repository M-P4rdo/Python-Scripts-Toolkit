"""Command line interface.

Examples:
    python -m architectures list
    python -m architectures show hexagonal
    python -m architectures create clean my_api --output ./projects
    python -m architectures create microservices shop --units 3 --dry-run
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import BASE_FILES, build, render
from .patterns import load_patterns


def _tree_for(pattern, name: str, units: int) -> dict:
    tree = pattern.structure(name, units)
    tree[name].setdefault(".", [])
    tree[name]["."] = list(tree[name]["."]) + [f for f in BASE_FILES if f not in tree[name]["."]]
    return tree


def cmd_list(patterns, _args) -> int:
    width = max((len(k) for k in patterns), default=0)
    for key, p in patterns.items():
        print(f"  {key:<{width}}  {p.TITLE}: {p.SUMMARY}")
    return 0


def cmd_show(patterns, args) -> int:
    p = patterns[args.pattern]
    print(f"{p.TITLE}\n\n{p.SUMMARY}\n\nCuándo usarla: {p.WHEN_TO_USE}\nEvitarla si:   {p.AVOID_WHEN}\n")
    print(render(_tree_for(p, "my_project", args.units)))
    return 0


def cmd_create(patterns, args) -> int:
    p = patterns[args.pattern]
    tree = _tree_for(p, args.name, args.units)
    output = Path(args.output)
    if args.dry_run:
        print(render(tree))
        return 0
    result = build(output, tree)
    print(f"[OK] {p.TITLE} creada en {output / args.name} "
          f"({len(result.folders)} carpetas, {len(result.files)} archivos)")
    return 0


def main(argv: list[str] | None = None) -> int:
    # Windows consoles default to cp1252; force UTF-8 for accents and tree characters
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    patterns = load_patterns()
    parser = argparse.ArgumentParser(prog="python -m architectures", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List available architectures")

    show = sub.add_parser("show", help="Describe an architecture and preview its tree")
    show.add_argument("pattern", choices=patterns)
    show.add_argument("--units", type=int, default=2, help="Services/modules/plugins to generate")

    create = sub.add_parser("create", help="Generate a project")
    create.add_argument("pattern", choices=patterns)
    create.add_argument("name", help="Project folder name")
    create.add_argument("--units", type=int, default=2, help="Services/modules/plugins to generate")
    create.add_argument("--output", default=".", help="Destination directory (default: .)")
    create.add_argument("--dry-run", action="store_true", help="Only print the tree")

    args = parser.parse_args(argv)
    handlers = {"list": cmd_list, "show": cmd_show, "create": cmd_create}
    return handlers[args.command](patterns, args)


if __name__ == "__main__":
    sys.exit(main())
