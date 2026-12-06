#!/usr/bin/env python3
"""run_mac_tests - build Apple's Macintosh examples from the 5/85 Macintosh
Workshop Supplement with the tools of this folder, and compare the results
with the applications Apple built from them.

    run_mac_tests.py [--save] [SUPPLEMENT_DISK_IMAGES_FOLDER]

SUPPLEMENT_DISK_IMAGES_FOLDER (default: workshop3.9_supplement_DO_NOT_COMMIT,
next to this script) holds the disk images of the supplement.  They are not
in the repository (they are Apple's copyrighted software; git ignores that
folder): download them with a web browser from
  https://bitsavers.org/bits/Apple/Lisa/workshop_3.0/5-85_Workshop_Supplement.zip
and extract them into that folder (from for-macintosh/):
  unzip -j 5-85_Workshop_Supplement.zip '*.dc42' -d tests/workshop3.9_supplement_DO_NOT_COMMIT
The test uses:
  5-85_Examples_1.dc42, 5-85_Examples_2.dc42   sources and resource files
  5-85_MacStuff_2.dc42                         the example applications
  5-85_MacStuff_4.dc42                         the desk accessory (Uriah)
  5-85_Mac_Build_Disk.dc42                     a startup disk (System, Finder)
  5-85_Workshop_Supplement_2.dc42              (a Lisa disk) the assembler
                                               include files TLAsm/*.text
The TLAsm files (Apple's Macintosh equates and trap macros, which the File
example and the desk accessory .INCLUDE) are not in the repository either:
when lib/TLAsm doesn't exist, they are extracted from Workshop Supplement 2
into lib/TLAsm for the tests, and deleted afterwards (a lib/TLAsm that
exists already is used and kept).

For each example: assemble, compile with $M+, maclink, rmaker, then compare
every resource with the one in Apple's application.  The report (one line
per resource) is compared with mac_baseline.txt; --save rewrites it.
Expected, and recorded in the baseline:
  * all resources but CODE: identical
  * CODE 0 (jump table, A5 world): identical (Modal2: its source differs
    from the one the application was built from)
  * CODE 1..n: a few differing bytes in code compiled from Pascal: the
    applications were compiled by a later compiler than the Workshop 3.0
    one this repository reproduces (branch-to-branch elimination, register
    choice, LINK A5 size in the main program); the code of the libraries,
    the jump table references and the segment layout are identical
  * SineGrid, Boxes: 56 bytes more: the supplement's FixAsm (FIXMATH) is a
    later version than the one they were linked with
  * Skel (compiled with --3.9: it uses SANE): identical
  * SoundLab (arithmetic on extended), Event Tutor (the ** operator): not
    compiled: the --3.9 build doesn't have these rarely used features of the
    3.9 compiler (they are the only examples that use them)
Also checked: the desk accessory's DRVR, the resource file layout (sizes),
and that an MFS disk image is written back unchanged.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MAC = os.path.dirname(HERE)
ROOT = os.path.dirname(MAC)
sys.path.insert(0, MAC)
import mfs  # noqa: E402
import rsrcfork  # noqa: E402

# (source, application on MacStuff 2, link file)
EXAMPLES = [
    ('Samp', 'Samp', 'MinLink'), ('Window', 'Window', 'MinLink'), ('Menu', 'Menu', 'MinLink'),
    ('Modeless', 'Modeless', 'MinLink'), ('Modal1', 'Modal1', 'MinLink'),
    ('SFSample', 'SFSample', 'MinLink'), ('TextEdit', 'TextEdit', 'MinLink'),
    ('Control', 'Control', 'MinLink'), ('DebugWindow', 'DebugWindow', 'WritelnLink'),
    ('Print', 'Print', 'PrintLink'), ('Modal2', 'Modal2', 'MinLink'), ('Grow', 'Grow', 'MinLink'),
    ('Modal', 'Modal', 'MinLink'), ('PicScrap', 'PicScrap', 'MinLink'),
    ('QDSample', 'QDSample', 'MinLink'), ('Scroll', 'Scroll', 'MinLink'),
    ('ShowPaint', 'ShowPaint', 'MinLink'), ('SineGrid', 'SineGrid', 'Graf3DLink'),
    ('Boxes', 'Boxes', 'Graf3DLink'), ('File', 'File', 'PrintLink'),
    ('Skel', 'Skel', 'MaxLink'), ('SoundLab', 'SoundLab', 'SANELink'),
    ('Event Tutor', 'Event Tutor', 'MinLink'),
]


def run(cmd: list[str], cwd: str, env: dict) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    return p.returncode, p.stdout.decode('latin-1')


def compare(name: str, ours: bytes, ref: bytes) -> list[str]:
    a = {(r.type, r.id): r for r in rsrcfork.parse(ours)}
    b = {(r.type, r.id): r for r in rsrcfork.parse(ref)}
    out = []
    for k in sorted(set(a) | set(b), key=lambda k: (k[0] != b'CODE', k)):
        label = '%-12s %s %d' % (name, k[0].decode('mac_roman'), k[1])
        ra, rb = a.get(k), b.get(k)
        if ra is None or rb is None:
            out.append('%s: only in %s' % (label, 'ours' if rb is None else "Apple's"))
        elif ra.data == rb.data and ra.attrs == rb.attrs and ra.name == rb.name:
            out.append('%s: identical' % label)
        else:
            nd = sum(1 for x, y in zip(ra.data, rb.data) if x != y)
            out.append('%s: differs (%d/%d bytes, %d differ%s)' % (
                label, len(ra.data), len(rb.data), nd,
                '' if ra.attrs == rb.attrs and ra.name == rb.name else ', attributes or name'))
    if len(ours) == len(ref):
        out.append('%-12s file: same size (%d bytes)' % (name, len(ours)))
    else:
        out.append('%-12s file: %d bytes, Apple\'s %d' % (name, len(ours), len(ref)))
    return out


# where to get the disk images
SUPPLEMENT_ZIP = 'https://bitsavers.org/bits/Apple/Lisa/workshop_3.0/5-85_Workshop_Supplement.zip'

# what the test takes from each disk image
IMAGE_USES = {
    '5-85_Examples_1': 'the example sources and resource files',
    '5-85_Examples_2': 'the example sources and resource files',
    '5-85_MacStuff_2': "Apple's built example applications, to compare with",
    '5-85_MacStuff_4': "Apple's built desk accessory (Uriah), to compare with",
    '5-85_Mac_Build_Disk': 'a Macintosh startup disk (System, Finder)',
    '5-85_Workshop_Supplement_2': 'the assembler include files TLAsm/* (a Lisa disk)',
}
TLASM = os.path.join(MAC, 'lib', 'TLAsm')
TLASM_DISK = '5-85_Workshop_Supplement_2'


def extract_tlasm(image: str) -> None:
    """dump the Lisa disk image (Workshop Supplement 2) with
    LisaFileSystemTool and copy its folder TLAsm to lib/TLAsm"""
    with tempfile.TemporaryDirectory() as tmp:
        dump = os.path.join(tmp, 'dump')
        rc, log = run([sys.executable, os.path.join(ROOT, 'file-system-tools', 'LisaFileSystemTool.py'),
                       'dump', image, dump], tmp, dict(os.environ))
        if rc != 0 or not os.path.isdir(os.path.join(dump, 'TLAsm')):
            sys.exit('run_mac_tests: no folder TLAsm dumped from %s:\n%s' % (image, log))
        shutil.copytree(os.path.join(dump, 'TLAsm'), TLASM)


def main() -> int:
    args = [a for a in sys.argv[1:] if a != '--save']
    save = '--save' in sys.argv[1:]
    images = args[0] if args else os.path.join(HERE, 'workshop3.9_supplement_DO_NOT_COMMIT')
    need = ['5-85_Examples_1', '5-85_Examples_2', '5-85_MacStuff_2', '5-85_MacStuff_4', '5-85_Mac_Build_Disk']
    have_tlasm = os.path.isdir(TLASM)
    missing = [n + '.dc42' for n in need + ([] if have_tlasm else [TLASM_DISK])]
    missing = [n for n in missing if not os.path.exists(os.path.join(images, n))]
    if missing:
        if os.path.isdir(images):
            print('SKIPPED: these disk images are missing from %s:' % images)
        else:
            print("SKIPPED: the folder %s doesn't exist.  It must hold these disk images:" % images)
        for n in missing:
            print('  %-33s %s' % (n, IMAGE_USES[n[:-len('.dc42')]]))
        print('They are DiskCopy 4.2 images of Apple\'s "Macintosh Software Supplement"\n'
              'for the Lisa Workshop (5/85).  They are Apple\'s copyrighted software, so\n'
              'they are not in the repository.  Download them with a web browser from\n'
              '    %s\n'
              'and extract them into the default folder (ignored by git):\n'
              '    unzip -j 5-85_Workshop_Supplement.zip \'*.dc42\' -d %s\n'
              'or give their folder as an argument: run_mac_tests.py [--save] SUPPLEMENT_DISK_IMAGES_FOLDER'
              % (SUPPLEMENT_ZIP, os.path.join(HERE, 'workshop3.9_supplement_DO_NOT_COMMIT')))
        return 0
    if have_tlasm:
        return build_and_compare(images, need, save)
    extract_tlasm(os.path.join(images, TLASM_DISK + '.dc42'))
    try:
        return build_and_compare(images, need, save)
    finally:
        shutil.rmtree(TLASM, ignore_errors=True)


def build_and_compare(images: str, need: list[str], save: bool) -> int:
    """build every example, compare with Apple's applications and with
    mac_baseline.txt; 0 if the same"""
    vols = {n: mfs.MFSVolume(mfs.read_image(os.path.join(images, n + '.dc42'))) for n in need}
    apps = {f.name: f for f in vols['5-85_MacStuff_2'].files}
    report = []
    env = dict(os.environ, LISA_BOOT=os.path.join(MAC, 'lib'))
    with tempfile.TemporaryDirectory() as work:
        ex = os.path.join(work, 'Example')
        os.makedirs(ex)
        for v in ('5-85_Examples_1', '5-85_Examples_2'):
            for f in vols[v].files:
                if f.name.upper().startswith(('EXAMPLE/', '3.9ONLY/EXAMPLE/')):
                    with open(os.path.join(ex, f.name.split('/')[-1]), 'wb') as fp:
                        fp.write(f.data.replace(b'\r', b'\n'))
        for src, app, link in EXAMPLES:
            # names with a space: build under a name without it
            base = src.replace(' ', '')
            if base != src:
                for suffix in ('', 'R'):
                    os.rename(os.path.join(ex, (src + suffix + '.TEXT').upper()),
                              os.path.join(ex, (base + suffix + '.TEXT').upper()))
            rc, log = run([sys.executable, os.path.join(MAC, 'macbuild.py'), '-l', 'Example/' + link,
                           'Example/' + base], work, env)
            if rc != 0:
                step = [l for l in log.splitlines() if l.startswith('====')]
                why = [l.strip() for l in log.splitlines() if 'Error' in l and '***' in l][:1]
                report.append('%-12s not built: %s failed%s' % (
                    src, step[-1].split(':')[0][5:] if step else '?', (' (%s)' % why[0]) if why else ''))
                continue
            rsrc = [f for f in os.listdir(ex) if f.lower() == base.lower() + '.rsrc']
            report += compare(src, open(os.path.join(ex, rsrc[0]), 'rb').read(), apps[app].rsrc)
        # the desk accessory: assembled, then RMaker's DRVR
        rc, log = run([sys.executable, os.path.join(ROOT, 'assembler', 'assembler.py'),
                       'Example/ADeskAcc', '', 'Example/ADeskAcc'], work, env)
        rc2, log2 = run([sys.executable, os.path.join(MAC, 'rmaker.py'), '-o', 'da.rsrc',
                         'Example/ADeskAccR'], work, env) if rc == 0 else (1, '')
        ref = {f.name: f for f in vols['5-85_MacStuff_4'].files}['ADeskAcc (Uriah)']
        if rc or rc2:
            report.append('ADeskAcc     not built')
        else:
            report += [l for l in compare('ADeskAcc', open(os.path.join(work, 'da.rsrc'), 'rb').read(), ref.rsrc)
                       if 'file:' not in l]
    # an MFS volume written back unchanged
    bd = vols['5-85_Mac_Build_Disk']
    again = mfs.MFSVolume(mfs.build_image(bd.name, bd.files, bd.boot))
    same = all(a.name == b.name and a.data == b.data and a.rsrc == b.rsrc and a.finfo == b.finfo
               for a, b in zip(bd.files, again.files)) and len(bd.files) == len(again.files)
    report.append('MFS          Mac Build Disk rewritten: %s' % ('files identical' if same else 'DIFFERENT'))
    text = '\n'.join(report) + '\n'
    baseline = os.path.join(HERE, 'mac_baseline.txt')
    if save:
        open(baseline, 'w').write(text)
        print('baseline saved: %s' % baseline)
        return 0
    old = open(baseline).read() if os.path.exists(baseline) else ''
    if old == text:
        n_id = sum('identical' in l for l in report)
        print('PASSED: same as mac_baseline.txt (%d lines, %d identical resources)' % (len(report), n_id))
        return 0
    import difflib
    sys.stdout.writelines(difflib.unified_diff(old.splitlines(True), text.splitlines(True),
                                               'mac_baseline.txt', 'now'))
    print('FAILED: different from mac_baseline.txt')
    return 1


if __name__ == '__main__':
    sys.exit(main())
