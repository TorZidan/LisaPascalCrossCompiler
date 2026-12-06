# Macintosh development, the Lisa Workshop way

In 1984-1985 Apple developers used the Lisa Workshop (version 3.0 and later 3.9) to develop and build early
Macintosh applications in Pascal and assembly, using the the *Macintosh Software Supplement* (latest version is 5/85) .

Here you can find modern versions of the Macintosh Software Supplement tools that are needed to
build Macintosh applications from Lisa Pascal and 68000 assembly
sources. They reuse this repository's compiler
(`pascal/`), assembler (`assembler/`) and linker (`linker/`). Like them, they
are Python 3 tools that use the standard Python library only.

| Tool | Lisa Workshop equivalent | What it does |
|---|---|---|
| [`macbuild.py`](macbuild.py) | `Example/Exec` | Runs the whole build: assemble, compile with `$M+`, link, RMaker, MacCom |
| [`maclink.py`](maclink.py) | `L(ink` | Links a program compiled with `$M+` with the Macintosh libraries, using Macintosh jump-table references |
| [`rmaker.py`](rmaker.py) | `RMaker` | Compiles a resource definition file (`xxxR.TEXT`) into a resource file, turning the linked program into `CODE` resources |
| [`maccom.py`](maccom.py) | `MacCom` | Puts the resource file on a Macintosh 400K disk image as an application (type, creator, bundle bit), optionally a startup disk |
| [`maccode.py`](maccode.py) | (inside RMaker) | Converts a linked program into `CODE 0` (jump table, A5 world) and `CODE 1..n` |
| [`mfs.py`](mfs.py) | — | Reads and writes MFS disk images (`.dc42` or raw): `list`, `dump`, `create` |
| [`rsrcfork.py`](rsrcfork.py) | — | Lists, extracts and compares resource forks |

## Quick start

```sh
cd my_project            # holds Example/Samp.TEXT and Example/SampR.TEXT
python3 /path/to/for-macintosh/macbuild.py -d Samp.dc42 \
    -b 5-85_Mac_Build_Disk.dc42 Example/Samp
```

