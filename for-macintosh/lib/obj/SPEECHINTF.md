# `SPEECHINTF` (`obj/SpeechIntf.obj`) — Speech (MacinTalk)

[Back to Library Index](LIBRARIES.md)

The interface to MacinTalk, the speech synthesizer: opening the speech driver, rate, pitch and voice, conversion of English text to phonemes (Reader), and speaking phonemes.

- **Interface file**: `for-macintosh/lib/obj/SpeechIntf.obj` (Macintosh Pascal unit `SpeechIntf`; the interface text is embedded in it)
- **Code**: no inline traps; the others are in `obj/SpeechAsm.obj`
- **Contents**: 7 procedures and functions; uses `MemTypes`, `QuickDraw`, `OSIntf`, `ToolIntf`

## Importing and Linking

```pascal
{$U-}
USES {$U Obj/MemTypes} MemTypes,
     {$U Obj/QuickDraw} QuickDraw,
     {$U Obj/OSIntf} OSIntf,
     {$U Obj/ToolIntf} ToolIntf,
     {$U Obj/SpeechIntf} SpeechIntf;
```

Link with Apple's `Example/SpeechLink` list (or a larger one), which includes `obj/SpeechAsm`:

```sh
python3 for-macintosh/macbuild.py -l Example/SpeechLink Example/MyProg
```

## Constants, Types and Variables

```pascal
CONST
        noExcpsFile  = '';
        noReader = 'noReader';
        fullUnitT = -4000;

TYPE
        SpeechErr = Integer;
        SpeechRecord  = array [0..99] of byte;
        SpeechPointer = ^SpeechRecord;
        SpeechHandle  = ^SpeechPointer;

        Sex      = (Male, Female);
        F0Mode   = (Natural, Robotic, NoChange);
        Language = (xEnglish, French, Spanish, German, Italian);

        VoiceRecord = RECORD
                        theSex:       Sex;
                        theLanguage:  Language;
                        theRate:      INTEGER;
                        thePitch:     INTEGER;
                        theMode:      F0Mode;
                        theName:      Str255;
                        refCon:       LongInt;
                      END;
        VoicePtr = ^VoiceRecord;
```

## Procedures and Functions

The **Implementation** column gives the trap word of a routine that the compiler calls inline (an A-line trap into the ROM), or the object file that defines it.

| Routine | Signature | Implementation | Description |
|---|---|---|---|
| `SpeechOn` | `FUNCTION SpeechOn(ExcpsFile: Str255; VAR theSpeech: SpeechHandle) : SpeechErr;` | `SpeechAsm.obj` | Opens the MacinTalk speech driver; `ExcpsFile` names the exception-rules file for Reader (`noExcpsFile`: basic rules; `noReader`: no Reader). Returns the speech handle in `theSpeech`. |
| `SpeechOff` | `PROCEDURE SpeechOff(theSpeech: SpeechHandle);` | `SpeechAsm.obj` | Closes the speech driver and releases `theSpeech`. |
| `SpeechRate` | `PROCEDURE SpeechRate(theSpeech: SpeechHandle; theRate: Integer);` | `SpeechAsm.obj` | Sets the speaking rate (words per minute, 85..425). |
| `SpeechPitch` | `PROCEDURE SpeechPitch(theSpeech: SpeechHandle; thePitch: Integer; theMode: F0Mode);` | `SpeechAsm.obj` | Sets the pitch (65..500 Hz) and intonation mode (`Natural`, `Robotic`). |
| `SpeechSex` | `PROCEDURE SpeechSex(theSpeech: SpeechHandle; theSex: Sex);` | `SpeechAsm.obj` | Sets the voice (`Male`, `Female`); reserved for future implementation. |
| `Reader` | `FUNCTION Reader(theSpeech: SpeechHandle; EnglishInput: Ptr; InputLength: LongInt; PhoneticOutput: Handle) : SpeechErr;` | `SpeechAsm.obj` | Converts `InputLength` bytes of English text at `EnglishInput` into phonemes in handle `PhoneticOutput`. |
| `MacinTalk` | `FUNCTION MacinTalk(theSpeech: SpeechHandle; Phonemes: Handle) : SpeechErr;` | `SpeechAsm.obj` | Speaks the phonemes in handle `Phonemes`. |
