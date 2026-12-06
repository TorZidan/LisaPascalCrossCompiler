# `PASLIBINTF` (`obj/PasLibIntf.obj`) — Macintosh Pascal Library Calls

[Back to Library Index](LIBRARIES.md)

Calls to the Macintosh Pascal run-time library (`PasLib`): the size and behaviour of the Pascal heap (`New`, `Dispose`, `Mark`, `Release`), and where `Write`/`WriteLn` output goes.

- **Interface file**: `for-macintosh/lib/obj/PasLibIntf.obj` (Macintosh Pascal unit `PasLibIntf`; the interface text is embedded in it)
- **Code**: no inline traps; the others are in `obj/PasLib.obj`, `obj/PasLibAsm.obj`
- **Contents**: 6 procedures and functions; uses `MemTypes`, `QuickDraw`, `OSIntf`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf} OSIntf,
     {$U Obj/PasLibIntf} PasLibIntf;
```

Link with Apple's `Example/MinLink` list (or a larger one), which includes `obj/PasLib`, `obj/PasLibAsm`:

```sh
python3 for-macintosh/macbuild.py -l Example/MinLink Example/MyProg
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `PLInitHeap` | `PROCEDURE PLInitHeap(sizepheap: LONGINT; memerrProc: ProcPtr; allowNonCont, allowDispose: BOOLEAN);` | `PasLib.obj` | Initializes the Pascal heap (for New/Dispose) with `sizepheap` bytes; `memerrProc` is called when memory runs out; `allowNonCont` lets the heap be noncontiguous, `allowDispose` enables Dispose. |
| `PLSetNonCont` | `PROCEDURE PLSetNonCont(allowNonCont: BOOLEAN);` | `PasLib.obj` | Sets whether the Pascal heap may be noncontiguous. |
| `PLSetMErrProc` | `PROCEDURE PLSetMErrProc(memerrProc: ProcPtr);` | `PasLib.obj` | Sets the procedure called when the Pascal heap runs out of memory. |
| `PLSetHeapType` | `PROCEDURE PLSetHeapType(forDispose: BOOLEAN);` | `PasLib.obj` | Sets whether the Pascal heap supports Dispose (`forDispose`) or only Mark/Release. |
| `PLSetWrPort` | `PROCEDURE PLSetWrPort(portptr: GrafPtr);` | `PasLibAsm.obj` | Sets the grafPort (window) that Write and WriteLn draw in; 0 returns to the screen. |
| `PLSetWProc` | `PROCEDURE PLSetWProc(wrproc: ProcPtr);` | `PasLibAsm.obj` | Sets a procedure `wrproc(buf: Ptr; count: integer)` that receives Write/WriteLn output; 0 returns to the standard one. |
