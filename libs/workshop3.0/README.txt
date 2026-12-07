Boot volume for Workshop 3.0 - the default (LISA_BOOT overrides it).
See LIBRARIES.md and the per-library *.md files in this folder for full unit,
procedure/function, and Clascal class/method signatures.

From a Workshop 3.0 disk dump, copied unchanged (only the extension is
written in lowercase, .obj):
  INTRINSIC.LIB   (identical to the dump's Intrinsic.Lib)
  ObjIOLib.obj  iospaslib.obj  Sys1Lib.obj  IOSFPLIB.obj  Sys2Lib.obj
  PRLib.obj  SUlib.obj  LCORBGLIB.obj
Not found in the dump: *IUPASLIB.OBJ.

The Lisa ToolKit, from the Pascal Workshop 3.0 floppy disks, copied unchanged
(TKLIB and TK2LIB replace the dump's code-only copies, which a ToolKit
application can't be compiled against or linked with):
  TKLIB.obj  TK2LIB.obj
                  (Disk 8's TKLIB.Obj and TK2LIB.Obj; the units UObject,
                  UDraw, UABC and UDialog, UText, UTKUniversalText)
  QPLIB.obj       (Disk 9's QPlib.Obj, the QuickPort library: the units
                  UQPGraph, UQPPrint, UStdTerm, UVT100, USoroc; it replaces
                  the dump's code-only copy too)
  QP/Hardware.obj  QP/UQPortCall.obj  QP/UQPortGraph.obj  QP/UQuickPort.obj
  QP/UQPortVT100.obj  QP/UQPortSoroc.obj
                  (Disk 9's QP/*.Obj: QuickPort's plain unit files. A
                  QuickPort program names them with {$U QP/UQPortGraph} and
                  so on, and links QP/UQuickPort, QP/UQPortGraph,
                  QP/UQPortVT100 and QP/UQPortSoroc, as Apple's QP/Make does;
                  both are looked up here when not in the current directory)

Written for this project (not Apple's file):
  TK/PABC.TEXT    the ToolKit's generic phrases, which a ToolKit
                  application's phrase file includes with $-#BOOT-TK/PABC
                  (alert/alert.py finds it here). It replaces Apple's
                  LIBTK/PABC.TEXT (Workshop 3.0 Disk 9): same phrase and
                  command numbers, new alert wording; see the file itself.
  QP/QPPHRASE.TEXT the source of a QuickPort application's phrase file
                  (alert/alert.py $LISA_BOOT/QP/QPPHRASE.TEXT '{T<number>}').
                  It replaces Apple's ready-made QP/PHRASE (Disk 9): the same
                  phrase numbers, menus and command numbers, new alert
                  wording; see the file itself.

Library files with embedded interface text (usable by USES through
INTRINSIC.LIB):
  Sys1Lib, Sys2Lib, SUlib, iospaslib, IOSFPLIB, PRLib, ObjIOLib, TKLIB,
  TK2LIB, QPLIB.
LCORBGLIB contains code only (no InterfLoc block): it is used for linking,
not for compiling.

Also SYSCALL.obj and PASLIBCALL.obj, the plain unit files of Workshop 3.0 (the
dump's SysCall.Obj and PasLibCall.Obj): they are not in INTRINSIC.LIB, and a
program names them with {$U SysCall.obj}, which is looked up here when it is
not in the current directory.

SYSTEM.UNPACK: the pack table for packed code (a PackTable block, 520 bytes),
from the boot volume of lisaem-profile-5MB-FreshInstallOf_PascalWorkshop3.0.dc42
(a LisaEm ProFile image of a fresh Pascal Workshop 3.0 install).  Used by
linker/lisalinker.py -p and linker/lisapack.py; see linker/README.md.
