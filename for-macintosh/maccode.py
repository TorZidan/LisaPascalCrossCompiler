"""maccode - turn a linked Macintosh program (a Lisa-format linked .OBJ, as
maclink.py writes it) into CODE resources, as RMaker's "Type CODE" does.

The linked file is a Lisa executable whose code was linked for the Macintosh
(see maclink.py): references to other segments already point into the
Macintosh jump table.  The conversion:

  CODE 0   the jump table (Inside Macintosh II-61, "The Jump Table"):
             above-A5 size (32 + jump table size), below-A5 (globals) size,
             jump table size, jump table offset from A5 (32), then one 8-byte
             entry per Lisa jump table descriptor, in the same order:
               offset of the routine in its segment (2), MOVE.W #seg,-(SP)
               ($3F3C, segment number), _LoadSeg ($A9F0)
  CODE n   segment n (the Lisa segments in order, from 1): the offset of its
             first jump table entry (from the start of the jump table) and
             the number of its entries (2 + 2 bytes), then its code.  A
             segment without code (the Lisa Linker lists one for a segment
             name it saw, even when no module of it was selected) gives a
             4-byte CODE resource.

The routine offsets are relative to the segment's code (after the 4-byte
header): in the Lisa file, the code of a segment starts 8 bytes into it.
"""
from __future__ import annotations

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'linker'))
from lisaobj import CODEBLOCK, EXECUTABLE, STARTADDRESS, read_blocks  # noqa: E402
import rsrcfork  # noqa: E402

LOADSEG = 0xA9F0
MOVE_W_IMM_SP = 0x3F3C
JT_OFFSET = 32                 # the jump table starts 32 bytes above A5
MIN_GLOBALS = 512              # see below_a5_size

# CODE resource attributes, as RMaker sets them
ATTR_CODE0 = 0x20              # purgeable
ATTR_CODE1 = 0x34              # purgeable, locked, preload (the main segment)
ATTR_CODEN = 0x30              # purgeable, locked


class LinkedProgram:
    """the parts of a linked Lisa-format program that matter on the Macintosh"""

    def __init__(self, data: bytes):
        self.segments: list[tuple[int, int, bytes]] = []    # (base, size, code)
        self.descriptors: list[int] = []
        code_at: dict[int, bytes] = {}
        exe = None
        self.main_size = self.data_size = 0
        for b in read_blocks(data):
            if b.type == EXECUTABLE:
                exe = b.body
            elif b.type == CODEBLOCK:
                code_at[struct.unpack('>L', b.body[:4])[0]] = b.body[4:]
        if exe is None:
            raise ValueError('not a linked program (no Executable block)')
        jtl, jt_size, self.data_size, self.main_size = struct.unpack('>4L', exe[:16])
        p = 40
        nseg = struct.unpack('>H', exe[p:p + 2])[0]
        p += 2
        for _ in range(nseg):
            fa, packed, size, base = struct.unpack('>LHHL', exe[p:p + 12])
            p += 12
            if packed:
                raise ValueError('packed code is not supported: link without -p')
            self.segments.append((base, size - 8, code_at.get(base, b'') if fa else b''))
        ndesc = struct.unpack('>H', exe[p:p + 2])[0]
        p += 2
        for _ in range(ndesc):
            op, addr = struct.unpack('>HL', exe[p:p + 6])
            p += 6
            self.descriptors.append(addr)

    def segment_of(self, addr: int) -> tuple[int, int]:
        """(segment number from 1, offset in its code) of a code address"""
        for i, (base, size, code) in enumerate(self.segments):
            if base + 8 <= addr < base + 8 + max(size, 1):
                return i + 1, addr - base - 8
        raise ValueError('jump table address $%06X is in no segment' % addr)


def below_a5_size(prog: LinkedProgram) -> int:
    """the application globals: the main program's and the units' (the
    QuickDraw globals are among the units').  The value in the reference
    applications is never below 512."""
    return max(MIN_GLOBALS, prog.main_size + prog.data_size)


def code_resources(linked: bytes, first_id: int = 0) -> list[rsrcfork.Resource]:
    """CODE first_id (the jump table) and CODE first_id+1.. (the segments)"""
    prog = LinkedProgram(linked)
    entries = []
    per_seg: dict[int, list[int]] = {}
    for i, addr in enumerate(prog.descriptors):
        seg, off = prog.segment_of(addr)
        if off > 0xFFFF:
            raise ValueError('a jump table entry is more than 64K into segment %d' % seg)
        entries.append(struct.pack('>HHHH', off, MOVE_W_IMM_SP, seg, LOADSEG))
        per_seg.setdefault(seg, []).append(i)
    jt = b''.join(entries)
    code0 = struct.pack('>LLLL', JT_OFFSET + len(jt), below_a5_size(prog), len(jt), JT_OFFSET) + jt
    out = [rsrcfork.Resource(b'CODE', first_id, code0, ATTR_CODE0)]
    before = 0
    for n, (base, size, code) in enumerate(prog.segments, start=1):
        idx = per_seg.get(n, [])
        if idx and idx != list(range(idx[0], idx[0] + len(idx))):
            raise ValueError('the jump table entries of segment %d are not contiguous' % n)
        first = idx[0] if idx else before
        before = first + len(idx)
        hdr = struct.pack('>HH', 8 * first, len(idx))
        out.append(rsrcfork.Resource(b'CODE', first_id + n, hdr + code,
                                     ATTR_CODE1 if n == 1 else ATTR_CODEN))
    return out
