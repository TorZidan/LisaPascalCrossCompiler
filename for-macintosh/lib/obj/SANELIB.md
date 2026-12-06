# `SANELIB` (`obj/SANELib.obj` + `obj/SANELibAsm.obj`) — Standard Apple Numerics Environment (SANE), Macintosh Version

[Back to Library Index](LIBRARIES.md)

The Pascal interface to SANE, the Standard Apple Numerics Environment (version of 22 Jan 1985, by Clayton Lewis and the Apple Numerics Group). It provides the IEEE-754 operations that the Pascal language doesn't have built in: conversions between the binary types (`real`, `double`, `extended`, `comp`) and decimal strings or records, remainder, rounding, scaling, logarithms and exponentials, financial functions, number-class inquiry, NaNs, and control of the floating-point environment (exceptions, halts, rounding direction and precision). It came with the Lisa Workshop 3.9 (Update Disk 2), the Workshop release used to build Macintosh applications on a Lisa.

- **Interface file**: `for-macintosh/lib/obj/SANELib.obj` (unit `SANE`: interface text only, no code)
- **Code file**: `for-macintosh/lib/obj/SANELibAsm.obj` (30 assembly modules, 74 entry points, about 3 KB of code)
- **Interface source**: not kept: the interface is the text embedded in `obj/SANELib.obj`, which this page documents
- **Contents**: 1 unit, 52 procedures/functions, plus 22 Pascal runtime entry points

> [!NOTE]
> **This is the Macintosh build of SANE.** The source header says: *"The M+
> option is the only difference between Mac and Lisa versions"*, and the unit
> starts with `{$M+}`. Its assembly code calls the Macintosh SANE packages
> through A-line traps (`_FP68K` = `$A9EB` in 32 places, `_Elems68K` = `$A9EC`
> in 5) instead of `JSR FP68K` into the Lisa's `IOSFPLIB`. A program linked
> with it runs on a Macintosh, not under the Lisa OS. (The Lisa build of SANE
> is on the Workshop Supplement 3 disk, `3.9only/Lisa/SANELib*`.)