This writes `Example/Samp.OBJ` (compiled), `Example/SampL.OBJ` (linked) and
`Example/Samp.Rsrc` (the application's resource fork, named in `SampR.TEXT`).
Finally it puts the application `Samp` on the startup disk image `Samp.dc42`,
which boots in a Macintosh emulator. Use `-c SAMP` to set a creator, which
also sets the bundle bit. Use `-l Example/PrintLink` (or `MaxLink`,
`WritelnLink`, `Graf3DLink`, `SANELink`, `SpeechLink`) to link with more
libraries. If `Example/SampAsm.TEXT` exists, it is assembled and linked in.

The same steps, one at a time, as in Apple's `Example/Exec`:

```sh
export LISA_BOOT=/path/to/for-macintosh/lib      # Obj/..., TLAsm/..., Example/MinLink
python3 assembler/assembler.py Example/FileAsm '' Example/FileAsm
python3 pascal/lpc.py '$M+' Example/File
python3 for-macintosh/maclink.py -o Example/FileL Example/File Example/FileAsm '<Example/PrintLink'
python3 for-macintosh/rmaker.py Example/FileR
python3 for-macintosh/maccom.py -c CARY -B Files.dc42 Example/File.Rsrc File
```

A program uses the Macintosh interfaces through `{$U Obj/...}` and turns off
the Lisa libraries with `{$U-}`, as Apple's examples do:

```pascal
{$X-}  {$U-}
USES {$U Obj/MemTypes } MemTypes, {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf   } OSIntf,   {$U Obj/ToolIntf } ToolIntf;
```

## `lib/`: the Macintosh libraries

The library files come from the *Macintosh Software Supplement* disks for the
Lisa Workshop (5/85), copied unchanged. The `.md` pages next to them in
`lib/obj/`, indexed by [`lib/obj/LIBRARIES.md`](lib/obj/LIBRARIES.md),
document the interface units, one page per library, from the interface text
embedded in their object files (the supplement's `intrfc/*.text` interface
sources are not kept):

| Folder | Contents | From |
|---|---|---|
| `lib/obj/` | Interface units and libraries: `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf`, `PackIntf`, `MacPrint`, `FixMath`, `Graf3D`, `SpeechIntf`, `ABPasIntf`, `WritelnWindow`, `PasLibIntf`; the trap glue `OSTraps`, `ToolTraps`, `PackTraps`; the run time `PasLib`, `PasLibAsm`, `PasInit`, `RTLib`, `PrLink`, `PrScreen`; the assembly parts `FixAsm`, `Graf3DAsm`, `SpeechAsm`, `ABPasCalls` | Workshop Supplement 1 (`obj/`) |
| `lib/obj/SANELib.obj`, `SANELibAsm.obj` | SANE for the Macintosh: see [`lib/obj/SANELIB.md`](lib/obj/SANELIB.md) | Workshop 3.9 Update Disk 2 |
| `lib/TLAsm/` | **Not in the repository** (Apple-copyrighted; ignored by git). Assembler equates and trap macros (`SysEqu`, `SysTraps`, `ToolEqu`, `ToolTraps`, `QuickEqu`, `QuickTraps`, `FSEqu`, `SANEMacs`, ...) for `.INCLUDE TLAsm/...`. To assemble code that includes them, extract them: `python3 ../file-system-tools/LisaFileSystemTool.py dump 5-85_Workshop_Supplement_2.dc42 /tmp/ws2`, then copy `/tmp/ws2/TLAsm` here; the assembler says so when one is missing | Workshop Supplement 2 (a Lisa disk) |
| `lib/Example/*Link.TEXT` | Apple's link lists (see [`lib/Example/README.md`](lib/Example/README.md)) (`MinLink`, `MaxLink`, `PrintLink`, `WritelnLink`, `Graf3DLink`, `SANELink`, `SpeechLink`) | Workshop Supplement 3 (`3.9only/example/`) |

`macbuild.py` uses `lib/` as the boot folder unless `$LISA_BOOT` is set. The
compiler, the assembler (`.INCLUDE`) and the linker look up a file there when
it isn't in the current directory.

## How a Macintosh program is linked

The Workshop links a Macintosh program with the same Linker as a Lisa
program. `maclink.py` uses `linker/lisalinker.py` for module selection,
segments, unit globals and patching. Two things differ:

* **Calls between segments** go through the Macintosh jump table, 32 bytes
  above A5, with 8-byte entries (Inside Macintosh II-61). A
  `JSR`/`JMP`/`PEA`/`LEA d(A5)` gets `d = 32 + 8 × entry + 2`, the entry's
  `MOVE.W #segment,-(SP)`. The entries are the Lisa Linker's jump-table
  descriptors, in its order: the main program first, then each name called
  from another segment, by segment and by name.
* **No intrinsic units.** All libraries are regular units or assembly
  modules, linked into the program.

RMaker's `Type CODE` (in `maccode.py`) turns the linked file into
resources:

* **`CODE 0`** (the application's jump table and A5-world sizes, which the
  Segment Loader reads at launch; it holds no code): above-A5 size (32 +
  jump-table size), globals size (main program + units, at least 512),
  jump-table size, offset 32, then per descriptor
  `offset, $3F3C segment, $A9F0` (`_LoadSeg`).
* **`CODE n`**: Lisa segment *n*: offset of its first jump-table entry and
  its number of entries, then its code.

## Verification

[`tests/run_mac_tests.py`](tests/run_mac_tests.py) builds Apple's examples
from the supplement's *Examples* disks with these tools and compares every
resource with the applications Apple built from them (*MacStuff 2*). It
needs the supplement's disk images in `tests/workshop3.09_supplement_DO_NOT_COMMIT/`,
which are Apple's copyrighted software and are not in the repository.
Without them the test is skipped. When `lib/TLAsm/` doesn't exist, the test
extracts it from `5-85_Workshop_Supplement_2.dc42` for the File example and the
desk accessory, and deletes it when done. The result is compared with
[`tests/mac_baseline.txt`](tests/mac_baseline.txt):

* **21 applications** built: Samp, Window, Menu, Modeless, Modal1, SFSample,
  TextEdit, Control, DebugWindow (3 segments), Print, Modal2, Grow, Modal,
  PicScrap, QDSample, Scroll, ShowPaint, SineGrid, Boxes, File (10
  segments, 76 jump-table entries, Pascal and assembly), and Skel (which
  uses SANE, compiled with `--3.9`).
* **Every resource other than `CODE` is identical** (`MENU`, `WIND`, `DLOG`,
  `DITL`, `ALRT`, `CNTL`, `STR`, `STR#`, `BNDL`, `FREF`, `ICN#`, version
  strings), and every resource file has the same size and layout.
* **`CODE 0` (the jump table and A5-world sizes, built by the linker) is
  identical** in all of them except Modal2, whose source on the
  Examples disk isn't the one its application was built from. The jump
  tables match too: 76 entries in File, cross-segment calls in File and
  DebugWindow.
* **Skel, Modal, PicScrap and ShowPaint are identical in full**, as are 4 of File's
  10 code segments and DebugWindow's 2 library segments.
* **The remaining `CODE` differences come from the compiler, not the
  linker.** Apple's applications were compiled by a later compiler than
  this repository's, presumably the Workshop 3.9 one. This repository's
  compiler is a translation of the Workshop 3.0 compiler (the only one whose
  source is public), with `--3.9` adding only the SANE types; its code
  generator is the 3.0 one. The later compiler jumps directly to the
  final target of a branch to a branch, allocates registers a little
  differently, and in Samp writes the globals size into the main program's
  `LINK A5`, where the 3.0 code generator writes 0. Library code, references
  between segments and the segment layout are identical.
* **SineGrid and Boxes are 56 bytes longer.** The supplement's `FixAsm`
  (`FIXMATH`) is a later version than the one they were linked with.
* **The desk accessory** (`ADeskAcc`, assembled, RMaker `DRVR` with the name
  `\0Uriah`) is identical to Apple's.

### Not done yet

* **Some compiler features of Workshop 3.9, which are rarely used.**
  `macbuild.py` compiles with `pascal/lpc.py --3.9`, which adds the SANE
  types `extended`, `double` and `comp` for declarations, assignment,
  parameters and function results: enough for Skel and for calling SANE.
  Not implemented:
  * arithmetic, comparisons, conversions and `Read`/`Write` of the SANE
    types. Of Apple's ~25 examples on the supplement disks, only **SoundLab**
    uses them;
  * the `**` operator. Only **Event Tutor** uses it.

  Otherwise the code is the Workshop 3.0 compiler's.
* **Packed code and 32-bit references.** As in `lisalinker.py`, `External`
  (32-bit) references and `Relocation` blocks aren't supported. None of the
  supplement's libraries need them.
* **RMaker formats beyond those Apple's examples use** (`PICT`, `FONT`,
  `PROC` from MDS files, ...). `GNRL` and `HEXA` are there for anything else.
* **The 2.0-only tools** of Supplement 2 (`2.0only/Convert`) and the
  Lisa-side utilities of Supplement 3 (`REdit`, `DumpObj`, `XRef`,
  `ShowInterface`, `ProcNames`) aren't reimplemented.
