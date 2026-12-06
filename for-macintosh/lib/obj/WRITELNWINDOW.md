# `WRITELNWINDOW` (`obj/WritelnWindow.obj`) — WriteLn Window

[Back to Library Index](LIBRARIES.md)

A window that shows a program's `Write`/`WriteLn` output and reads keyboard input (`WWReadCh`, `WWReadLn`): for debugging output in a Macintosh application, as Apple's DebugWindow example uses it.

- **Interface file**: `for-macintosh/lib/obj/WritelnWindow.obj` (Macintosh Pascal unit `WritelnWindow`; the interface text is embedded in it)
- **Code**: no inline traps; the others are in `obj/WritelnWindow.obj`
- **Contents**: 10 procedures and functions; uses `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf`, `PasLibIntf`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf} OSIntf,
     {$U Obj/ToolIntf} ToolIntf,
     {$U Obj/PasLibIntf} PasLibIntf,
     {$U Obj/WritelnWindow} WritelnWindow;
```

Link with Apple's `Example/WritelnLink` list (or a larger one), which includes `obj/WritelnWindow`:

```sh
python3 for-macintosh/macbuild.py -l Example/WritelnLink Example/MyProg
```

## Constants, Types and Variables

```pascal
CONST
    kWWEol = CHR($0D);

VAR gDebugWindowPtr:    WindowPtr;
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `WWInit` | `PROCEDURE WWInit(numLines, numCharsPerLine: INTEGER);` | `WritelnWindow.obj` | Call once at the start of the program: sets the size of the text kept (`numLines` lines of `numCharsPerLine` characters). |
| `WWNew` | `PROCEDURE WWNew(bounds: Rect; windowTitle: Str255; goAway: BOOLEAN; visible: BOOLEAN; outputFont, outputSize: INTEGER);` | `WritelnWindow.obj` | Creates the WriteLn window `gDebugWindowPtr` with `bounds`, `windowTitle`, close box (`goAway`: clicking it hides the window), visibility and font, and directs Write/WriteLn to it. |
| `WWReadCh` | `FUNCTION WWReadCh: CHAR;` | `WritelnWindow.obj` | Reads one character typed in the WriteLn window. |
| `WWReadLn` | `PROCEDURE WWReadLn(VAR s: Str255);` | `WritelnWindow.obj` | Reads a line typed in the WriteLn window. |
| `WWInvalGrowBox` | `PROCEDURE WWInvalGrowBox;` | `WritelnWindow.obj` | Call before SizeWindow when resizing the WriteLn window from the program. |
| `WWGrown` | `PROCEDURE WWGrown;` | `WritelnWindow.obj` | Call after SizeWindow when resizing the WriteLn window from the program. |
| `WWActivateEvent` | `PROCEDURE WWActivateEvent(modifiers: INTEGER);` | `WritelnWindow.obj` | Handles an activate event for the WriteLn window. |
| `WWMouseDown` | `PROCEDURE WWMouseDown(where: INTEGER; pt: Point; modifiers: INTEGER);` | `WritelnWindow.obj` | Handles a mouse-down in the WriteLn window (`where` is FindWindow's result). |
| `WWUpdateEvent` | `PROCEDURE WWUpdateEvent;` | `WritelnWindow.obj` | Handles an update event for the WriteLn window. |
| `WWScroll` | `PROCEDURE WWScroll(howManyLines: INTEGER);` | `WritelnWindow.obj` | Scrolls the WriteLn window by `howManyLines` lines (negative: backwards). |
