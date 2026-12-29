"""Store files small on APFS: copy-on-write clones, and transparent compression (the file reads back byte for byte as before)."""
import ctypes, hashlib, os, struct
_libc = ctypes.CDLL(None, use_errno=True)
_lib = ctypes.CDLL("/usr/lib/libcompression.dylib")
_lib.compression_encode_buffer.restype = ctypes.c_size_t
_lib.compression_encode_buffer.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_int]
_libc.setxattr.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32, ctypes.c_int]
LZFSE, CHUNK, SHOW, UF_COMPRESSED = 0x801, 65536, 0x20, 0x20


def clone(src, dst):
    """dst (must not exist) shares src's storage until one of them changes."""
    if _libc.clonefile(os.fsencode(src), os.fsencode(dst), 0):
        e = ctypes.get_errno(); raise OSError(e, os.strerror(e), dst)


def compress(path):
    """Compress a private, finished file in place. True if it is now stored compressed; on any problem it keeps its plain content."""
    data = open(path, "rb").read(); mode = os.stat(path).st_mode & 0o777
    if len(data) < 16384 or len(data) >= 2**31: return False
    parts, buf = [], ctypes.create_string_buffer(CHUNK + 4096)
    for i in range(0, len(data), CHUNK):
        c = data[i:i + CHUNK]; n = _lib.compression_encode_buffer(buf, len(buf), c, len(c), None, LZFSE)
        parts.append(buf.raw[:n] if 0 < n < len(c) else b"\xff" + c)
    pos = 4 * (len(parts) + 1); table = [pos]
    for p in parts: pos += len(p); table.append(pos)
    if pos > 0.9 * len(data): return False
    fork = struct.pack(f"<{len(table)}I", *table) + b"".join(parts)
    head = struct.pack("<IIQ", 0x636D7066, 12, len(data))
    p, tmp = os.fsencode(path), os.fspath(path) + ".cmp"; t = os.fsencode(tmp)
    try:
        open(tmp, "wb").close()
        if _libc.setxattr(t, b"com.apple.ResourceFork", fork, len(fork), 0, SHOW) or _libc.setxattr(t, b"com.apple.decmpfs", head, len(head), 0, SHOW): return False
        os.chflags(tmp, UF_COMPRESSED)
        with open(tmp, "rb") as fh: same = fh.read() == data
        if not same: return False
        os.chmod(tmp, mode); os.replace(tmp, path); return True
    except OSError: return False
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
