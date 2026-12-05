#!/usr/bin/env python3
"""CLI entry point for the Lisa Pascal Front End (.TEXT -> .I)."""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from frontend import PascalCompiler  # noqa: E402
import builds  # noqa: E402
from lisalib import LisaRuntime      # noqa: E402


def main(argv: list[str] | None = None, build: str | None = None, exe_path: str | None = None) -> int:
    """Run the Lisa Pascal front-end pass to compile .TEXT source into .I intermediate code.

    Selects the Workshop build (2.0, 3.0 or 3.9; see builds.py) from leading
    ``--2.0``/``--3.0``/``--3.9`` flags, else ``build``, else ``$BUILD``;
    feeds remaining arguments to ``StdUnit`` line prompts, and returns the compiler
    exit status.
    """
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        build = builds.take_flags(args, build)
    except ValueError as e:
        print('%s: %s' % (os.path.basename(sys.argv[0]), e), file=sys.stderr)
        return 2
    rt = LisaRuntime(args=args, exe_path=exe_path or os.path.abspath(__file__))
    comp = PascalCompiler(rt=rt, build=build)
    return comp.run()


if __name__ == '__main__':
    sys.exit(main())
