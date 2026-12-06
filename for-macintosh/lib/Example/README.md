# `lib/Example/`: Apple's link lists

These are Apple's **link lists** for Macintosh applications, copied unchanged
from the Lisa Workshop 3.9 Macintosh supplement (5/85), disk *Workshop
Supplement 3*, folder `3.9only/example/`. Each file is a plain list of the
Macintosh library object files a program is linked with, one per line, in
link order. The names refer to [`../obj/`](../obj).

| File | Links | Use it for |
|---|---|---|
| `MinLink.TEXT` | the base set: `QuickDraw`, `ToolTraps`, `OSTraps`, `PackTraps`, `PasLib`, `PasLibAsm`, `PasInit`, `RTLib` | most programs (the default of `macbuild.py`) |
| `PrintLink.TEXT` | the base set + `PrLink` | programs that print |
| `WritelnLink.TEXT` | the base set + `PrLink`, `WritelnWindow` | programs that use `WritelnWindow` for text output |
| `Graf3DLink.TEXT` | the base set + `Graf3D`, `Graf3DAsm`, `FixAsm` | programs that use `Graf3D` or `FixMath` |
| `SANELink.TEXT` | the base set + `PrLink`, `SANELibAsm` | programs that use SANE |
| `SpeechLink.TEXT` | the base set + `SpeechIntf`, `SpeechAsm` | programs that use the speech unit |
| `MaxLink.TEXT` | all of the above | programs that use several of these units (Skel) |

## How they are used

The linker reads a list wherever an input starts with `<`:

```sh
export LISA_BOOT=/path/to/for-macintosh/lib
python3 for-macintosh/maclink.py -o Example/FileL Example/File Example/FileAsm '<Example/PrintLink'
```

[`macbuild.py`](../../macbuild.py) does the same through its `-l` option
(default `Example/MinLink`):

```sh
python3 for-macintosh/macbuild.py -l Example/Graf3DLink Example/SineGrid
```

[`tests/run_mac_tests.py`](../../tests/run_mac_tests.py) builds each of
Apple's examples with the list Apple used for it: `PrintLink` for File,
`Graf3DLink` for SineGrid and Boxes, `MaxLink` for Skel, and so on.

## Why they are under `lib`

`lib` stands in for the Lisa's boot volume: it is the folder `$LISA_BOOT`
names. On the Lisa, the Workshop 3.9 Macintosh setup kept these files on the
boot volume as `Example/MinLink` and so on, next to the libraries
(`obj/QuickDraw`, ...). Apple's build script (`Example/Exec`) and the
examples' instructions name them that way.

The tools look up a relative name first in the current folder, then in
`$LISA_BOOT`. With Apple's layout kept here:

* `<Example/MinLink` finds `lib/Example/MinLink.TEXT`, and the `obj/...`
  names inside it find `lib/obj/...`, so Apple's commands work unchanged.
* Your project can have its own `Example/` folder of sources, as Apple's
  examples do, and still get these lists from the boot folder. If it has its
  own `Example/MinLink.TEXT`, that one wins.

The folder name `Example` is only Apple's convention. If it were renamed,
`Example/MinLink` in Apple's instructions and in `macbuild.py`'s default
would have to change too.
