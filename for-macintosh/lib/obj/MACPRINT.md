# `MACPRINT` (`obj/MacPrint.obj`) — Printing Manager

[Back to Library Index](LIBRARIES.md)

The Printing Manager: print records, the Page Setup and Print dialogs, printing documents and pages through a printing grafPort, spool files, and the low-level printer driver calls.

- **Interface file**: `for-macintosh/lib/obj/MacPrint.obj` (Macintosh Pascal unit `MacPrint`; the interface text is embedded in it)
- **Code**: no inline traps; the others are in `obj/PrLink.obj`
- **Contents**: 41 procedures and functions; uses `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf} OSIntf,
     {$U Obj/ToolIntf} ToolIntf,
     {$U Obj/MacPrint} MacPrint;
```

Link with Apple's `Example/PrintLink` list (or a larger one), which includes `obj/PrLink`:

```sh
python3 for-macintosh/macbuild.py -l Example/PrintLink Example/MyProg
```

## Constants, Types and Variables

```pascal
CONST
   iPrPgFract  = 120;

   iPrPgFst = 1;
   iPrPgMax = 9999;

   iPrRelease = 3;
   iPfMaxPgs  = 128;

   iPrBitsCtl = 4;
   lScreenBits= $00000000;
   lPaintBits = $00000001;
   lHiScreenBits= $00000010;
   lHiPaintBits = $00000011;
   iPrIOCtl   = 5;
   iPrEvtCtl  = 6;
   lPrEvtAll  = $0002FFFD;
   lPrEvtTop  = $0001FFFD;
   iPrDevCtl  = 7;
   lPrReset   = $00010000;
   lPrPageEnd = $00020000;
   lPrLineFeed= $00030000;
   lPrLFSixth = $0003FFFF;
   lPrLFEighth= $0003FFFE;
   iFMgrCtl   = 8;

   iMemFullErr = -108;
   iPrAbort    = 128;
   iIOAbort    = -27;

   pPrGlobals  = $00000944;
   bDraftLoop  = 0;
   bSpoolLoop  = 1;
   bUser1Loop  = 2;
   bUser2Loop  = 3;

   bDevCItoh = 1;  iDevCItoh = $0100;
   bDevDaisy = 2;  iDevDaisy = $0200;
   bDevLaser = 3;  iDevLaser = $0300;

TYPE

   TPRect   =  ^Rect;
   TPBitMap =  ^BitMap;

   TPrVars = RECORD
      iPrErr:     Integer;
      bDocLoop:   SignedByte;

      bUser1:     SignedByte;
      lUser1:     LongInt;
      lUser2:     LongInt;
      lUser3:     LongInt;
   END;
   TPPrVars = ^TPrVars;

   TPrInfo = RECORD
      iDev:       Integer;
      iVRes:      Integer;
      iHRes:      Integer;
      rPage:      Rect;
   END;
   TPPrInfo = ^TPrInfo;

   TFeed = ( feedCut, feedFanfold, feedMechCut, feedOther );

   TPrStl = RECORD
      wDev:       Integer;

      iPageV:     Integer;
      iPageH:     Integer;
      bPort:      SignedByte;
      feed:       TFeed;
   END;
   TPPrStl = ^TPrStl;

   TScan =
      ( scanTB,  scanBT, scanLR, scanRL );

   TPrXInfo = RECORD
      iRowBytes:  Integer;
      iBandV:     Integer;
      iBandH:     Integer;
      iDevBytes:  Integer;
      iBands:     Integer;

      bPatScale:  SignedByte;
      bULThick:   SignedByte;
      bULOffset:  SignedByte;
      bULShadow:  SignedByte;

      scan:       TScan;
      bXInfoX:    SignedByte;
   END;
   TPPrXInfo = ^TPrXInfo;

   TPrJob = RECORD
      iFstPage:   Integer;
      iLstPage:   Integer;
      iCopies:    Integer;
      bJDocLoop:  SignedByte;
      fFromUsr:   Boolean;
      pIdleProc:  ProcPtr;
      pFileName:  StringPtr;
      iFileVol:   Integer;
      bFileVers:  SignedByte;
      bJobX:      SignedByte;
   END;
   TPPrJob = ^TPrJob;

   TPrint = RECORD
      iPrVersion: Integer;
      PrInfo:     TPrInfo;
      rPaper:     Rect;
      PrStl:      TPrStl;
      PrInfoPT:   TPrInfo;
      PrXInfo:    TPrXInfo;
      PrJob:      TPrJob;

      PrintX:     Array[1..19]of Integer;
   END;
   TPPrint = ^TPrint;
   THPrint = ^TPPrint;

   TPrPort =  RECORD
      GPort:      GrafPort;
      GProcs:     QDProcs;

      lGParam1:   LongInt;
      lGParam2:   LongInt;
      lGParam3:   LongInt;
      lGParam4:   LongInt;

      fOurPtr:    Boolean;
      fOurBits:   Boolean;
   END;
   TPPrPort = ^TPrPort;

   TPrStatus = RECORD
      iTotPages:  Integer;
      iCurPage:   Integer;
      iTotCopies: Integer;
      iCurCopy:   Integer;
      iTotBands:  Integer;
      iCurBand:   Integer;
      fPgDirty:   Boolean;
      fImaging:   Boolean;
      hPrint:     THPrint;
      pPrPort:    TPPrPort;
      hPic:       PicHandle;
   END;
   TPPrStatus = ^TPrStatus;

   TPfPgDir =  RECORD
      iPages:     Integer;
      lPgPos:     ARRAY [0..iPfMaxPgs] OF LongInt;
   END;
   TPPfPgDir = ^TPfPgDir;
   THPfPgDir = ^TPPfPgDir;

   TPfHeader =  RECORD
      Print:      TPrint;
      PfPgDir:    TPfPgDir;
   END;
   TPPfHeader = ^TPfHeader;
   THPfHeader = ^TPPfHeader;

   TPrDlg = RECORD
      Dlg:        DialogRecord;
      pFltrProc:  ProcPtr;
      pItemProc:  ProcPtr;
      hPrintUsr:  THPrint;
      fDoIt:      Boolean;
      fDone:      Boolean;
      lUser1:     LongInt;
      lUser2:     LongInt;
      lUser3:     LongInt;
      lUser4:     LongInt;

   END;
   TPPrDlg = ^TPrDlg;

CONST

   iIOBufBytes= 522;
   iIOBlkBytes= 512;

   lPStrType = $53545220;
   iPStrRFil = $E000;
   iPStrPFil = $E001;

   lPrintType = $50524543;
   iPrintDef = 0;
   iPrintLst = 1;
   iPrintDrvr= 2;
   iPrintPSiz= 3;
   iMyPrDrvr = $E000;

   lPfType     = $5046494C;
   lPfSig      = $50535953;
   iPfIcon     = 140;

   lPrType     = $4150504C;
   lPrSig      = $50535953;
   iPrIcon     = 138;

   sPrDrvr    = '.Print';
   iPrDrvrID  = 2;
   iPrDrvrRef = $FFFD;
   iPrDrvrDev = $FD00;

   iOK = 1;  iCancel = 2;
   iPrStlDlg= $E000;
   iPrJobDlg= $E001;
   iPrCfgDlg= $E002;
   iPgFeedAx= $E00A;
   iPicSizAx= $E00B;
   iIOAbrtAx= $E00C;

   bETX = 3; bBS = 8; bHTab = 9; bLF = 10; bCR = 13; bSO = 14; bSI = 15; bESC = 27;

TYPE

   TN    =  0..15;
   TWord = PACKED RECORD
      CASE Integer OF
         0: ( c1, c0: Char );
         1: ( b1, b0: SignedByte );
         2: ( usb1, usb0: Byte );
         3: ( n3, n2, n1, n0: TN );
         4: ( f15, f14, f13, f12, f11, f10, f9, f8, f7, f6, f5, f4, f3, f2, f1, f0: Boolean );
         5: ( i0: Integer );
   END;
   TLong = RECORD
      CASE Integer OF
         0: ( w1, w0: TWord );
         1: ( l0: LongInt );
         2: ( p0: Ptr );
         3: ( h0: Handle );
         4: ( pt: Point );
   END;
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it; "not in `lib/obj`" marks a routine that none of the supplement's libraries define (an internal of the printer driver: a program cannot link with it).

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `PrOpen` | `PROCEDURE PrOpen;` | `PrLink.obj` | Opens the Printing Manager: the current printer's resource file and driver. Call before printing. |
| `PrClose` | `PROCEDURE PrClose;` | `PrLink.obj` | Closes the Printing Manager (the printer resource file). |
| `PrintDefault` | `PROCEDURE PrintDefault(hPrint: THPrint);` | `PrLink.obj` | Fills print record `hPrint` with the default values for the current printer. |
| `PrValidate` | `FUNCTION PrValidate(hPrint: THPrint) : Boolean;` | `PrLink.obj` | Checks print record `hPrint` against the current printer, correcting it; returns TRUE if it changed. |
| `PrStlDialog` | `FUNCTION PrStlDialog(hPrint: THPrint) : Boolean;` | `PrLink.obj` | Shows the "Page Setup" (style) dialog for `hPrint`; returns TRUE if the user confirmed. |
| `PrJobDialog` | `FUNCTION PrJobDialog(hPrint: THPrint) : Boolean;` | `PrLink.obj` | Shows the "Print" (job) dialog for `hPrint`; returns TRUE if the user confirmed. |
| `PrJobMerge` | `PROCEDURE PrJobMerge(hPrintSrc, hPrintDst: THPrint);` | `PrLink.obj` | Copies the job information (copies, page range, ...) of `hPrintSrc` into `hPrintDst`. |
| `PrOpenDoc` | `FUNCTION PrOpenDoc(hPrint: THPrint; pPrPort: TPPrPort; pIOBuf: Ptr) : TPPrPort;` | `PrLink.obj` | Starts printing a document with print record `hPrint`; returns the printing grafPort. |
| `PrCloseDoc` | `PROCEDURE PrCloseDoc(pPrPort: TPPrPort);` | `PrLink.obj` | Ends printing the document opened with PrOpenDoc. |
| `PrOpenPage` | `PROCEDURE PrOpenPage(pPrPort: TPPrPort; pPageFrame: TPRect);` | `PrLink.obj` | Starts a new page (`pPageFrame`: scaling rectangle, NIL for none). |
| `PrClosePage` | `PROCEDURE PrClosePage(pPrPort: TPPrPort);` | `PrLink.obj` | Ends the current page. |
| `PrPicFile` | `PROCEDURE PrPicFile(hPrint: THPrint; pPrPort: TPPrPort; pIOBuf: Ptr; pDevBuf: Ptr; VAR PrStatus: TPrStatus);` | `PrLink.obj` | Prints the spool file made by draft-less printing ("spool" mode), with `PrStatus` for progress. |
| `PrError` | `FUNCTION PrError: Integer;` | `PrLink.obj` | Returns the result code of the last Printing Manager call. |
| `PrSetError` | `PROCEDURE PrSetError(iErr: Integer);` | `PrLink.obj` | Sets the Printing Manager result code (e.g. to cancel printing with iPrAbort). |
| `PrDrvrOpen` | `PROCEDURE PrDrvrOpen;` | `PrLink.obj` | Low-level printing: opens the printer driver. |
| `PrDrvrClose` | `PROCEDURE PrDrvrClose;` | `PrLink.obj` | Low-level printing: closes the printer driver. |
| `PrCtlCall` | `PROCEDURE PrCtlCall(iWhichCtl: Integer; lParam1, lParam2, lParam3: LongInt);` | `PrLink.obj` | Low-level printing: sends control call `iWhichCtl` with three parameters to the printer driver (bitmap, text streaming, control). |
| `PrPurge` | `PROCEDURE PrPurge;` | `PrScreen.obj` | Low-level printing: makes the printer driver purgeable. |
| `PrNoPurge` | `PROCEDURE PrNoPurge;` | `PrScreen.obj` | Low-level printing: makes the printer driver unpurgeable. |
| `PrDrvrDCE` | `FUNCTION PrDrvrDCE: Handle;` | `PrScreen.obj` | Low-level printing: returns a handle to the printer driver's device control entry. |
| `PrDrvrVers` | `FUNCTION PrDrvrVers: Integer;` | `PrScreen.obj` | Low-level printing: returns the printer driver's version number. |
| `PrStlInit` | `FUNCTION PrStlInit(hPrint: THPrint) : TPPrDlg;` | `PrLink.obj` | Printing internals: initializes the style dialog record for `hPrint`. |
| `PrJobInit` | `FUNCTION PrJobInit(hPrint: THPrint) : TPPrDlg;` | `PrLink.obj` | Printing internals: initializes the job dialog record for `hPrint`. |
| `PrDlgMain` | `FUNCTION PrDlgMain(hPrint: THPrint; pDlgInit: ProcPtr) : Boolean;` | `PrLink.obj` | Printing internals: runs a printing dialog initialized by `pDlgInit`. |
| `PrCfgDialog` | `PROCEDURE PrCfgDialog;` | `PrLink.obj` | Printing internals: shows the printer configuration dialog. |
| `PrHack` | `PROCEDURE PrHack(lParam1, lParam2, lParam3: LongInt);` | `PrLink.obj` | Printing internals (reserved). |
| `PrCreateFile` | `FUNCTION PrCreateFile(pName: StringPtr; iVol: Integer; bVersion: SignedByte) : Integer;` | not in `lib/obj` | Printing internals: creates the spool file. |
| `PrDeleteFile` | `FUNCTION PrDeleteFile(pName: StringPtr; iVol: Integer; bVersion: SignedByte) : Integer;` | not in `lib/obj` | Printing internals: deletes the spool file. |
| `PrOpenFile` | `FUNCTION PrOpenFile(pName: StringPtr; iVol: Integer; bVersion: SignedByte; fTrunc: Boolean; pBuf: Ptr; VAR iRefNum: Integer) : Integer;` | not in `lib/obj` | Printing internals: opens the spool file. |
| `PrWriteBlk` | `FUNCTION PrWriteBlk(iRefNum, iMode: Integer; lPos: LongInt; p: Ptr; lBytes: LongInt) : Integer;` | not in `lib/obj` | Printing internals: writes a block to the spool file. |
| `PrReadBlk` | `FUNCTION PrReadBlk(iRefNum, iMode: Integer; lPos: LongInt; p: Ptr; lBytes: LongInt) : Integer;` | not in `lib/obj` | Printing internals: reads a block from the spool file. |
| `PrCloseFile` | `FUNCTION PrCloseFile(iRefNum: Integer) : Integer;` | not in `lib/obj` | Printing internals: closes the spool file. |
| `PrSCCInit` | `FUNCTION PrSCCInit(iBaudEtc: Integer; lHndShk: LongInt) : Integer;` | not in `lib/obj` | Printing internals: initializes the serial port for the printer. |
| `PrBlockOut` | `FUNCTION PrBlockOut(pIdleProc: ProcPtr; pData: Ptr; lBytes: LongInt) : Integer;` | not in `lib/obj` | Printing internals: sends a block of data to the printer. |
| `XPrIdle` | `PROCEDURE XPrIdle(pIdleProc: ProcPtr);` | not in `lib/obj` | Printing internals: the idle procedure called while printing (checks for Command-period). |
| `PrAbortCheck` | `PROCEDURE PrAbortCheck;` | not in `lib/obj` | Printing internals: checks whether the user cancelled printing (Command-period). |
| `lPrMul` | `FUNCTION lPrMul(i1, i0: Integer) : LongInt;` | not in `lib/obj` | Printing internals: multiplies two long integers. |
| `lPrDiv` | `FUNCTION lPrDiv(lTop: LongInt; iBot: Integer) : LongInt;` | not in `lib/obj` | Printing internals: divides two long integers. |
| `SpyInit` | `Procedure SpyInit;` | not in `lib/obj` | Printing internals (debugging aid). |
| `SpyClose` | `Procedure SpyClose;` | not in `lib/obj` | Printing internals (debugging aid). |
| `Spy` | `Procedure Spy(iBucket: Integer);` | not in `lib/obj` | Printing internals (debugging aid). |
