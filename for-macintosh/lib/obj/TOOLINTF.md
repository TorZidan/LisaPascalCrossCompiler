# `TOOLINTF` (`obj/ToolIntf.obj`) — User Interface Toolbox

[Back to Library Index](LIBRARIES.md)

The User Interface Toolbox: Toolbox utilities, the Font Manager, the Toolbox Event Manager, the Window Manager, TextEdit, the Resource Manager, the Control Manager, the Dialog Manager, the Desk Manager, the Menu Manager, the Scrap Manager and the Package Manager.

- **Interface file**: `for-macintosh/lib/obj/ToolIntf.obj` (Macintosh Pascal unit `ToolIntf`; the interface text is embedded in it)
- **Code**: 244 of its 257 routines are inline traps into the Macintosh ROM (`INLINE $Axxx`), with no code to link; the others are in `obj/ToolTraps.obj`
- **Contents**: 257 procedures and functions; uses `MemTypes`, `QuickDraw`, `OSIntf`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf} OSIntf,
     {$U Obj/ToolIntf} ToolIntf;
```

Link with Apple's `Example/MinLink` list (or a larger one), which includes `obj/ToolTraps`:

```sh
python3 for-macintosh/macbuild.py -l Example/MinLink Example/MyProg
```

## Constants, Types and Variables

```pascal
CONST

  commandMark =   $11;
  checkMark   =   $12;
  diamondMark =   $13;
  appleMark   =   $14;

  systemFont = 0;
  applFont   = 1;
  newYork = 2;
  geneva  = 3;
  monaco = 4;
  venice = 5;
  london = 6;
  athens = 7;
  sanFran = 8;
  toronto = 9;
  cairo = 11;
  losAngeles = 12;
  times = 20;
  helvetica = 21;
  courier = 22;
  symbol = 23;
  taliesin = 24;

  propFont = $9000;
  fixedFont = $B000;
  fontWid = $ACB0;

  wDraw         = 0;
  wHit          = 1;
  wCalcRgns     = 2;
  wNew          = 3;
  wDispose      = 4;
  wGrow         = 5;
  wDrawGIcon    = 6;

  dialogKind  = 2;
  userKind    = 8;

  deskPatID = 16;

  documentProc = 0;
  dBoxProc     = 1;
  plainDBox    = 2;
  altDBoxProc  = 3;
  noGrowDocProc = 4;
  rDocProc     = 16;

  inDesk       = 0;
  inMenuBar    = 1;
  inSysWindow  = 2;
  inContent    = 3;
  inDrag       = 4;
  inGrow       = 5;
  inGoAway     = 6;

  wNoHit       = 0;
  wInContent   = 1;
  wInDrag      = 2;
  wInGrow      = 3;
  wInGoAway    = 4;

  noConstraint = 0;
  hAxisOnly    = 1;
  vAxisOnly    = 2;

  teJustLeft    = 0;
  teJustRight   = -1;
  teJustCenter  = 1;

  resSysHeap=     64;
  resPurgeable=   32;
  resLocked=      16;
  resProtected=   8;
  resPreload=     4;
  resChanged=     2;

  mapReadOnly=    128;
  mapCompact=     64;
  mapChanged=     32;

  resNotFound=    -192;
  resFNotFound=   -193;
  addResFailed=   -194;
  rmvResFailed=   -196;

iBeamCursor = 1;
crossCursor = 2;
plusCursor  = 3;
watchCursor = 4;

stopIcon = 0;
noteIcon = 1;
cautionIcon = 2;

sysPatListID = 0;

  drawCntl  = 0;
  testCntl  = 1;
  calcCRgns = 2;
  initCntl  = 3;
  dispCntl  = 4;
  posCntl   = 5;
  thumbCntl = 6;
  dragCntl  = 7;
  autoTrack = 8;

  inButton     = 10;
  inCheckbox   = 11;
  inUpButton   = 20;
  inDownButton = 21;
  inPageUp     = 22;
  inPageDown   = 23;
  inThumb      = 129;

  pushButProc   = 0;
  checkBoxProc  = 1;
  radioButProc  = 2;
  scrollBarProc = 16;

  useWFont      = 8;

  userItem=     0;
  ctrlItem=     4;
    btnCtrl=    0;
    chkCtrl=    1;
    radCtrl=    2;
    resCtrl=    3;

  statText=     8;
  editText=     16;
  iconItem=     32;
  picItem=      64;
  itemDisable=   128;

  OK=           1;
  Cancel=       2;

  noMark      =    0;
  TextMenuProc =  0;

  mDrawMsg    = 0;
  mChooseMsg  = 1;
  mSizeMsg    = 2;

  noScrapErr = -100;
  noTypeErr = -102;

  dskInit = 2;
  stdFile = 3;
  flPoint = 4;
  trFunc = 5;
  intUtil = 6;
  bdConv = 7;

