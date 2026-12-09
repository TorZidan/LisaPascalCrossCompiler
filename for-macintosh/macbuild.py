#!/usr/bin/env python3
"""macbuild - build a Macintosh application from Lisa Pascal (and assembly)
sources, as Apple's Example/Exec does in the Lisa Workshop 3.9:

    macbuild.py [options] SOURCE

  SOURCE         the program, a Lisa name without .TEXT (e.g. Example/Samp)
  -a ASM         the assembly part (default: SOURCE + "Asm", if it exists)
  -r RFILE       the resource definition file (default: SOURCE + "R")
  -l LINKFILE    the file of libraries to link with (default:
                 Example/MinLink; also Example/MaxLink, Example/PrintLink,
                 Example/WritelnLink, Example/Graf3DLink, Example/SANELink,
                 Example/SpeechLink)
  -c CREATOR     the application's creator; sets the bundle bit
  -d DISK        put the application on this Macintosh disk image (added to
                 it, or a new disk), as MacCom does: DiskCopy 4.2 if the
                 name ends in .dc42, otherwise raw (use .dsk for an emulator)
  -b BOOTDISK    for a new disk: make it a startup disk with the System and
                 Finder of BOOTDISK
  -n MACNAME     the application's name on the disk (default: the last part
                 of SOURCE)
  -o OBJDIR      put the object files (.OBJ) in this folder, under the last
                 part of their name (default: next to SOURCE); with -o .,
                 the sources can stay in their own folder (SOURCE a path to
                 it) and everything built is in the current directory

Steps (each one only if its input exists):
  1. assemble SOURCE+Asm.TEXT           -> SOURCE+Asm.OBJ    (assembler/assembler.py)
  2. compile SOURCE.TEXT with $M+        -> SOURCE.OBJ        (pascal/lpc.py --3.9:
                                         the Workshop 3.9 compiler, which has the
                                         SANE types; see pascal/builds.py)
  3. link both with the libraries        -> SOURCE+L.OBJ      (maclink.py)
  4. RMaker the resource definition file -> e.g. SOURCE.Rsrc  (rmaker.py)
  5. MacCom onto DISK                                         (maccom.py)
File names are Lisa names, relative to the current directory (the prefix
volume); libraries, link files and the interfaces named by {$U Obj/...} are
looked up in the current directory and then in the boot folder, which is
for-macintosh/lib unless $LISA_BOOT is set.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import rmaker  # noqa: E402


def run(cmd: list[str], what: str) -> None:
    print('==== %s: %s' % (what, ' '.join(cmd[1:])))
    rc = subprocess.call(cmd, stdin=subprocess.DEVNULL)
    if rc != 0:
        sys.exit('macbuild: %s failed' % what)


def exists(name: str, ext: str = '.TEXT') -> str | None:
    return rmaker.find_ci(name + ext) or rmaker.find_ci(name + ext.lower())


def main() -> None:
    ap = argparse.ArgumentParser(description='build a Macintosh application as Example/Exec does on the Lisa')
    ap.add_argument('source')
    ap.add_argument('-a', '--asm')
    ap.add_argument('-r', '--rfile')
    ap.add_argument('-l', '--link', default='Example/MinLink')
    ap.add_argument('-c', '--creator', default='')
    ap.add_argument('-d', '--disk')
    ap.add_argument('-b', '--boot-from')
    ap.add_argument('-n', '--name')
    ap.add_argument('-o', '--objdir')
    args = ap.parse_args()
    os.environ.setdefault('LISA_BOOT', os.path.join(HERE, 'lib'))
    py = sys.executable
    src = args.source[:-5] if args.source.upper().endswith('.TEXT') else args.source
    asm = args.asm or src + 'Asm'

    def obj(name: str) -> str:
        """where the object file of name goes"""
        return os.path.normpath(os.path.join(args.objdir, os.path.basename(name))) if args.objdir else name

    inputs = []
    if exists(asm):
        run([py, os.path.join(ROOT, 'assembler', 'assembler.py'), asm, '', obj(asm)], 'Assemble')
    if exists(src):
        run([py, os.path.join(ROOT, 'pascal', 'lpc.py'), '--3.9', '$M+', src, '', obj(src)], 'Compile')
        inputs.append(obj(src))
    if exists(obj(asm), '.OBJ'):
        inputs.append(obj(asm))
    if not inputs:
        sys.exit('macbuild: neither %s.TEXT nor %s.TEXT found' % (src, asm))
    run([py, os.path.join(HERE, 'maclink.py'), '-o', obj(src) + 'L'] + inputs + ['<' + args.link], 'Link')
    rfile = args.rfile or src + 'R'
    rpath = exists(rfile)
    if not rpath:
        sys.exit('macbuild: the resource definition file %s.TEXT was not found' % rfile)
    outname, _, _ = rmaker.compile_r(rpath)
    run([py, os.path.join(HERE, 'rmaker.py'), rpath], 'RMaker')
    if args.disk:
        rsrc = rmaker.find_ci(outname)
        name = args.name or os.path.basename(src)
        cmd = [py, os.path.join(HERE, 'maccom.py'), args.disk, rsrc, name, '-c', args.creator or '????']
        if args.creator:
            cmd.append('-B')
        if args.boot_from:
            cmd += ['-b', args.boot_from]
        run(cmd, 'MacCom')


if __name__ == '__main__':
    main()
