# `OSINTF` (`obj/OSIntf.obj`) — Operating System Interface

[Back to Library Index](LIBRARIES.md)

The Macintosh Operating System: the Event Manager (low level), the Memory Manager, the Segment Loader, the File Manager (high and low level), the Device Manager and serial, disk and sound drivers, the Vertical Retrace Manager, the date and time, the queues and the system error handler.

- **Interface file**: `for-macintosh/lib/obj/OSIntf.obj` (Macintosh Pascal unit `OSIntf`; the interface text is embedded in it)
- **Code**: 16 of its 163 routines are inline traps into the Macintosh ROM (`INLINE $Axxx`), with no code to link; the others are in `obj/OSTraps.obj`
- **Contents**: 163 procedures and functions; uses `MemTypes`, `QuickDraw`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf} OSIntf;
```

Link with Apple's `Example/MinLink` list (or a larger one), which includes `obj/OSTraps`:

```sh
python3 for-macintosh/macbuild.py -l Example/MinLink Example/MyProg
```

## Constants, Types and Variables

```pascal
CONST

  everyEvent  = -1;
  NullEvent   = 0;
  mouseDown   = 1;
  mouseUp     = 2;
  keyDown     = 3;
  keyUp       = 4;
  autoKey     = 5;
  updateEvt   = 6;
  diskEvt     = 7;
  activateEvt = 8;
  networkEvt  = 10;
  driverEvt   = 11;
  app1Evt     = 12;
  app2Evt     = 13;
  app3Evt     = 14;
  app4Evt     = 15;

  mDownMask     = 2;
  mUpMask       = 4;
  keyDownMask   = 8;
  keyUpMask     = 16;
  autoKeyMask   = 32;
  updateMask    = 64;
  diskMask      = 128;
  activMask     = 256;
  networkMask   = 1024;
  driverMask    = 2048;
  app1Mask      = 4096;
  app2Mask      = 8192;
  app3Mask      = 16384;
  app4Mask      = -32768;

  charCodeMask = $000000FF;
  keyCodeMask = $0000FF00;

  optionKey= 2048;
  alphaLock= 1024;
  ShiftKey=   512;
  CmdKey=     256;
  BtnState=   128;

  activeFlag  = 1;

  EvtNotEnb = 1;

  MemFullErr  =   -108;
  NilHandleErr =  -109;
  MemWZErr    =   -111;
  MemPurErr   =   -112;
  MemLockedErr =  -117;
  NoErr       =      0;

  DirFulErr   =    -33;
  DskFulErr   =    -34;
  NSVErr      =    -35;
  IOErr       =    -36;
  BdNamErr    =    -37;
  FNOpnErr    =    -38;
  EOFErr      =    -39;
  PosErr      =    -40;
  MFulErr     =    -41;
  TMFOErr     =    -42;
  FNFErr      =    -43;

  WPrErr      =    -44;
  FLckdErr    =    -45;
  VLckdErr    =    -46;
  FBsyErr     =    -47;
  DupFNErr    =    -48;
  OpWrErr     =    -49;
  ParamErr    =    -50;
  RFNumErr    =    -51;
  GFPErr      =    -52;
  VolOffLinErr =   -53;
  PermErr     =    -54;
  VolOnLinErr =    -55;
  NSDrvErr    =    -56;
  NoMacDskErr =    -57;
  ExtFSErr    =    -58;
  FSRnErr     =    -59;
  BadMDBErr   =    -60;
  WrPermErr   =    -61;

  lastDskErr  =    -64;
  noDriveErr  =    -64;
  offLinErr   =    -65;
  noNybErr    =    -66;
  noAdrMkErr  =    -67;
  dataVerErr  =    -68;
  badCkSmErr  =    -69;
  badBtSlpErr =    -70;
  noDtaMkErr  =    -71;
  badDCkSum   =    -72;
  badDBtSlp   =    -73;
  wrUnderRun  =    -74;
  cantStepErr =    -75;
  tk0BadErr   =    -76;
  initIWMErr  =    -77;
  twoSideErr  =    -78;
  spdAdjErr   =    -79;
  seekErr     =    -80;
  sectNFErr   =    -81;
  firstDskErr =    -84;

  MaxSize    = $800000;

  fHasBundle = 8192;
  fInvisible = 16384;
  fTrash = -3;
  fDesktop = -2;
  fDisk = 0;

  fsAtMark = 0;
  fsFromStart = 1;
  fsFromLEOF = 2;
  fsFromMark = 3;
  rdVerify = 64;

  fsCurPerm = 0;
  fsRdPerm = 1;
  fsWrPerm = 2;
  fsRdWrPerm = 3;

  AinRefNum = -6;
  AoutRefNum = -7;
  BinRefNum = -8;
  BoutRefNum = -9;

  baud300 = 380;
  baud600 = 189;
  baud1200 = 94;
  baud1800 = 62;
  baud2400 = 46;
  baud3600 = 30;
  baud4800 = 22;
  baud7200 = 14;
  baud9600 = 10;
  baud19200 = 4;
  baud57600 = 0;

  stop10 = 16384;
  stop15 = -32768;
  stop20 = -16384;
  noParity = 0;
  oddParity = 4096;
  evenParity = 12288;
  data5 = 0;
  data6 = 2048;
  data7 = 1024;
  data8 = 3072;

  swOverrunErr = 1;
  parityErr = 16;
  hwOverrunErr = 32;
  framingErr = 64;

  useFree  = 0;
  useATalk = 1;
  useAsync = 2;

  xOffWasSent = $80;

  appOpen = 0;
  appPrint = 1;

  SWmode = -1;
  FTmode = 1;
  FFmode = 0;

  macXLMachine = 0;
  macMachine   = 1;