TYPE

  Int64Bit =
      RECORD
          hiLong: LongInt;
          loLong: LongInt;
      END;

  CursPtr = ^Cursor;
  CursHandle = ^CursPtr;

  PatPtr = ^Pattern;
  PatHandle = ^PatPtr;

  FMInput = PACKED RECORD
              family:   INTEGER;
              size:     INTEGER;
              face:     Style;
              needBits: BOOLEAN;
              device:   INTEGER;
              numer:    Point;
              denom:    Point;
            END;

  FMOutPtr = ^FMOutPut;

  FMOutPut = PACKED RECORD
               errNum:     INTEGER;
               fontHandle: Handle;
               bold:       Byte;
               italic:     Byte;
               ulOffset:   Byte;
               ulShadow:   Byte;
               ulThick:    Byte;
               shadow:     Byte;
               extra:      SignedByte;
               ascent:     Byte;
               descent:    Byte;
               widMax:     Byte;
               leading:    SignedByte;
               unused:     Byte;
               numer:      Point;
               denom:      Point;
             END;

  FontRec = RECORD
              fontType:    INTEGER;
              firstChar:   INTEGER;
              lastChar:    INTEGER;
              widMax:      INTEGER;
              kernMax:     INTEGER;
              nDescent:    INTEGER;
              fRectWidth:  INTEGER;
              fRectHeight: INTEGER;
              owTLoc:      INTEGER;
              ascent:      INTEGER;
              descent:     INTEGER;
              leading:     INTEGER;
              rowWords:    INTEGER;

            END;

   KeyMap = PACKED ARRAY[0..127] OF BOOLEAN;

  WindowPtr    = GrafPtr;
  WindowPeek   = ^WindowRecord;
  ControlHandle = ^ControlPtr;

  WindowRecord = RECORD
                   port:          GrafPort;
                   windowKind:    INTEGER;
                   visible:       BOOLEAN;
                   hilited:       BOOLEAN;
                   goAwayFlag:    BOOLEAN;
                   spareFlag:     BOOLEAN;
                   strucRgn:      RgnHandle;
                   contRgn:       RgnHandle;
                   updateRgn:     RgnHandle;
                   windowDefProc: Handle;
                   dataHandle:    Handle;
                   titleHandle:   StringHandle;
                   titleWidth:    INTEGER;
                   ControlList:   ControlHandle;
                   nextWindow:    WindowPeek;
                   windowPic:     PicHandle;
                   refCon:        LongInt;
                 END;

  TERec = RECORD
            destRect: Rect;
            viewRect: Rect;
            selRect: Rect;
            lineHeight: INTEGER;
            fontAscent: INTEGER;
            selPoint: Point;

            selStart: INTEGER;
            selEnd: INTEGER;

            active: INTEGER;

            wordBreak:  ProcPtr;
            clikLoop:  ProcPtr;

            clickTime: LONGINT;
            clickLoc: INTEGER;

            caretTime: LONGINT;
            caretState: INTEGER;

            just: INTEGER;

            TELength: INTEGER;
            hText: Handle;

            recalBack: INTEGER;
            recalLines: INTEGER;
            clikStuff: INTEGER;

            crOnly: INTEGER;

            txFont: INTEGER;
            txFace: Style;
            txMode: INTEGER;
            txSize: INTEGER;

            inPort: GrafPtr;

            highHook: ProcPtr;
            caretHook: ProcPtr;

            nLines: INTEGER;
            lineStarts: ARRAY [0..16000] OF INTEGER;
          END;
  TEPtr = ^TERec;
  TEHandle = ^TEPtr;

  CharsHandle = ^CharsPtr;
  CharsPtr = ^Chars;
  Chars = PACKED ARRAY[0..32000] OF CHAR;

  ResType=PACKED ARRAY[1..4] OF CHAR;

  ControlPtr    = ^ControlRecord;

  ControlRecord =
     PACKED RECORD
       nextControl:        ControlHandle;
       contrlOwner:        WindowPtr;
       contrlRect:         Rect;
       contrlVis:          Byte;
       contrlHilite:       Byte;
       contrlValue:        INTEGER;
       contrlMin:          INTEGER;
       contrlMax:          INTEGER;
       contrlDefProc:      Handle;
       contrlData:         Handle;
       contrlAction:       ProcPtr;
       contrlrfCon:        LONGINT;
       contrlTitle:        Str255;
     END;

  DialogPtr=    WindowPtr;
  DialogPeek=   ^DialogRecord;
  DialogRecord= Record
                  window:      WindowRecord;
                  Items:       Handle;
                  textH:       TEHandle;
                  EditField:   Integer;
                  EditOpen:    INTEGER;
                  ADefItem:    INTEGER;
                End;

  DialogTHndl=  ^DialogTPtr;
  DialogTPtr=   ^DialogTemplate;
  DialogTemplate=RECORD
                   boundsRect:  Rect;
                   procID:      INTEGER;
                   visible:     BOOLEAN;
                   filler1:     BOOLEAN;
                   goAwayFlag:  BOOLEAN;
                   filler2:     BOOLEAN;
                   refCon:      LongInt;
                   ItemsID:     INTEGER;
                   title:       Str255;
                 END;

  StageList=    PACKED RECORD
                  boldItm4:  0..1;
                  boxDrwn4:  BOOLEAN;
                  sound4:    0..3;
                  boldItm3:  0..1;
                  boxDrwn3:  BOOLEAN;
                  sound3:    0..3;
                  boldItm2:  0..1;
                  boxDrwn2:  BOOLEAN;
                  sound2:    0..3;
                  boldItm1:  0..1;
                  boxDrwn1:  BOOLEAN;
                  sound1:    0..3;
                END;

  AlertTHndl=  ^AlertTPtr;
  AlertTPtr=   ^AlertTemplate;
  AlertTemplate=RECORD
                  boundsRect:  Rect;
                  itemsID:     INTEGER;
                  stages:      StageList;
                END;

  MenuPtr = ^MenuInfo;
  MenuHandle = ^MenuPtr;
  MenuInfo = RECORD
               menuId:       INTEGER;
               menuWidth:    INTEGER;
               menuHeight:   INTEGER;
               menuProc:     Handle;
               enableFlags:  LongInt;
               menuData:     Str255;
             END;

  ScrapStuff = RECORD
      scrapSize: LONGINT;
      scrapHandle: Handle;
      scrapCount: INTEGER;
      scrapState: INTEGER;
      scrapName: StringPtr;
  END;
  pScrapStuff = ^ScrapStuff;
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `BitAnd` | `FUNCTION BitAnd(long1, long2: LongInt) : LongInt;` | trap `$A858` | Returns the bitwise AND of long integers `long1` and `long2`. |
| `BitOr` | `FUNCTION BitOr(long1, long2: LongInt) : LongInt;` | trap `$A85B` | Returns the bitwise OR of `long1` and `long2`. |
| `BitXor` | `FUNCTION BitXor(long1, long2: LongInt) : LongInt;` | trap `$A859` | Returns the bitwise exclusive OR of `long1` and `long2`. |
| `BitNot` | `FUNCTION BitNot(long: LongInt) : LongInt;` | trap `$A85A` | Returns the bitwise complement of `long`. |
| `BitShift` | `FUNCTION BitShift(long: LongInt; count: INTEGER) : LongInt;` | trap `$A85C` | Returns `long` shifted left by `count` bits (right if `count` is negative). |
| `BitTst` | `FUNCTION BitTst(bytePtr: Ptr; bitNum: LongInt) : BOOLEAN;` | trap `$A85D` | Returns TRUE if bit `bitNum` (counted from the high bit of the byte at `bytePtr`) is set. |
| `BitSet` | `PROCEDURE BitSet(bytePtr: Ptr; bitNum: LongInt);` | trap `$A85E` | Sets bit `bitNum` from the byte at `bytePtr`. |
| `BitClr` | `PROCEDURE BitClr(bytePtr: Ptr; bitNum: LongInt);` | trap `$A85F` | Clears bit `bitNum` from the byte at `bytePtr`. |
| `LongMul` | `PROCEDURE LongMul(a, b: LongInt; VAR dst: Int64Bit);` | trap `$A867` | Multiplies long integers `a` and `b` into the 64-bit result `dst`. |
| `FixMul` | `FUNCTION FixMul(a, b: Fixed) : Fixed;` | trap `$A868` | Returns the fixed-point product of `a` and `b`. |
| `FixRatio` | `FUNCTION FixRatio(numer, denom: INTEGER) : Fixed;` | trap `$A869` | Returns the fixed-point quotient `numer` / `denom` of two integers. |
| `HiWord` | `FUNCTION HiWord(x: LongInt) : INTEGER;` | trap `$A86A` | Returns the high-order word of `x`. |
| `LoWord` | `FUNCTION LoWord(x: LongInt) : INTEGER;` | trap `$A86B` | Returns the low-order word of `x`. |
| `FixRound` | `FUNCTION FixRound(x: Fixed) : INTEGER;` | trap `$A86C` | Rounds fixed-point number `x` to the nearest integer. |
| `PackBits` | `PROCEDURE PackBits(VAR srcPtr, dstPtr: Ptr; srcBytes: INTEGER);` | trap `$A8CF` | Compresses `srcBytes` bytes from `srcPtr` into `dstPtr` (run-length encoding, as for MacPaint), advancing both pointers. |
| `UnPackBits` | `PROCEDURE UnPackBits(VAR srcPtr, dstPtr: Ptr; dstBytes: INTEGER);` | trap `$A8D0` | Expands PackBits data from `srcPtr` into `dstBytes` bytes at `dstPtr`, advancing both pointers. |
| `SlopeFromAngle` | `FUNCTION SlopeFromAngle(angle: INTEGER) : Fixed;` | trap `$A8BC` | Returns the slope (dh/dv, fixed point) of a line at `angle` degrees. |
| `AngleFromSlope` | `FUNCTION AngleFromSlope(slope: Fixed) : INTEGER;` | trap `$A8C4` | Returns the angle in degrees of a line with slope `slope`. |
| `DeltaPoint` | `FUNCTION DeltaPoint(ptA, ptB: Point) : LongInt;` | trap `$A94F` | Returns `ptA` minus `ptB` as a long (vertical difference in the high word). |
| `NewString` | `FUNCTION NewString(theString: Str255) : StringHandle;` | trap `$A906` | Allocates a handle containing a copy of string `theString`. |
| `SetString` | `PROCEDURE SetString(theString: StringHandle; strNew: Str255);` | trap `$A907` | Changes the string referenced by `theString` to `strNew`. |
| `GetString` | `FUNCTION GetString(stringID: INTEGER) : StringHandle;` | trap `$A9BA` | Returns a handle to the string resource (`STR `) with ID `stringID`. |
| `GetIndString` | `PROCEDURE GetIndString(VAR theString: str255; strListID: INTEGER; index: INTEGER);` | `ToolTraps.obj` | Returns in `theString` string number `index` of the string list (`STR#`) `strListID`. |
| `Munger` | `FUNCTION Munger(h: Handle; offset: LongInt; ptr1: Ptr; len1: LongInt; ptr2: Ptr; len2: LongInt) : LongInt;` | trap `$A9E0` | Searches handle `h` from `offset` for `len1` bytes at `ptr1` and replaces them with `len2` bytes at `ptr2` (or only searches/inserts/deletes); returns the offset found. |
| `GetIcon` | `FUNCTION GetIcon(iconID: INTEGER) : Handle;` | trap `$A9BB` | Returns a handle to the icon resource (`ICON`) with ID `iconID`. |
| `PlotIcon` | `PROCEDURE PlotIcon(theRect: Rect; theIcon: Handle);` | trap `$A94B` | Draws icon `theIcon` in rectangle `theRect` of the current port. |
| `GetCursor` | `FUNCTION GetCursor(cursorID: INTEGER) : CursHandle;` | trap `$A9B9` | Returns a handle to the cursor resource (`CURS`) with ID `cursorID`. |
| `GetPattern` | `FUNCTION GetPattern(patID: INTEGER) : PatHandle;` | trap `$A9B8` | Returns a handle to the pattern resource (`PAT `) with ID `patID`. |
| `GetPicture` | `FUNCTION GetPicture(picID: INTEGER) : PicHandle;` | trap `$A9BC` | Returns a handle to the picture resource (`PICT`) with ID `picID`. |
| `GetIndPattern` | `PROCEDURE GetIndPattern(VAR thePat: Pattern; patListID: INTEGER; index: INTEGER);` | `ToolTraps.obj` | Returns in `thePat` pattern number `index` of the pattern list (`PAT#`) `patListID`. |
| `ShieldCursor` | `PROCEDURE ShieldCursor(shieldRect: Rect; offsetPt: Point);` | trap `$A855` | Hides the cursor if it is in rectangle `shieldRect` (in the coordinates given by `offsetPt`). |
| `ScreenRes` | `PROCEDURE ScreenRes(VAR scrnHRes, scrnVRes: INTEGER);` | `ToolTraps.obj` | Returns the screen resolution in dots per inch (horizontal and vertical). |
| `InitFonts` | `PROCEDURE InitFonts;` | trap `$A8FE` | Initializes the Font Manager (loads the system font). Call after InitGraf. |
| `GetFontName` | `PROCEDURE GetFontName(familyID: INTEGER; VAR theName: Str255);` | trap `$A8FF` | Returns in `theName` the name of font number `familyID`. |
| `GetFNum` | `PROCEDURE GetFNum(theName: Str255; VAR familyID: INTEGER);` | trap `$A900` | Returns in `familyID` the number of the font named `theName`. |
| `SetFontLock` | `PROCEDURE SetFontLock(lockFlag: BOOLEAN);` | trap `$A903` | Makes the current font's resources unpurgeable (`lockFlag` TRUE) or purgeable. |
| `FMSwapFont` | `FUNCTION FMSwapFont(inRec: FMInput) : FMOutPtr;` | trap `$A901` | The low-level Font Manager call that returns the font that best matches the request `inRec`. |
| `RealFont` | `FUNCTION RealFont(famID: INTEGER; size: INTEGER) : BOOLEAN;` | trap `$A902` | Returns TRUE if font `famID` exists in size `size` (not scaled). |
| `EventAvail` | `FUNCTION EventAvail(mask: INTEGER; VAR theEvent: EventRecord) : BOOLEAN;` | trap `$A971` | Returns TRUE and the next event of a type in `mask` in `theEvent`, leaving it in the queue. |
| `GetNextEvent` | `FUNCTION GetNextEvent(mask: INTEGER; VAR theEvent: EventRecord) : BOOLEAN;` | trap `$A970` | Returns TRUE and removes the next event of a type in `mask`; also runs desk accessories and window update/activate events. |
| `StillDown` | `FUNCTION StillDown: BOOLEAN;` | trap `$A973` | Returns TRUE if the mouse button is still down from the last mouse-down event. |
| `WaitMouseUp` | `FUNCTION WaitMouseUp: BOOLEAN;` | trap `$A977` | Like StillDown, but also removes the mouse-up event from the queue. |
| `GetMouse` | `PROCEDURE GetMouse(VAR pt: Point);` | trap `$A972` | Returns the mouse location in `pt`, in the current port's local coordinates. |
| `TickCount` | `FUNCTION TickCount: LongInt;` | trap `$A975` | Returns the number of ticks (1/60 s) since the system started. |
| `Button` | `FUNCTION Button: BOOLEAN;` | trap `$A974` | Returns TRUE if the mouse button is down. |
| `GetKeys` | `PROCEDURE GetKeys(VAR k: keyMap);` | trap `$A976` | Returns in `k` the state of every key of the keyboard and keypad. |
| `GetDblTime` | `FUNCTION GetDblTime: LongInt;` | inline `$2EB8` `$02F0` | Returns the double-click interval in ticks (set by the user). |
| `GetCaretTime` | `FUNCTION GetCaretTime: LongInt;` | inline `$2EB8` `$02F4` | Returns the caret blink interval in ticks. |
| `ClipAbove` | `PROCEDURE ClipAbove(window: WindowPeek);` | trap `$A90B` | Sets the Window Manager port's clip region to the desktop minus the windows in front of `window`. |
| `PaintOne` | `PROCEDURE PaintOne(window: WindowPeek; clobbered: RgnHandle);` | trap `$A90C` | Paints the frame and background of `window` within `clobbered`, generating an update event. |
| `PaintBehind` | `PROCEDURE PaintBehind(startWindow: WindowPeek; clobbered: RgnHandle);` | trap `$A90D` | Paints the windows from `startWindow` back, within `clobbered`. |
| `SaveOld` | `PROCEDURE SaveOld(window: WindowPeek);` | trap `$A90E` | Saves the window's structure and content regions (before a change of the window); use with DrawNew. |
| `DrawNew` | `PROCEDURE DrawNew(window: WindowPeek; fUpdate: BOOLEAN);` | trap `$A90F` | Redraws the parts of `window` changed since SaveOld; `fUpdate` generates update events. |
| `CalcVis` | `PROCEDURE CalcVis(window: WindowPeek);` | trap `$A909` | Calculates the visible region of `window`. |
| `CalcVisBehind` | `PROCEDURE CalcVisBehind(startWindow: WindowPeek; clobbered: RgnHandle);` | trap `$A90A` | Calculates the visible regions of the windows from `startWindow` back that intersect `clobbered`. |
| `ShowHide` | `PROCEDURE ShowHide(window: WindowPtr; showFlag: BOOLEAN);` | trap `$A908` | Shows or hides `window` without changing the front-to-back order or highlighting. |
| `CheckUpdate` | `FUNCTION CheckUpdate(VAR theEvent: EventRecord) : BOOLEAN;` | trap `$A911` | Returns TRUE and an update event in `theEvent` if a window needs updating. |
| `GetWMgrPort` | `PROCEDURE GetWMgrPort(VAR wPort: GrafPtr);` | trap `$A910` | Returns the Window Manager's grafPort (the whole screen). |
| `InitWindows` | `PROCEDURE InitWindows;` | trap `$A912` | Initializes the Window Manager and draws the desktop and menu bar. Call after InitGraf and InitFonts. |
| `NewWindow` | `FUNCTION NewWindow(wStorage: Ptr; boundsRect: Rect; title: Str255; visible: BOOLEAN; theProc: INTEGER; behind: WindowPtr; goAwayFlag: BOOLEAN; refCon: LongInt) : WindowPtr;` | trap `$A913` | Creates a window with the given bounds, title, visibility, definition procedure, plane (`behind`), close box and reference value; uses `wStorage` if not NIL. |
| `DisposeWindow` | `PROCEDURE DisposeWindow(theWindow: WindowPtr);` | trap `$A914` | Closes `theWindow` and releases its memory. |
| `CloseWindow` | `PROCEDURE CloseWindow(theWindow: WindowPtr);` | trap `$A92D` | Closes `theWindow` but not the window record (allocated by the application). |
| `MoveWindow` | `PROCEDURE MoveWindow(theWindow: WindowPtr; h, v: INTEGER; BringToFront: BOOLEAN);` | trap `$A91B` | Moves `theWindow` so that its top left corner is at (`h`, `v`) in global coordinates; brings it to the front if `BringToFront`. |
| `SizeWindow` | `PROCEDURE SizeWindow(theWindow: WindowPtr; width, height: INTEGER; fUpdate: BOOLEAN);` | trap `$A91D` | Changes the size of `theWindow` to `width` by `height`; `fUpdate` adds the new area to the update region. |
| `GrowWindow` | `FUNCTION GrowWindow(theWindow: windowPtr; startPt: Point; bBox: Rect) : LongInt;` | trap `$A92B` | Tracks the mouse while the user drags the size box; returns the new size (height in the high word), or 0. |
| `DragWindow` | `PROCEDURE DragWindow(theWindow: WindowPtr; startPt: Point; boundsRect: Rect);` | trap `$A925` | Tracks the mouse while the user drags `theWindow` within `boundsRect`, and moves it. |
| `ShowWindow` | `PROCEDURE ShowWindow(theWindow: WindowPtr);` | trap `$A915` | Makes `theWindow` visible. |
| `HideWindow` | `PROCEDURE HideWindow(theWindow: WindowPtr);` | trap `$A916` | Makes `theWindow` invisible. |
| `SetWTitle` | `PROCEDURE SetWTitle(theWindow: WindowPtr; title: Str255);` | trap `$A91A` | Changes the title of `theWindow` to `title`. |
| `GetWTitle` | `PROCEDURE GetWTitle(theWindow: WindowPtr; VAR title: Str255);` | trap `$A919` | Returns the title of `theWindow`. |
| `HiliteWindow` | `PROCEDURE HiliteWindow(theWindow: WindowPtr; fHiLite: BOOLEAN);` | trap `$A91C` | Highlights (`fHiLite` TRUE) or unhighlights `theWindow`. |
| `BeginUpdate` | `PROCEDURE BeginUpdate(theWindow: WindowPtr);` | trap `$A922` | Restricts drawing to the update region of `theWindow` (call when handling an update event). |
| `EndUpdate` | `PROCEDURE EndUpdate(theWindow: WindowPtr);` | trap `$A923` | Ends drawing started with BeginUpdate and clears the update region. |
| `SetWRefCon` | `PROCEDURE SetWRefCon(theWindow: WindowPtr; data: LongInt);` | trap `$A918` | Sets the reference value of `theWindow`. |
| `GetWRefCon` | `FUNCTION GetWRefCon(theWindow: WindowPtr) : LongInt;` | trap `$A917` | Returns the reference value of `theWindow`. |
| `SetWindowPic` | `PROCEDURE SetWindowPic(theWindow: WindowPtr; thePic: PicHandle);` | trap `$A92E` | Makes `theWindow` draw picture `thePic` instead of generating update events. |
| `GetWindowPic` | `FUNCTION GetWindowPic(theWindow: WindowPtr) : PicHandle;` | trap `$A92F` | Returns the picture of `theWindow`, or NIL. |
| `BringToFront` | `PROCEDURE BringToFront(theWindow: WindowPtr);` | trap `$A920` | Brings `theWindow` to the front without highlighting it. |
| `SendBehind` | `PROCEDURE SendBehind(theWindow, behindWindow: WindowPtr);` | trap `$A921` | Sends `theWindow` behind `behindWindow` (to the back if NIL). |
| `FrontWindow` | `FUNCTION FrontWindow: WindowPtr;` | trap `$A924` | Returns the frontmost visible window, or NIL. |
| `SelectWindow` | `PROCEDURE SelectWindow(theWindow: WindowPtr);` | trap `$A91F` | Brings `theWindow` to the front, highlights it and unhighlights the previous active window. |
| `TrackGoAway` | `FUNCTION TrackGoAway(theWindow: WindowPtr; thePt: Point) : BOOLEAN;` | trap `$A91E` | Tracks the mouse in the close box of `theWindow`; returns TRUE if it is released inside. |
| `DrawGrowIcon` | `PROCEDURE DrawGrowIcon(theWindow: WindowPtr);` | trap `$A904` | Draws the size box of `theWindow`. |
| `ValidRect` | `PROCEDURE ValidRect(goodRect: Rect);` | trap `$A92A` | Removes rectangle `goodRect` from the update region of the current window. |
| `ValidRgn` | `PROCEDURE ValidRgn(goodRgn: RgnHandle);` | trap `$A929` | Removes region `goodRgn` from the update region of the current window. |
| `InvalRect` | `PROCEDURE InvalRect(badRect: Rect);` | trap `$A928` | Adds rectangle `badRect` to the update region of the current window. |
| `InvalRgn` | `PROCEDURE InvalRgn(badRgn: RgnHandle);` | trap `$A927` | Adds region `badRgn` to the update region of the current window. |
| `FindWindow` | `FUNCTION FindWindow(thePoint: Point; VAR theWindow: WindowPtr) : INTEGER;` | trap `$A92C` | Returns where point `thePoint` (global) is: in the menu bar, a system window, a window's content, drag region, size box or close box, or the desktop; and the window. |
| `GetNewWindow` | `FUNCTION GetNewWindow(windowID: INTEGER; wStorage: Ptr; behind: WindowPtr) : WindowPtr;` | trap `$A9BD` | Creates a window from the window template (`WIND`) with ID `windowID`. |
| `PinRect` | `FUNCTION PinRect(theRect: Rect; thePt: Point) : LongInt;` | trap `$A94E` | Returns point `thePt` constrained to rectangle `theRect`. |
| `DragGrayRgn` | `FUNCTION DragGrayRgn(theRgn: RgnHandle; startPt: Point; boundsRect, slopRect: Rect; axis: INTEGER; actionProc: ProcPtr) : LongInt;` | trap `$A905` | Tracks a gray outline of region `theRgn` while the user drags it within `boundsRect`; returns the distance moved. |
| `TEActivate` | `PROCEDURE TEActivate(h: TEHandle);` | trap `$A9D8` | Activates edit record `h`: highlights its selection or shows its caret. |
| `TECalText` | `PROCEDURE TECalText(h: TEHandle);` | trap `$A9D0` | Recalculates the line starts of edit record `h` (after changing its text or rectangle). |
| `TEClick` | `PROCEDURE TEClick(pt: Point; extend: BOOLEAN; h: TEHandle);` | trap `$A9D4` | Handles a mouse-down at `pt` in edit record `h` (`extend` for Shift-click). |
| `TECopy` | `PROCEDURE TECopy(h: TEHandle);` | trap `$A9D5` | Copies the selection of `h` to the TextEdit scrap. |
| `TECut` | `PROCEDURE TECut(h: TEHandle);` | trap `$A9D6` | Removes the selection of `h` and copies it to the TextEdit scrap. |
| `TEDeActivate` | `PROCEDURE TEDeActivate(h: TEHandle);` | trap `$A9D9` | Deactivates edit record `h`. |
| `TEDelete` | `PROCEDURE TEDelete(h: TEHandle);` | trap `$A9D7` | Removes the selection of `h` (without copying it to the scrap). |
| `TEDispose` | `PROCEDURE TEDispose(h: TEHandle);` | trap `$A9CD` | Releases edit record `h` and its text. |
| `TEIdle` | `PROCEDURE TEIdle(h: TEHandle);` | trap `$A9DA` | Blinks the caret of `h` (call often). |
| `TEInit` | `PROCEDURE TEInit;` | trap `$A9CC` | Initializes TextEdit (allocates the TextEdit scrap). Call after InitWindows. |
| `TEKey` | `PROCEDURE TEKey(key: CHAR; h: TEHandle);` | trap `$A9DC` | Replaces the selection of `h` with character `key` (or handles Backspace). |
| `TENew` | `FUNCTION TENew(dest, view: Rect) : TEHandle;` | trap `$A9D2` | Creates an edit record with destination rectangle `dest` and view rectangle `view` in the current port. |
| `TEPaste` | `PROCEDURE TEPaste(h: TEHandle);` | trap `$A9DB` | Replaces the selection of `h` with the TextEdit scrap. |
| `TEScroll` | `PROCEDURE TEScroll(dh, dv: INTEGER; h: TEHandle);` | trap `$A9DD` | Scrolls the text of `h` by (`dh`, `dv`) pixels. |
| `TESetSelect` | `PROCEDURE TESetSelect(selStart, selEnd: LONGINT; h: TEHandle);` | trap `$A9D1` | Sets the selection of `h` to the characters from `selStart` to `selEnd`. |
| `TESetText` | `PROCEDURE TESetText(inText: Ptr; textLength: LONGINT; h: TEHandle);` | trap `$A9CF` | Copies `textLength` bytes at `inText` into edit record `h`. |
| `TEInsert` | `PROCEDURE TEInsert(inText: Ptr; textLength: LONGINT; h: TEHandle);` | trap `$A9DE` | Inserts `textLength` bytes at `inText` before the selection of `h`. |
| `TEUpdate` | `PROCEDURE TEUpdate(rUpdate: Rect; h: TEHandle);` | trap `$A9D3` | Draws the text of `h` within `rUpdate` (call when handling an update event). |
| `TESetJust` | `PROCEDURE TESetJust(just: INTEGER; h: TEHandle);` | trap `$A9DF` | Sets the justification of `h` (`teJustLeft`, `teJustCenter`, `teJustRight`). |
| `TEGetText` | `FUNCTION TEGetText(h: TEHandle) : CharsHandle;` | trap `$A9CB` | Returns the handle to the text of `h`. |
| `TEScrapHandle` | `FUNCTION TEScrapHandle: Handle;` | inline `$2EB8` `$0AB4` | Returns the handle to the TextEdit scrap. |
| `TEGetScrapLen` | `FUNCTION TEGetScrapLen: LongInt;` | `ToolTraps.obj` | Returns the length of the TextEdit scrap. |
| `TESetScrapLen` | `PROCEDURE TESetScrapLen(length: LongInt);` | `ToolTraps.obj` | Sets the length of the TextEdit scrap. |
| `TEFromScrap` | `FUNCTION TEFromScrap: OsErr;` | `ToolTraps.obj` | Copies the desk scrap to the TextEdit scrap; returns an error code. |
| `TEToScrap` | `FUNCTION TEToScrap: OsErr;` | `ToolTraps.obj` | Copies the TextEdit scrap to the desk scrap; returns an error code. |
| `SetWordBreak` | `PROCEDURE SetWordBreak(wBrkProc: ProcPtr; hTE: TEHandle);` | `ToolTraps.obj` | Installs `wBrkProc` as the word-break routine of `hTE`. |
| `SetClikLoop` | `PROCEDURE SetClikLoop(clikProc: ProcPtr; hTE: TEHandle);` | `ToolTraps.obj` | Installs `clikProc` as the click-loop routine of `hTE` (called while the mouse is down, e.g. for scrolling). |
| `TextBox` | `PROCEDURE TextBox(inText: Ptr; textLength: LONGINT; r: Rect; style: INTEGER);` | trap `$A9CE` | Draws `textLength` bytes of `inText` in rectangle `r`, word-wrapped and justified as `style` (`teJustLeft`, `teJustCenter`, `teJustRight`). |
| `InitResources` | `FUNCTION InitResources: INTEGER;` | trap `$A995` | Initializes the Resource Manager (opens the system resource file); returns its reference number. |
| `RsrcZoneInit` | `PROCEDURE RsrcZoneInit;` | trap `$A996` | Closes all resource files but the system's (when the application heap is reinitialized). |
| `CreateResFile` | `PROCEDURE CreateResFile(fileName: Str255);` | trap `$A9B1` | Creates an empty resource fork for file `fileName`. |
| `OpenResFile` | `FUNCTION OpenResFile(fileName: Str255) : INTEGER;` | trap `$A997` | Opens the resource fork of `fileName`, making it the current resource file; returns its reference number (-1 on error). |
| `UseResFile` | `PROCEDURE UseResFile(refNum: INTEGER);` | trap `$A998` | Makes resource file `refNum` the current one (searched first). |
| `GetResFileAttrs` | `FUNCTION GetResFileAttrs(refNum: INTEGER) : INTEGER;` | trap `$A9F6` | Returns the attributes of resource file `refNum`. |
| `SetResFileAttrs` | `PROCEDURE SetResFileAttrs(refNum: INTEGER; attrs: INTEGER);` | trap `$A9F7` | Sets the attributes of resource file `refNum`. |
| `UpdateResFile` | `PROCEDURE UpdateResFile(refNum: INTEGER);` | trap `$A999` | Writes changes to resource file `refNum` without closing it. |
| `CloseResFile` | `PROCEDURE CloseResFile(refNum: INTEGER);` | trap `$A99A` | Writes changes to and closes resource file `refNum`, releasing its resources. |
| `SetResPurge` | `PROCEDURE SetResPurge(install: Boolean);` | trap `$A993` | Makes the Memory Manager write changed resources before purging them (`install` TRUE). |
| `SetResLoad` | `PROCEDURE SetResLoad(AutoLoad: Boolean);` | trap `$A99B` | Sets whether getting a resource also reads its data (`AutoLoad`). |
| `CountResources` | `FUNCTION CountResources(theType: ResType) : INTEGER;` | trap `$A99C` | Returns the number of resources of type `theType` in all open resource files. |
| `GetIndResource` | `FUNCTION GetIndResource(theType: ResType; index: INTEGER) : Handle;` | trap `$A99D` | Returns the `index`th resource of type `theType` in all open resource files. |
| `CountTypes` | `FUNCTION CountTypes: INTEGER;` | trap `$A99E` | Returns the number of resource types in all open resource files. |
| `GetIndType` | `PROCEDURE GetIndType(VAR theType: ResType; index: INTEGER);` | trap `$A99F` | Returns in `theType` the `index`th resource type. |
| `UniqueID` | `FUNCTION UniqueID(theType: ResType) : INTEGER;` | trap `$A9C1` | Returns a resource ID not yet used for type `theType`. |
| `GetResource` | `FUNCTION GetResource(theType: ResType; ID: INTEGER) : Handle;` | trap `$A9A0` | Returns a handle to the resource of type `theType` and ID `ID` (reading it if needed); NIL if not found. |
| `GetNamedResource` | `FUNCTION GetNamedResource(theType: ResType; name: Str255) : Handle;` | trap `$A9A1` | Returns a handle to the resource of type `theType` named `name`. |
| `LoadResource` | `PROCEDURE LoadResource(theResource: Handle);` | trap `$A9A2` | Reads the data of resource `theResource` if it is not in memory (e.g. after purging). |
| `ReleaseResource` | `PROCEDURE ReleaseResource(theResource: Handle);` | trap `$A9A3` | Releases the memory of resource `theResource` (its handle becomes invalid). |
| `DetachResource` | `PROCEDURE DetachResource(theResource: Handle);` | trap `$A992` | Makes `theResource` an ordinary handle, no longer managed by the Resource Manager. |
| `ChangedResource` | `PROCEDURE ChangedResource(theResource: Handle);` | trap `$A9AA` | Marks `theResource` as changed, to be written on UpdateResFile or CloseResFile. |
| `WriteResource` | `PROCEDURE WriteResource(theResource: Handle);` | trap `$A9B0` | Writes `theResource` to its resource file if it was changed. |
| `HomeResFile` | `FUNCTION HomeResFile(theResource: Handle) : INTEGER;` | trap `$A9A4` | Returns the reference number of the resource file containing `theResource`. |
| `CurResFile` | `FUNCTION CurResFile: INTEGER;` | trap `$A994` | Returns the reference number of the current resource file. |
| `GetResAttrs` | `FUNCTION GetResAttrs(theResource: Handle) : INTEGER;` | trap `$A9A6` | Returns the attributes of `theResource` (purgeable, locked, preload, ...). |
| `SetResAttrs` | `PROCEDURE SetResAttrs(theResource: Handle; attrs: INTEGER);` | trap `$A9A7` | Sets the attributes of `theResource`. |
| `GetResInfo` | `PROCEDURE GetResInfo(theResource: Handle; VAR theID: INTEGER; VAR theType: ResType; VAR name: Str255);` | trap `$A9A8` | Returns the ID, type and name of `theResource`. |
| `SetResInfo` | `PROCEDURE SetResInfo(theResource: Handle; theID: INTEGER; name: Str255);` | trap `$A9A9` | Changes the ID and name of `theResource`. |
| `AddResource` | `PROCEDURE AddResource(theResource: Handle; theType: ResType; theID: INTEGER; name: Str255);` | trap `$A9AB` | Adds handle `theResource` to the current resource file as a resource of `theType`, ID and name. |
| `RmveResource` | `PROCEDURE RmveResource(theResource: Handle);` | trap `$A9AD` | Removes `theResource` from its resource file. |
| `SizeResource` | `FUNCTION SizeResource(theResource: Handle) : LongInt;` | trap `$A9A5` | Returns the size in bytes of `theResource` on disk. |
| `ResError` | `FUNCTION ResError: INTEGER;` | trap `$A9AF` | Returns the result code of the last Resource Manager call. |
| `NewControl` | `FUNCTION NewControl(curWindow: windowPtr; boundsRect: Rect; title: Str255; visible: BOOLEAN; value: INTEGER; min: INTEGER; max: INTEGER; contrlProc: INTEGER; refCon: LongInt) : ControlHandle;` | trap `$A954` | Creates a control in `curWindow` with bounds, title, visibility, value, minimum, maximum, definition procedure and reference value. |
| `DisposeControl` | `PROCEDURE DisposeControl(theControl: ControlHandle);` | trap `$A955` | Removes `theControl` from its window and releases it. |
| `KillControls` | `PROCEDURE KillControls(theWindow: WindowPtr);` | trap `$A956` | Disposes of all the controls of `theWindow`. |
| `MoveControl` | `PROCEDURE MoveControl(theControl: ControlHandle; h, v: INTEGER);` | trap `$A959` | Moves `theControl` to (`h`, `v`) in its window. |
| `SizeControl` | `PROCEDURE SizeControl(theControl: ControlHandle; w, h: INTEGER);` | trap `$A95C` | Changes the size of `theControl` to `w` by `h`. |
| `DragControl` | `PROCEDURE DragControl(theControl: ControlHandle; startPt: Point; bounds: Rect; slopRect: Rect; axis: INTEGER);` | trap `$A967` | Tracks a gray outline of `theControl` while the user drags it, and moves it. |
| `ShowControl` | `PROCEDURE ShowControl(theControl: ControlHandle);` | trap `$A957` | Makes `theControl` visible. |
| `HideControl` | `PROCEDURE HideControl(theControl: ControlHandle);` | trap `$A958` | Makes `theControl` invisible. |
| `SetCTitle` | `PROCEDURE SetCTitle(theControl: ControlHandle; title: Str255);` | trap `$A95F` | Changes the title of `theControl`. |
| `GetCTitle` | `PROCEDURE GetCTitle(theControl: ControlHandle; VAR title: Str255);` | trap `$A95E` | Returns the title of `theControl`. |
| `HiliteControl` | `PROCEDURE HiliteControl(theControl: ControlHandle; hiliteState: INTEGER);` | trap `$A95D` | Highlights part `hiliteState` of `theControl` (0 none, 255 inactive). |
| `SetCRefCon` | `PROCEDURE SetCRefCon(theControl: ControlHandle; data: LongInt);` | trap `$A95B` | Sets the reference value of `theControl`. |
| `GetCRefCon` | `FUNCTION GetCRefCon(theControl: ControlHandle) : LongInt;` | trap `$A95A` | Returns the reference value of `theControl`. |
| `SetCtlValue` | `PROCEDURE SetCtlValue(theControl: ControlHandle; theValue: INTEGER);` | trap `$A963` | Sets the value of `theControl` (redrawing it). |
| `GetCtlValue` | `FUNCTION GetCtlValue(theControl: ControlHandle) : INTEGER;` | trap `$A960` | Returns the value of `theControl`. |
| `GetCtlMin` | `FUNCTION GetCtlMin(theControl: ControlHandle) : INTEGER;` | trap `$A961` | Returns the minimum value of `theControl`. |
| `GetCtlMax` | `FUNCTION GetCtlMax(theControl: ControlHandle) : INTEGER;` | trap `$A962` | Returns the maximum value of `theControl`. |
| `SetCtlMin` | `PROCEDURE SetCtlMin(theControl: ControlHandle; theValue: INTEGER);` | trap `$A964` | Sets the minimum value of `theControl`. |
| `SetCtlMax` | `PROCEDURE SetCtlMax(theControl: ControlHandle; theValue: INTEGER);` | trap `$A965` | Sets the maximum value of `theControl`. |
| `GetCtlAction` | `FUNCTION GetCtlAction(theControl: ControlHandle) : ProcPtr;` | trap `$A96A` | Returns the default action procedure of `theControl`. |
| `SetCtlAction` | `PROCEDURE SetCtlAction(theControl: ControlHandle; newProc: ProcPtr);` | trap `$A96B` | Sets the default action procedure of `theControl`. |
| `TestControl` | `FUNCTION TestControl(theControl: ControlHandle; thePt: Point) : INTEGER;` | trap `$A966` | Returns the part code of `theControl` at point `thePt`, or 0. |
| `TrackControl` | `FUNCTION TrackControl(theControl: ControlHandle; thePt: Point; actionProc: ProcPtr) : INTEGER;` | trap `$A968` | Tracks the mouse in `theControl` from `thePt`, calling `actionProc` while it is down; returns the part released in, or 0. |
| `FindControl` | `FUNCTION FindControl(thePoint: Point; theWindow: WindowPtr; VAR theControl: ControlHandle) : INTEGER;` | trap `$A96C` | Returns the part code and in `theControl` the control of `theWindow` at point `thePoint`. |
| `DrawControls` | `PROCEDURE DrawControls(theWindow: WindowPtr);` | trap `$A969` | Draws all the controls of `theWindow`. |
| `GetNewControl` | `FUNCTION GetNewControl(controlID: INTEGER; owner: WindowPtr) : ControlHandle;` | trap `$A9BE` | Creates a control in `owner` from the control template (`CNTL`) with ID `controlID`. |
| `InitDialogs` | `PROCEDURE InitDialogs(resumeProc: ProcPtr);` | trap `$A97B` | Initializes the Dialog Manager; `resumeProc` is called after a system error. Call after TEInit. |
| `GetNewDialog` | `FUNCTION GetNewDialog(dialogID: Integer; wStorage: Ptr; behind: WindowPtr) : DialogPtr;` | trap `$A97C` | Creates a dialog from the dialog template (`DLOG`) with ID `dialogID`. |
| `NewDialog` | `FUNCTION NewDialog(wStorage: Ptr; boundsRect: Rect; title: Str255; visible: BOOLEAN; theProc: INTEGER; behind: WindowPtr; goAwayFlag: BOOLEAN; refCon: LongInt; itmLstHndl: Handle) : DialogPtr;` | trap `$A97D` | Creates a dialog with the given bounds, title, visibility, definition procedure, plane, close box, reference value and item list `itmLstHndl`. |
| `IsDialogEvent` | `FUNCTION IsDialogEvent(event: EventRecord) : BOOLEAN;` | trap `$A97F` | Returns TRUE if `event` is for a modeless dialog. |
| `DialogSelect` | `FUNCTION DialogSelect(event: EventRecord; VAR theDialog: DialogPtr; VAR itemHit: INTEGER) : BOOLEAN;` | trap `$A980` | Handles `event` in a modeless dialog; returns TRUE and the dialog and item number if an enabled item was hit. |
| `ModalDialog` | `PROCEDURE ModalDialog(filterProc: ProcPtr; VAR itemHit: INTEGER);` | trap `$A991` | Handles events in the frontmost (modal) dialog until an enabled item is hit; returns its number in `itemHit`. |
| `DrawDialog` | `PROCEDURE DrawDialog(dialog: DialogPtr);` | trap `$A981` | Draws the items of dialog `dialog`. |
| `CloseDialog` | `PROCEDURE CloseDialog(dialog: DialogPtr);` | trap `$A982` | Closes dialog `dialog` but not its record (allocated by the application). |
| `DisposDialog` | `PROCEDURE DisposDialog(dialog: DialogPtr);` | trap `$A983` | Closes dialog `dialog` and releases its memory. |
| `Alert` | `FUNCTION Alert(alertID: Integer; filterProc: ProcPtr) : Integer;` | trap `$A985` | Shows the alert (`ALRT`) with ID `alertID` and handles it until an item is hit; returns its number. |
| `StopAlert` | `FUNCTION StopAlert(alertID: Integer; filterProc: ProcPtr) : Integer;` | trap `$A986` | Like Alert, with the "stop" icon. |
| `NoteAlert` | `FUNCTION NoteAlert(alertID: Integer; filterProc: ProcPtr) : Integer;` | trap `$A987` | Like Alert, with the "note" icon. |
| `CautionAlert` | `FUNCTION CautionAlert(alertID: Integer; filterProc: ProcPtr) : Integer;` | trap `$A988` | Like Alert, with the "caution" icon. |
| `CouldAlert` | `PROCEDURE CouldAlert(alertID: Integer);` | trap `$A989` | Makes the resources of alert `alertID` unpurgeable (before ejecting the application disk). |
| `FreeAlert` | `PROCEDURE FreeAlert(alertID: Integer);` | trap `$A98A` | Makes the resources of alert `alertID` purgeable again. |
| `CouldDialog` | `PROCEDURE CouldDialog(DlgID: Integer);` | trap `$A979` | Makes the resources of dialog `DlgID` unpurgeable. |
| `FreeDialog` | `PROCEDURE FreeDialog(DlgID: Integer);` | trap `$A97A` | Makes the resources of dialog `DlgID` purgeable again. |
| `ParamText` | `PROCEDURE ParamText(cite0, cite1, cite2, cite3: Str255);` | trap `$A98B` | Sets the strings that replace ^0 to ^3 in static text items. |
| `ErrorSound` | `PROCEDURE ErrorSound(sound: ProcPtr);` | trap `$A98C` | Installs `sound` as the sound procedure of alerts (NIL: no sound). |
| `GetDItem` | `PROCEDURE GetDItem(dialog: DialogPtr; itemNo: Integer; VAR kind: Integer; VAR item: Handle; VAR box: Rect);` | trap `$A98D` | Returns the type, handle and rectangle of item `itemNo` of `dialog`. |
| `SetDItem` | `PROCEDURE SetDItem(dialog: DialogPtr; itemNo: Integer; kind: Integer; item: Handle; box: Rect);` | trap `$A98E` | Sets the type, handle and rectangle of item `itemNo` of `dialog`. |
| `SetIText` | `PROCEDURE SetIText(item: Handle; text: Str255);` | trap `$A98F` | Sets the text of a static or editable text item (`item` is its handle). |
| `GetIText` | `PROCEDURE GetIText(item: Handle; VAR text: Str255);` | trap `$A990` | Returns the text of a static or editable text item. |
| `SelIText` | `PROCEDURE SelIText(dialog: DialogPtr; itemNo: Integer; startSel, endSel: INTEGER);` | trap `$A97E` | Selects characters `startSel` to `endSel` of editable text item `itemNo`. |
| `GetAlrtStage` | `FUNCTION GetAlrtStage: INTEGER;` | inline `$3EB8` `$0A9A` | Returns the stage of the last alert (0..3). |
| `ResetAlrtStage` | `PROCEDURE ResetAlrtStage;` | inline `$4278` `$0A9A` | Resets the alert stage to 0. |
| `DlgCut` | `PROCEDURE DlgCut(dialog: DialogPtr);` | `ToolTraps.obj` | Cuts the selection of the current editable text item of `dialog`. |
| `DlgPaste` | `PROCEDURE DlgPaste(dialog: DialogPtr);` | `ToolTraps.obj` | Pastes into the current editable text item of `dialog`. |
| `DlgCopy` | `PROCEDURE DlgCopy(dialog: DialogPtr);` | `ToolTraps.obj` | Copies the selection of the current editable text item of `dialog`. |
| `DlgDelete` | `PROCEDURE DlgDelete(dialog: DialogPtr);` | `ToolTraps.obj` | Deletes the selection of the current editable text item of `dialog`. |
| `SetDAFont` | `PROCEDURE SetDAFont(fontNum: INTEGER);` | inline `$31DF` `$0AFA` | Sets the font of the dialogs' text items. |
| `SystemEvent` | `FUNCTION SystemEvent(myEvent: EventRecord) : BOOLEAN;` | trap `$A9B2` | Passes `myEvent` to a desk accessory if it is for one; returns TRUE if so (called by GetNextEvent). |
| `SystemClick` | `PROCEDURE SystemClick(theEvent: EventRecord; theWindow: windowPtr);` | trap `$A9B3` | Passes a mouse-down in a system window (desk accessory) to it. |
| `SystemTask` | `PROCEDURE SystemTask;` | trap `$A9B4` | Gives desk accessories time to run periodic actions (call in the event loop). |
| `SystemMenu` | `PROCEDURE SystemMenu(menuResult: LongInt);` | trap `$A9B5` | Passes a menu choice belonging to a desk accessory to it (called by MenuSelect and MenuKey). |
| `SystemEdit` | `FUNCTION SystemEdit(editCode: INTEGER) : BOOLEAN;` | trap `$A9C2` | Passes an Edit command (`editCode`: undo, cut, copy, paste, clear) to the active desk accessory; returns TRUE if it handled it. |
| `OpenDeskAcc` | `FUNCTION OpenDeskAcc(theAcc: Str255) : INTEGER;` | trap `$A9B6` | Opens the desk accessory named `theAcc` (from the Apple menu); returns its reference number. |
| `CloseDeskAcc` | `PROCEDURE CloseDeskAcc(refNum: INTEGER);` | trap `$A9B7` | Closes desk accessory `refNum`. |
| `InitMenus` | `PROCEDURE InitMenus;` | trap `$A930` | Initializes the Menu Manager and draws an empty menu bar. Call after InitWindows. |
| `NewMenu` | `FUNCTION NewMenu(menuID: INTEGER; menuTitle: Str255) : menuHandle;` | trap `$A931` | Creates an empty menu with ID `menuID` and title `menuTitle`. |
| `GetMenu` | `FUNCTION GetMenu(rsrcID: INTEGER) : MenuHandle;` | trap `$A9BF` | Returns the menu from the menu resource (`MENU`) with ID `rsrcID`. |
| `DisposeMenu` | `PROCEDURE DisposeMenu(menu: menuHandle);` | trap `$A932` | Releases the memory of `menu`. |
| `AppendMenu` | `PROCEDURE AppendMenu(menu: menuHandle; data: str255);` | trap `$A933` | Adds the items in `data` (with metacharacters ; ^ ! < / ( ) to the end of `menu`. |
| `InsertMenu` | `PROCEDURE InsertMenu(menu: MenuHandle; beforeId: INTEGER);` | trap `$A935` | Inserts `menu` into the menu bar before menu `beforeId` (0: at the end). |
| `DeleteMenu` | `PROCEDURE DeleteMenu(menuId: INTEGER);` | trap `$A936` | Removes menu `menuId` from the menu bar. |
| `DrawMenuBar` | `PROCEDURE DrawMenuBar;` | trap `$A937` | Redraws the menu bar. |
| `ClearMenuBar` | `PROCEDURE ClearMenuBar;` | trap `$A934` | Removes all menus from the menu bar. |
| `GetMenuBar` | `FUNCTION GetMenuBar: Handle;` | trap `$A93B` | Returns a copy of the current menu list. |
| `GetNewMBar` | `FUNCTION GetNewMBar(menuBarID: INTEGER) : Handle;` | trap `$A9C0` | Returns a menu list made from the menu bar resource (`MBAR`) `menuBarID`. |
| `SetMenuBar` | `PROCEDURE SetMenuBar(menuBar: Handle);` | trap `$A93C` | Makes `menuBar` the current menu list. |
| `MenuSelect` | `FUNCTION MenuSelect(startPt: Point) : LongInt;` | trap `$A93D` | Tracks the mouse in the menu bar from `startPt`; returns the chosen menu ID (high word) and item (low word), or 0. |
| `MenuKey` | `FUNCTION MenuKey(ch: CHAR) : LongInt;` | trap `$A93E` | Returns the menu ID and item of the command-key equivalent `ch`, or 0. |
| `HiLiteMenu` | `PROCEDURE HiLiteMenu(menuId: INTEGER);` | trap `$A938` | Highlights the title of menu `menuId` (0: unhighlights). |
| `SetItem` | `PROCEDURE SetItem(menu: menuHandle; item: INTEGER; itemString: Str255);` | trap `$A947` | Changes the text of item `item` of `menu`. |
| `GetItem` | `PROCEDURE GetItem(menu: menuHandle; item: INTEGER; VAR itemString: Str255);` | trap `$A946` | Returns the text of item `item` of `menu`. |
| `EnableItem` | `PROCEDURE EnableItem(menu: menuHandle; item: INTEGER);` | trap `$A939` | Enables item `item` of `menu` (0: the whole menu). |
| `DisableItem` | `PROCEDURE DisableItem(menu: menuHandle; item: INTEGER);` | trap `$A93A` | Disables item `item` of `menu` (0: the whole menu). |
| `CheckItem` | `PROCEDURE CheckItem(menu: menuHandle; item: INTEGER; checked: BOOLEAN);` | trap `$A945` | Places (`checked` TRUE) or removes a check mark at item `item`. |
| `SetItemIcon` | `PROCEDURE SetItemIcon(menu: menuHandle; item: INTEGER; iconNum: Byte);` | trap `$A940` | Sets the icon of item `item` (icon resource ID - 256). |
| `GetItemIcon` | `PROCEDURE GetItemIcon(menu: menuHandle; item: INTEGER; VAR iconNum: Byte);` | trap `$A93F` | Returns the icon of item `item`. |
| `SetItemStyle` | `PROCEDURE SetItemStyle(menu: menuHandle; item: INTEGER; styleVal: Style);` | trap `$A942` | Sets the character style of item `item`. |
| `GetItemStyle` | `PROCEDURE GetItemStyle(menu: menuHandle; item: INTEGER; VAR styleVal: Style);` | trap `$A941` | Returns the character style of item `item`. |
| `SetItemMark` | `PROCEDURE SetItemMark(menu: menuHandle; item: INTEGER; markChar: CHAR);` | trap `$A944` | Sets the mark character of item `item`. |
| `GetItemMark` | `PROCEDURE GetItemMark(menu: menuHandle; item: INTEGER; VAR markChar: CHAR);` | trap `$A943` | Returns the mark character of item `item`. |
| `SetMenuFlash` | `PROCEDURE SetMenuFlash(flashCount: INTEGER);` | trap `$A94A` | Sets how many times a chosen item blinks. |
| `FlashMenuBar` | `PROCEDURE FlashMenuBar(menuID: INTEGER);` | trap `$A94C` | Inverts the title of menu `menuID` (0: the whole menu bar). |
| `GetMHandle` | `FUNCTION GetMHandle(menuID: INTEGER) : menuHandle;` | trap `$A949` | Returns the handle of menu `menuID` of the menu bar. |
| `CountMItems` | `FUNCTION CountMItems(menu: menuHandle) : INTEGER;` | trap `$A950` | Returns the number of items of `menu`. |
| `AddResMenu` | `PROCEDURE AddResMenu(menu: menuHandle; theType: ResType);` | trap `$A94D` | Appends the names of all resources of type `theType` (e.g. `'DRVR'` for desk accessories, `'FONT'`) to `menu`. |
| `InsertResMenu` | `PROCEDURE InsertResMenu(menu: menuHandle; theType: ResType; afterItem: INTEGER);` | trap `$A951` | Inserts the names of all resources of type `theType` after item `afterItem`. |
| `CalcMenuSize` | `PROCEDURE CalcMenuSize(menu: menuHandle);` | trap `$A948` | Recalculates the size of `menu`. |
| `GetScrap` | `FUNCTION GetScrap(hDest: Handle; what: ResType; VAR offset: LONGINT) : LONGINT;` | trap `$A9FD` | Copies the desk scrap data of type `what` into `hDest`; returns its length and in `offset` its position (negative: error). |
| `InfoScrap` | `FUNCTION InfoScrap: pScrapStuff;` | trap `$A9F9` | Returns a pointer to the scrap information (size, handle, count, state, name). |
| `LoadScrap` | `FUNCTION LoadScrap: LONGINT;` | trap `$A9FB` | Reads the desk scrap from the Clipboard file into memory. |
| `PutScrap` | `FUNCTION PutScrap(length: LONGINT; what: ResType; source: Ptr) : LONGINT;` | trap `$A9FE` | Writes `length` bytes of data of type `what` from `source` into the desk scrap. |
| `UnloadScrap` | `FUNCTION UnloadScrap: LONGINT;` | trap `$A9FA` | Writes the desk scrap to the Clipboard file. |
| `ZeroScrap` | `FUNCTION ZeroScrap: LONGINT;` | trap `$A9FC` | Empties the desk scrap. |
| `InitAllPacks` | `PROCEDURE InitAllPacks;` | trap `$A9E6` | Initializes all the standard packages (calls InitPack for each). |
| `InitPack` | `PROCEDURE InitPack(packID: INTEGER);` | trap `$A9E5` | Initializes package `packID` (reads its code resource). |
