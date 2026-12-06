# `QUICKDRAW` (`obj/QuickDraw.obj`) — QuickDraw Graphics

[Back to Library Index](LIBRARIES.md)

The QuickDraw graphics package in ROM: grafPorts, the pen, text drawing, points and rectangles, shapes (rectangles, rounded rectangles, ovals, arcs, polygons, regions), bit transfer, pictures, cursors and patterns, and the low-level drawing routines that can be customized.

- **Interface file**: `for-macintosh/lib/obj/QuickDraw.obj` (Macintosh Pascal unit `QuickDraw`; the interface text is embedded in it)
- **Code**: 145 of its 145 routines are inline traps into the Macintosh ROM (`INLINE $Axxx`), with no code to link
- **Contents**: 145 procedures and functions; uses `MemTypes`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw;
```

Link with Apple's `Example/MinLink` list (or a larger one), which includes `obj/QuickDraw`:

```sh
python3 for-macintosh/macbuild.py -l Example/MinLink Example/MyProg
```

## Constants, Types and Variables

```pascal
CONST srcCopy      = 0;
      srcOr        = 1;
      srcXor       = 2;
      srcBic       = 3;
      notSrcCopy   = 4;
      notSrcOr     = 5;
      notSrcXor    = 6;
      notSrcBic    = 7;
      patCopy      = 8;
      patOr        = 9;
      patXor       = 10;
      patBic       = 11;
      notPatCopy   = 12;
      notPatOr     = 13;
      notPatXor    = 14;
      notPatBic    = 15;

      normalBit    = 0;
      inverseBit   = 1;
      redBit       = 4;
      greenBit     = 3;
      blueBit      = 2;
      cyanBit      = 8;
      magentaBit   = 7;
      yellowBit    = 6;
      blackBit     = 5;

      blackColor   = 33;
      whiteColor   = 30;
      redColor     = 205;
      greenColor   = 341;
      blueColor    = 409;
      cyanColor    = 273;
      magentaColor = 137;
      yellowColor  = 69;

      picLParen    = 0;
      picRParen    = 1;

TYPE QDByte    =  SignedByte;
     QDPtr     =  Ptr;
     QDHandle  =  Handle;
     Pattern   =  PACKED ARRAY[0..7] OF 0..255;
     Bits16    =  ARRAY[0..15] OF INTEGER;
     VHSelect  =  (v,h);
     GrafVerb  =  (frame,paint,erase,invert,fill);
     StyleItem =  (bold,italic,underline,outline,shadow,condense,extend);
     Style     =  SET OF StyleItem;

     FontInfo  =  RECORD
                    ascent:  INTEGER;
                    descent: INTEGER;
                    widMax:  INTEGER;
                    leading: INTEGER;
                  END;

     Point = RECORD CASE INTEGER OF

               0: (v: INTEGER;
                   h: INTEGER);

               1: (vh: ARRAY[VHSelect] OF INTEGER);

             END;

     Rect = RECORD CASE INTEGER OF

              0: (top:      INTEGER;
                  left:     INTEGER;
                  bottom:   INTEGER;
                  right:    INTEGER);

              1: (topLeft:  Point;
                  botRight: Point);
            END;

     BitMap = RECORD
                baseAddr: Ptr;
                rowBytes: INTEGER;
                bounds:   Rect;
              END;

     Cursor = RECORD
                data:    Bits16;
                mask:    Bits16;
                hotSpot: Point;
              END;

     PenState = RECORD
                  pnLoc:   Point;
                  pnSize:  Point;
                  pnMode:  INTEGER;
                  pnPat:   Pattern;
                END;

     PolyHandle = ^PolyPtr;
     PolyPtr    = ^Polygon;
     Polygon    = RECORD
                    polySize:   INTEGER;
                    polyBBox:   Rect;
                    polyPoints: ARRAY[0..0] OF Point;
                  END;

     RgnHandle = ^RgnPtr;
     RgnPtr    = ^Region;
     Region    =  RECORD
                    rgnSize:   INTEGER;
                    rgnBBox:   Rect;

                  END;

     PicHandle = ^PicPtr;
     PicPtr    = ^Picture;
     Picture   =  RECORD
                    picSize:    INTEGER;
                    picFrame:   Rect;

                  END;

     QDProcsPtr = ^QDProcs;
     QDProcs = RECORD
                 textProc:    Ptr;
                 lineProc:    Ptr;
                 rectProc:    Ptr;
                 rRectProc:   Ptr;
                 ovalProc:    Ptr;
                 arcProc:     Ptr;
                 polyProc:    Ptr;
                 rgnProc:     Ptr;
                 bitsProc:    Ptr;
                 commentProc: Ptr;
                 txMeasProc:  Ptr;
                 getPicProc:  Ptr;
                 putPicProc:  Ptr;
               END;

     GrafPtr  = ^GrafPort;
     GrafPort = RECORD
                  device:      INTEGER;
                  portBits:    BitMap;
                  portRect:    Rect;
                  visRgn:      RgnHandle;
                  clipRgn:     RgnHandle;
                  bkPat:       Pattern;
                  fillPat:     Pattern;
                  pnLoc:       Point;
                  pnSize:      Point;
                  pnMode:      INTEGER;
                  pnPat:       Pattern;
                  pnVis:       INTEGER;
                  txFont:      INTEGER;
                  txFace:      Style;
                  txMode:      INTEGER;
                  txSize:      INTEGER;
                  spExtra:     LongInt;
                  fgColor:     LongInt;
                  bkColor:     LongInt;
                  colrBit:     INTEGER;
                  patStretch:  INTEGER;
                  picSave:     Handle;
                  rgnSave:     Handle;
                  polySave:    Handle;
                  grafProcs:   QDProcsPtr;
                END;

