# `ABPASINTF` (`obj/ABPasIntf.obj`) — AppleTalk

[Back to Library Index](LIBRARIES.md)

The Pascal interface to AppleTalk: the Link Access Protocol (ALAP), the Datagram Delivery Protocol (DDP), the Name Binding Protocol (NBP) and the AppleTalk Transaction Protocol (ATP), with their parameter records (`ABusRecord`) and error codes.

- **Interface file**: `for-macintosh/lib/obj/ABPasIntf.obj` (Macintosh Pascal unit `ABPasIntf`; the interface text is embedded in it)
- **Code**: no inline traps; the others are in `obj/ABPasCalls.obj`, `obj/ABPasIntf.obj`
- **Contents**: 35 procedures and functions; uses `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf} OSIntf,
     {$U Obj/ToolIntf} ToolIntf,
     {$U Obj/ABPasIntf} ABPasIntf;
```

No Apple link list includes it: add `obj/ABPasCalls`, `obj/ABPasIntf` to the link, e.g.:

```sh
LISA_BOOT=for-macintosh/lib python3 for-macintosh/maclink.py -o Example/MyProgL Example/MyProg '<Example/MinLink' obj/ABPasCalls obj/ABPasIntf
```

## Constants, Types and Variables

```pascal
INTERFACE

  CONST

    lapSize = 20;
    ddpSize = 26;
    nbpSize = 26;
    atpSize = 56;

    ddpSktErr     = -91;
    ddpLenErr     = -92;
    noBridgeErr   = -93;
    LAPProtErr    = -94;
    excessCollsns = -95;

    nbpBuffOvr    = -1024;
    nbpNoConfirm  = -1025;
    nbpConfDiff   = -1026;
    nbpDuplicate  = -1027;
    nbpNotFound   = -1028;
    nbpNISErr     = -1029;

    reqFailed     = -1096;
    tooManyReqs   = -1097;
    tooManySkts   = -1098;
    badATPSkt     = -1099;
    badBuffNum    = -1100;
    noRelErr      = -1101;
    cbNotFound    = -1102;
    noSendResp    = -1103;
    noDataArea    = -1104;
    reqAborted    = -1105;

    buf2SmallErr  = -3101;
    noMPPErr      = -3102;
    ckSumErr      = -3103;
    extractErr    = -3104;
    readQErr      = -3105;
    atpLenErr     = -3106;
    atpBadRsp     = -3107;
    recNotFnd     = -3108;
    sktClosedErr  = -3109;

  TYPE

    ABByte = 1..127;

    STR32 = STRING[32];

    ABCallType = (tLAPRead,tLAPWrite,tDDPRead,tDDPWrite,tNBPLookUp,
                  tNBPConfirm,tNBPRegister,tATPSndRequest,tATPGetRequest,
                  tATPSdRsp,tATPAddRsp,tATPRequest,tATPResponse);

    ABProtoType = (lapProto,ddpProto,nbpProto,atpProto);

    LAPAdrBlock = PACKED RECORD
                    dstNodeID : Byte;
                    srcNodeID : Byte;
                    LAPProtType : ABByte;
                  END;

    AddrBlock = PACKED RECORD
                    aNet : INTEGER;
                    aNode : Byte;
                    aSocket : Byte;
                   END;

     EntityName = RECORD
                    objStr : Str32;
                    typeStr : Str32;
                    zoneStr : Str32;
                  END;

     EntityPtr = ^EntityName;

     RetransType = PACKED RECORD
                     retransInterval : Byte;
                     retransCount : Byte;
                   END;

     BitMapType = PACKED ARRAY [0..7] OF BOOLEAN;

     BDSElement = RECORD
                    BuffSize : INTEGER;
                    BuffPtr : Ptr;
                    DataSize : INTEGER;
                    UserBytes : LongInt;
                  END;

     BDSType = ARRAY [0..7] OF BDSElement;

     BDSPtr = ^BDSType;

     ABusRecord = RECORD
                    abOpCode : abCallType;
                    abResult : INTEGER;
                    abUserReference : LongInt;

                    CASE abProtoType OF
                      lapProto:
                        (lapAddress : LAPAdrBlock;
                         lapReqCount : INTEGER;
                         lapActCount : INTEGER;
                         lapDataPtr : Ptr;
                        );

                      ddpProto:
                        (ddpType : Byte;
                         ddpSocket : Byte;
                         ddpAddress : AddrBlock;
                         ddpReqCount : INTEGER;
                         ddpActCount : INTEGER;
                         ddpDataPtr : Ptr;
                         ddpNodeID : Byte;
                        );

                      nbpProto:
                        (nbpEntityPtr : EntityPtr;
                         nbpBufPtr : Ptr;
                         nbpBufSize : INTEGER;
                         nbpDataField : INTEGER;
                         nbpAddress : AddrBlock;
                         nbpRetransmitInfo : RetransType;
                        );

                      atpProto:
                        (
                         atpSocket : Byte;
                         atpAddress : AddrBlock;
                         atpReqCount : INTEGER;
                         atpDataPtr : Ptr;
                         atpRspBDSPtr : BDSPtr;
                         atpBitMap : BitMapType;
                         atpTransID : INTEGER;
                         atpActCount : INTEGER;
                         atpUserData : LongInt;
                         atpXO : BOOLEAN;
                         atpEOM : BOOLEAN;
                         atpTimeOut : Byte;
                         atpRetries : Byte;
                         atpNumBufs : Byte;
                         atpNumRsp : Byte;
                         atpBDSSize : Byte;

                         atpRspUData : LongInt;
                         atpRspBuf : Ptr;
                         atpRspSize : INTEGER;
                        );

                  END;

     ABRecPtr = ^ABusRecord;
     ABRecHandle = ^ABRecPtr;
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `LAPOpenProtocol` | `FUNCTION LAPOpenProtocol(theLAPType: ABByte; protoPtr: Ptr) : OsErr;` | `ABPasCalls.obj` | AppleTalk Link Access Protocol: attaches protocol handler `protoPtr` (NIL: the default) for ALAP type `theLAPType`. |
| `LAPCloseProtocol` | `FUNCTION LAPCloseProtocol(theLAPType: ABByte) : OsErr;` | `ABPasCalls.obj` | AppleTalk Link Access Protocol: detaches the handler of ALAP type `theLAPType`. |
| `LAPRead` | `FUNCTION LAPRead(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | AppleTalk Link Access Protocol: reads a frame as described by the ABusRecord `abRecord` (async if `async`). |
| `LAPWrite` | `FUNCTION LAPWrite(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | AppleTalk Link Access Protocol: sends a frame described by `abRecord`. |
| `LAPRdCancel` | `FUNCTION LAPRdCancel(abRecord: ABRecHandle) : OsErr;` | `ABPasCalls.obj` | AppleTalk Link Access Protocol: cancels a pending LAPRead. |
| `DDPOpenSocket` | `FUNCTION DDPOpenSocket(VAR theSocket: Byte; sktListener: Ptr) : OsErr;` | `ABPasCalls.obj` | Datagram Delivery Protocol: opens socket `theSocket` (0: any) with listener `sktListener`. |
| `DDPCloseSocket` | `FUNCTION DDPCloseSocket(theSocket: Byte) : OsErr;` | `ABPasCalls.obj` | Datagram Delivery Protocol: closes socket `theSocket`. |
| `DDPRead` | `FUNCTION DDPRead(abRecord: ABRecHandle; retCksumErrs: BOOLEAN; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | Datagram Delivery Protocol: reads a datagram into `abRecord` (`retCksumErrs`: also those with checksum errors). |
| `DDPWrite` | `FUNCTION DDPWrite(abRecord: ABRecHandle; doCheckSum: BOOLEAN; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | Datagram Delivery Protocol: sends a datagram described by `abRecord` (`doCheckSum`: with a checksum). |
| `DDPRdCancel` | `FUNCTION DDPRdCancel(abRecord: ABRecHandle) : OsErr;` | `ABPasCalls.obj` | Datagram Delivery Protocol: cancels a pending DDPRead. |
| `NBPLoad` | `FUNCTION NBPLoad: OsErr;` | `ABPasCalls.obj` | Name Binding Protocol: reads the NBP code into memory. |
| `NBPUnLoad` | `FUNCTION NBPUnLoad: OsErr;` | `ABPasCalls.obj` | Name Binding Protocol: makes the NBP code purgeable. |
| `NBPLookUp` | `FUNCTION NBPLookUp(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | Name Binding Protocol: looks up the network addresses of the entity names matching `abRecord` (wildcards allowed). |
| `NBPConfirm` | `FUNCTION NBPConfirm(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | Name Binding Protocol: confirms that an entity name is still at its address. |
| `NBPRegister` | `FUNCTION NBPRegister(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | Name Binding Protocol: registers an entity name at a socket. |
| `NBPRemove` | `FUNCTION NBPRemove(entityName: EntityPtr) : OsErr;` | `ABPasCalls.obj` | Name Binding Protocol: removes the registered entity name `entityName`. |
| `NBPExtract` | `FUNCTION NBPExtract(theBuffer: Ptr; numInBuf: INTEGER; whichOne: INTEGER; VAR abEntity: EntityName; VAR address: AddrBlock) : OsErr;` | `ABPasCalls.obj` | Name Binding Protocol: returns the `whichOne`th entity name and address found by NBPLookUp in buffer `theBuffer`. |
| `ATPLoad` | `FUNCTION ATPLoad: OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: reads the ATP code into memory. |
| `ATPUnLoad` | `FUNCTION ATPUnLoad: OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: makes the ATP code purgeable. |
| `ATPOpenSocket` | `FUNCTION ATPOpenSocket(addrRcvd: AddrBlock; VAR atpSocket: Byte) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: opens a responding socket accepting requests from `addrRcvd`. |
| `ATPCloseSocket` | `FUNCTION ATPCloseSocket(atpSocket: Byte) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: closes socket `atpSocket`. |
| `ATPSndRequest` | `FUNCTION ATPSndRequest(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: sends a request and waits for its response (described by `abRecord`). |
| `ATPGetRequest` | `FUNCTION ATPGetRequest(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: waits for a request on a responding socket. |
| `ATPSndRsp` | `FUNCTION ATPSndRsp(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: sends a response to a request. |
| `ATPAddRsp` | `FUNCTION ATPAddRsp(abRecord: ABRecHandle) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: sends one additional response packet. |
| `ATPRequest` | `FUNCTION ATPRequest(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: like ATPSndRequest (newer form). |
| `ATPResponse` | `FUNCTION ATPResponse(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: like ATPSndRsp (newer form). |
| `ATPReqCancel` | `FUNCTION ATPReqCancel(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: cancels a pending ATPRequest. |
| `ATPRspCancel` | `FUNCTION ATPRspCancel(abRecord: ABRecHandle; async: BOOLEAN) : OsErr;` | `ABPasCalls.obj` | AppleTalk Transaction Protocol: cancels a pending ATPResponse. |
| `RemoveHdlBlks` | `PROCEDURE RemoveHdlBlks;` | `ABPasCalls.obj` | Releases the handles of the parameter blocks of completed asynchronous calls. |
| `GetNodeAddress` | `FUNCTION GetNodeAddress(VAR myNode, myNet: INTEGER) : OSErr;` | `ABPasCalls.obj` | Returns this node's AppleTalk node and network numbers. |
| `MPPOpen` | `FUNCTION MPPOpen: OSErr;` | `ABPasCalls.obj` | Opens the AppleTalk drivers (.MPP, and .ATP). |
| `MPPClose` | `FUNCTION MPPClose: OSErr;` | `ABPasCalls.obj` | Closes the AppleTalk drivers. |
| `IsMPPOpen` | `FUNCTION IsMPPOpen: BOOLEAN;` | `ABPasCalls.obj` | Returns TRUE if the .MPP driver is open. |
| `IsATPOpen` | `FUNCTION IsATPOpen: BOOLEAN;` | `ABPasCalls.obj` | Returns TRUE if the .ATP driver is open. |
