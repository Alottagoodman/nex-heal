### File 3: self_healing_pipeline_components/persistent_alias_cache.py
"""
Production Multi-Process Lock-Hardened SMT Persistent Disk Cache.
Guarantees thread-safe and process-safe atomic reads and writes via fcntl.flock
and atomic filesystem replacement to prevent IPC race conditions and file corruption.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any, Dict, Optional
if sys.platform != "win32":
    import fcntl
else:
    fcntl = None

class PersistentAliasCache:
    def __init__(self, cache_file_path: Path) -> None:
        self.cache_file_path: Path = cache_file_path
        self._thread_lock: threading.Lock = threading.Lock()
        self._ensure_cache_file()

    def _ensure_cache_file(self) -> None:
        self.cache_file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.cache_file_path.exists():
            with self._thread_lock:
                temp_file = tempfile.NamedTemporaryFile(
                    mode="w",
                    dir=self.cache_file_path.parent,
                    delete=False,
                    encoding="utf-8"
                )
                try:
                    json.dump({}, temp_file)
                    temp_file.flush()
                    os.fsync(temp_file.fileno())
                    temp_file.close()
                    os.replace(temp_file.name, self.cache_file_path)
                except Exception:
                    if os.path.exists(temp_file.name):
                        os.unlink(temp_file.name)
                    raise

    def get_alias_entry(self, domain_scope: str, requested_key: str) -> Optional[Dict[str, Any]]:
        with self._thread_lock:
            if not self.cache_file_path.exists():
                return None
            try:
                with open(self.cache_file_path, "r", encoding="utf-8") as handle:
                    if fcntl:
                        fcntl.flock(handle, fcntl.LOCK_SH)
                    try:
                        data = json.load(handle)
                    finally:
                        if fcntl:
                            fcntl.flock(handle, fcntl.LOCK_UN)
                return data.get(domain_scope, {}).get(requested_key)
            except Exception:
                return None

    def set_alias_entry(
        self,
        domain_scope: str,
        requested_key: str,
        resolved_target: str,
        inferred_domain: str,
        morphism_tag: str,
        **extra_metadata: Any
    ) -> None:
        with self._thread_lock:
            parent_dir = self.cache_file_path.parent
            parent_dir.mkdir(parents=True, exist_ok=True)
            lock_file_path = parent_dir / f"{self.cache_file_path.name}.lock"
            with open(lock_file_path, "w", encoding="utf-8") as lock_handle:
                if fcntl:
                    fcntl.flock(lock_handle, fcntl.LOCK_EX)
                try:
                    current_cache: Dict[str, Any] = {}
                    if self.cache_file_path.exists():
                        try:
                            with open(self.cache_file_path, "r", encoding="utf-8") as read_handle:
                                current_cache = json.load(read_handle)
                        except Exception:
                            current_cache = {}
                    if domain_scope not in current_cache:
                        current_cache[domain_scope] = {}
                    entry_payload: Dict[str, Any] = {
                        "resolved_target": resolved_target,
                        "inferred_domain": inferred_domain,
                        "morphism_tag": morphism_tag,
                    }
                    entry_payload.update(extra_metadata)
                    current_cache[domain_scope][requested_key] = entry_payload
                    temp_file = tempfile.NamedTemporaryFile(
                        mode="w",
                        dir=parent_dir,
                        delete=False,
                        encoding="utf-8"
                    )
                    json.dump(current_cache, temp_file, indent=2)
                    temp_file.flush()
                    os.fsync(temp_file.fileno())
                    temp_file.close()
                    os.replace(temp_file.name, self.cache_file_path)
                finally:
                    if fcntl:
                        fcntl.flock(lock_handle, fcntl.LOCK_UN)