TYPE

  EventRecord = RECORD
                  what:      INTEGER;
                  message:   LongInt;
                  when:      LongInt;
                  where:     Point;
                  modifiers: INTEGER;
                 END;

  Zone       = Record
                  BkLim:      Ptr;
                  PurgePtr:   Ptr;
                  HFstFree:   Ptr;
                  ZCBFree:    LongInt;
                  GZProc:     ProcPtr;
                  MoreMast:   Integer;
                  Flags:      Integer;
                  CntRel:     Integer;
                  MaxRel:     Integer;
                  CntNRel:    Integer;
                  MaxNRel:    Integer;
                  CntEmpty:   Integer;
                  CntHandles: Integer;
                  MinCBFree:  LongInt;
                  PurgeProc:  ProcPtr;
                  SparePtr:   Ptr;
                  AllocPtr:   Ptr;
                  HeapData:   Integer;
               End;
  THz        = ^Zone;
  Size       = LongInt;
  OSErr     = Integer;

  QElemPtr = ^QElem;

VBLTask = RECORD
    qLink: QElemPtr;
    qType: INTEGER;
    vblAddr: ProcPtr;
    vblCount: INTEGER;
    vblPhase: INTEGER;
  END;

evQEl = RECORD
    qLink:      QElemPtr;
    qType:      INTEGER;
    evtQwhat:   INTEGER;
    evtQmessage:LongInt;
    evtQwhen:   LongInt;
    evtQwhere:  Point;
    evtQmodifiers: INTEGER;
  END;

DrvQEl = RECORD
    qLink:      QElemPtr;
    qType:      INTEGER;
    dQDrive:    INTEGER;
    dQRefNum:   INTEGER;
    dQFSID:     INTEGER;
    dQDrvSize:  INTEGER;
  END;
DrvQElPtr = ^DrvQEl;

  ParamBlkType = (IOParam,FileParam,VolumeParam,CntrlParam);

  OSType = PACKED ARRAY[1..4] OF CHAR;
  FInfo = RECORD
            fdType: OSType;
            fdCreator: OSType;
            fdFlags: INTEGER;
            fdLocation: Point;
            fdFldr: INTEGER;
          END;

  ParamBlockRec = RECORD

        qLink: QElemPtr;
        qType: INTEGER;
        ioTrap: INTEGER;
        ioCmdAddr: Ptr;

        ioCompletion: ProcPtr;
        ioResult: OSErr;
        ioNamePtr: StringPtr;
        ioVRefNum: INTEGER;

        CASE ParamBlkType OF
        ioParam:
          (ioRefNum: INTEGER;
           ioVersNum: SignedByte;
           ioPermssn: SignedByte;

           ioMisc: Ptr;

           ioBuffer: Ptr;
           ioReqCount: LongInt;
           ioActCount: LongInt;
           ioPosMode: INTEGER;
           ioPosOffset: LongInt);

        FileParam:
          (ioFRefNum: INTEGER;
           ioFVersNum: SignedByte;
           filler1: SignedByte;
           ioFDirIndex: INTEGER;
           ioFlAttrib: SignedByte;
           ioFlVersNum: SignedByte;
           ioFlFndrInfo: FInfo;
           ioFlNum: LongInt;
           ioFlStBlk: INTEGER;
           ioFlLgLen: LongInt;
           ioFlPyLen: LongInt;
           ioFlRStBlk: INTEGER;
           ioFlRLgLen: LongInt;
           ioFlRPyLen: LongInt;
           ioFlCrDat: LongInt;
           ioFlMdDat: LongInt);

         VolumeParam:
           (filler2: LongInt;
            ioVolIndex: INTEGER;
            ioVCrDate: LongInt;
            ioVLsBkUp: LongInt;
            ioVAtrb: INTEGER;
            ioVNmFls: INTEGER;
            ioVDirSt: INTEGER;
            ioVBlLn: INTEGER;
            ioVNmAlBlks: INTEGER;
            ioVAlBlkSiz: LongInt;
            ioVClpSiz: LongInt;
            ioAlBlSt: INTEGER;
            ioVNxtFNum: LongInt;
            ioVFrBlk: INTEGER);

          CntrlParam:
            (ioCRefNum: INTEGER;
             CSCode: INTEGER;
             CSParam: ARRAY[0..10] OF INTEGER);
      END;
  ParmBlkPtr = ^ParamBlockRec;

  SysParmType = PACKED RECORD
          Valid: Byte;
          ATalkA: Byte;
          ATalkB: Byte;
          Config: Byte;
          PortA: INTEGER;
          PortB: INTEGER;
          Alarm: LongInt;
          Font: INTEGER;
          KbdPrint: INTEGER;

          VolClik: INTEGER;

          Misc: INTEGER;

     END;
  SysPPtr = ^SysParmType;

VCB = RECORD
    qLink:          QElemPtr;
    qType:          INTEGER;
    vcbFlags:       INTEGER;
    vcbSigWord:     INTEGER;
    vcbCrDate:      LongInt;
    vcbLsBkUp:      LongInt;
    vcbAtrb:        INTEGER;
    vcbNmFls:       INTEGER;
    vcbDirSt:       INTEGER;
    vcbBlLn:        INTEGER;
    vcbNmBlks:      INTEGER;
    vcbAlBlkSiz:    LongInt;
    vcbClpSIz:      LongInt;
    vcbAlBlSt:      INTEGER;
    vcbNxtFNum:     LongInt;
    vcbFreeBks:     INTEGER;
    vcbVN:          STRING[27];
    vcbDrvNum:      INTEGER;
    vcbDRefNum:     INTEGER;
    vcbFSId:        INTEGER;
    vcbVRefNum:     INTEGER;
    vcbMAdr:        Ptr;
    vcbBufAdr:      Ptr;
    vcbMLen:        INTEGER;
    vcbDirIndex:    INTEGER;
    vcbDirBlk:      INTEGER;
