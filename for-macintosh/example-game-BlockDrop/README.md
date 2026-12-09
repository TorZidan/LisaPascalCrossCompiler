# Block Drop: a Macintosh game in Lisa Pascal

Block Drop is a falling-block puzzle game for the original Macintosh: the 128K, 512K, Plus and later
models, with the 64K ROM or newer. It is written in Lisa Pascal, the way Macintosh applications were
written in 1984-1985 with the Lisa Workshop and Apple's *Macintosh Software Supplement*. It is built on a
modern PC with this folder's tools (`for-macintosh/`), and the result runs in a Macintosh emulator such as
[Mini vMac](https://www.gryphel.com/c/minivmac/) or [Infinite Mac](https://infinitemac.org/).

It is a complete, small Macintosh application, with menus, a window, an About box, desk accessories and its
own Finder icon. It is a good example to start from when writing your own.

## The game

Pieces of four blocks, in seven shapes, fall into a well 10 blocks wide and 20 deep. Move and turn them
so that they fill whole rows. A full row disappears and the rows above it move down. The game ends when a
new piece has no room at the top.

- **Scoring:** 40, 100, 300 or 1200 points times the level, for 1, 2, 3 or 4 rows cleared at once. Speeding
  a piece up gives 1 point per row, and dropping it gives 2 points per row.
- **Levels:** every 10 rows cleared make a new level, and the pieces fall faster.
- **The panel** next to the well shows the score, the lines (rows cleared), the level, the best score of this session and
  the next piece.

| Keys | What they do |
|---|---|
| J, 4, ← | move left |
| L, 6, → | move right |
| K, 5, ↑ | rotate |
| I, 8, ↓ | speed up (one row down) |
| Space, comma, 2 | drop |
| P, ⌘P | pause or go on |
| N, ⌘N | show or hide the next piece |
| Return, Enter | new game, once the game is over |
| ⌘G | new game |
| ⌘Q | quit |

The digits are for the numeric keypad; the main keyboard's digits work too. The arrow keys are on the
Macintosh Plus keyboard and later ones. The game takes one key at a time: keys pressed while a move is
being made are ignored.

The game pauses when it opens the About box or a desk accessory, or when another window comes to the
front.

## Files and folders

| File | What it is |
|---|---|
| [`BLOCKDROP.TEXT`](BLOCKDROP.TEXT) | The program, in Lisa Pascal |
| [`BLOCKDROPR.TEXT`](BLOCKDROPR.TEXT) | The resource definition file, for RMaker: the menus, the window, the About box, the Finder icon and bundle, and the `CODE` (the linked program) |
| [`BlockDropIcon.png`](BlockDropIcon.png) | The application's Finder icon, as a picture: 32 x 32 pixels, transparent outside the icon's mask |
| [`make.sh`](make.sh) | Builds everything into `build/` |
| `build/` | Made by `make.sh` and not in git (see below) |

The source files use the Lisa's names: upper case, with the `.TEXT` extension. The build tools find
`BlockDrop` and `BlockDropR` in either case.

`make.sh` makes these files in `build/`:

| File | What it is |
|---|---|
| `BlockDrop.OBJ` | The compiled program |
| `BlockDropL.OBJ` | The program linked with the Macintosh libraries |
| `BlockDrop.Rsrc` | The application's resources, including the `CODE` |
| `BlockDrop.dsk` | A 400K Macintosh startup disk, raw: System, Finder and Block Drop |
| `BlockDrop.dc42` | The same disk, as a DiskCopy 4.2 image |
| `macbuild.log` | The output of every step |

`build/` is in the repository's `.gitignore`: the disk images contain Apple's System and Finder.

## Building

You need Python 3, and nothing else from outside this repository, to compile and link. For a startup disk
you also need Apple's *Macintosh Software Supplement* disk images, which are not in this repository: see
[The supplement's floppy disk images](../README.md#the-supplements-floppy-disk-images). `make.sh` copies
the System and Finder from `5-85_Mac_Build_Disk.dc42`.

```sh
./make.sh          # build into build/
./make.sh clean    # delete build/
```

Without the supplement's Mac Build Disk, the disk images hold only Block Drop. Mount such a disk in the
emulator next to a startup disk.

To play, drop `build/BlockDrop.dsk` on Mini vMac or Infinite Mac, and open Block Drop. Use the `.dsk`
image to start up Mini vMac, which opens `.dc42` images locked.

`make.sh` takes these settings from the environment:

| Variable | Default | What it is |
|---|---|---|
| `LISA_PASCAL` | `../..` | The LisaPascalCrossCompiler folder |
| `BUILD_DISK` | `$LISA_PASCAL/for-macintosh/tests/workshop3.9_supplement_DO_NOT_COMMIT/5-85_Mac_Build_Disk.dc42` | The disk to copy the System and Finder from |
| `DISK_IMAGE` | `build/BlockDrop.dsk` and `build/BlockDrop.dc42`, made anew | Put Block Drop on this disk image only. If the image exists, Block Drop is added to it and its other files are kept. A name ending in `.dc42` gives a DiskCopy 4.2 image, any other a raw image |
| `BUILD_DIR` | `build` | Where the outputs go |

### The steps

`make.sh` checks the source, then runs [`macbuild.py`](../macbuild.py), which does what Apple's
`Example/Exec` exec file did on a Lisa:

1. **Check** the program for Lisa Pascal's 8-character rule (`pascal/audit_8char.py`). The compiler only
   looks at the first 8 characters of an identifier, so `DrawStatus` and `DrawStats` would be the same
   name. The check also compares the program's names with those of the Macintosh interface units.
2. **Compile** `BLOCKDROP.TEXT` with `$M+`, for the Macintosh (`pascal/lpc.py`) → `BlockDrop.OBJ`.
3. **Link** it with the Macintosh libraries listed in `Example/MinLink` (`maclink.py`) →
   `BlockDropL.OBJ`.
4. **RMaker** `BLOCKDROPR.TEXT` (`rmaker.py`) → `BlockDrop.Rsrc`. Its last entry, `CODE BlockDropL,0`,
   turns the linked program into the application's `CODE` resources.
5. **MacCom** (`maccom.py`) puts `BlockDrop.Rsrc` on a new 400K disk as the application "Block Drop":
   type `APPL`, creator `BDRP`, with the bundle bit set so the Finder shows its icon. With the Mac Build
   Disk, it also copies the System and Finder and the boot blocks, making it a startup disk.
   `make.sh` runs MacCom a second time for the `.dc42` image.

The sources stay in this folder. `make.sh` runs the build in `build/` and gives `macbuild.py` the path to
the sources, with `-o .` so that the `.OBJ` files are written in `build/` too.

## How the program works

`BLOCKDROP.TEXT` is a classic Macintosh application in one Pascal program, about 900 lines.

### Units and compiler options

```pascal
{$X-}  {$U-}  {$R-}
USES {$U Obj/MemTypes } MemTypes, {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf   } OSIntf,   {$U Obj/ToolIntf } ToolIntf;
```

- `$X-` and `$U-` turn off the Lisa's stack expansion and libraries; a Macintosh program needs neither.
- `$R-` turns off range checking.
- The four units are the Macintosh interfaces from the supplement: QuickDraw for drawing, the Operating
  System (events, timing) and the Toolbox (windows, menus, dialogs).

### The game data

- **The well** is `board: ARRAY[0..9,0..19] OF INTEGER`, one entry per block: 0 is empty, and 1 to 7 is
  the shape of the piece that left the block there.
- **The piece in play** is its shape (`pieceType`), position (`pieceCol`, `pieceRow`) and rotation
  (`rotation`, 0 to 3).
- **`PieceCell(n, typ, rot, dc, dr)`** is the table of the shapes: the column and row offsets of the
  piece's block `n` (0 to 3) from the piece's position. Everything else uses it, so the shapes are in one
  place.
- **`PieceFits(col, row, rot)`** tests whether all four blocks would be inside the well and on empty
  places. Every move is "try it, and do it if it fits":
  - `MovePiece` moves left, right or down.
  - `RotatePiece` turns the piece. Next to a wall or a block, it also tries one or two columns to either
    side.
  - `HardDrop` moves down until the piece no longer fits.
- **`LockPiece`** writes a landed piece into `board`. `CheckLines` then removes the full rows (`RowFull`,
  `ClearRow`), `AddScore` adds the points, and `SpawnPiece` brings the next piece in at the top. The game
  is over when that piece doesn't fit.
- **`NextFromBag`** chooses the pieces: it shuffles a "bag" of all seven shapes with the Toolbox's
  `Random`, and deals from it. Every shape comes once in every seven pieces.

### Drawing

All drawing is QuickDraw, in the game window:

- `DrawCell` fills a block with one of seven patterns (set up with `StuffHex` in `InitPatterns`), one per
  shape, and frames it.
- `DrawPiece` draws or erases the four blocks of the piece. A move erases the piece, changes its position
  and draws it again, so only the blocks that change are redrawn.
- `DrawBoard`, `DrawStats`, `DrawNext` and `ShowStatus` draw the well, the numbers, the next piece and the
  status line ("Game over", "Paused"). `DrawAll` draws everything, for an update event.

### The event loop

The main program initializes the Toolbox managers (`InitGraf`, `InitFonts`, `InitWindows`, `InitMenus`,
`TEInit`, `InitDialogs`). It sets up the menus from the `MENU` resources, opens the window from its `WIND`
resource, starts a game, and then loops:

```pascal
REPEAT
  SystemTask;                                {desk accessories get time}
  IF GetNextEvent(everyEvent,myEvent) THEN
    CASE myEvent.what OF
      mouseDown:       {menu bar, window drag, desk accessory}
      keyDown,autoKey: {⌘ keys: MenuKey; other keys: DoKey}
      activateEvt:     {Edit menu for desk accessories; pause}
      updateEvt:       {BeginUpdate; DrawAll; EndUpdate}
    END;
  IF (NOT gameOver) AND (NOT paused) AND (FrontWindow=myWindow) THEN
    IF TickCount>=nextFall THEN
      StepDown                               {gravity}
UNTIL doneFlag
```

- **Time** is the Macintosh's tick count, 60 ticks a second. `nextFall` is the tick at which the piece
  next moves down by itself. The time between steps is `48 - 4 × (level - 1)` ticks, but at least 6
  (`SetSpeed`). Speeding up or dropping a piece starts that time again.
- **Keys:** `DoKey` turns a key into a move. After each key, `FlushEvents(keyDownMask+autoKeyMask, 0)`
  removes the keys that were pressed while it was being handled, so that they don't pile up.
- **Menus:** `DoCommand` handles both menu choices and ⌘ keys: About, the desk accessories, New Game,
  Quit, Pause and Next Piece. The Edit menu is only for desk accessories (`SystemEdit`). The Options
  menu's check marks follow the game's state (`CheckMenus`).

### The resources

`BLOCKDROPR.TEXT` describes everything that isn't code:

| Resource | What it is |
|---|---|
| `BDRP 0` | The version string, named after the creator |
| `MENU 128`–`131` | The Apple, File, Edit and Options menus, with their ⌘ keys |
| `WIND 128` | The game window: its place on the screen and title |
| `ALRT 128`, `DITL 128` | The About box and its text and button |
| `BNDL 128`, `FREF 128`, `ICN# 128` | The application's Finder icon and the bundle that names it |
| `CODE` | The linked program (`BlockDropL`) |

The program finds them by number: `GetMenu(128)`, `GetNewWindow(128, ...)`, `NoteAlert(128, NIL)`.

Why 128 so often:

- **IDs 0 to 127 are the System file's.** Applications number their resources from 128, which is why the
  first resource of each type is 128.
- **Each type is numbered on its own.** A resource is named by its type and its number, so `MENU 128`,
  `WIND 128` and `ALRT 128` are different resources.
- **The menus are 128 to 131,** because a menu's resource ID is also its menu ID, which tells the program
  which menu was chosen.
- **Other applications on the same disk can use the same numbers.** An application's resources are in its
  own file, and while it runs only that file and the System file are searched. The Finder tells the
  applications' icons apart by their creator (here `BDRP`), which must be unique.

The creator, `BDRP` (Block DRoP), is always exactly 4 characters, like the file type (`APPL`) and the
resource types (`MENU`, `ICN#`). A longer name such as `BLOCKDROP` can't be used: `maccom.py` would cut
it to `BLOC`. Apple kept all-lowercase creators for itself, so use at least one capital. The creator is
in three places, which must match: `-c BDRP` in `make.sh`, and `Type BDRP = STR` and the bundle's
`BDRP 0` in `BLOCKDROPR.TEXT`.

### The application icon

The icon is the `ICN#` resource in file `BLOCKDROPR.TEXT`: 32 lines of 8 hex digits for the picture (one line per row of 32 pixels,
a 1 bit is black), then 32 lines for the mask, the pixels that belong to the icon. Here the mask covers the
whole well, so the inside of the well is white, not the desktop pattern.

`BlockDropIcon.png` is the same icon, as a PNG file. To change the icon, edit the PNG in any paint program,
keeping it 32 x 32 pixels in black, white and transparent, and save it into `BLOCKDROPR.TEXT` with
[`png2icn.py`](../png2icn.py):

```sh
python3 ../png2icn.py -u BLOCKDROPR.TEXT BlockDropIcon.png   # the PNG into the ICN#
python3 ../png2icn.py -x BLOCKDROPR.TEXT BlockDropIcon.png   # the ICN# into the PNG
./make.sh
```

The transparent pixels become the mask. A picture without transparency gets the icon's outline as its
mask, and `-m MASK.png` gives a mask of your own. See `png2icn.py -h`.

## Credits

The original game was written for the Lisa Office System by Reid, a member of
[LisaList2](https://lisalist2.com), the Apple Lisa community forum. Block Drop is that game rewritten for
the Macintosh, reusing its game logic: the shapes, the well, the line clearing and the scoring.