VAR thePort:    GrafPtr;
    white:      Pattern;
    black:      Pattern;
    gray:       Pattern;
    ltGray:     Pattern;
    dkGray:     Pattern;
    arrow:      Cursor;
    screenBits: BitMap;
    randSeed:   LongInt;
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `InitGraf` | `PROCEDURE InitGraf(globalPtr: Ptr);` | trap `$A86E` | Initializes QuickDraw: sets up its global variables (`thePort`, `screenBits`, `randSeed`, patterns, the arrow cursor) at the address `globalPtr` (pass `@thePort`). Call once, first. |
| `OpenPort` | `PROCEDURE OpenPort(port: GrafPtr);` | trap `$A86F` | Allocates the port's visible and clipping regions and initializes the grafPort `port` (`InitPort`), making it the current port. |
| `InitPort` | `PROCEDURE InitPort(port: GrafPtr);` | trap `$A86D` | Resets the fields of an open grafPort to their defaults (full-screen bitmap, wide-open clip, black pen, font 0) and makes it the current port. |
| `ClosePort` | `PROCEDURE ClosePort(port: GrafPtr);` | trap `$A87D` | Releases the visible and clipping regions of `port` (but not the port record itself). |
| `SetPort` | `PROCEDURE SetPort(port: GrafPtr);` | trap `$A873` | Makes `port` the current grafPort, used by all subsequent drawing. |
| `GetPort` | `PROCEDURE GetPort(VAR port: GrafPtr);` | trap `$A874` | Returns the current grafPort in `port`. |
| `GrafDevice` | `PROCEDURE GrafDevice(device: INTEGER);` | trap `$A872` | Sets the current port's output device (`device` field), used by the Font Manager to choose fonts. |
| `SetPortBits` | `PROCEDURE SetPortBits(bm: BitMap);` | trap `$A875` | Sets the current port's bitmap (`portBits`) to `bm`, to draw into an off-screen bitmap. |
| `PortSize` | `PROCEDURE PortSize(width, height: INTEGER);` | trap `$A876` | Changes the size of the current port's `portRect` to `width` by `height`, keeping its top left corner. |
| `MovePortTo` | `PROCEDURE MovePortTo(leftGlobal, topGlobal: INTEGER);` | trap `$A877` | Moves the current port's `portRect` to (`leftGlobal`, `topGlobal`) in global coordinates. |
| `SetOrigin` | `PROCEDURE SetOrigin(h, v: INTEGER);` | trap `$A878` | Changes the local coordinates of the current port so that its top left corner is (`h`, `v`); the clip region is not moved. |
| `SetClip` | `PROCEDURE SetClip(rgn: RgnHandle);` | trap `$A879` | Copies region `rgn` into the current port's clipping region. |
| `GetClip` | `PROCEDURE GetClip(rgn: RgnHandle);` | trap `$A87A` | Copies the current port's clipping region into `rgn`. |
| `ClipRect` | `PROCEDURE ClipRect(r: Rect);` | trap `$A87B` | Sets the current port's clipping region to rectangle `r`. |
| `BackPat` | `PROCEDURE BackPat(pat: Pattern);` | trap `$A87C` | Sets the current port's background pattern (used by Erase... and ScrollRect) to `pat`. |
| `InitCursor` | `PROCEDURE InitCursor;` | trap `$A850` | Sets the cursor to the standard arrow and makes it visible (cursor level 0). |
| `SetCursor` | `PROCEDURE SetCursor(crsr: Cursor);` | trap `$A851` | Makes `crsr` the current cursor. |
| `HideCursor` | `PROCEDURE HideCursor;` | trap `$A852` | Hides the cursor (decrements the cursor level). |
| `ShowCursor` | `PROCEDURE ShowCursor;` | trap `$A853` | Shows the cursor again (increments the cursor level, up to 0). |
| `ObscureCursor` | `PROCEDURE ObscureCursor;` | trap `$A856` | Hides the cursor until the next time the mouse moves (e.g. while typing). |
| `HidePen` | `PROCEDURE HidePen;` | trap `$A896` | Stops drawing with the pen (decrements the pen level) without changing its position. |
| `ShowPen` | `PROCEDURE ShowPen;` | trap `$A897` | Re-enables drawing with the pen (increments the pen level). |
| `GetPen` | `PROCEDURE GetPen(VAR pt: Point);` | trap `$A89A` | Returns the current pen location in `pt` (local coordinates). |
| `GetPenState` | `PROCEDURE GetPenState(VAR pnState: PenState);` | trap `$A898` | Saves the current pen location, size, mode and pattern in `pnState`. |
| `SetPenState` | `PROCEDURE SetPenState(pnState: PenState);` | trap `$A899` | Restores the pen location, size, mode and pattern from `pnState`. |
| `PenSize` | `PROCEDURE PenSize(width, height: INTEGER);` | trap `$A89B` | Sets the pen size to `width` by `height` pixels. |
| `PenMode` | `PROCEDURE PenMode(mode: INTEGER);` | trap `$A89C` | Sets the pen's transfer mode (`patCopy`, `patOr`, `patXor`, ...). |
| `PenPat` | `PROCEDURE PenPat(pat: Pattern);` | trap `$A89D` | Sets the pen pattern to `pat`. |
| `PenNormal` | `PROCEDURE PenNormal;` | trap `$A89E` | Resets the pen to 1x1 pixels, `patCopy` mode and black pattern. |
| `MoveTo` | `PROCEDURE MoveTo(h, v: INTEGER);` | trap `$A893` | Moves the pen to (`h`, `v`) without drawing. |
| `Move` | `PROCEDURE Move(dh, dv: INTEGER);` | trap `$A894` | Moves the pen by (`dh`, `dv`) without drawing. |
| `LineTo` | `PROCEDURE LineTo(h, v: INTEGER);` | trap `$A891` | Draws a line from the pen location to (`h`, `v`) and moves the pen there. |
| `Line` | `PROCEDURE Line(dh, dv: INTEGER);` | trap `$A892` | Draws a line from the pen location by (`dh`, `dv`) and moves the pen there. |
| `TextFont` | `PROCEDURE TextFont(font: INTEGER);` | trap `$A887` | Sets the current port's font number (0 = system font, 1 = application font). |
| `TextFace` | `PROCEDURE TextFace(face: Style);` | trap `$A888` | Sets the current port's character style (`bold`, `italic`, `underline`, ...). |
| `TextMode` | `PROCEDURE TextMode(mode: INTEGER);` | trap `$A889` | Sets the current port's text transfer mode (`srcOr`, `srcXor`, `srcBic`, ...). |
| `TextSize` | `PROCEDURE TextSize(size: INTEGER);` | trap `$A88A` | Sets the current port's font size in points (0 = system font size). |
| `SpaceExtra` | `PROCEDURE SpaceExtra(extra: Fixed);` | trap `$A88E` | Sets the extra width added to each space character in drawn text. |
| `DrawChar` | `PROCEDURE DrawChar(ch: char);` | trap `$A883` | Draws character `ch` at the pen location and advances the pen. |
| `DrawString` | `PROCEDURE DrawString(s: Str255);` | trap `$A884` | Draws string `s` at the pen location and advances the pen. |
| `DrawText` | `PROCEDURE DrawText(textBuf: Ptr; firstByte, byteCount: INTEGER);` | trap `$A885` | Draws `byteCount` characters of `textBuf` starting at `firstByte`, and advances the pen. |
| `CharWidth` | `FUNCTION CharWidth(ch: CHAR) : INTEGER;` | trap `$A88D` | Returns the width of character `ch` in the current font, face and size. |
| `StringWidth` | `FUNCTION StringWidth(s: Str255) : INTEGER;` | trap `$A88C` | Returns the width of string `s` in the current font, face and size. |
| `TextWidth` | `FUNCTION TextWidth(textBuf: Ptr; firstByte, byteCount: INTEGER) : INTEGER;` | trap `$A886` | Returns the width of `byteCount` characters of `textBuf` from `firstByte`. |
| `GetFontInfo` | `PROCEDURE GetFontInfo(VAR info: FontInfo);` | trap `$A88B` | Returns the ascent, descent, maximum width and leading of the current font in `info`. |
| `AddPt` | `PROCEDURE AddPt(src: Point; VAR dst: Point);` | trap `$A87E` | Adds point `src` to point `dst` (in `dst`). |
| `SubPt` | `PROCEDURE SubPt(src: Point; VAR dst: Point);` | trap `$A87F` | Subtracts point `src` from point `dst` (in `dst`). |
| `SetPt` | `PROCEDURE SetPt(VAR pt: Point; h, v: INTEGER);` | trap `$A880` | Sets point `pt` to (`h`, `v`). |
| `EqualPt` | `FUNCTION EqualPt(pt1, pt2: Point) : BOOLEAN;` | trap `$A881` | Returns TRUE if the two points are equal. |
| `ScalePt` | `PROCEDURE ScalePt(VAR pt: Point; fromRect, toRect: Rect);` | trap `$A8F8` | Scales the width and height in point `pt` from rectangle `fromRect`'s size to `toRect`'s size. |
| `MapPt` | `PROCEDURE MapPt(VAR pt: Point; fromRect, toRect: Rect);` | trap `$A8F9` | Maps point `pt` from rectangle `fromRect` to the corresponding position in `toRect`. |
| `LocalToGlobal` | `PROCEDURE LocalToGlobal(VAR pt: Point);` | trap `$A870` | Converts point `pt` from the current port's local coordinates to global (screen) coordinates. |
| `GlobalToLocal` | `PROCEDURE GlobalToLocal(VAR pt: Point);` | trap `$A871` | Converts point `pt` from global (screen) coordinates to the current port's local coordinates. |
| `SetRect` | `PROCEDURE SetRect(VAR r: Rect; left, top, right, bottom: INTEGER);` | trap `$A8A7` | Sets rectangle `r` to (`left`, `top`, `right`, `bottom`). |
| `EqualRect` | `FUNCTION EqualRect(rect1, rect2: Rect) : BOOLEAN;` | trap `$A8A6` | Returns TRUE if the two rectangles are equal. |
| `EmptyRect` | `FUNCTION EmptyRect(r: Rect) : BOOLEAN;` | trap `$A8AE` | Returns TRUE if rectangle `r` is empty (bottom <= top or right <= left). |
| `OffsetRect` | `PROCEDURE OffsetRect(VAR r: Rect; dh, dv: INTEGER);` | trap `$A8A8` | Moves rectangle `r` by (`dh`, `dv`). |
| `MapRect` | `PROCEDURE MapRect(VAR r: Rect; fromRect, toRect: Rect);` | trap `$A8FA` | Maps rectangle `r` from `fromRect` to the corresponding rectangle in `toRect`. |
| `InsetRect` | `PROCEDURE InsetRect(VAR r: Rect; dh, dv: INTEGER);` | trap `$A8A9` | Shrinks rectangle `r` by `dh` horizontally and `dv` vertically on each side (negative values expand it). |
| `SectRect` | `FUNCTION SectRect(src1, src2: Rect; VAR dstRect: Rect) : BOOLEAN;` | trap `$A8AA` | Sets `dstRect` to the intersection of `src1` and `src2`; returns TRUE if they intersect. |
| `UnionRect` | `PROCEDURE UnionRect(src1, src2: Rect; VAR dstRect: Rect);` | trap `$A8AB` | Sets `dstRect` to the smallest rectangle enclosing `src1` and `src2`. |
| `PtInRect` | `FUNCTION PtInRect(pt: Point; r: Rect) : BOOLEAN;` | trap `$A8AD` | Returns TRUE if point `pt` is inside rectangle `r`. |
| `Pt2Rect` | `PROCEDURE Pt2Rect(pt1, pt2: Point; VAR dstRect: Rect);` | trap `$A8AC` | Sets `dstRect` to the smallest rectangle enclosing points `pt1` and `pt2`. |
| `FrameRect` | `PROCEDURE FrameRect(r: Rect);` | trap `$A8A1` | Draws the outline of rectangle `r` with the current pen. |
| `PaintRect` | `PROCEDURE PaintRect(r: Rect);` | trap `$A8A2` | Fills rectangle `r` with the pen pattern and mode. |
| `EraseRect` | `PROCEDURE EraseRect(r: Rect);` | trap `$A8A3` | Fills rectangle `r` with the background pattern. |
| `InvertRect` | `PROCEDURE InvertRect(r: Rect);` | trap `$A8A4` | Inverts the pixels in rectangle `r`. |
| `FillRect` | `PROCEDURE FillRect(r: Rect; pat: Pattern);` | trap `$A8A5` | Fills rectangle `r` with pattern `pat`. |
| `FrameRoundRect` | `PROCEDURE FrameRoundRect(r: Rect; ovWd, ovHt: INTEGER);` | trap `$A8B0` | Draws the outline of a rounded rectangle with corner ovals `ovWd` by `ovHt`. |
| `PaintRoundRect` | `PROCEDURE PaintRoundRect(r: Rect; ovWd, ovHt: INTEGER);` | trap `$A8B1` | Fills a rounded rectangle with the pen pattern and mode. |
| `EraseRoundRect` | `PROCEDURE EraseRoundRect(r: Rect; ovWd, ovHt: INTEGER);` | trap `$A8B2` | Fills a rounded rectangle with the background pattern. |
| `InvertRoundRect` | `PROCEDURE InvertRoundRect(r: Rect; ovWd, ovHt: INTEGER);` | trap `$A8B3` | Inverts the pixels in a rounded rectangle. |
| `FillRoundRect` | `PROCEDURE FillRoundRect(r: Rect; ovWd, ovHt: INTEGER; pat: Pattern);` | trap `$A8B4` | Fills a rounded rectangle with pattern `pat`. |
| `FrameOval` | `PROCEDURE FrameOval(r: Rect);` | trap `$A8B7` | Draws the outline of the oval inscribed in rectangle `r`. |
| `PaintOval` | `PROCEDURE PaintOval(r: Rect);` | trap `$A8B8` | Fills the oval inscribed in `r` with the pen pattern and mode. |
| `EraseOval` | `PROCEDURE EraseOval(r: Rect);` | trap `$A8B9` | Fills the oval inscribed in `r` with the background pattern. |
| `InvertOval` | `PROCEDURE InvertOval(r: Rect);` | trap `$A8BA` | Inverts the pixels in the oval inscribed in `r`. |
| `FillOval` | `PROCEDURE FillOval(r: Rect; pat: Pattern);` | trap `$A8BB` | Fills the oval inscribed in `r` with pattern `pat`. |
| `FrameArc` | `PROCEDURE FrameArc(r: Rect; startAngle, arcAngle: INTEGER);` | trap `$A8BE` | Draws an arc of the oval in `r`, from `startAngle` through `arcAngle` degrees. |
| `PaintArc` | `PROCEDURE PaintArc(r: Rect; startAngle, arcAngle: INTEGER);` | trap `$A8BF` | Fills a wedge of the oval in `r` with the pen pattern and mode. |
| `EraseArc` | `PROCEDURE EraseArc(r: Rect; startAngle, arcAngle: INTEGER);` | trap `$A8C0` | Fills a wedge of the oval in `r` with the background pattern. |
| `InvertArc` | `PROCEDURE InvertArc(r: Rect; startAngle, arcAngle: INTEGER);` | trap `$A8C1` | Inverts the pixels in a wedge of the oval in `r`. |
| `FillArc` | `PROCEDURE FillArc(r: Rect; startAngle, arcAngle: INTEGER; pat: Pattern);` | trap `$A8C2` | Fills a wedge of the oval in `r` with pattern `pat`. |
| `PtToAngle` | `PROCEDURE PtToAngle(r: Rect; pt: Point; VAR angle: INTEGER);` | trap `$A8C3` | Returns in `angle` the angle (degrees, clockwise from 12 o'clock) of point `pt` relative to the center of `r`. |
| `OpenPoly` | `FUNCTION OpenPoly: PolyHandle;` | trap `$A8CB` | Starts recording a polygon (line drawing calls define its vertices); returns its handle. |
| `ClosePoly` | `PROCEDURE ClosePoly;` | trap `$A8CC` | Stops recording the polygon started with OpenPoly. |
| `KillPoly` | `PROCEDURE KillPoly(poly: PolyHandle);` | trap `$A8CD` | Releases the memory of polygon `poly`. |
| `OffsetPoly` | `PROCEDURE OffsetPoly(poly: PolyHandle; dh, dv: INTEGER);` | trap `$A8CE` | Moves polygon `poly` by (`dh`, `dv`). |
| `MapPoly` | `PROCEDURE MapPoly(poly: PolyHandle; fromRect, toRect: Rect);` | trap `$A8FC` | Maps polygon `poly` from `fromRect` to `toRect`. |
| `FramePoly` | `PROCEDURE FramePoly(poly: PolyHandle);` | trap `$A8C6` | Draws the outline of polygon `poly`. |
| `PaintPoly` | `PROCEDURE PaintPoly(poly: PolyHandle);` | trap `$A8C7` | Fills polygon `poly` with the pen pattern and mode. |
| `ErasePoly` | `PROCEDURE ErasePoly(poly: PolyHandle);` | trap `$A8C8` | Fills polygon `poly` with the background pattern. |
| `InvertPoly` | `PROCEDURE InvertPoly(poly: PolyHandle);` | trap `$A8C9` | Inverts the pixels in polygon `poly`. |
| `FillPoly` | `PROCEDURE FillPoly(poly: PolyHandle; pat: Pattern);` | trap `$A8CA` | Fills polygon `poly` with pattern `pat`. |
| `NewRgn` | `FUNCTION NewRgn: RgnHandle;` | trap `$A8D8` | Allocates a new, empty region and returns its handle. |
| `DisposeRgn` | `PROCEDURE DisposeRgn(rgn: RgnHandle);` | trap `$A8D9` | Releases the memory of region `rgn`. |
| `CopyRgn` | `PROCEDURE CopyRgn(srcRgn, dstRgn: RgnHandle);` | trap `$A8DC` | Copies region `srcRgn` into `dstRgn`. |
| `SetEmptyRgn` | `PROCEDURE SetEmptyRgn(rgn: RgnHandle);` | trap `$A8DD` | Makes region `rgn` empty. |
| `SetRectRgn` | `PROCEDURE SetRectRgn(rgn: RgnHandle; left, top, right, bottom: INTEGER);` | trap `$A8DE` | Sets region `rgn` to the rectangle (`left`, `top`, `right`, `bottom`). |
| `RectRgn` | `PROCEDURE RectRgn(rgn: RgnHandle; r: Rect);` | trap `$A8DF` | Sets region `rgn` to rectangle `r`. |
| `OpenRgn` | `PROCEDURE OpenRgn;` | trap `$A8DA` | Starts recording a region (subsequent line and shape outlines define it). |
| `CloseRgn` | `PROCEDURE CloseRgn(dstRgn: RgnHandle);` | trap `$A8DB` | Stops recording the region started with OpenRgn and stores it in `dstRgn`. |
| `OffsetRgn` | `PROCEDURE OffsetRgn(rgn: RgnHandle; dh, dv: INTEGER);` | trap `$A8E0` | Moves region `rgn` by (`dh`, `dv`). |
| `MapRgn` | `PROCEDURE MapRgn(rgn: RgnHandle; fromRect, toRect: Rect);` | trap `$A8FB` | Maps region `rgn` from `fromRect` to `toRect`. |
| `InsetRgn` | `PROCEDURE InsetRgn(rgn: RgnHandle; dh, dv: INTEGER);` | trap `$A8E1` | Shrinks region `rgn` by `dh` and `dv` on all sides (negative values expand it). |
| `SectRgn` | `PROCEDURE SectRgn(srcRgnA, srcRgnB, dstRgn: RgnHandle);` | trap `$A8E4` | Sets `dstRgn` to the intersection of `srcRgnA` and `srcRgnB`. |
| `UnionRgn` | `PROCEDURE UnionRgn(srcRgnA, srcRgnB, dstRgn: RgnHandle);` | trap `$A8E5` | Sets `dstRgn` to the union of `srcRgnA` and `srcRgnB`. |
| `DiffRgn` | `PROCEDURE DiffRgn(srcRgnA, srcRgnB, dstRgn: RgnHandle);` | trap `$A8E6` | Sets `dstRgn` to `srcRgnA` minus `srcRgnB`. |
| `XorRgn` | `PROCEDURE XorRgn(srcRgnA, srcRgnB, dstRgn: RgnHandle);` | trap `$A8E7` | Sets `dstRgn` to the points in exactly one of `srcRgnA` and `srcRgnB`. |
| `EqualRgn` | `FUNCTION EqualRgn(rgnA, rgnB: RgnHandle) : BOOLEAN;` | trap `$A8E3` | Returns TRUE if the two regions are equal. |
| `EmptyRgn` | `FUNCTION EmptyRgn(rgn: RgnHandle) : BOOLEAN;` | trap `$A8E2` | Returns TRUE if region `rgn` is empty. |
| `PtInRgn` | `FUNCTION PtInRgn(pt: Point; rgn: RgnHandle) : BOOLEAN;` | trap `$A8E8` | Returns TRUE if point `pt` is in region `rgn`. |
| `RectInRgn` | `FUNCTION RectInRgn(r: Rect; rgn: RgnHandle) : BOOLEAN;` | trap `$A8E9` | Returns TRUE if rectangle `r` intersects region `rgn`. |
| `FrameRgn` | `PROCEDURE FrameRgn(rgn: RgnHandle);` | trap `$A8D2` | Draws the outline of region `rgn`. |
| `PaintRgn` | `PROCEDURE PaintRgn(rgn: RgnHandle);` | trap `$A8D3` | Fills region `rgn` with the pen pattern and mode. |
| `EraseRgn` | `PROCEDURE EraseRgn(rgn: RgnHandle);` | trap `$A8D4` | Fills region `rgn` with the background pattern. |
| `InvertRgn` | `PROCEDURE InvertRgn(rgn: RgnHandle);` | trap `$A8D5` | Inverts the pixels in region `rgn`. |
| `FillRgn` | `PROCEDURE FillRgn(rgn: RgnHandle; pat: Pattern);` | trap `$A8D6` | Fills region `rgn` with pattern `pat`. |
| `ScrollRect` | `PROCEDURE ScrollRect(dstRect: Rect; dh, dv: INTEGER; updateRgn: rgnHandle);` | trap `$A8EF` | Scrolls the bits in rectangle `dstRect` by (`dh`, `dv`), filling the vacated area with the background pattern and returning it in `updateRgn`. |
| `CopyBits` | `PROCEDURE CopyBits(srcBits, dstBits: BitMap; srcRect, dstRect: Rect; mode: INTEGER; maskRgn: RgnHandle);` | trap `$A8EC` | Copies `srcRect` of bitmap `srcBits` into `dstRect` of `dstBits` (scaling if the sizes differ), with transfer `mode`, clipped to `maskRgn`. |
| `OpenPicture` | `FUNCTION OpenPicture(picFrame: Rect) : PicHandle;` | trap `$A8F3` | Starts recording drawing commands into a new picture with frame `picFrame`; returns its handle. |
| `ClosePicture` | `PROCEDURE ClosePicture;` | trap `$A8F4` | Stops recording the picture started with OpenPicture. |
| `DrawPicture` | `PROCEDURE DrawPicture(myPicture: PicHandle; dstRect: Rect);` | trap `$A8F6` | Draws picture `myPicture`, scaled to fit `dstRect`. |
| `PicComment` | `PROCEDURE PicComment(kind, dataSize: INTEGER; dataHandle: Handle);` | trap `$A8F2` | Inserts a comment of `kind` with `dataSize` bytes of data `dataHandle` into the picture being recorded. |
| `KillPicture` | `PROCEDURE KillPicture(myPicture: PicHandle);` | trap `$A8F5` | Releases the memory of picture `myPicture`. |
| `SetStdProcs` | `PROCEDURE SetStdProcs(VAR procs: QDProcs);` | trap `$A8EA` | Fills `procs` with the addresses of the standard low-level drawing routines (to customize some of them). |
| `StdText` | `PROCEDURE StdText(count: INTEGER; textAddr: Ptr; numer, denom: Point);` | trap `$A882` | The standard low-level routine that draws text (the default `textProc`). |
| `StdLine` | `PROCEDURE StdLine(newPt: Point);` | trap `$A890` | The standard low-level routine that draws lines (the default `lineProc`). |
| `StdRect` | `PROCEDURE StdRect(verb: GrafVerb; r: Rect);` | trap `$A8A0` | The standard low-level routine that draws rectangles (the default `rectProc`). |
| `StdRRect` | `PROCEDURE StdRRect(verb: GrafVerb; r: Rect; ovWd, ovHt: INTEGER);` | trap `$A8AF` | The standard low-level routine that draws rounded rectangles (the default `rRectProc`). |
| `StdOval` | `PROCEDURE StdOval(verb: GrafVerb; r: Rect);` | trap `$A8B6` | The standard low-level routine that draws ovals (the default `ovalProc`). |
| `StdArc` | `PROCEDURE StdArc(verb: GrafVerb; r: Rect; startAngle, arcAngle: INTEGER);` | trap `$A8BD` | The standard low-level routine that draws arcs and wedges (the default `arcProc`). |
| `StdPoly` | `PROCEDURE StdPoly(verb: GrafVerb; poly: PolyHandle);` | trap `$A8C5` | The standard low-level routine that draws polygons (the default `polyProc`). |
| `StdRgn` | `PROCEDURE StdRgn(verb: GrafVerb; rgn: RgnHandle);` | trap `$A8D1` | The standard low-level routine that draws regions (the default `rgnProc`). |
| `StdBits` | `PROCEDURE StdBits(VAR srcBits: BitMap; VAR srcRect, dstRect: Rect; mode: INTEGER; maskRgn: RgnHandle);` | trap `$A8EB` | The standard low-level routine that transfers bit images (the default `bitsProc`). |
| `StdComment` | `PROCEDURE StdComment(kind, dataSize: INTEGER; dataHandle: Handle);` | trap `$A8F1` | The standard low-level routine that handles picture comments (the default `commentProc`). |
| `StdTxMeas` | `FUNCTION StdTxMeas(count: INTEGER; textAddr: Ptr; VAR numer, denom: Point; VAR info: FontInfo) : INTEGER;` | trap `$A8ED` | The standard low-level routine that measures text (the default `txMeasProc`). |
| `StdGetPic` | `PROCEDURE StdGetPic(dataPtr: Ptr; byteCount: INTEGER);` | trap `$A8EE` | The standard low-level routine that reads picture data (the default `getPicProc`). |
| `StdPutPic` | `PROCEDURE StdPutPic(dataPtr: Ptr; byteCount: INTEGER);` | trap `$A8F0` | The standard low-level routine that saves picture data (the default `putPicProc`). |
| `GetPixel` | `FUNCTION GetPixel(h, v: INTEGER) : BOOLEAN;` | trap `$A865` | Returns TRUE if the pixel at (`h`, `v`) in the current port is black. |
| `Random` | `FUNCTION Random: INTEGER;` | trap `$A861` | Returns a pseudo-random integer in -32767..32767 (seeded by `randSeed`). |
| `StuffHex` | `PROCEDURE StuffHex(thingptr: Ptr; s: Str255);` | trap `$A866` | Stores the bytes given as hexadecimal digits in string `s` at address `thingptr`. |
| `ForeColor` | `PROCEDURE ForeColor(color: LongInt);` | trap `$A862` | Sets the current port's foreground color (for color printers; `blackColor`, `redColor`, ...). |
| `BackColor` | `PROCEDURE BackColor(color: LongInt);` | trap `$A863` | Sets the current port's background color. |
| `ColorBit` | `PROCEDURE ColorBit(whichBit: INTEGER);` | trap `$A864` | Selects which plane of a multi-plane color device the port draws into. |
