"""Runtime fixes for forensic-metascience-ai-toolkit 1.102.0; repos/ stays unmodified.

1. `tools/celltypes.py` `_BRACKETED_TRAILING_LETTERS` uses `[a-zA-Z]\\s*,?\\s*` inside `(...)+`: a space can match two ways,
   so a long prose cell after a closing bracket (Cochrane "characteristics of studies" tables) takes exponential time and
   hangs `metascience batch` for good. The replacement matches exactly the same strings, in linear time.
2. `fsclone.py` only makes storage-sharing copies on Linux. Here they are made with macOS `clonefile`.
3. `analysis_runs.py` keeps raw page images (about 15 MB per paper) in papers/.analysis_runs. They are stored with APFS
   transparent compression (15 times smaller, same bytes and hash when read; see apfs_small.py).
4. `analysis_runs.py` repeats every agent transcript in index.json and rewrites that file at each step. The transcript stays
   in runs/<id>.json, where the readers take it from, and is left out of the index.

Loaded in every Python of .venv by site-packages/metascience_hotfix.pth. Check: python -m metascience_hotfix
"""
import errno
import importlib.abc
import importlib.util
import json
import re
import sys

OLD = r"(?<=[)\]}])\s*((?:[a-zA-Z]\s*,?\s*)+)$"
NEW = r"(?<=[)\]}])\s*((?:[a-zA-Z](?:\s*,\s*|\s*))+)$"
PKG = "forensic_metascience_ai_toolkit."


def _celltypes(module):
    rx = getattr(module, "_BRACKETED_TRAILING_LETTERS", None)
    if rx is not None and rx.pattern == OLD:      # an upstream change is left alone
        module._BRACKETED_TRAILING_LETTERS = re.compile(NEW, rx.flags)


def _fsclone(module):
    if sys.platform != "darwin":
        return
    from apfs_small import clone

    def _clone(src, dst):
        try:
            clone(src, dst)
        except OSError as e:                      # anything unusual: the caller makes an ordinary copy
            raise OSError(errno.EOPNOTSUPP, str(e)) from e
    module._clone = _clone


def _analysis_runs(module):
    if sys.platform != "darwin":
        return
    from apfs_small import compress
    archive, store = module.Archive, module.Archive.object

    def object(self, source):
        record = store(self, source)
        path = self.base / "objects" / record["sha256"][:2] / record["sha256"]
        try:
            if path.stat().st_blocks * 512 >= record["size"]:     # not compressed yet
                compress(path)
        except OSError:
            pass
        return record

    def _index(self, obj):
        path = self.base / "index.json"
        idx = module.read(path, {"runs": {}})
        idx["runs"][obj["id"]] = {**obj, "n_items": len(obj["items"])}
        for run in idx["runs"].values():
            for key in ("items", "artifacts", "stage_output"):
                run.pop(key, None)
        module.atomic_write_text(path, json.dumps(idx))
        from forensic_metascience_ai_toolkit.integration import published
        published(self.root, obj)
    archive.object, archive._index = object, _index


PATCHES = {PKG + "tools.celltypes": _celltypes, PKG + "fsclone": _fsclone, PKG + "analysis_runs": _analysis_runs}


class _Finder(importlib.abc.MetaPathFinder):
    busy = False

    def find_spec(self, name, path=None, target=None):
        if name not in PATCHES or _Finder.busy:
            return None
        _Finder.busy = True
        try:
            spec = importlib.util.find_spec(name)
        finally:
            _Finder.busy = False
        if spec and spec.loader:
            run = spec.loader.exec_module
            def exec_module(module):
                run(module)
                PATCHES[name](module)
            spec.loader.exec_module = exec_module
        return spec


if not any(type(f).__name__ == "_Finder" and type(f).__module__ == "metascience_hotfix" for f in sys.meta_path):
    for _name, _patch in PATCHES.items():
        if _name in sys.modules:
            _patch(sys.modules[_name])
    sys.meta_path.insert(0, _Finder())

if __name__ == "__main__":
    from forensic_metascience_ai_toolkit import analysis_runs, fsclone
    from forensic_metascience_ai_toolkit.tools import celltypes
    ok = celltypes._BRACKETED_TRAILING_LETTERS.pattern == NEW and (sys.platform != "darwin" or (
        fsclone._clone.__module__ == analysis_runs.Archive.object.__module__ == "metascience_hotfix"))
    print("hotfix active" if ok else "HOTFIX NOT ACTIVE"); sys.exit(not ok)
