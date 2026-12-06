# `MEMTYPES` (`obj/MemTypes.obj`) — Basic Memory Types

[Back to Library Index](LIBRARIES.md)

The basic data types every Macintosh interface uses: `SignedByte`, `Byte`, `Ptr`, `Handle`, `ProcPtr`, `Fixed`, `Str255`, `StringPtr`, `StringHandle`. It has no routines and no code.

- **Interface file**: `for-macintosh/lib/obj/MemTypes.obj` (Macintosh Pascal unit `MemTypes`; the interface text is embedded in it)
- **Code**: none (types only)
- **Contents**: 0 procedures and functions

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes;
```

Link with Apple's `Example/MinLink` list (or a larger one), which includes the run time:

```sh
python3 for-macintosh/macbuild.py -l Example/MinLink Example/MyProg
```

## Constants, Types and Variables

```pascal
TYPE

   SignedByte   = -128..127;
   Byte         = 0..255;
   Ptr          = ^SignedByte;
   Handle       = ^Ptr;
   ProcPtr      = Ptr;
   Fixed        = LongInt;

   Str255       =  String[255];
   StringPtr    = ^Str255;
   StringHandle = ^StringPtr;
```
