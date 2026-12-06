# `FIXMATH` (`obj/FixMath.obj`) — Fixed-Point Math

[Back to Library Index](LIBRARIES.md)

Arithmetic on the fixed-point types `Fixed` (16.16) and `Fract` (2.30): multiplication, division, square root, sine and cosine.

- **Interface file**: `for-macintosh/lib/obj/FixMath.obj` (Macintosh Pascal unit `FixMath`; the interface text is embedded in it)
- **Code**: no inline traps; the others are in `obj/FixAsm.obj`
- **Contents**: 6 procedures and functions; uses `MemTypes`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/FixMath} FixMath;
```

Link with Apple's `Example/Graf3DLink` list (or a larger one), which includes `obj/FixAsm`:

```sh
python3 for-macintosh/macbuild.py -l Example/Graf3DLink Example/MyProg
```

## Constants, Types and Variables

```pascal
TYPE Fract = LONGINT;
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `FracMul` | `FUNCTION FracMul(x, y: Fract) : Fract;` | `FixAsm.obj` | Returns x * y for Fract (2.30 fixed point) values; also LONGINT * Fract --> LONGINT and Fixed * Fract --> Fixed. |
| `FixDiv` | `FUNCTION FixDiv(x, y: Fixed) : Fixed;` | `FixAsm.obj` | Returns x / y as a Fixed (16.16) value; also LONGINT / Fixed --> LONGINT and Fract / Fixed --> Fract. |
| `FracDiv` | `FUNCTION FracDiv(x, y: Fract) : Fract;` | `FixAsm.obj` | Returns x / y as a Fract (2.30) value; also LONGINT / Fract --> LONGINT and Fixed / Fract --> Fixed. |
| `FracSqrt` | `FUNCTION FracSqrt(x: Fract) : Fract;` | `FixAsm.obj` | Returns the square root of `x` (argument and result unsigned Fract). |
| `FracCos` | `FUNCTION FracCos(x: Fixed) : Fract;` | `FixAsm.obj` | Returns the cosine, as a Fract, of `x` radians (Fixed). |
| `FracSin` | `FUNCTION FracSin(x: Fixed) : Fract;` | `FixAsm.obj` | Returns the sine, as a Fract, of `x` radians (Fixed). |
