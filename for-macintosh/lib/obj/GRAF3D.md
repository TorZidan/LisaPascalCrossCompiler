# `GRAF3D` (`obj/Graf3D.obj`) — Three-Dimensional Graphics

[Back to Library Index](LIBRARIES.md)

Graf3D, three-dimensional graphics on top of QuickDraw: a 3D port, a viewing transformation (viewport, view angle, scaling, translation and rotation) and drawing of lines in 3D and 2D, with `Fixed` coordinates. Uses FixMath.

- **Interface file**: `for-macintosh/lib/obj/Graf3D.obj` (Macintosh Pascal unit `Graf3D`; the interface text is embedded in it)
- **Code**: no inline traps; the others are in `obj/Graf3D.obj`, `obj/Graf3DAsm.obj`
- **Contents**: 26 procedures and functions; uses `MemTypes`, `QuickDraw`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/Graf3D} Graf3D;
```

Link with Apple's `Example/Graf3DLink` list (or a larger one), which includes `obj/Graf3D`, `obj/Graf3DAsm`:

```sh
python3 for-macintosh/macbuild.py -l Example/Graf3DLink Example/MyProg
```

## Constants, Types and Variables

```pascal
CONST radConst = 3754936;

TYPE Point3D=RECORD
               x: fixed;
               y: fixed;
               z: fixed;
             END;

     Point2D=RECORD
               x: fixed;
               y: fixed;
             END;

     XfMatrix  = ARRAY[0..3,0..3] OF fixed;
     Port3DPtr = ^Port3D;
     Port3D    = RECORD
                   GrPort:                    GrafPtr;
                   viewRect:                  Rect;
                   xLeft,yTop,xRight,yBottom: fixed;
                   pen,penPrime,eye:          Point3D;
                   hSize,vSize:               fixed;
                   hCenter,vCenter:           fixed;
                   xCotan,yCotan:             fixed;
                   ident:                     BOOLEAN;
                   xForm:                     XfMatrix;
                 END;

VAR thePort3D: Port3DPtr;
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `InitGrf3D` | `PROCEDURE InitGrf3D(globalPtr: Ptr);` | `Graf3DAsm.obj` | Initializes Graf3D; `globalPtr` points to its global variables (pass `@thePort3D`). Call after InitGraf. |
| `Open3DPort` | `PROCEDURE Open3DPort(port: Port3DPtr);` | `Graf3DAsm.obj` | Initializes the 3D port `port` on the current grafPort and makes it the current 3D port. |
| `SetPort3D` | `PROCEDURE SetPort3D(port: Port3DPtr);` | `Graf3DAsm.obj` | Makes `port` the current 3D port (and its grafPort the current port). |
| `GetPort3D` | `PROCEDURE GetPort3D(VAR port: Port3DPtr);` | `Graf3DAsm.obj` | Returns the current 3D port. |
| `MoveTo2D` | `PROCEDURE MoveTo2D(x, y: fixed);` | `Graf3DAsm.obj` | Moves the pen to (`x`, `y`) in the 2D plane z = 0, without drawing. |
| `MoveTo3D` | `PROCEDURE MoveTo3D(x, y, z: fixed);` | `Graf3DAsm.obj` | Moves the pen to (`x`, `y`, `z`) without drawing. |
| `LineTo2D` | `PROCEDURE LineTo2D(x, y: fixed);` | `Graf3DAsm.obj` | Draws a line to (`x`, `y`) in the plane z = 0. |
| `LineTo3D` | `PROCEDURE LineTo3D(x, y, z: fixed);` | `Graf3DAsm.obj` | Draws a line to (`x`, `y`, `z`). |
| `Move2D` | `PROCEDURE Move2D(dx, dy: fixed);` | `Graf3DAsm.obj` | Moves the pen by (`dx`, `dy`) in the plane z = 0. |
| `Move3D` | `PROCEDURE Move3D(dx, dy, dz: fixed);` | `Graf3DAsm.obj` | Moves the pen by (`dx`, `dy`, `dz`). |
| `Line2D` | `PROCEDURE Line2D(dx, dy: fixed);` | `Graf3DAsm.obj` | Draws a line by (`dx`, `dy`) in the plane z = 0. |
| `Line3D` | `PROCEDURE Line3D(dx, dy, dz: fixed);` | `Graf3DAsm.obj` | Draws a line by (`dx`, `dy`, `dz`). |
| `ViewPort` | `PROCEDURE ViewPort(r: Rect);` | `Graf3DAsm.obj` | Sets the rectangle of the current grafPort that the 3D image is mapped into. |
| `LookAt` | `PROCEDURE LookAt(left, top, right, bottom: fixed);` | `Graf3DAsm.obj` | Sets the world rectangle (`left`, `top`, `right`, `bottom`) mapped into the viewport. |
| `ViewAngle` | `PROCEDURE ViewAngle(angle: fixed);` | `Graf3DAsm.obj` | Sets the horizontal viewing angle in degrees (0: orthographic projection). |
| `Identity` | `PROCEDURE Identity;` | `Graf3DAsm.obj` | Resets the transformation matrix to the identity. |
| `Scale` | `PROCEDURE Scale(xFactor, yFactor, zFactor: fixed);` | `Graf3DAsm.obj` | Scales the transformation by `xFactor`, `yFactor`, `zFactor`. |
| `Translate` | `PROCEDURE Translate(dx, dy, dz: fixed);` | `Graf3DAsm.obj` | Translates the transformation by (`dx`, `dy`, `dz`). |
| `Pitch` | `PROCEDURE Pitch(xAngle: fixed);` | `Graf3DAsm.obj` | Rotates the transformation by `xAngle` degrees around the x axis. |
| `Yaw` | `PROCEDURE Yaw(yAngle: fixed);` | `Graf3DAsm.obj` | Rotates the transformation by `yAngle` degrees around the y axis. |
| `Roll` | `PROCEDURE Roll(zAngle: fixed);` | `Graf3DAsm.obj` | Rotates the transformation by `zAngle` degrees around the z axis. |
| `Skew` | `PROCEDURE Skew(zAngle: fixed);` | `Graf3DAsm.obj` | Skews the transformation by `zAngle` degrees (x is changed by y). |
| `TransForm` | `PROCEDURE TransForm(src: Point3D; VAR dst: Point3D);` | `Graf3DAsm.obj` | Applies the transformation matrix to point `src`, giving `dst`. |
| `Clip3D` | `FUNCTION Clip3D(src1, src2: Point3D; VAR dst1, dst2: POINT) : BOOLEAN;` | `Graf3DAsm.obj` | Clips the 3D line from `src1` to `src2` to the viewing pyramid; returns TRUE and the visible part in `dst1`, `dst2` if any. |
| `SetPt3D` | `PROCEDURE SetPt3D(VAR pt3D: Point3D; x, y, z: fixed);` | `Graf3DAsm.obj` | Sets 3D point `pt3D` to (`x`, `y`, `z`). |
| `SetPt2D` | `PROCEDURE SetPt2D(VAR pt2D: Point2D; x, y: fixed);` | `Graf3DAsm.obj` | Sets 2D point `pt2D` to (`x`, `y`). |
