Boot volume for Workshop 3.9, the Lisa Workshop release most commonly used to
develop Macintosh applications on the Lisa.  Use it with:
    LISA_BOOT=/path/to/LisaPascalCrossCompiler/libs/workshop3.9 pascal/lpc.py MYPROG
(the default boot volume is libs/workshop3.0).  See LIBRARIES.md and the
per-library *.md files in this folder for full unit and routine signatures,
and for what changed from Workshop 3.0.

From a dump of lisaem-profile-5MB-FreshInstallOf-Workshop3.9.image (a LisaEm
ProFile image of a fresh Workshop 3.9 install), copied unchanged (only the
extension is written in lowercase, .obj):
  INTRINSIC.LIB   (the dump's Intrinsic.Lib)
  ObjIOLib.obj  iospaslib.obj  Sys1Lib.obj  IOSFPLIB.obj  Sys2Lib.obj
  PRLib.obj  SUlib.obj
  SYSCALL.obj  PASLIBCALL.obj  OEMSYSCALL.obj
                  (the dump's SysCall.Obj, PasLibCall.Obj, OEMSyscall.Obj)
  OBJ/SANELIB.obj  OBJ/SANELIBASM.obj
                  (the dump's OBJ/SANELIB.OBJ and OBJ/SANELIBASM.OBJ)
Not kept: the dump's INTRFC/SANELIB.TEXT, the interface source of the SANE
unit (its interface is embedded in OBJ/SANELIB.obj, and the same file is
for-macintosh/lib/intrfc/SANELib.text).
Not found in the dump: *IUPASLIB.OBJ, LCORBGLIB.OBJ, QPLIB.OBJ, TKLIB.OBJ,
TK2LIB.OBJ.  INTRINSIC.LIB still lists their units; for those, use
libs/workshop3.0.

Compared with libs/workshop3.0:
  * ObjIOLib, Sys1Lib, IOSFPLIB, Sys2Lib, PRLib, SUlib, SYSCALL and
    PASLIBCALL are byte-for-byte identical.
  * iospaslib.obj is an updated build (PaslibVersion 1106 instead of 1105):
    BlkIOIntr gains the globals haltaddress and fpcb and the function
    %%%zenviron.  INTRINSIC.LIB differs only in the matching global and
    segment sizes.  See IOSPASLIB.md.
  * New: OEMSYSCALL.obj, a plain unit (like SYSCALL.obj) with OEM volume
    utilities and password-protected file calls.  See OEMSYSCALL.md.
  * New: the SANE numerics unit for Macintosh programs, compiled with {$M+}
    (its code uses the Macintosh _FP68K and _Elems68K traps).  Its interface
    needs the extended, double and comp types, which this project's
    compiler (based on Workshop 3.0) doesn't support yet.  See SANELIB.md.

Library files with embedded interface text (usable by USES through
INTRINSIC.LIB):
  Sys1Lib, Sys2Lib, SUlib, iospaslib, IOSFPLIB, PRLib, ObjIOLib.
SYSCALL.obj, PASLIBCALL.obj, OEMSYSCALL.obj and OBJ/SANELIB.obj are plain
unit files: they are not in INTRINSIC.LIB, and a program names them with
{$U ...}, e.g. {$U SysCall.obj}, which is looked up here when it is not in
the current directory.

SYSTEM.UNPACK: the pack table for packed code (a PackTable block, 520 bytes),
from the boot volume of the same image (the dump's file is 1024 bytes: the
same 520 bytes, identical to libs/workshop3.0/SYSTEM.UNPACK, padded to two
blocks).  Used by linker/lisalinker.py -p and linker/lisapack.py; see
linker/README.md.

Removed from the dump, because they are not libraries: the Workshop tools
(PASCAL, CODE, LINKER, ASSEMBLER, EDITOR, RMAKER, MACCOM, Transfer,
IUManager, PortConfig, SHELL.WORKSHOP), the Lisa OS and its drivers
(system.*), printer drivers, fonts, error-message files, MAC.BOOT, help and
menu text files, and the {T11} desktop tool.  They are still in the image.
