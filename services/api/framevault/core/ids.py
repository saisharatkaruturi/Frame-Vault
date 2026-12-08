"""UUIDv7 generation (time-ordered primary keys, T-1601).

Python 3.14 adds ``uuid.uuid7``; until then we implement RFC 9562 directly.
"""

from __future__ import annotations

import os
import threading
import time
import uuid

_lock = threading.Lock()
_last_ms = 0
_seq = 0


def uuid7() -> uuid.UUID:
    """Return an RFC 9562 version-7 UUID, monotonic within this process."""
    global _last_ms, _seq
    with _lock:
        ms = time.time_ns() // 1_000_000
        if ms <= _last_ms:
            # Same (or regressed) millisecond: bump a 12-bit counter in rand_a.
            ms = _last_ms
            _seq += 1
            if _seq > 0xFFF:
                ms += 1
                _seq = 0
        else:
            _seq = int.from_bytes(os.urandom(2), "big") & 0x7FF  # leave headroom
        _last_ms = ms
        rand_b = int.from_bytes(os.urandom(8), "big") & ((1 << 62) - 1)
        value = (
            ((ms & ((1 << 48) - 1)) << 80)
            | (0x7 << 76)
            | ((_seq & 0xFFF) << 64)
            | (0b10 << 62)
            | rand_b
        )
    return uuid.UUID(int=value)
