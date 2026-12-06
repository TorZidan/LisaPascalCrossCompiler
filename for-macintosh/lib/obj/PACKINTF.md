# `PACKINTF` (`obj/PackIntf.obj`) — Packages

[Back to Library Index](LIBRARIES.md)

The standard packages in the System file: the Disk Initialization Package, the Standard File Package (the Open and Save dialogs), the International Utilities Package and the Binary-Decimal Conversion Package.

- **Interface file**: `for-macintosh/lib/obj/PackIntf.obj` (Macintosh Pascal unit `PackIntf`; the interface text is embedded in it)
- **Code**: no inline traps; the others are in `obj/PackTraps.obj`
- **Contents**: 23 procedures and functions; uses `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf} OSIntf,
     {$U Obj/ToolIntf} ToolIntf,
     {$U Obj/PackIntf} PackIntf;
```

Link with Apple's `Example/MinLink` list (or a larger one), which includes `obj/PackTraps`:

```sh
python3 for-macintosh/macbuild.py -l Example/MinLink Example/MyProg
```

## Constants, Types and Variables

```pascal
CONST

   putDlgID = -3999;

   putSave = 1;
   putCancel = 2;
   putEject = 5;
   putDrive = 6;
   putName = 7;

   getDlgID = -4000;

   getOpen = 1;
   getCancel = 3;
   getEject = 5;
   getDrive = 6;
   getNmList = 7;
   getScroll = 8;

TYPE

   SFReply = RECORD
               good: BOOLEAN;
               copy: BOOLEAN;
               fType: OsType;
               vRefNum: INTEGER;
               version: INTEGER;
               fName: String[63];
             END;
   SFTypeList = ARRAY[0..3] OF OSType;

CONST

   currSymLead = 16;
   currNegSym = 32;
   currTrailingZ = 64;
   currLeadingZ = 128;

   MDY = 0;
   DMY = 1;
   YMD = 2;

   dayLdingZ = 32;
   mntLdingZ = 64;
   century = 128;

   secLeadingZ = 32;
   minLeadingZ = 64;
   hrLeadingZ = 128;

   verUS         = 0;
   verFrance     = 1;
   verBritain    = 2;
   verGermany    = 3;
   verItaly      = 4;
   verNetherlands   = 5;
   verBelgiumLux    = 6;
   verSweden        = 7;
   verSpain         = 8;
   verDenmark       = 9;
   verPortugal      = 10;
   verFrCanada      = 11;
   verNorway        = 12;
   verIsrael        = 13;
   verJapan         = 14;
   verAustralia     = 15;
   verArabia        = 16;
   verFinland       = 17;
   verFrSwiss       = 18;
   verGrSwiss       = 19;
   verGreece        = 20;
   verIceland       = 21;
   verMalta         = 22;
   verCyprus        = 23;
   verTurkey        = 24;
   verYugoslavia    = 25;

TYPE

   intl0Hndl = ^intl0Ptr;
   intl0Ptr = ^intl0REc;
   intl0Rec = PACKED RECORD
       decimalPt: char;
       thousSep: char;
       listSep: char;
       currSym1: char;
       currSym2: char;
       currSym3: char;
       currFmt: Byte;
       dateOrder: Byte;
       shrtDateFmt: Byte;
       dateSep: char;
       timeCycle: Byte;
       timeFmt: Byte;
       mornStr: PACKED ARRAY[1..4] OF char;
       eveStr: PACKED ARRAY[1..4] OF char;
       timeSep: char;
       time1Suff: char;
       time2Suff: char;
       time3Suff: char;
       time4Suff: char;
       time5Suff: char;
       time6Suff: char;
       time7Suff: char;
       time8Suff: char;
       metricSys: Byte;
       intl0Vers: INTEGER;
     END;

   intl1Hndl = ^intl1Ptr;
   intl1Ptr = ^intl1REc;
   intl1Rec = PACKED RECORD
       days: ARRAY[1..7] OF String[15];
       months: ARRAY[1..12] OF String[15];
       suppressDay: Byte;
       lngDateFmt: Byte;
       dayLeading0: Byte;
       abbrLen: Byte;
       st0: PACKED ARRAY[1..4] OF char;
       st1: PACKED ARRAY[1..4] OF char;
       st2: PACKED ARRAY[1..4] OF char;
       st3: PACKED ARRAY[1..4] OF char;
       st4: PACKED ARRAY[1..4] OF char;
       intl1Vers: INTEGER;
       localRtn: INTEGER;

     END;

   DateForm = (shortDate, longDate, abbrevDate);
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `DILoad` | `PROCEDURE DILoad;` | `PackTraps.obj` | Disk Initialization Package: reads it into memory and keeps it there (before ejecting the system disk). |
| `DIUnLoad` | `PROCEDURE DIUnLoad;` | `PackTraps.obj` | Disk Initialization Package: makes its code purgeable. |
| `DIBadMount` | `FUNCTION DIBadMount(where: Point; evtMessage: LongInt) : INTEGER;` | `PackTraps.obj` | Disk Initialization Package: shows the dialog for an unreadable disk (`evtMessage` of a disk-inserted event at `where`) and offers to initialize it; returns an error code. |
| `DIFormat` | `FUNCTION DIFormat(drvNum: INTEGER) : OsErr;` | `PackTraps.obj` | Disk Initialization Package: formats the disk in drive `drvNum`. |
| `DIVerify` | `FUNCTION DIVerify(drvNum: INTEGER) : OsErr;` | `PackTraps.obj` | Disk Initialization Package: verifies the format of the disk in drive `drvNum`. |
| `DIZero` | `FUNCTION DIZero(drvNum: INTEGER; volName: Str255) : OsErr;` | `PackTraps.obj` | Disk Initialization Package: writes an empty file directory, named `volName`, on the disk in drive `drvNum`. |
| `SFPutFile` | `PROCEDURE SFPutFile(where: Point; prompt: Str255; origName: Str255; dlgHook: ProcPtr; VAR reply: SFReply);` | `PackTraps.obj` | Standard File Package: shows the "Save" dialog at `where` with `prompt` and default name `origName`; returns the user's choice in `reply`. |
| `SFPPutFile` | `PROCEDURE SFPPutFile(where: Point; prompt: Str255; origName: Str255; dlgHook: ProcPtr; VAR reply: SFReply; dlgID: INTEGER; filterProc: ProcPtr);` | `PackTraps.obj` | Standard File Package: like SFPutFile, with a custom dialog `dlgID` and filter `filterProc`. |
| `SFGetFile` | `PROCEDURE SFGetFile(where: Point; prompt: Str255; fileFilter: ProcPtr; numTypes: INTEGER; typeList: SFTypeList; dlgHook: ProcPtr; VAR reply: SFReply);` | `PackTraps.obj` | Standard File Package: shows the "Open" dialog at `where`, listing the files of the `numTypes` types in `typeList` (filtered by `fileFilter`); returns the user's choice in `reply`. |
| `SFPGetFile` | `PROCEDURE SFPGetFile(where: Point; prompt: Str255; fileFilter: ProcPtr; numTypes: INTEGER; typeList: SFTypeList; dlgHook: ProcPtr; VAR reply: SFReply; dlgID: INTEGER; filterProc: ProcPtr);` | `PackTraps.obj` | Standard File Package: like SFGetFile, with a custom dialog `dlgID` and filter `filterProc`. |
| `IUGetIntl` | `FUNCTION IUGetIntl(theID: INTEGER) : Handle;` | `PackTraps.obj` | International Utilities Package: returns a handle to international resource `theID` (0: number and date formats, 1: names of days and months). |
| `IUSetIntl` | `PROCEDURE IUSetIntl(refNum: INTEGER; theID: INTEGER; intlParam: Handle);` | `PackTraps.obj` | International Utilities Package: stores international resource `theID` from `intlParam` in resource file `refNum`. |
| `IUDateString` | `PROCEDURE IUDateString(dateTime: LongInt; longFlag: DateForm; VAR result: Str255);` | `PackTraps.obj` | International Utilities Package: returns in `result` date `dateTime` in the form `longFlag` (short, long or abbreviated). |
| `IUDatePString` | `PROCEDURE IUDatePString(dateTime: LongInt; longFlag: DateForm; VAR result: Str255; intlParam: Handle);` | `PackTraps.obj` | International Utilities Package: like IUDateString, with the formats of resource `intlParam`. |
| `IUTimeString` | `PROCEDURE IUTimeString(dateTime: LongInt; wantSeconds: BOOLEAN; VAR result: Str255);` | `PackTraps.obj` | International Utilities Package: returns in `result` the time of `dateTime`, with seconds if `wantSeconds`. |
| `IUTimePString` | `PROCEDURE IUTimePString(dateTime: LongInt; wantSeconds: BOOLEAN; VAR result: Str255; intlParam: Handle);` | `PackTraps.obj` | International Utilities Package: like IUTimeString, with the formats of resource `intlParam`. |
| `IUMetric` | `FUNCTION IUMetric: BOOLEAN;` | `PackTraps.obj` | International Utilities Package: returns TRUE if the metric system is used. |
| `IUCompString` | `FUNCTION IUCompString(aStr, bStr: Str255) : INTEGER;` | `PackTraps.obj` | International Utilities Package: compares two strings by the international sort order; returns -1, 0 or 1. |
| `IUEqualString` | `FUNCTION IUEqualString(aStr, bStr: Str255) : INTEGER;` | `PackTraps.obj` | International Utilities Package: returns 0 if the two strings are equal (ignoring diacriticals and case), else 1. |
| `IUMagString` | `FUNCTION IUMagString(aPtr, bPtr: Ptr; aLen, bLen: INTEGER) : INTEGER;` | `PackTraps.obj` | International Utilities Package: compares `aLen` bytes at `aPtr` with `bLen` bytes at `bPtr` by the international sort order; returns -1, 0 or 1. |
| `IUMagIDString` | `FUNCTION IUMagIDString(aPtr, bPtr: Ptr; aLen, bLen: INTEGER) : INTEGER;` | `PackTraps.obj` | International Utilities Package: like IUMagString, returning 0 if the texts are equal, else 1. |
| `StringToNum` | `PROCEDURE StringToNum(theString: Str255; VAR theNum: LongInt);` | `PackTraps.obj` | Binary-Decimal Conversion Package: returns in `theNum` the long integer written in `theString`. |
| `NumToString` | `PROCEDURE NumToString(theNum: LongInt; VAR theString: Str255);` | `PackTraps.obj` | Binary-Decimal Conversion Package: returns in `theString` the decimal form of `theNum`. |
