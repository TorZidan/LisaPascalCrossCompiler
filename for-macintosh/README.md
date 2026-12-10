# Macintosh development, the Lisa Workshop way

When Apple introduced the Macintosh computer in 1984, all Macintosh
programming by Apple and others was done in Lisa Pascal, on Apple Lisa computers, in the
Lisa Workshop development environment. For this activity Apple created an extensive set of
libraries containing the Macintosh toolbox interfaces, later named the *Macintosh Software Supplement*.
Many important Macintosh programs were written in Lisa Pascal, including MacPaint, MacWrite, MacDraw, and MacTerminal ([Source](https://bitsavers.org/pdf/apple/lisa/pascal_monitor/Craig_-_A_Brief_History_of_Apple_Computers_Work_with_the_Pascal_Language_1992.pdf)).

Here you can find a modern rewrite (in Python) of the *Macintosh Software Supplement* toolkit that can
build Macintosh applications written in Lisa Pascal and 68000 assembly. These tools reuse this repository's compiler
(`pascal/`), assembler (`assembler/`) and linker (`linker/`). Like them, they
are Python 3 tools that use the standard Python library only.

| Tool | Lisa Workshop equivalent | What it does |
|---|---|---|
| [`macbuild.py`](macbuild.py) | `Example/Exec` | Runs the whole build: assemble, compile with `$M+`, link, RMaker, MacCom |
| [`maclink.py`](maclink.py) | `L(ink` | Links a program compiled with `$M+` with the Macintosh libraries, using Macintosh jump-table references |
| [`rmaker.py`](rmaker.py) | `RMaker` | Compiles a resource definition file (`xxxR.TEXT`) into a resource file, turning the linked program into `CODE` resources |
| [`maccom.py`](maccom.py) | `MacCom` | Puts the resource file on a Macintosh 400K disk image as an application (type, creator, bundle bit), optionally a startup disk |
| [`maccode.py`](maccode.py) | (inside RMaker) | Converts a linked program into `CODE 0` (jump table, A5 world) and `CODE 1..n` |
| [`png2icn.py`](png2icn.py) | (ResEdit, or the hex typed in by hand) | Turns a 32 x 32 PNG into the hex of an `ICN#` icon and its mask for the resource definition file (`-u` puts it there), and back (`-x`) |
| [`mfs.py`](mfs.py) | — | Reads and writes MFS disk images (`.dc42` or raw): `list`, `dump`, `create` |
| [`rsrcfork.py`](rsrcfork.py) | — | Lists, extracts and compares resource forks |

## The supplement's floppy disk images

The *Macintosh Software Supplement* floppy disk images are Apple's copyrighted software, so they are not in this repository.
Bitsavers has disk images of all of them in one zip file:
[`5-85_Workshop_Supplement.zip`](https://bitsavers.org/bits/Apple/Lisa/workshop_3.0/5-85_Workshop_Supplement.zip).

You DON'T need them in order to build your own Macintosh apps. You may need them for three things:

* If you want to take a look at the Pascal source code of the `Samp` example described below (it is part of the Macintosh Software Supplement disks).

* If you want to run [the tests](#verification).

* If you want to create a **bootable** Macintosh floppy disk image that contains your app (creating non-bootable disks works even without the Supplement disks).

In these cases, download the zip file with `rsync` or a web browser (bitsavers refuses plain `curl` commands),
then extract its disk images into `tests/workshop3.9_supplement_DO_NOT_COMMIT/`,
where the examples below and [the tests](#verification) look for them (git
ignores that folder). To do so from this folder:

```sh
rsync -t rsync://bitsavers.org/bitsavers/bits/Apple/Lisa/workshop_3.0/5-85_Workshop_Supplement.zip .
unzip -j 5-85_Workshop_Supplement.zip '*.dc42' -d tests/workshop3.9_supplement_DO_NOT_COMMIT
```

(`-j` drops the zip's folder `5-85_Workshop_Supplement/`; the zip also holds
photos of the disk labels, which aren't needed.)

## Quick start: The `Samp` example app

This builds Apple's sample application *Samp*. Its source, `Example/Samp.TEXT`
(Pascal) and `Example/SampR.TEXT` (RMaker resource definitions), is on the
supplement's *Examples 2* disk, `5-85_Examples_2.dc42` (see
[above](#the-supplements-disk-images)). That is a Macintosh (MFS) disk, so extract the files
with `mfs.py dump`. It names them as on the disk (`EXAMPLE:SAMP.TEXT`): copy
them into your project's `Example` folder. They have Macintosh line endings
(CR), which all the tools read, as well as Unix (LF) and Windows (CR LF) ones:

```sh
IMAGES=/path/to/for-macintosh/tests/workshop3.9_supplement_DO_NOT_COMMIT
python3 /path/to/for-macintosh/mfs.py dump $IMAGES/5-85_Examples_2.dc42 /tmp/examples2
mkdir -p my_project/Example
cp /tmp/examples2/EXAMPLE:SAMP.TEXT  my_project/Example/SAMP.TEXT
cp /tmp/examples2/EXAMPLE:SAMPR.TEXT my_project/Example/SAMPR.TEXT
```

Then build:

```sh
cd my_project            # holds Example/SAMP.TEXT and Example/SAMPR.TEXT
python3 /path/to/for-macintosh/macbuild.py -d Samp.dsk \
    -b $IMAGES/5-85_Mac_Build_Disk.dc42 Example/Samp
```

This writes `Example/Samp.OBJ` (compiled), `Example/SampL.OBJ` (linked) and
`Example/Samp.Rsrc` (the application's resource fork, named in `SampR.TEXT`).
Finally it puts the application `Samp` on the startup disk image `Samp.dsk`:
`-b` copies the boot blocks and the
`System` and `Finder` files from `5-85_Mac_Build_Disk.dc42`, the
supplement's Macintosh build disk.

The produced floppy disk image format ("raw" va "dc42") is being determined
from the image filename: a name ending in `.dc42` produces a
DiskCopy 4.2 image, any other name (`.dsk`, `.img`) produces a raw 400K image. 
Suggestion: use a raw image in an emulator, as some emulators cannot mount dc42
disk images in read/write mode. Tested in
[Mini vMac](https://www.gryphel.com/c/minivmac/start.html): dropped on a freshly
started Mini vMac, `Samp.dsk` boots, and `Samp` runs from it.

Use `-b` to generate a bootable floippy disk image. Without `-b`,
a new disk holds only the application and doesn't boot;
mount it in the emulator next to a startup disk. 

Use `-c SAMP` to set a creator, which
also sets the bundle bit. 

Use `-l Example/PrintLink` (or `MaxLink`,
`WritelnLink`, `Graf3DLink`, `SANELink`, `SpeechLink`) to link with more
libraries. If `Example/SampAsm.TEXT` exists, it is assembled and linked in.

Below are the same steps, run one at a time, as in Apple's `Example/Exec`:

```sh
export LISA_BOOT=/path/to/for-macintosh/lib      # Obj/..., TLAsm/..., Example/MinLink
python3 assembler/assembler.py Example/FileAsm '' Example/FileAsm
python3 pascal/lpc.py '$M+' Example/File
python3 for-macintosh/maclink.py -o Example/FileL Example/File Example/FileAsm '<Example/PrintLink'
python3 for-macintosh/rmaker.py Example/FileR
python3 for-macintosh/maccom.py -c CARY -B -b 5-85_Mac_Build_Disk.dc42 Files.dc42 Example/File.Rsrc File
```

Apple's `Exec` had MacCom write the application to the Macintosh disk in the
Lisa's drive. It never made a startup disk. Here `-b` does that, as in the
quick start. `maccom.py`'s capital `-B` is a different option: it sets the
bundle bit, which `macbuild.py` sets by itself when it is given `-c`.

A program uses the Macintosh interfaces through `{$U Obj/...}` and turns off
the Lisa libraries with `{$U-}`, as Apple's examples do:

```pascal
{$X-}  {$U-}
USES {$U Obj/MemTypes } MemTypes, {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf   } OSIntf,   {$U Obj/ToolIntf } ToolIntf;
```

## A more sophisticated example: a complete Macintosh game

Find the **Block Drop** source code [here](./example-game-BlockDrop).

## Quick intro to Macintosh emulators

You can use e.g MiniVMac, BasiliskII or an online one, like https://infinitemac.org/

I like https://infinitemac.org/ for quick testing, because there is nothing to install: it runs in your browser. How to use it:
* To run your app from a non-bootable image (built without the `-b`): Boot the e.g. "System 1.0" emulator, and then do a drag-and-drop of the image file (e.g. `Samp.dsk`) from your File Manager onto the browser window. It will get mounted as the 2nd floppy disk drive. Double-click on the floppy disk icon to open it, and double-click on the app icon to run the app.
* To run your app from a bootable image (built with the `-b` option): Before booting the emulator (e.g. the "System 1.0" one), click on "Embed" in it, then, in the "Disk" dropdown go all the way down and choose "Disk File". An "Open File" menu will appear. Navigate to the disk image file on your PC (e.g. `Samp.dsk`) and select it. Close and run the emulator. It will boot from that disk image. Once booted, double-click on the floppy disk icon to open it, and double-click on the app icon to run the app.

## Subfolder `lib/`: the Macintosh libraries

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
| `lib/TLAsm/` | **Not in the repository** (Apple-copyrighted; ignored by git). Assembler equates and trap macros (`SysEqu`, `SysTraps`, `ToolEqu`, `ToolTraps`, `QuickEqu`, `QuickTraps`, `FSEqu`, `SANEMacs`, ...) for `.INCLUDE TLAsm/...`. To assemble code that includes them, extract them from the Workshop Supplement 2 disk image (see [The supplement's disk images](#the-supplements-disk-images)): `python3 ../file-system-tools/LisaFileSystemTool.py dump tests/workshop3.9_supplement_DO_NOT_COMMIT/5-85_Workshop_Supplement_2.dc42 /tmp/ws2`, then copy `/tmp/ws2/TLAsm` here; the assembler says so when one is missing (the tests extract them by themselves) | Workshop Supplement 2 (a Lisa disk) |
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
needs the supplement's disk images in `tests/workshop3.9_supplement_DO_NOT_COMMIT/`
(see [The supplement's disk images](#the-supplements-disk-images) for where to
get them). Without them the test is skipped, and says which images are missing. When `lib/TLAsm/` doesn't exist, the test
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

## Further reading

[Macintosh Software Development: Historical Overview](https://macgui.com/news/article.php?t=455)

[Macintosh Software Supplement 1985](https://macgui.com/news/article.php?t=447)

[Developing Macintosh Software with Lisa Workshop Pascal](https://macgui.com/news/article.php?t=477)
