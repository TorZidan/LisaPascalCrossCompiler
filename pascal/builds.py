"""builds - the Workshop compiler versions ("builds") this compiler reproduces.

    2.0   the Workshop 1.0 / 2.0 compiler
    3.0   the Workshop 3.0 compiler (the default)
    3.9   the Workshop 3.9 compiler.  Not implemented yet: it compiles as 3.0
          does; its features (the SANE types extended, double and comp, the
          ** operator, ...) are to be added under it.

The build is chosen by a leading --2.0, --3.0 or --3.9 argument of
pascal.py, code.py and lpc.py, else by $BUILD (2.0, 3.0 or 3.9), else 3.0.
The compiler classes keep the build as `build` (one of BUILDS), with
`build30` true for 3.0 and later (the 3.0 behaviour, which 3.9 keeps) and
`build39` true for 3.9.
"""
from __future__ import annotations

import os

BUILDS = ('2.0', '3.0', '3.9')
DEFAULT = '3.0'
FLAGS = {'--' + b: b for b in BUILDS}


def check(build: str) -> str:
    """build, if it is one of BUILDS; else ValueError"""
    if build not in BUILDS:
        raise ValueError('unknown build %r: one of %s' % (build, ', '.join(BUILDS)))
    return build


def from_env() -> str:
    """the build given by $BUILD, else the default"""
    return check(os.environ.get('BUILD', DEFAULT) or DEFAULT)


def take_flags(args: list[str], build: str | None = None) -> str:
    """remove the leading --2.0/--3.0/--3.9 arguments from args (the last one
    wins) and return the build: from them, else build, else $BUILD"""
    if build is None:
        build = from_env()
    while args and args[0] in FLAGS:
        build = FLAGS[args.pop(0)]
    return check(build)