END;

QHdr = RECORD
    QFlags: INTEGER;
    QHead: QElemPtr;
    QTail: QElemPtr;
  END;
QHdrPtr = ^QHdr;

QTypes = (dummyType,vType,ioQType,drvQType,evType,fsQType);

QElem = RECORD
        CASE QTypes OF
        vType:
          (vblQelem: VBLTask);

        ioQType:
          (ioQElem: ParamBlockRec);

        drvQType:
          (drvQElem: DrvQEl);

        evType:
          (evQElem: EvQEl);

        fsQType:
          (vcbQElem: VCB);

  END;

 DCtlEntry = RECORD
               DCtlDriver: Ptr;
               DCtlFlags: INTEGER;
               DCtlQHdr: QHdr;
               DCtlPosition: LongInt;
               DCtlStorage: Handle;
               DCtlRefNum: INTEGER;
               DCtlCurTicks: LongInt;
               DCtlWindow: Ptr;
               DCtlDelay: INTEGER;
               DCtlEMask: INTEGER;
               DCtlMenu: INTEGER;
             END;
 DCtlPtr = ^DCtlEntry;
 DCtlHandle = ^DCtlPtr;

SerShk = PACKED RECORD
                  fXOn: Byte;
                  fCTS: Byte;
                  xon:  Char;
                  xoff: Char;
                  errs: Byte;
                  evts: Byte;
                  fInX: Byte;
                  null: Byte;
                END;

SerStaRec = PACKED RECORD
                     cumErrs:  Byte;
                     XOFFSent: Byte;
                     rdPend:   Byte;
                     wrPend:   Byte;
                     ctsHold:  Byte;
                     XOFFHold: Byte;
                   End;

  Wave = PACKED ARRAY[0..255] OF Byte;
  WavePtr = ^Wave;
  FTSoundRec = RECORD
                  duration: INTEGER;
                  sound1Rate: LongInt;
                  sound1Phase: LongInt;
                  sound2Rate: LongInt;
                  sound2Phase: LongInt;
                  sound3Rate: LongInt;
                  sound3Phase: LongInt;
                  sound4Rate: LongInt;
                  sound4Phase: LongInt;
                  sound1Wave: WavePtr;
                  sound2Wave: WavePtr;
                  sound3Wave: WavePtr;
                  sound4Wave: WavePtr;
                END;
  FTSndRecPtr = ^FTSoundRec;

  FTSynthRec = RECORD
                 mode: INTEGER;
                 sndRec: FTSndRecPtr;
               END;
  FTSynthPtr = ^FTSynthRec;

  Tone = RECORD
           count: INTEGER;
           amplitude: INTEGER;
           duration: INTEGER;
         END;

  Tones = ARRAY[0..5000] OF Tone;

  SWSynthRec = RECORD
                 mode: INTEGER;
                 triplets: Tones;
               END;
  SWSynthPtr = ^SWSynthRec;

  freeWave = PACKED ARRAY[0..30000] OF Byte;

  FFSynthRec = RECORD
                 mode: INTEGER;
                 count: Fixed;
                 waveBytes: freeWave;
               END;

  FFSynthPtr = ^FFSynthRec;

DateTimeRec = RECORD
                Year,
                Month,
                Day,
                Hour,
                Minute,
                Second,
                DayOfWeek: INTEGER;
              END;

appFile = RECORD
                 vRefNum: INTEGER;
                 ftype: OSType;
                 versNum: INTEGER;
                 fName: str255;
               END;

SPortSel = (SPortA,SPortB);

DrvSts = RECORD
        track: INTEGER;
        writeProt: SignedByte;
        diskInPlace: SignedByte;
        installed: SignedByte;
        sides: SignedByte;
        qLink: QElemPtr;
        qType: INTEGER;
        dqDrive: INTEGER;
        dqRefNum: INTEGER;
        dqFSID: INTEGER;
        twoSideFmt: SignedByte;
        needsFlush: SignedByte;
        diskErrs:   INTEGER;
    END;