> [!WARNING]
> **Compile with `--3.9`, and expect only part of SANE to work yet.**
> The interface uses the SANE types `extended`, `double` and `comp`, and the
> header says the unit *"Cannot be used with early versions of the Pascal
> compiler (2.0 & 3.0)"*. This project's compiler has the types only in its
> 3.9 build (`pascal/lpc.py --3.9`, which `macbuild.py` uses), and so far only
> for declarations, assignment, parameters and function results: you can
> call SANE, e.g. `y := Log2(x)` or `i := Num2Integer(Log2(x))`, and write
> functions that take and return `extended`. Arithmetic, comparisons,
> conversions between the types (`d := x`, `x := 1.5`) and `Read`/`Write`
> of them are rejected with an error; `Num2Double`, `Num2Str`, ... convert
> instead. They are not implemented because they are rarely used: of
> Apple's ~25 Macintosh examples on the 5/85 Workshop Supplement disks, only
> SoundLab does arithmetic on `extended`, so it doesn't build. Apple's Skel,
> which uses SANE but does no arithmetic, builds identical to Apple's.

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes, ..., {$U Obj/SANELib} SANE;
```

Link with Apple's `Example/SANELink` list, which adds `obj/SANELibAsm` to the
minimal libraries:

```sh
python3 for-macintosh/macbuild.py -l Example/SANELink Example/MyProg
# or, step by step:
LISA_BOOT=for-macintosh/lib python3 for-macintosh/maclink.py -o Example/MyProgL Example/MyProg '<Example/SANELink'
```

`maclink.py` finds `obj/SANELibAsm` in the boot folder (`for-macintosh/lib`).

`SANELibAsm.obj` also defines the Pascal runtime's floating-point entry points
(see [Runtime Support Entry Points](#runtime-support-entry-points)), which the
Lisa's `IOSFPLIB` defines too; a Macintosh program never links with
`IOSFPLIB`.

## Units in This Library

| Unit | 8-Char Symbol | `USES` Dependencies | Routines | Summary |
|---|---|---|---|---|
| [`SANE`](#unit-sane) | `SANE` | — | 52 | Pascal interface to the Standard Apple Numerics Environment: binary/decimal conversions, IEEE remainder, rounding and scaling, logarithms, exponentials and financial functions, number-class inquiry, NaNs, comparisons, and floating-point environment control (exceptions, halts, rounding direction and precision). |

---

## Unit SANE

Pascal interface to the Standard Apple Numerics Environment: binary/decimal conversions, IEEE remainder, rounding and scaling, logarithms, exponentials and financial functions, number-class inquiry, NaNs, comparisons, and floating-point environment control (exceptions, halts, rounding direction and precision).

- **Import**: `USES {$U Obj/SANELib} SANE;`
- **Unit kind**: regular unit (`SANE`), compiled with `{$M+}` (Macintosh code)
- **Interface dependencies**: none

### Constants

| Constant | Value | Meaning |
|---|---|---|
| `DecStrLen` | `255` | Maximum length of a `DecStr` |
| `SigDigLen` | `20` | Maximum significant digits in a `Decimal` (68000 SANE; 28 in 6502 SANE) |
| `Invalid` | `1` | Invalid-operation exception flag |
| `Underflow` | `2` | Underflow exception flag |
| `Overflow` | `4` | Overflow exception flag |
| `DivByZero` | `8` | Divide-by-zero exception flag |
| `Inexact` | `16` | Inexact-result exception flag |

The exception constants are bits; add them to test, set or halt on several
exceptions at once.

### Types

| Type | Definition | Meaning |
|---|---|---|
| `DecStr` | `string[DecStrLen]` | Decimal number as text |
| `CStrPtr` | `^char` | Pointer to a character buffer or C string |
| `Decimal` | `record sgn: 0..1; exp: integer; sig: string[SigDigLen] end` | Decimal record: sign, exponent and significand digits (value = (-1)^`sgn` × `sig` × 10^`exp`) |
| `DecForm` | `record style: (FloatDecimal, FixedDecimal); digits: integer end` | Output format: `FloatDecimal` (scientific notation, `digits` significant digits) or `FixedDecimal` (`digits` digits after the point) |
| `RelOp` | `(GreaterThan, LessThan, EqualTo, Unordered)` | Result of `Relation` |
| `NumClass` | `(SNaN, QNaN, Infinite, ZeroNum, NormalNum, DenormalNum)` | Result of the `Class...` functions |
| `Exception` | `integer` | Set of exception flags (sum of the constants above) |
| `RoundDir` | `(ToNearest, Upward, Downward, TowardZero)` | Rounding direction |
| `RoundPre` | `(ExtPrecision, DblPrecision, RealPrecision)` | Rounding precision |
| `Environment` | `integer` | Saved floating-point environment word |

### Conversions Between Numeric Binary Types

| Routine | Signature | Description |
|---|---|---|
| `Num2Integer` | `function Num2Integer(x: extended): integer;` | Converts `x` to a 16-bit `integer`, rounding by the current rounding direction. |
| `Num2Longint` | `function Num2Longint(x: extended): longint;` | Converts `x` to a 32-bit `longint`, rounding by the current rounding direction. |
| `Num2Real` | `function Num2Real(x: extended): real;` | Converts `x` to single precision (`real`). |
| `Num2Double` | `function Num2Double(x: extended): double;` | Converts `x` to double precision. |
| `Num2Extended` | `function Num2Extended(x: extended): extended;` | Returns `x` as `extended` (the identity conversion, for symmetry). |
| `Num2Comp` | `function Num2Comp(x: extended): comp;` | Converts `x` to the 64-bit integer type `comp`. |

### Conversions Between Binary and Decimal

| Routine | Signature | Description |
|---|---|---|
| `Num2Dec` | `procedure Num2Dec(f: DecForm; x: extended; var d: Decimal);` | Sets `d` to the decimal record of `x` in format `f`. |
| `Dec2Num` | `function Dec2Num(d: Decimal): extended;` | Returns the binary value of decimal record `d`. |
| `Num2Str` | `procedure Num2Str(f: DecForm; x: extended; var s: DecStr);` | Sets `s` to the text of `x` in format `f`. |
| `Str2Num` | `function Str2Num(s: DecStr): extended;` | Returns the value of the number written in `s`. |

### Conversions Between Decimal Formats

| Routine | Signature | Description |
|---|---|---|
| `Str2Dec` | `procedure Str2Dec(s: DecStr; var Index: integer; var d: Decimal; var ValidPrefix: boolean);` | Scans `s` from position `Index` for the longest numeric substring and sets `d` to its decimal record. On return `Index` is one past that substring's last character, and `ValidPrefix` is `TRUE` if the text from the starting `Index` is a valid number or a valid prefix of one. |
| `CStr2Dec` | `procedure CStr2Dec(s: CStrPtr; var Index: integer; var d: Decimal; var ValidPrefix: boolean);` | `Str2Dec` for a character buffer or C string at address `s`; `ValidPrefix` is `TRUE` if scanning ended at a null byte. |
| `Dec2Str` | `procedure Dec2Str(f: DecForm; d: Decimal; var s: DecStr);` | Sets `s` to the text of decimal record `d` in format `f`. |

### Arithmetic, Auxiliary, and Elementary Functions

| Routine | Signature | Description |
|---|---|---|
| `Remainder` | `function Remainder(x, y: extended; var quo: integer): extended;` | Returns the IEEE remainder `x rem y`, and in `quo` the low-order seven bits of the integer quotient `x/y` (`-127 < quo < 127`). |
| `Rint` | `function Rint(x: extended): extended;` | Rounds `x` to an integral value by the current rounding direction. |
| `Scalb` | `function Scalb(n: integer; x: extended): extended;` | Returns `x * 2^n` (binary scaling). |
| `Logb` | `function Logb(x: extended): extended;` | Returns the unbiased binary exponent of `x`. |
| `CopySign` | `function CopySign(x, y: extended): extended;` | Returns `y` with the sign of `x`. |
| `NextReal` | `function NextReal(x, y: real): real;` | Returns the next single-precision value after `x` in the direction of `y`. |
| `NextDouble` | `function NextDouble(x, y: double): double;` | Returns the next double-precision value after `x` in the direction of `y`. |
| `NextExtended` | `function NextExtended(x, y: extended): extended;` | Returns the next extended-precision value after `x` in the direction of `y`. |
| `Log2` | `function Log2(x: extended): extended;` | Base-2 logarithm of `x`. |
| `Ln1` | `function Ln1(x: extended): extended;` | Returns `ln(1+x)`, accurate for small `x`. |
| `Exp2` | `function Exp2(x: extended): extended;` | Returns `2^x`. |
| `Exp1` | `function Exp1(x: extended): extended;` | Returns `exp(x) - 1`, accurate for small `x`. |
| `XpwrI` | `function XpwrI(x: extended; i: integer): extended;` | Returns `x^i` for integer `i`. |
| `XpwrY` | `function XpwrY(x, y: extended): extended;` | Returns `x^y`. |
| `Compound` | `function Compound(r, n: extended): extended;` | Compound interest factor `(1+r)^n`. |
| `Annuity` | `function Annuity(r, n: extended): extended;` | Present-value annuity factor `(1 - (1+r)^(-n)) / r`. |
| `Tan` | `function Tan(x: extended): extended;` | Tangent of `x` (radians). |
| `RandomX` | `function RandomX(var x: extended): extended;` | Returns the next pseudo-random number and stores it in `x`, the seed (an integral value, `1 <= x <= 2^31 - 2`). |

### Inquiry Routines

| Routine | Signature | Description |
|---|---|---|
| `ClassReal` | `function ClassReal(x: real): NumClass;` | Class of single-precision `x` (signaling or quiet NaN, infinite, zero, normal, denormal). |
| `ClassDouble` | `function ClassDouble(x: double): NumClass;` | Class of double-precision `x`. |
| `ClassComp` | `function ClassComp(x: comp): NumClass;` | Class of `comp` value `x`. |
| `ClassExtended` | `function ClassExtended(x: extended): NumClass;` | Class of extended-precision `x`. |
| `SignNum` | `function SignNum(x: extended): integer;` | Returns `0` if the sign bit of `x` is clear, `1` if it is set. |

### NaN Function

| Routine | Signature | Description |
|---|---|---|
| `NAN` | `function NAN(i: integer): extended;` | Returns a NaN with code `i`. |

### Environment Access Routines

| Routine | Signature | Description |
|---|---|---|
| `SetException` | `procedure SetException(e: Exception; b: boolean);` | Sets the exception flags `e` if `b` is `TRUE`, clears them otherwise; setting a flag whose halt is enabled halts. |
| `TestException` | `function TestException(e: Exception): boolean;` | Returns `TRUE` if any of the exception flags `e` is set. |
| `SetHalt` | `procedure SetHalt(e: Exception; b: boolean);` | Enables halts on exceptions `e` if `b` is `TRUE`, disables them otherwise. |
| `TestHalt` | `function TestHalt(e: Exception): boolean;` | Returns `TRUE` if a halt is enabled for any of the exceptions `e`. |
| `SetRound` | `procedure SetRound(r: RoundDir);` | Sets the rounding direction to `r`. |
| `GetRound` | `function GetRound: RoundDir;` | Returns the rounding direction. |
| `SetPrecision` | `procedure SetPrecision(p: RoundPre);` | Sets the rounding precision to `p`. |
| `GetPrecision` | `function GetPrecision: RoundPre;` | Returns the rounding precision. |
| `SetEnvironment` | `procedure SetEnvironment(e: Environment);` | Sets the whole floating-point environment to `e`. |
| `GetEnvironment` | `procedure GetEnvironment(var e: Environment);` | Returns the whole floating-point environment in `e`. |
| `ProcEntry` | `procedure ProcEntry(var e: Environment);` | Saves the environment in `e` and sets the IEEE default environment (call on entry to a numeric routine). |
| `ProcExit` | `procedure ProcExit(e: Environment);` | Restores environment `e`, then signals the exceptions that were raised since `ProcEntry` (call on exit). |
| `GetHaltVector` | `function GetHaltVector: longint;` | Returns the address of the halt handler. |
| `SetHaltVector` | `procedure SetHaltVector(v: longint);` | Sets the halt handler address to `v`. |

### Comparison Routine

| Routine | Signature | Description |
|---|---|---|
| `Relation` | `function Relation(x, y: extended): RelOp;` | Returns the relation that holds in `x Relation y`: `GreaterThan`, `LessThan`, `EqualTo`, or `Unordered` (when either is a NaN). |

### Runtime Support Entry Points

`SANELibAsm.obj` also defines these Pascal runtime entry points. Code compiled
with `{$M+}` calls them for the standard functions and for reading and
writing floating-point values. They have no Pascal declarations.

| Entry points | Purpose |
|---|---|
| `%_SIN`, `%_COS`, `%_ARCTAN`, `%_EXP`, `%_LN` | Standard Pascal functions `Sin`, `Cos`, `ArcTan`, `Exp`, `Ln` |
| `%%_TRUNC`, `%%_ROUND` | `Trunc` and `Round` of floating-point values |
| `%R_SGL`, `%R_DBL`, `%R_COMP`, `%R_EXT`, `F32%%R_R` | `Read` of `real`, `double`, `comp` and `extended` values |
| `%W_E_SGL`, `%W_E_DBL`, `%W_E_COM`, `%W_E_EXT`, `%SGLE2` | `Write` in exponential (`E`) form |
| `%W_F_SGL`, `%W_F_DBL`, `%W_F_COM`, `%W_F_EXT`, `%SGLF2` | `Write` in fixed-point (`F`, `x:w:d`) form |

These modules call the text-I/O runtime (`%_EOF`, `%_EOLN`, `%_IORES`,
`%_SETIOR`, `%_BACKUP`, `%W_STR`, `%R_C`), so a program needs the Pascal I/O
runtime as well.
