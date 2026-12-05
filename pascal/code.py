#!/usr/bin/env python3
"""CLI entry point for the Lisa Pascal MC68000 Code Generator (.I -> .OBJ)."""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from codegen import CodeGenerator  # noqa: E402
import builds  # noqa: E402
from lisalib import LisaRuntime    # noqa: E402


def main(argv: list[str] | None = None, build: str | None = None, exe_path: str | None = None) -> int:
    """Run the Lisa Pascal MC68000 code generator pass to translate .I code into a Lisa .OBJ file.

    Selects the Workshop build (2.0, 3.0 or 3.9; see builds.py) from leading
    ``--2.0``/``--3.0``/``--3.9`` flags, else ``build``, else ``$BUILD``;
    initializes ``LisaRuntime`` for ``PROGCOMM.TEXT`` or prompt input, and returns
    the code generator exit status.
    """
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        build = builds.take_flags(args, build)
    except ValueError as e:
        print('%s: %s' % (os.path.basename(sys.argv[0]), e), file=sys.stderr)
        return 2
    rt = LisaRuntime(args=args, exe_path=exe_path or os.path.abspath(__file__))
    gen = CodeGenerator(rt=rt, build=build)
    return gen.run()


if __name__ == '__main__':
    sys.exit(main())
