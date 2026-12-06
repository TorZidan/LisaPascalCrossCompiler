# Macintosh Libraries (Lisa Workshop 3.9 Supplement, 5/85)

[Back to for-macintosh](../../README.md)

The Macintosh interface units and libraries in `for-macintosh/lib/obj/`, from the *Macintosh Software Supplement* for the Lisa Workshop (5/85) and the Workshop 3.9 Update Disk 2. A program names each unit with `{$U Obj/...}` and turns off the Lisa libraries with `{$U-}`; `macbuild.py` finds them here, with `LISA_BOOT` set to `for-macintosh/lib`. Each page lists the unit's routines with their signatures, as the compiler reads them from the interface text embedded in the object file, and their constants and types. The routines' full documentation is Apple's *Inside Macintosh*.

| Library | Title | Routines | Inline traps | Code to link | Link list | Uses |
|---|---|---|---|---|---|---|
| [`MemTypes`](MEMTYPES.md) | Basic Memory Types | 0 | 0 | — | `Example/MinLink` | — |
| [`QuickDraw`](QUICKDRAW.md) | QuickDraw Graphics | 145 | 145 | `obj/QuickDraw.obj` | `Example/MinLink` | `MemTypes` |
| [`OSIntf`](OSINTF.md) | Operating System Interface | 163 | 16 | `obj/OSTraps.obj` | `Example/MinLink` | `MemTypes`, `QuickDraw` |
| [`ToolIntf`](TOOLINTF.md) | User Interface Toolbox | 257 | 244 | `obj/ToolTraps.obj` | `Example/MinLink` | `MemTypes`, `QuickDraw`, `OSIntf` |
| [`PackIntf`](PACKINTF.md) | Packages | 23 | 0 | `obj/PackTraps.obj` | `Example/MinLink` | `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf` |
| [`MacPrint`](MACPRINT.md) | Printing Manager | 41 | 0 | `obj/PrLink.obj` | `Example/PrintLink` | `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf` |
| [`FixMath`](FIXMATH.md) | Fixed-Point Math | 6 | 0 | `obj/FixAsm.obj` | `Example/Graf3DLink` | `MemTypes` |
| [`Graf3D`](GRAF3D.md) | Three-Dimensional Graphics | 26 | 0 | `obj/Graf3D.obj`, `obj/Graf3DAsm.obj` | `Example/Graf3DLink` | `MemTypes`, `QuickDraw` |
| [`SpeechIntf`](SPEECHINTF.md) | Speech (MacinTalk) | 7 | 0 | `obj/SpeechAsm.obj` | `Example/SpeechLink` | `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf` |
| [`ABPasIntf`](ABPASINTF.md) | AppleTalk | 35 | 0 | `obj/ABPasCalls.obj`, `obj/ABPasIntf.obj` | — | `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf` |
| [`PasLibIntf`](PASLIBINTF.md) | Macintosh Pascal Library Calls | 6 | 0 | `obj/PasLib.obj`, `obj/PasLibAsm.obj` | `Example/MinLink` | `MemTypes`, `QuickDraw`, `OSIntf` |
| [`WritelnWindow`](WRITELNWINDOW.md) | WriteLn Window | 10 | 0 | `obj/WritelnWindow.obj` | `Example/WritelnLink` | `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf`, `PasLibIntf` |
| [`SANE`](SANELIB.md) | Standard Apple Numerics Environment | 52 | 0 | `obj/SANELibAsm.obj` | `Example/SANELink` | — |

The run-time library that every program links with (`Example/MinLink`) has no Pascal interface of its own: `obj/PasLib.obj`, `obj/PasLibAsm.obj`, `obj/PasInit.obj` and `obj/RTLib.obj` (the Pascal run time for the Macintosh), with the trap glue `obj/OSTraps.obj`, `obj/ToolTraps.obj` and `obj/PackTraps.obj`. `obj/PrScreen.obj` holds the screen-printing routine of the Printing Manager.
