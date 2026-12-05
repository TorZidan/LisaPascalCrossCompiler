# `OEMSYSCALL` (`OEMSYSCALL.obj`) — OEM Volume Utilities and Password-Protected File Calls

[Back to Library Index](LIBRARIES.md)

Extra Lisa OS calls that Apple shipped for OEM and third-party developers. The volume routines eject, scavenge, initialize and verify a volume. The secure-file routines create, delete, open and rename password-protected files, and verify or change their passwords. The unit is new in Workshop 3.9; the Workshop 1.0, 2.0 and 3.0 libraries in this repository have no equivalent.

- **Object file**: `libs/workshop3.9/OEMSYSCALL.obj` (Plain unit (`.obj`); the Workshop 3.9 disk calls it `OEMSyscall.Obj`)
- **Contents**: 1 unit, 10 top-level procedures (plus 1 private helper module)

## Importing and Linking

```pascal
USES {$U SysCall.obj} SysCall, {$U OEMSysCall.obj} OEMSysCall;
```

```sh
LISA_BOOT=libs/workshop3.9 pascal/lpc.py --link=IOSPASLIB,OEMSYSCALL,SYSCALL MYPROG
```

`OEMSysCall` is a plain unit file like `SysCall`. It is not registered in
`INTRINSIC.LIB`, so name its file with `{$U ...}`. Its routines need nothing
beyond `IOSPASLIB`: every external it references (`FS_UTILITY`, `LOOKUP`,
`UNITIO`, `MAKE_SECURE`, `OPEN_SECURE`, `%_CAT`, `%_SRCHK`, ...) is defined in
`iospaslib.obj`.

The interface also names `{$U Psyscall.Obj} psyscall`, a private Lisa OS unit
that is not on the Workshop 3.9 disk. This project's compiler compiles a
program that uses `OEMSysCall` against this folder without it, and links it
with the command above (tested).

## Units in This Library

| Unit | 8-Char Symbol | `USES` Dependencies | Routines | Summary |
|---|---|---|---|---|
| [`OEMSysCall`](#unit-oemsyscall) | `OEMSYSCA` | `SysCall`, `psyscall` | 10 | Lisa OS volume utilities (eject, scavenge, initialize, verify) and password-protected ("secure") file operations, each reporting its OS error code in `errnum`. |

---

## Unit OEMSysCall

Lisa OS volume utilities (eject, scavenge, initialize, verify) and password-protected ("secure") file operations, each reporting its OS error code in `errnum`.

- **Import**: `USES {$U SysCall.obj} SysCall, {$U OEMSysCall.obj} OEMSysCall;`
- **Unit kind**: regular unit (`OEMSYSCA`, no globals)
- **Interface dependencies**: `SysCall` (types `e_name`, `pathname`, `mset`), `psyscall`

All routines return `0` in `errnum` on success and a Lisa OS error code
otherwise (see the Workshop's `OSERRS.ERR`). The types are those of
[`SysCall`](SYSCALL.md): `e_name` is `STRING[32]`, `pathname` is `STRING[255]`,
`mset` is the access-mode set used by `SysCall.Open`.

### Volume Utilities

These routines take a device name (`devname`), look up the device, and call the OS
file-system utility (`FS_UTILITY`) or unit-I/O (`UNITIO`) entry points.

| Routine | Signature | Description |
|---|---|---|
| `EJECTVOL` | `procedure EJECTVOL(var errnum: integer; devname: e_name);` | Ejects the disk mounted in device `devname`. |
| `SCAVENGEVOL` | `procedure SCAVENGEVOL(var errnum: integer; devname: e_name);` | Runs the file-system scavenger (consistency check and repair) on the volume in device `devname`. |
| `INIT_VOL` | `procedure INIT_VOL(var errnum: integer; devname: e_name; volname: e_name; password: e_name);` | Initializes (formats and creates an empty file system on) the volume in device `devname`, naming it `volname` with volume password `password`. Erases the disk. |
| `VERIFYVOL` | `procedure VERIFYVOL(var errnum: integer; sourcedev: e_name; destdev: e_name; buffaddr: longint; buffsize: longint);` | Verifies the volume in `destdev` against the one in `sourcedev` (for example after a disk copy), reading blocks through the caller-supplied buffer at address `buffaddr` of `buffsize` bytes. |

### Password-Protected ("Secure") Files

Each routine is a thin wrapper around the Lisa OS call of the same purpose
(`MAKE_SECURE`, `KILL_SECURE`, `OPEN_SECURE`, `RENAME_SECURE`,
`VERIFY_PASSWORD`, `CHANGE_PASSWORD`). Apart from the password, they work like
the matching `SysCall` routines (`Make_File`, `Kill_Object`, `Open`,
`Rename_Entry`).

| Routine | Signature | Description |
|---|---|---|
| `MAKESECURE` | `procedure MAKESECURE(var errnum: integer; var path: pathname; var passwd: e_name);` | Creates file `path` protected by password `passwd`. |
| `KILLSECURE` | `procedure KILLSECURE(var errnum: integer; var path: pathname; var passwd: e_name);` | Deletes password-protected file `path`, given its password `passwd`. |
| `OPENSECURE` | `procedure OPENSECURE(var errnum: integer; var path: pathname; var refnum: integer; manip: mset; var passwd: e_name);` | Opens password-protected file `path` with access modes `manip`, given its password `passwd`, and returns its OS reference number in `refnum` (use it with the `SysCall` read, write and close routines). |
| `RENAMESECURE` | `procedure RENAMESECURE(var errnum: integer; var path: pathname; var newname: e_name; var passwd: e_name);` | Renames password-protected file `path` to `newname`, given its password `passwd`. |
| `VERIFYPASSWORD` | `procedure VERIFYPASSWORD(var errnum: integer; var path: pathname; var passwd: e_name);` | Checks whether `passwd` is the password of file `path`; `errnum` is `0` if it is. |
| `CHANGEPASSWORD` | `procedure CHANGEPASSWORD(var errnum: integer; var path: pathname; var oldpasswd: e_name; var newpasswd: e_name);` | Changes the password of file `path` from `oldpasswd` to `newpasswd`. |

### Object File Contents

| Module | Code bytes | Calls |
|---|---|---|
| `GETDEVIC` (private, entry `$1000000`) | 140 | `FS_UTILI` |
| `EJECTVOL` | 174 | `LOOKUP`, `FS_UTILI`, `%_CAT` |
| `SCAVENGE` | 172 | `LOOKUP`, `FS_UTILI`, `%_CAT` |
| `INIT_VOL` | 426 | `GETDEVIC`, `LOOKUP`, `FS_UTILI`, `UNITIO`, `%_CAT`, `%_SRCHK` |
| `VERIFYVO` | 656 | `GETDEVIC`, `LOOKUP`, `UNITIO`, `%_CAT`, `%_SRCHK`, `%I_DIV4` |
| `MAKESECU` | 44 | `MAKE_SEC` |
| `KILLSECU` | 44 | `KILL_SEC` |
| `OPENSECU` | 74 | `OPEN_SEC`, `%_ADJ` |
| `RENAMESE` | 48 | `RENAME_S` |
| `VERIFYPA` | 44 | `VERIFY_P` |
| `CHANGEPA` | 48 | `CHANGE_P` |

The descriptions above are based on the routine names, the interface text
embedded in the object file, and the OS entry points each module calls. Apple
documentation for this unit has not been found yet.
