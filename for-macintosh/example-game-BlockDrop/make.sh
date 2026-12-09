#!/bin/sh
# make.sh -- build BlockDrop, a falling-block puzzle game for the Macintosh,
# on a PC with the Lisa Pascal cross-compiler's Macintosh tools
# (https://github.com/TorZidan/LisaPascalCrossCompiler, folder for-macintosh:
# the Lisa Workshop's Macintosh Software Supplement, as Python tools).
#
# The steps (for-macintosh/macbuild.py, the same as Apple's Example/Exec on
# the Lisa):
#   1. check BLOCKDROP.TEXT for Lisa Pascal's 8-character identifier rule,
#      also against the Macintosh interface units it uses
#      ($LISA_PASCAL/pascal/audit_8char.py)
#   2. compile BLOCKDROP.TEXT with $M+               -> build/BlockDrop.OBJ
#   3. link it with the Macintosh libraries (MinLink) -> build/BlockDropL.OBJ
#   4. RMaker BLOCKDROPR.TEXT (menus, window, About box, icon, and the code)
#                                                     -> build/BlockDrop.Rsrc
#   5. MacCom: put the application "Block Drop" (type APPL, creator BDRP) on a
#      400K Macintosh disk image                      -> build/BlockDrop.dsk
#      and the same disk as a DiskCopy 4.2 image      -> build/BlockDrop.dc42
#
#   ./make.sh                 build
#   ./make.sh clean           delete build/
#
# The disk image is a startup disk when the supplement's Macintosh build disk,
# 5-85_Mac_Build_Disk.dc42, is found (its System and Finder are copied; see
# for-macintosh/README.md, "The supplement's floppy disk images"); otherwise
# it holds only the application: mount it in the emulator next to a startup
# disk. Run it in an emulator such as Mini vMac or https://infinitemac.org/:
# drop build/BlockDrop.dsk on it. BlockDrop.dc42 is for tools and emulators
# that want DiskCopy 4.2 images (Mini vMac opens a .dc42 locked, and cannot
# start up from it).
#
# Environment:
#   LISA_PASCAL   the LisaPascalCrossCompiler folder (default: the one this
#                 example is in, ../..)
#   BUILD_DISK    the supplement's Macintosh build disk image (default:
#                 $LISA_PASCAL/for-macintosh/tests/workshop3.9_supplement_DO_NOT_COMMIT/5-85_Mac_Build_Disk.dc42)
#   DISK_IMAGE    the Macintosh disk image to put BlockDrop on (default:
#                 build/BlockDrop.dsk and build/BlockDrop.dc42, made anew;
#                 an existing image named here gets BlockDrop added, and no
#                 other image is made). A name ending in .dc42 gives a
#                 DiskCopy 4.2 image, any other a raw image (better for
#                 emulators: Mini vMac opens .dc42 images locked)
#   BUILD_DIR     where the outputs go (default: build)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LISA_PASCAL=${LISA_PASCAL:-$HERE/../..}
BUILD_DIR=${BUILD_DIR:-$HERE/build}
APP_NAME="Block Drop"           # the name on the Macintosh disk (and the volume's)

die() { echo "make.sh: $*" >&2; exit 1; }

cd "$HERE"
case "$1" in
  clean) rm -rf "$BUILD_DIR"; echo "deleted $BUILD_DIR/"; exit 0 ;;
  "")    ;;
  *)     die "unknown argument '$1' (use: clean, or nothing to build)" ;;
esac

[ -d "$LISA_PASCAL" ] || die "no compiler at $LISA_PASCAL (set LISA_PASCAL)"
LISA_PASCAL=$(cd "$LISA_PASCAL" && pwd)
MAC=$LISA_PASCAL/for-macintosh
[ -f "$MAC/macbuild.py" ] || die "no for-macintosh/macbuild.py in $LISA_PASCAL (set LISA_PASCAL)"
[ -f "$LISA_PASCAL/pascal/audit_8char.py" ] || die "no pascal/audit_8char.py in $LISA_PASCAL"
command -v python3 > /dev/null || die "python3 is needed"
for f in BLOCKDROP.TEXT BLOCKDROPR.TEXT; do [ -f "$HERE/$f" ] || die "no $f in $HERE"; done
BUILD_DISK=${BUILD_DISK:-$MAC/tests/workshop3.9_supplement_DO_NOT_COMMIT/5-85_Mac_Build_Disk.dc42}

# The build folder is the prefix volume: everything built goes there. The
# sources are read from this folder ($HERE/BlockDrop names BLOCKDROP.TEXT
# and, with R, BLOCKDROPR.TEXT).
mkdir -p "$BUILD_DIR"
BUILD_DIR=$(cd "$BUILD_DIR" && pwd)
rm -f "$BUILD_DIR/BLOCKDROP.TEXT" "$BUILD_DIR/BLOCKDROPR.TEXT"   # (copied there by older versions)

DC42_IMAGE=
if [ -z "$DISK_IMAGE" ]; then
  DISK_IMAGE=$BUILD_DIR/BlockDrop.dsk
  DC42_IMAGE=$BUILD_DIR/BlockDrop.dc42
  rm -f "$DISK_IMAGE" "$DC42_IMAGE"
else
  DISK_IMAGE=$(cd "$(dirname "$DISK_IMAGE")" && pwd)/$(basename "$DISK_IMAGE")
fi
BOOT_OPT=
if [ -f "$BUILD_DISK" ]; then
  BOOT_OPT="-b $BUILD_DISK"
else
  echo "Note: file $BUILD_DISK not found: the generated disk image will not be a startup/bootable disk (to fix, set BUILD_DISK to a valid path to file 5-85_Mac_Build_Disk.dc42)"
fi

echo "=== $APP_NAME (Macintosh application)"
echo "checking 8-character identifier rules in BLOCKDROP.TEXT (audit_8char.py)"
( cd "$BUILD_DIR" && LISA_BOOT=$MAC/lib python3 "$LISA_PASCAL/pascal/audit_8char.py" -q \
    --boot "$MAC/lib" "$HERE/BlockDrop" ) ||
  die "audit_8char.py found identifier collisions in BLOCKDROP.TEXT"

echo "building with macbuild.py"
log="$BUILD_DIR/macbuild.log"
( cd "$BUILD_DIR" && python3 "$MAC/macbuild.py" -c BDRP -d "$DISK_IMAGE" $BOOT_OPT -n "$APP_NAME" -o . "$HERE/BlockDrop" \
    < /dev/null > "$log" 2>&1 ) ||
  { tail -40 "$log"; die "the build failed (see $log)"; }
echo "  $(grep 'Compilation complete' "$log" | sed 's/^ *//')"
echo "  $(grep '^BlockDropL.OBJ' "$log")"
echo "  $(grep 'resources,' "$log" | sed 's/^\.\///')"
echo "  $(grep "^$(basename "$DISK_IMAGE"):" "$log" || grep "'$APP_NAME' (APPL" "$log")"
echo "  $DISK_IMAGE"

if [ -n "$DC42_IMAGE" ]; then
  # the same disk as a DiskCopy 4.2 image: MacCom again, onto a new .dc42
  ( cd "$BUILD_DIR" && python3 "$MAC/maccom.py" -c BDRP -B $BOOT_OPT "$DC42_IMAGE" BlockDrop.Rsrc "$APP_NAME" \
      < /dev/null >> "$log" 2>&1 ) ||
    { tail -20 "$log"; die "making $DC42_IMAGE failed (see $log)"; }
  echo "  $DC42_IMAGE"
fi