PROCEDUR  Secs2Date(s: LongInt; VAR d: DateTimeRec);
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `PostEvent` | `FUNCTION PostEvent(eventNum: INTEGER; eventMsg: LongInt) : OSErr;` | `OSTraps.obj` | Posts an event of `eventNum` with message `eventMsg` into the event queue; returns an error code. |
| `FlushEvents` | `PROCEDURE FlushEvents(whichMask, stopMask: INTEGER);` | inline `$201F` `$A032` | Removes the events of the types in `whichMask` from the event queue, up to the first one in `stopMask`. |
| `SetEventMask` | `PROCEDURE SetEventMask(theMask: INTEGER);` | inline `$31DF` `$0144` | Sets the system event mask: which event types are posted into the queue. |
| `OSEventAvail` | `FUNCTION OSEventAvail(mask: INTEGER; VAR theEvent: EventRecord) : BOOLEAN;` | `OSTraps.obj` | Returns TRUE and the next event of a type in `mask` in `theEvent`, leaving it in the queue (low level, no window events). |
| `GetOSEvent` | `FUNCTION GetOSEvent(mask: INTEGER; VAR theEvent: EventRecord) : BOOLEAN;` | `OSTraps.obj` | Returns TRUE and removes the next event of a type in `mask` from the queue (low level, no window events). |
| `HandToHand` | `FUNCTION HandToHand(VAR theHndl: Handle) : OSErr;` | `ToolTraps.obj` | Replaces `theHndl` with a handle to a new copy of the block it refers to; returns an error code. |
| `PtrToXHand` | `FUNCTION PtrToXHand(srcPtr: Ptr; dstHndl: Handle; size: LongInt) : OSErr;` | `ToolTraps.obj` | Copies `size` bytes at `srcPtr` into the existing handle `dstHndl`, resizing it; returns an error code. |
| `PtrToHand` | `FUNCTION PtrToHand(srcPtr: Ptr; VAR dstHndl: Handle; size: LongInt) : OSErr;` | `ToolTraps.obj` | Copies `size` bytes at `srcPtr` into a new handle returned in `dstHndl`; returns an error code. |
| `HandAndHand` | `FUNCTION HandAndHand(hand1, hand2: Handle) : OSErr;` | `ToolTraps.obj` | Appends the contents of handle `hand1` to handle `hand2`; returns an error code. |
| `PtrAndHand` | `FUNCTION PtrAndHand(ptr1: Ptr; hand2: Handle; size: LongInt) : OSErr;` | `ToolTraps.obj` | Appends `size` bytes at `ptr1` to handle `hand2`; returns an error code. |
| `SysBeep` | `PROCEDURE SysBeep(duration: INTEGER);` | trap `$A9C8` | Sounds the system beep, for `duration` ticks. |
| `Environs` | `PROCEDURE Environs(VAR rom, machine: INTEGER);` | `OSTraps.obj` | Returns the ROM version (`rom`) and machine type (`machine`). |
| `Restart` | `PROCEDURE Restart;` | `OSTraps.obj` | Restarts the Macintosh. |
| `SetUpA5` | `PROCEDURE SetUpA5;` | inline `$2F0D` `$2A78` `$0904` | Saves the current A5 and sets A5 to the application's globals (for interrupt code); undo with RestoreA5. |
| `RestoreA5` | `PROCEDURE RestoreA5;` | trap `$2A5F` | Restores the A5 saved by SetUpA5. |
| `SetApplBase` | `PROCEDURE SetApplBase(startPtr: Ptr);` | `OSTraps.obj` | Sets the start of the application heap zone to `startPtr` and reinitializes it. |
| `InitApplZone` | `PROCEDURE InitApplZone;` | `OSTraps.obj` | Reinitializes the application heap zone (all its blocks are lost). |
| `InitZone` | `PROCEDURE InitZone(pgrowZone: ProcPtr; cmoreMasters: Integer; limitPtr, startPtr: Ptr);` | `OSTraps.obj` | Initializes a new heap zone in the memory from `startPtr` to `limitPtr` with `cmoreMasters` master pointers and grow-zone function `pgrowZone`. |
| `GetZone` | `FUNCTION GetZone: THz;` | `OSTraps.obj` | Returns the current heap zone. |
| `SetZone` | `PROCEDURE SetZone(hz: THz);` | `OSTraps.obj` | Makes `hz` the current heap zone. |
| `ApplicZone` | `FUNCTION ApplicZone: THz;` | inline `$2EB8` `$02AA` | Returns the application heap zone. |
| `SystemZone` | `FUNCTION SystemZone: THz;` | inline `$2EB8` `$02A6` | Returns the system heap zone. |
| `CompactMem` | `FUNCTION CompactMem(cbNeeded: Size) : Size;` | `OSTraps.obj` | Compacts the current heap zone until a free block of `cbNeeded` bytes exists; returns the largest free block size. |
| `PurgeMem` | `PROCEDURE PurgeMem(cbNeeded: Size);` | `OSTraps.obj` | Purges purgeable blocks from the current heap zone until `cbNeeded` contiguous bytes are free. |
| `FreeMem` | `FUNCTION FreeMem: LongInt;` | `OSTraps.obj` | Returns the total free bytes in the current heap zone. |
| `ResrvMem` | `PROCEDURE ResrvMem(cbNeeded: Size);` | `OSTraps.obj` | Makes room for a block of `cbNeeded` bytes as low as possible in the current heap zone. |
| `MaxMem` | `FUNCTION MaxMem(Var grow: Size) : Size;` | `OSTraps.obj` | Compacts and purges the current heap zone; returns the largest free block and in `grow` how much the zone could grow. |
| `TopMem` | `FUNCTION TopMem: Ptr;` | inline `$2EB8` `$0108` | Returns the address of the end of RAM (where the application's A5 world ends). |
| `SetGrowZone` | `PROCEDURE SetGrowZone(growZone: ProcPtr);` | `OSTraps.obj` | Sets the current heap zone's grow-zone function, called when memory runs out. |
| `SetApplLimit` | `PROCEDURE SetApplLimit(zoneLimit: Ptr);` | `OSTraps.obj` | Sets the limit to which the application heap zone may grow. |
| `GetApplLimit` | `FUNCTION GetApplLimit: Ptr;` | inline `$2EB8` `$0130` | Returns the limit of the application heap zone. |
| `MaxApplZone` | `PROCEDURE MaxApplZone;` | `OSTraps.obj` | Grows the application heap zone to its limit. |
| `MoveHHi` | `PROCEDURE MoveHHi(h: handle);` | `OSTraps.obj` | Moves relocatable block `h` as high as possible in its heap zone (before locking it). |
| `NewPtr` | `FUNCTION NewPtr(byteCount: Size) : Ptr;` | `OSTraps.obj` | Allocates a nonrelocatable block of `byteCount` bytes; returns NIL if there is no room. |
| `DisposPtr` | `PROCEDURE DisposPtr(p: Ptr);` | `OSTraps.obj` | Releases nonrelocatable block `p`. |
| `GetPtrSize` | `FUNCTION GetPtrSize(p: Ptr) : Size;` | `OSTraps.obj` | Returns the size in bytes of nonrelocatable block `p`. |
| `SetPtrSize` | `PROCEDURE SetPtrSize(p: Ptr; newSize: Size);` | `OSTraps.obj` | Changes the size of nonrelocatable block `p` to `newSize`. |
| `PtrZone` | `FUNCTION PtrZone(p: Ptr) : THz;` | `OSTraps.obj` | Returns the heap zone that contains nonrelocatable block `p`. |
| `NewHandle` | `FUNCTION NewHandle(byteCount: Size) : Handle;` | `OSTraps.obj` | Allocates a relocatable block of `byteCount` bytes; returns its handle (NIL if there is no room). |
| `DisposHandle` | `PROCEDURE DisposHandle(h: Handle);` | `OSTraps.obj` | Releases relocatable block `h` and its master pointer. |
| `GetHandleSize` | `FUNCTION GetHandleSize(h: Handle) : Size;` | `OSTraps.obj` | Returns the size in bytes of relocatable block `h`. |
| `SetHandleSize` | `PROCEDURE SetHandleSize(h: Handle; newSize: Size);` | `OSTraps.obj` | Changes the size of relocatable block `h` to `newSize`. |
| `HandleZone` | `FUNCTION HandleZone(h: Handle) : THz;` | `OSTraps.obj` | Returns the heap zone that contains relocatable block `h`. |
| `RecoverHandle` | `FUNCTION RecoverHandle(p: Ptr) : Handle;` | `OSTraps.obj` | Returns the handle of the relocatable block that starts at address `p`. |
| `EmptyHandle` | `PROCEDURE EmptyHandle(h: Handle);` | `OSTraps.obj` | Purges relocatable block `h`, keeping its master pointer (set to NIL). |
| `ReAllocHandle` | `PROCEDURE ReAllocHandle(h: Handle; byteCount: Size);` | `OSTraps.obj` | Allocates a new block of `byteCount` bytes for the (purged) handle `h`. |
| `HLock` | `PROCEDURE HLock(h: Handle);` | `OSTraps.obj` | Locks relocatable block `h` so it does not move. |
| `HUnLock` | `PROCEDURE HUnLock(h: Handle);` | `OSTraps.obj` | Unlocks relocatable block `h`. |
| `HPurge` | `PROCEDURE HPurge(h: Handle);` | `OSTraps.obj` | Marks relocatable block `h` as purgeable. |
| `HNoPurge` | `PROCEDURE HNoPurge(h: Handle);` | `OSTraps.obj` | Marks relocatable block `h` as unpurgeable. |
| `MoreMasters` | `PROCEDURE MoreMasters;` | `OSTraps.obj` | Allocates another block of master pointers in the current heap zone. |
| `BlockMove` | `PROCEDURE BlockMove(srcPtr, destPtr: Ptr; byteCount: Size);` | `OSTraps.obj` | Copies `byteCount` bytes from `srcPtr` to `destPtr` (overlapping blocks allowed). |
| `MemError` | `FUNCTION MemError: OSErr;` | inline `$3EB8` `$0220` | Returns the result code of the last Memory Manager call. |
| `GZSaveHnd` | `FUNCTION GZSaveHnd: Handle;` | inline `$2EB8` `$0328` | Returns the handle that must not be purged or moved by the current grow-zone function. |
| `VInstall` | `FUNCTION VInstall(VBLTaskPtr: QElemPtr) : OSErr;` | `OSTraps.obj` | Installs a vertical-retrace (VBL) task; returns an error code. |
| `VRemove` | `FUNCTION VRemove(VBLTaskPtr: QElemPtr) : OSErr;` | `OSTraps.obj` | Removes a vertical-retrace (VBL) task; returns an error code. |
| `GetTrapAddress` | `FUNCTION GetTrapAddress(trapNum: INTEGER) : LongInt;` | `OSTraps.obj` | Returns the address of the routine of trap number `trapNum`. |
| `SetTrapAddress` | `PROCEDURE SetTrapAddress(trapAddr: LongInt; trapNum: INTEGER);` | `OSTraps.obj` | Patches trap number `trapNum` to call the routine at `trapAddr`. |
| `GetSysPPtr` | `FUNCTION GetSysPPtr: SysPPtr;` | `OSTraps.obj` | Returns a pointer to the copy of parameter RAM in memory. |
| `WriteParam` | `FUNCTION WriteParam: OSErr;` | `OSTraps.obj` | Writes the parameter RAM copy back to the clock chip; returns an error code. |
| `SetDateTime` | `FUNCTION SetDateTime(time: LongInt) : OSErr;` | `OSTraps.obj` | Sets the clock to `time` seconds since midnight, 1 January 1904; returns an error code. |
| `ReadDateTime` | `FUNCTION ReadDateTime(VAR time: LongInt) : OSErr;` | `OSTraps.obj` | Reads the clock into `time` (seconds since 1 January 1904); returns an error code. |
| `GetDateTime` | `PROCEDURE GetDateTime(VAR secs: LongInt);` | `OSTraps.obj` | Returns the current date and time in `secs` (seconds since 1 January 1904). |
| `SetTime` | `PROCEDURE SetTime(d: DateTimeRec);` | `OSTraps.obj` | Sets the clock from the date-time record `d`. |
| `GetTime` | `PROCEDURE GetTime(VAR d: DateTimeRec);` | `OSTraps.obj` | Returns the current date and time in the date-time record `d`. |
| `Date2Secs` | `PROCEDURE Date2Secs(d: DateTimeRec; VAR s: LongInt);` | `OSTraps.obj` | Converts date-time record `d` into seconds since 1 January 1904 (`s`). |
| `Delay` | `PROCEDURE Delay(numTicks: LongInt; VAR finalTicks: LongInt);` | `OSTraps.obj` | Waits `numTicks` ticks (1/60 s); returns in `finalTicks` the tick count at the end. |
| `EqualString` | `FUNCTION EqualString(str1, str2: Str255; caseSens, diacSens: BOOLEAN) : BOOLEAN;` | `OSTraps.obj` | Returns TRUE if strings `str1` and `str2` are equal, ignoring case if `caseSens` is FALSE and diacriticals if `diacSens` is FALSE. |
| `UprString` | `PROCEDURE UprString(VAR theString: Str255; diacSens: BOOLEAN);` | `OSTraps.obj` | Converts string `theString` to upper case (and strips diacriticals unless `diacSens`). |
| `InitUtil` | `FUNCTION InitUtil: OSErr;` | inline `$A03F` `$3E80` | Initializes the Operating System utilities (reads parameter RAM); returns an error code. |
| `UnLoadSeg` | `PROCEDURE UnLoadSeg(routineAddr: Ptr);` | trap `$A9F1` | Unloads the code segment containing `routineAddr` (makes it purgeable). |
| `ExitToShell` | `PROCEDURE ExitToShell;` | trap `$A9F4` | Quits the application and returns to the Finder. |
| `GetAppParms` | `PROCEDURE GetAppParms(VAR apName: str255; VAR apRefNum: INTEGER; VAR apParam: Handle);` | trap `$A9F5` | Returns the application's name, the reference number of its resource file and a handle to its Finder parameters. |
| `CountAppFiles` | `PROCEDURE CountAppFiles(VAR message: INTEGER; VAR count: INTEGER);` | `OSTraps.obj` | Returns how many documents the Finder asked to open or print (`message`: appOpen or appPrint) and their number. |
| `GetAppFiles` | `PROCEDURE GetAppFiles(index: INTEGER; VAR theFile: AppFile);` | `OSTraps.obj` | Returns in `theFile` information about the `index`th document the Finder passed. |
| `ClrAppFiles` | `PROCEDURE ClrAppFiles(index: INTEGER);` | `OSTraps.obj` | Marks the `index`th document passed by the Finder as processed. |
| `FInitQueue` | `PROCEDURE FInitQueue;` | `OSTraps.obj` | Clears all queued file system calls (except the current one). |
| `Enqueue` | `PROCEDURE Enqueue(qElement: QElemPtr; qHeader: QHdrPtr);` | `OSTraps.obj` | Adds element `qElement` to queue `qHeader`. |
| `Dequeue` | `FUNCTION Dequeue(qElement: QElemPtr; qHeader: QHdrPtr) : OSErr;` | `OSTraps.obj` | Removes element `qElement` from queue `qHeader`; returns an error code. |
| `GetFSQHdr` | `FUNCTION GetFSQHdr: QHdrPtr;` | `OSTraps.obj` | Returns a pointer to the file system queue header. |
| `GetDrvQHdr` | `FUNCTION GetDrvQHdr: QHdrPtr;` | `OSTraps.obj` | Returns a pointer to the drive queue header. |
| `GetVCBQHdr` | `FUNCTION GetVCBQHdr: QHdrPtr;` | `OSTraps.obj` | Returns a pointer to the volume-control-block queue header. |
| `GetVBLQHdr` | `FUNCTION GetVBLQHdr: QHdrPtr;` | `OSTraps.obj` | Returns a pointer to the vertical-retrace queue header. |
| `GetEvQHdr` | `FUNCTION GetEvQHdr: QHdrPtr;` | `OSTraps.obj` | Returns a pointer to the event queue header. |
| `GetDCtlEntry` | `FUNCTION GetDCtlEntry(refNum: INTEGER) : DCtlHandle;` | `OSTraps.obj` | Returns a handle to the device control entry of driver `refNum`. |
| `PBOpen` | `FUNCTION PBOpen(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Opens a file or device driver as described in parameter block `paramBlock` (synchronously, or asynchronously if `aSync`). |
| `PBClose` | `FUNCTION PBClose(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Closes the file or driver in the parameter block. |
| `PBRead` | `FUNCTION PBRead(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Reads from a file or driver as described in the parameter block. |
| `PBWrite` | `FUNCTION PBWrite(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Writes to a file or driver as described in the parameter block. |
| `PBControl` | `FUNCTION PBControl(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Sends a control call to a device driver. |
| `PBStatus` | `FUNCTION PBStatus(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Gets status information from a device driver. |
| `PBKillIO` | `FUNCTION PBKillIO(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Stops the current I/O of a driver and removes its pending calls. |
| `PBGetVInfo` | `FUNCTION PBGetVInfo(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Returns information about a volume (name, size, free space, ...). |
| `PBGetVol` | `FUNCTION PBGetVol(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Returns the default volume's name and reference number. |
| `PBSetVol` | `FUNCTION PBSetVol(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Sets the default volume. |
| `PBFlushVol` | `FUNCTION PBFlushVol(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Writes a volume's buffered data and directory to disk. |
| `PBCreate` | `FUNCTION PBCreate(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Creates a new file. |
| `PBDelete` | `FUNCTION PBDelete(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Deletes a closed file. |
| `PBOpenRF` | `FUNCTION PBOpenRF(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Opens a file's resource fork. |
| `PBRename` | `FUNCTION PBRename(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Renames a file or volume. |
| `PBGetFInfo` | `FUNCTION PBGetFInfo(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Returns information about a file (Finder info, sizes, dates). |
| `PBSetFInfo` | `FUNCTION PBSetFInfo(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Sets information about a file (Finder info, dates). |
| `PBSetFLock` | `FUNCTION PBSetFLock(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Locks a file. |
| `PBRstFLock` | `FUNCTION PBRstFLock(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Unlocks a file. |
| `PBSetFVers` | `FUNCTION PBSetFVers(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Changes a file's version number. |
| `PBAllocate` | `FUNCTION PBAllocate(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Adds space to an open file. |
| `PBGetEOF` | `FUNCTION PBGetEOF(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Returns the logical end-of-file of an open file. |
| `PBSetEOF` | `FUNCTION PBSetEOF(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Sets the logical end-of-file of an open file. |
| `PBGetFPos` | `FUNCTION PBGetFPos(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Returns the mark (current position) of an open file. |
| `PBSetFPos` | `FUNCTION PBSetFPos(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Sets the mark (current position) of an open file. |
| `PBFlushFile` | `FUNCTION PBFlushFile(paramBlock: ParmBlkPtr; aSync: BOOLEAN) : OSErr;` | `OSTraps.obj` | Writes an open file's buffered data to its volume. |
| `PBMountVol` | `FUNCTION PBMountVol(paramBlock: ParmBlkPtr) : OSErr;` | `OSTraps.obj` | Mounts the volume in a drive. |
| `PBUnMountVol` | `FUNCTION PBUnMountVol(paramBlock: ParmBlkPtr) : OSErr;` | `OSTraps.obj` | Unmounts a volume. |
| `PBEject` | `FUNCTION PBEject(paramBlock: ParmBlkPtr) : OSErr;` | `OSTraps.obj` | Ejects a volume's disk. |
| `PBOffLine` | `FUNCTION PBOffLine(paramBlock: ParmBlkPtr) : OSErr;` | `OSTraps.obj` | Puts a volume off line (releases its memory, keeps it known). |
| `AddDrive` | `PROCEDURE AddDrive(drvrRefNum: INTEGER; drvNum: INTEGER; QEl: drvQElPtr);` | `OSTraps.obj` | Adds a drive with number `drvNum`, driven by driver `drvrRefNum`, to the drive queue. |
| `FSOpen` | `FUNCTION FSOpen(fileName: Str255; vRefNum: INTEGER; VAR refNum: INTEGER) : OSErr;` | `OSTraps.obj` | Opens the data fork of file `fileName` on volume `vRefNum`; returns its reference number in `refNum` and an error code. |
| `FSClose` | `FUNCTION FSClose(refNum: INTEGER) : OSErr;` | `OSTraps.obj` | Closes open file `refNum`. |
| `FSRead` | `FUNCTION FSRead(refNum: INTEGER; VAR count: LongInt; buffPtr: Ptr) : OSErr;` | `OSTraps.obj` | Reads `count` bytes from open file `refNum` into `buffPtr`; returns in `count` the number read. |
| `FSWrite` | `FUNCTION FSWrite(refNum: INTEGER; VAR count: LongInt; buffPtr: Ptr) : OSErr;` | `OSTraps.obj` | Writes `count` bytes from `buffPtr` to open file `refNum`. |
| `Control` | `FUNCTION Control(refNum: INTEGER; csCode: INTEGER; csParamPtr: Ptr) : OSErr;` | `OSTraps.obj` | Sends control call `csCode` with parameters `csParamPtr` to driver `refNum`. |
| `Status` | `FUNCTION Status(refNum: INTEGER; csCode: INTEGER; csParamPtr: Ptr) : OSErr;` | `OSTraps.obj` | Gets status `csCode` from driver `refNum` into `csParamPtr`. |
| `KillIO` | `FUNCTION KillIO(refNum: INTEGER) : OSErr;` | `OSTraps.obj` | Stops the current I/O of driver `refNum` and removes its pending calls. |
| `GetVInfo` | `FUNCTION GetVInfo(drvNum: INTEGER; volName: StringPtr; VAR vRefNum: INTEGER; VAR FreeBytes: LongInt) : OSErr;` | `OSTraps.obj` | Returns the name, reference number and free bytes of the volume in drive `drvNum`. |
| `GetFInfo` | `FUNCTION GetFInfo(fileName: Str255; vRefNum: INTEGER; VAR FndrInfo: FInfo) : OSErr;` | `OSTraps.obj` | Returns the Finder information of file `fileName`. |
| `GetVol` | `FUNCTION GetVol(volName: StringPtr; VAR vRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Returns the name and reference number of the default volume. |
| `SetVol` | `FUNCTION SetVol(volName: StringPtr; vRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Sets the default volume. |
| `UnMountVol` | `FUNCTION UnMountVol(volName: StringPtr; vRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Unmounts a volume. |
| `Eject` | `FUNCTION Eject(volName: StringPtr; vRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Ejects a volume's disk (it stays mounted, off line). |
| `FlushVol` | `FUNCTION FlushVol(volName: StringPtr; vRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Writes a volume's buffered data and directory to disk. |
| `Create` | `FUNCTION Create(fileName: Str255; vRefNum: INTEGER; creator: OSType; fileType: OSType) : OSErr;` | `OSTraps.obj` | Creates file `fileName` with `creator` and `fileType`. |
| `FSDelete` | `FUNCTION FSDelete(fileName: Str255; vRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Deletes closed file `fileName`. |
| `OpenRF` | `FUNCTION OpenRF(fileName: Str255; vRefNum: INTEGER; VAR refNum: INTEGER) : OSErr;` | `OSTraps.obj` | Opens the resource fork of file `fileName`. |
| `Rename` | `FUNCTION Rename(oldName: Str255; vRefNum: INTEGER; newName: Str255) : OSErr;` | `OSTraps.obj` | Renames file or volume `oldName` to `newName`. |
| `SetFInfo` | `FUNCTION SetFInfo(fileName: Str255; vRefNum: INTEGER; FndrInfo: FInfo) : OSErr;` | `OSTraps.obj` | Sets the Finder information of file `fileName`. |
| `SetFLock` | `FUNCTION SetFLock(fileName: Str255; vRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Locks file `fileName`. |
| `RstFLock` | `FUNCTION RstFLock(fileName: Str255; vRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Unlocks file `fileName`. |
| `Allocate` | `FUNCTION Allocate(refNum: INTEGER; VAR count: LongInt) : OSErr;` | `OSTraps.obj` | Adds `count` bytes of space to open file `refNum`. |
| `GetEOF` | `FUNCTION GetEOF(refNum: INTEGER; VAR LogEOF: LongInt) : OSErr;` | `OSTraps.obj` | Returns the logical end-of-file of open file `refNum`. |
| `SetEOF` | `FUNCTION SetEOF(refNum: INTEGER; LogEOF: LongInt) : OSErr;` | `OSTraps.obj` | Sets the logical end-of-file of open file `refNum`. |
| `GetFPos` | `FUNCTION GetFPos(refNum: INTEGER; VAR filePos: LongInt) : OSErr;` | `OSTraps.obj` | Returns the mark (current position) of open file `refNum`. |
| `SetFPos` | `FUNCTION SetFPos(refNum: INTEGER; posMode: INTEGER; posOff: LongInt) : OSErr;` | `OSTraps.obj` | Sets the mark of open file `refNum` relative to `posMode` (start, end or mark). |
| `GetVRefNum` | `FUNCTION GetVRefNum(fileRefNum: INTEGER; VAR vRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Returns the reference number of the volume of open file `fileRefNum`. |
| `OpenDriver` | `FUNCTION OpenDriver(name: Str255; VAR drvrRefNum: INTEGER) : OSErr;` | `OSTraps.obj` | Opens device driver `name` (e.g. `'.AIn'`); returns its reference number. |
| `CloseDriver` | `FUNCTION CloseDriver(refNum: Integer) : OSErr;` | `OSTraps.obj` | Closes device driver `refNum`. |
| `SerReset` | `FUNCTION SerReset(refNum: INTEGER; serConfig: INTEGER) : OSErr;` | `OSTraps.obj` | Resets serial driver `refNum` with configuration `serConfig` (baud rate, data, parity, stop bits). |
| `SerSetBuf` | `FUNCTION SerSetBuf(refNum: INTEGER; serBPtr: Ptr; serBLen: INTEGER) : OSErr;` | `OSTraps.obj` | Gives serial driver `refNum` an input buffer of `serBLen` bytes at `serBPtr`. |
| `SerHShake` | `FUNCTION SerHShake(refNum: INTEGER; flags: SerShk) : OSErr;` | `OSTraps.obj` | Sets the handshake options (XON/XOFF, CTS) of serial driver `refNum`. |
| `SerSetBrk` | `FUNCTION SerSetBrk(refNum: INTEGER) : OSErr;` | `OSTraps.obj` | Starts a break on serial port `refNum`. |
| `SerClrBrk` | `FUNCTION SerClrBrk(refNum: INTEGER) : OSErr;` | `OSTraps.obj` | Ends a break on serial port `refNum`. |
| `SerGetBuf` | `FUNCTION SerGetBuf(refNum: INTEGER; VAR count: LongInt) : OSErr;` | `OSTraps.obj` | Returns in `count` the number of bytes in the input buffer of serial driver `refNum`. |
| `SerStatus` | `FUNCTION SerStatus(refNum: INTEGER; VAR serSta: SerStaRec) : OSErr;` | `OSTraps.obj` | Returns the status (errors, handshake state) of serial driver `refNum`. |
| `DiskEject` | `FUNCTION DiskEject(drvnum: INTEGER) : OSErr;` | `OSTraps.obj` | Ejects the disk in drive `drvnum`. |
| `SetTagBuffer` | `FUNCTION SetTagBuffer(buffPtr: Ptr) : OSErr;` | `OSTraps.obj` | Sets the buffer for the 12-byte tags of disk sectors read or written. |
| `DriveStatus` | `FUNCTION DriveStatus(drvNum: INTEGER; VAR status: DrvSts) : OSErr;` | `OSTraps.obj` | Returns the status of disk drive `drvNum`. |
| `RamSDOpen` | `FUNCTION RamSDOpen(whichPort: SPortSel) : OSErr;` | `OSTraps.obj` | Opens the RAM-based serial driver for `whichPort` (sPortA or sPortB). |
| `RamSDClose` | `PROCEDURE RamSDClose(whichPort: SPortSel);` | `OSTraps.obj` | Closes the RAM-based serial driver for `whichPort`. |
| `SetSoundVol` | `PROCEDURE SetSoundVol(level: INTEGER);` | `OSTraps.obj` | Sets the speaker volume (0..7). |
| `GetSoundVol` | `PROCEDURE GetSoundVol(VAR level: INTEGER);` | `OSTraps.obj` | Returns the speaker volume (0..7). |
| `StartSound` | `PROCEDURE StartSound(synthRec: Ptr; numBytes: LongInt; CompletionRtn: ProcPtr);` | `OSTraps.obj` | Starts playing the sound described by `synthRec` (`numBytes` bytes); `CompletionRtn` is called at the end. |
| `StopSound` | `PROCEDURE StopSound;` | `OSTraps.obj` | Stops the sound being played and any pending ones. |
| `SoundDone` | `FUNCTION SoundDone: BOOLEAN;` | `OSTraps.obj` | Returns TRUE if no sound is being played. |
| `SysError` | `PROCEDURE SysError(errorCode: INTEGER);` | inline `$301F` `$A9C9` | Shows the "system error" alert box with error code `errorCode` (no return). |
