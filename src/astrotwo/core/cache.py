# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Cache comune dei dati scaricati (A7).

Specifica: ``mdfiles/04-cache.md`` (stato ``approvato``).

- una sola cache per tutta l'app, in ``~/Library/Caches/AstroTwo/``;
- SQLite (``cache.sqlite``) per le righe dei moduli, file su disco
  (``files/<modulo>/``) per i dati in byte;
- ogni voce ha origine e data di scaricamento (UTC, ISO 8601) nel registro;
- un solo limite (5 × 10⁹ byte di default) sulla somma dei dati delle voci,
  con eliminazione LRU registrata nel log;
- nessuna richiesta di rete: i timeout comuni sono qui (``NETWORK_TIMEOUTS``)
  perché siano gli stessi per tutti i moduli.
"""

from __future__ import annotations

import hashlib
import logging
import os
import platform
import re
import shutil
import sqlite3
import tempfile
import threading
import time
import warnings
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

__all__ = [
    "DEFAULT_LIMIT_BYTES",
    "DEFAULT_ORPHAN_MIN_AGE",
    "NETWORK_TIMEOUTS",
    "CacheError",
    "CacheWarning",
    "CachedValue",
    "CacheTable",
    "CacheUsage",
    "NetworkTimeouts",
    "SharedCache",
    "default_cache_root",
    "default_data_root",
]

#: Limite unico di default: 5 GB = 5 × 10⁹ byte (CA2).
DEFAULT_LIMIT_BYTES = 5_000_000_000

#: Età minima (s) di un file orfano per eliminarlo: 10 minuti (D04, 2026-10-16). Un file più giovane può
#: essere la scrittura in corso di un altro thread o processo.
DEFAULT_ORPHAN_MIN_AGE = 600.0

# Cartelle già pulite dagli orfani in questo processo (D04: una sola volta per processo, alla prima apertura).
_CLEANED_ROOTS: set[Path] = set()
_CLEANED_LOCK = threading.Lock()

_DB_NAME = "cache.sqlite"
_FILES_DIR = "files"
_TMP_PREFIX = ".tmp-"
_MODULE_RE = re.compile(r"^\d{2}$")
_IDENT_RE = re.compile(r"^[a-z][a-z0-9_]*$")
_COLUMN_TYPES = frozenset({"TEXT", "REAL", "INTEGER", "BLOB"})

log = logging.getLogger("astrotwo.cache")


#: Attesa massima del lucchetto del database (s, §3 D04): 5 s come il default di ``sqlite3`` su macOS e Linux; 30 s su
#: Windows (D65-16, decisa dal proprietario il 2026-12-16: ``fsync`` e antivirus più lenti, T9 sul runner).
SQLITE_LOCK_TIMEOUT = 30.0 if os.name == "nt" else 5.0
#: Giornale di SQLite (§3 D04): ``DELETE`` su macOS e Linux; ``WAL`` su Windows (D65-16, seconda parte, decisa dal
#: proprietario il 2026-12-16): i lettori non bloccano chi scrive e i commit sono più brevi (T9 sul runner del build
#: dava ancora ``database is locked`` con 30 s di attesa).
SQLITE_JOURNAL_MODE = "WAL" if os.name == "nt" else "DELETE"
#: Attese tra i tentativi di ``os.replace`` (s, §3 D04, sprint W4a, 65 P36): su Windows un file aperto da un'altra
#: lettura (anche di questo processo, ``get`` di un altro thread) non si sostituisce (``PermissionError``, WinError 5)
#: finché la lettura non finisce; dopo circa 1,9 s la voce non si salva, con l'avviso ``CACHE_UNAVAILABLE``. macOS e
#: Linux: nessuna attesa, un ``PermissionError`` arriva a chi chiama come prima.
_REPLACE_PAUSES: tuple[float, ...] = (0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0) if os.name == "nt" else ()


def _replace_file(tmp: Path, final: Path) -> bool:
    """``os.replace`` con le attese di ``_REPLACE_PAUSES``; ``False`` se su Windows il file resta occupato."""
    for pause in _REPLACE_PAUSES:
        try:
            os.replace(tmp, final)
            return True
        except PermissionError:
            time.sleep(pause)
    try:
        os.replace(tmp, final)
    except PermissionError:
        if not _REPLACE_PAUSES:
            raise
        return False
    return True


@dataclass(frozen=True)
class NetworkTimeouts:
    """Timeout di rete comuni ai moduli del livello 1 (CA1), in secondi."""

    connect: float = 10.0
    read: float = 60.0

    def __post_init__(self) -> None:
        if not (self.connect > 0 and self.read > 0):
            raise ValueError("i timeout devono essere positivi")

    def as_requests(self) -> tuple[float, float]:
        """Forma ``(connessione, lettura)`` accettata da ``requests``."""
        return (self.connect, self.read)


#: Timeout di default: 10 s per la connessione, 60 s per la lettura (CA1).
NETWORK_TIMEOUTS = NetworkTimeouts()


class CacheError(Exception):
    """Errore della cache con identificatore della specifica (§10)."""

    def __init__(self, code: str, message: str, *, params: Mapping[str, object] | None = None,
                 **details: object) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.params = dict(params or {})  # valori JSON del messaggio (D40-3); il testo resta italiano e invariato
        self.details = details


class CacheWarning(UserWarning):
    """Avviso della cache (es. ``CACHE_UNAVAILABLE``): il programma continua."""

    def __init__(self, code: str, message: str, params: Mapping[str, object] | None = None) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.params = dict(params or {})


@dataclass(frozen=True)
class CachedValue:
    """Dato servito dalla cache con la sua provenienza (mai senza)."""

    module: str
    key: str
    data: object  # byte per i file, dizionario per le righe
    origin: str
    retrieved_at: datetime
    from_cache: bool = True


@dataclass(frozen=True)
class CacheUsage:
    """Spazio usato (somma dei dati delle voci) e limite, in byte."""

    total_bytes: int
    limit_bytes: int
    by_module: dict[str, int] = field(default_factory=dict)


def _windows_local_appdata() -> Path:
    """``%LOCALAPPDATA%`` (dati locali dell'utente, non copiati nei profili di rete); se manca, il suo default."""
    value = os.environ.get("LOCALAPPDATA", "")
    return Path(value) if value and os.path.isabs(value) else Path.home() / "AppData" / "Local"


def _xdg_folder(variable: str, default: str) -> Path:
    """Cartella XDG (XDG Base Directory Specification): la variabile se è un percorso assoluto, se no il default."""
    value = os.environ.get(variable, "")
    return Path(value) if value and os.path.isabs(value) else Path.home() / default


def default_cache_root(system: str | None = None) -> Path:
    """Cartella standard delle cache del sistema (D65-2; ``system`` = ``platform.system()`` se non dato).

    macOS ``~/Library/Caches/AstroTwo/`` (invariato); Windows ``%LOCALAPPDATA%\\AstroTwo\\Cache\\``; Linux e gli altri
    ``$XDG_CACHE_HOME/astrotwo/`` (di default ``~/.cache/astrotwo/``)."""
    system = platform.system() if system is None else system
    if system == "Darwin":
        return Path.home() / "Library" / "Caches" / "AstroTwo"
    if system == "Windows":
        return _windows_local_appdata() / "AstroTwo" / "Cache"
    return _xdg_folder("XDG_CACHE_HOME", ".cache") / "astrotwo"


def default_data_root(system: str | None = None) -> Path:
    """Cartella dei dati dell'app che si tengono (punti SED del 25, VOTable ricevuti via SAMP), D65-2.

    macOS ``~/Library/Application Support/AstroTwo/`` (invariato); Windows ``%LOCALAPPDATA%\\AstroTwo\\``; Linux e
    gli altri ``$XDG_DATA_HOME/astrotwo/`` (di default ``~/.local/share/astrotwo/``)."""
    system = platform.system() if system is None else system
    if system == "Darwin":
        return Path.home() / "Library" / "Application Support" / "AstroTwo"
    if system == "Windows":
        return _windows_local_appdata() / "AstroTwo"
    return _xdg_folder("XDG_DATA_HOME", ".local/share") / "astrotwo"


def _check_module(module: object) -> str:
    if not isinstance(module, str) or not _MODULE_RE.match(module):
        raise ValueError(f"identificativo di modulo non valido: {module!r} (es. '10')")
    return module


def _check_key(key: object) -> str:
    if not isinstance(key, str) or not key:
        raise ValueError("la chiave deve essere una stringa non vuota")
    return key


def _check_provenance(origin: object, retrieved_at: object) -> str:
    if not isinstance(origin, str) or not origin.strip():
        raise CacheError("CACHE_PROVENANCE_MISSING", "origine mancante: nessun dato senza provenienza",
                         params={"reason": "origin"})
    if not isinstance(retrieved_at, datetime):
        raise CacheError("CACHE_PROVENANCE_MISSING", "data di scaricamento mancante",
                         params={"reason": "retrieved_at"})
    if retrieved_at.tzinfo is None or retrieved_at.utcoffset() is None:
        raise CacheError("CACHE_PROVENANCE_MISSING", "data di scaricamento senza fuso orario: serve UTC",
                         params={"reason": "no_timezone"})
    return retrieved_at.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _parse_time(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def _value_size(value: object) -> int:
    if value is None:
        return 0
    if isinstance(value, (bytes, bytearray, memoryview)):
        return len(value)
    if isinstance(value, str):
        return len(value.encode("utf-8"))
    if isinstance(value, (bool, int, float)):
        return 8
    raise TypeError(f"valore non ammesso in una riga di cache: {type(value).__name__}")


class SharedCache:
    """Cache comune A7 (``04-cache.md`` §7).

    ``root`` si indica solo nei test (cartella temporanea) o per
    un'impostazione esplicita dell'utente; altrimenti è
    ``~/Library/Caches/AstroTwo/``.
    """

    def __init__(self, root: str | os.PathLike | None = None, limit_bytes: int = DEFAULT_LIMIT_BYTES,
                 orphan_min_age: float = DEFAULT_ORPHAN_MIN_AGE) -> None:
        if isinstance(limit_bytes, bool) or not isinstance(limit_bytes, int) or limit_bytes <= 0:
            raise ValueError("limit_bytes deve essere un intero positivo")
        if isinstance(orphan_min_age, bool) or not isinstance(orphan_min_age, (int, float)) or not orphan_min_age > 0:
            raise ValueError("orphan_min_age deve essere un numero di secondi positivo")
        self.root = Path(root) if root is not None else default_cache_root()
        self.limit_bytes = limit_bytes
        self.orphan_min_age = float(orphan_min_age)
        self.available = False
        self._db: sqlite3.Connection | None = None
        self._open()

    # -- apertura, ricreazione, chiusura ----------------------------------

    def _open(self) -> None:
        try:
            (self.root / _FILES_DIR).mkdir(parents=True, exist_ok=True)
            self._db = self._connect()
        except sqlite3.DatabaseError as exc:
            if self._is_corruption(exc):
                self._recreate("corrupt", f"database corrotto ({exc}): cache ricreata vuota", {"detail": str(exc)})
            else:
                self._disable("unusable", f"database non utilizzabile ({exc}): cache ignorata", {"detail": str(exc)})
            return
        except OSError as exc:
            self._disable("folder_unwritable", f"cartella {self.root} non scrivibile ({exc}): cache ignorata",
                          {"folder": str(self.root), "detail": str(exc)})
            return
        self.available = True
        with _CLEANED_LOCK:  # D04 (b): una sola volta per processo e per cartella
            first = self.root.resolve() not in _CLEANED_ROOTS
            _CLEANED_ROOTS.add(self.root.resolve())
        if first:
            self._remove_orphans()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.root / _DB_NAME, isolation_level=None, timeout=SQLITE_LOCK_TIMEOUT)
        try:
            db.execute(f"PRAGMA journal_mode={SQLITE_JOURNAL_MODE}")
            row = db.execute("PRAGMA quick_check").fetchone()
            if row is None or row[0] != "ok":
                raise sqlite3.DatabaseError(f"quick_check: {row}")
            db.execute(
                "CREATE TABLE IF NOT EXISTS registry ("
                " key TEXT PRIMARY KEY, module TEXT NOT NULL, kind TEXT NOT NULL,"
                " location TEXT NOT NULL, origin TEXT NOT NULL, retrieved_at TEXT NOT NULL,"
                " size INTEGER NOT NULL, last_use INTEGER NOT NULL, last_used_at TEXT NOT NULL)"
            )
            db.execute("CREATE TABLE IF NOT EXISTS meta (name TEXT PRIMARY KEY, value INTEGER NOT NULL)")
            db.execute("INSERT OR IGNORE INTO meta VALUES ('use_counter', 0)")
        except Exception:
            db.close()
            raise
        return db

    @staticmethod
    def _is_corruption(exc: sqlite3.DatabaseError) -> bool:
        text = str(exc).lower()
        return "not a database" in text or "malformed" in text or "quick_check" in text or "corrupt" in text

    def _recreate(self, reason: str, text: str, params: Mapping[str, object]) -> None:
        """Cache ricreata vuota (``CACHE_UNAVAILABLE`` con ``reason``, 04 §10.1)."""
        warnings.warn(CacheWarning("CACHE_UNAVAILABLE", text, {"reason": reason, **params}), stacklevel=3)
        log.warning("CACHE_UNAVAILABLE: %s", text)
        try:
            for suffix in ("", "-journal", "-wal", "-shm"):
                (self.root / f"{_DB_NAME}{suffix}").unlink(missing_ok=True)
            shutil.rmtree(self.root / _FILES_DIR, ignore_errors=True)
            (self.root / _FILES_DIR).mkdir(parents=True, exist_ok=True)
            self._db = self._connect()
        except (OSError, sqlite3.DatabaseError) as exc:
            self._disable("recreate_failed", f"ricreazione non riuscita ({exc}): cache ignorata",
                          {"detail": str(exc)})
            return
        self.available = True

    def _disable(self, reason: str, text: str, params: Mapping[str, object]) -> None:
        """Cache ignorata (``CACHE_UNAVAILABLE`` con ``reason``, 04 §10.1)."""
        warnings.warn(CacheWarning("CACHE_UNAVAILABLE", text, {"reason": reason, **params}), stacklevel=3)
        log.warning("CACHE_UNAVAILABLE: %s", text)
        self.available = False
        self._db = None

    def _remove_orphans(self) -> None:
        """File temporanei o senza registro più vecchi di ``orphan_min_age``: senza provenienza, si eliminano.

        D04 (a): un orfano più giovane può essere la scrittura in corso di un altro thread o processo.
        """
        known = {row[0] for row in self._db.execute("SELECT location FROM registry WHERE kind = 'file'")}
        files_dir = self.root / _FILES_DIR
        now = time.time()
        for path in files_dir.rglob("*"):
            try:
                if not path.is_file() or path.relative_to(files_dir).as_posix() in known:
                    continue
                age = now - path.stat().st_mtime
            except OSError:  # sparito nel frattempo (scrittura di un altro processo conclusa)
                continue
            if age >= self.orphan_min_age:
                path.unlink(missing_ok=True)
                log.info("file orfano eliminato: %s (età %.0f s, soglia %.0f s)", path, age, self.orphan_min_age)

    def close(self) -> None:
        if self._db is not None:
            self._db.close()
            self._db = None
        self.available = False

    def __enter__(self) -> SharedCache:
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # -- registro ----------------------------------------------------------

    def _next_use(self) -> int:
        self._db.execute("UPDATE meta SET value = value + 1 WHERE name = 'use_counter'")
        return self._db.execute("SELECT value FROM meta WHERE name = 'use_counter'").fetchone()[0]

    def _owner_check(self, module: str, key: str):
        row = self._db.execute(
            "SELECT module, kind, location, origin, retrieved_at, size FROM registry WHERE key = ?", (key,)
        ).fetchone()
        if row is not None and row[0] != module:
            raise CacheError(
                "CACHE_FORBIDDEN", f"la voce {key!r} appartiene al modulo {row[0]}, non al {module}",
                params={"reason": "other_module", "key": key, "owner": row[0], "module": module},
            )
        return row

    def _make_room(self, needed: int, replacing_key: str) -> None:
        """Elimina le voci usate meno di recente finché ``needed`` byte entrano."""
        total = self._db.execute("SELECT COALESCE(SUM(size), 0) FROM registry WHERE key != ?", (replacing_key,)).fetchone()[0]
        if total + needed <= self.limit_bytes:
            return
        victims = self._db.execute(
            "SELECT key, module, kind, location, size FROM registry WHERE key != ? ORDER BY last_use ASC",
            (replacing_key,),
        ).fetchall()
        for key, module, kind, location, size in victims:
            self._delete_entry(key, kind, location)
            log.info("eliminazione LRU: modulo %s, voce %r, %d byte (limite %d byte)", module, key, size, self.limit_bytes)
            total -= size
            if total + needed <= self.limit_bytes:
                return

    def _delete_entry(self, key: str, kind: str, location: str) -> None:
        self._db.execute("DELETE FROM registry WHERE key = ?", (key,))
        if kind == "file":
            (self.root / _FILES_DIR / location).unlink(missing_ok=True)
        else:
            self._db.execute(f'DELETE FROM "{location}" WHERE key = ?', (key,))

    def _check_fits(self, size: int, key: str) -> None:
        if size > self.limit_bytes:
            raise CacheError(
                "CACHE_FULL", f"la voce {key!r} ({size} byte) supera da sola il limite di {self.limit_bytes} byte",
                params={"key": key, "size": size, "limit": self.limit_bytes},
            )

    # -- dati in byte (file) ----------------------------------------------

    def put(self, module: str, key: str, data: bytes, origin: str, retrieved_at: datetime) -> None:
        """Salva ``data`` come file con la sua provenienza; applica il limite (LRU)."""
        module, key = _check_module(module), _check_key(key)
        stamp = _check_provenance(origin, retrieved_at)
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError("put accetta solo byte; per le righe usare table()")
        data = bytes(data)
        if not self.available:
            warnings.warn(CacheWarning("CACHE_UNAVAILABLE", "cache disattivata: voce non salvata",
                                       {"reason": "entry_not_saved"}), stacklevel=2)
            return
        self._check_fits(len(data), key)
        self._owner_check(module, key)
        location = f"{module}/{hashlib.sha256(key.encode('utf-8')).hexdigest()}.bin"
        final = self.root / _FILES_DIR / location
        final.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=_TMP_PREFIX, dir=final.parent)
        tmp = Path(tmp_name)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            self._db.execute("BEGIN IMMEDIATE")
            try:
                self._make_room(len(data), key)
                now = datetime.now(UTC).isoformat().replace("+00:00", "Z")
                self._db.execute(
                    "INSERT OR REPLACE INTO registry VALUES (?, ?, 'file', ?, ?, ?, ?, ?, ?)",
                    (key, module, location, origin, stamp, len(data), self._next_use(), now),
                )
                if not _replace_file(tmp, final):  # la voce diventa leggibile solo qui
                    self._db.execute("ROLLBACK")
                    warnings.warn(CacheWarning("CACHE_UNAVAILABLE", f"voce {key!r} in uso da un'altra lettura: "
                                               "non salvata", {"reason": "entry_not_saved"}), stacklevel=2)
                    return
                self._db.execute("COMMIT")
            except BaseException:
                self._db.execute("ROLLBACK")
                raise
        finally:
            tmp.unlink(missing_ok=True)

    def get(self, module: str, key: str) -> CachedValue | None:
        """Dato + provenienza, o ``None`` se assente; aggiorna l'ultimo uso."""
        module, key = _check_module(module), _check_key(key)
        if not self.available:
            return None
        row = self._owner_check(module, key)
        if row is None:
            return None
        _, kind, location, origin, stamp, _ = row
        if kind != "file":
            raise CacheError("CACHE_FORBIDDEN", f"la voce {key!r} è una riga della tabella {location}: usare table()",
                             params={"reason": "file_is_row", "key": key, "table": location})
        try:
            data = (self.root / _FILES_DIR / location).read_bytes()
        except OSError:
            # File sparito (es. pulizia del sistema): la voce non è più servibile.
            self._db.execute("DELETE FROM registry WHERE key = ?", (key,))
            return None
        self._touch(key)
        return CachedValue(module=module, key=key, data=data, origin=origin, retrieved_at=_parse_time(stamp))

    def _touch(self, key: str) -> None:
        now = datetime.now(UTC).isoformat().replace("+00:00", "Z")
        self._db.execute("BEGIN IMMEDIATE")
        self._db.execute("UPDATE registry SET last_use = ?, last_used_at = ? WHERE key = ?", (self._next_use(), now, key))
        self._db.execute("COMMIT")

    # -- righe (tabelle SQLite dei moduli) --------------------------------

    def table(self, module: str, name: str, columns: Mapping[str, str]) -> CacheTable:
        """Tabella SQLite propria del modulo, con colonne dichiarate dal modulo."""
        module = _check_module(module)
        if not isinstance(name, str) or not _IDENT_RE.match(name):
            raise ValueError(f"nome di tabella non valido: {name!r}")
        cols = dict(columns)
        if not cols:
            raise ValueError("servono le colonne della tabella")
        for col, sqltype in cols.items():
            if not _IDENT_RE.match(col) or col == "key":
                raise ValueError(f"nome di colonna non valido: {col!r}")
            if sqltype not in _COLUMN_TYPES:
                raise ValueError(f"tipo di colonna non ammesso: {sqltype!r} ({', '.join(sorted(_COLUMN_TYPES))})")
        return CacheTable(self, module, f"m{module}_{name}", cols)

    # -- stato e pulizia ----------------------------------------------------

    def usage(self) -> CacheUsage:
        if not self.available:
            return CacheUsage(total_bytes=0, limit_bytes=self.limit_bytes)
        rows = self._db.execute("SELECT module, SUM(size) FROM registry GROUP BY module").fetchall()
        by_module = {module: int(size) for module, size in rows}
        return CacheUsage(total_bytes=sum(by_module.values()), limit_bytes=self.limit_bytes, by_module=by_module)

    def clear(self, module: str | None = None) -> None:
        """Svuota tutta la cache o la parte di un modulo."""
        if module is not None:
            module = _check_module(module)
        if not self.available:
            return
        query = "SELECT key, kind, location FROM registry" + (" WHERE module = ?" if module else "")
        entries = self._db.execute(query, (module,) if module else ()).fetchall()
        self._db.execute("BEGIN IMMEDIATE")
        try:
            for key, kind, location in entries:
                self._delete_entry(key, kind, location)
            self._db.execute("COMMIT")
        except BaseException:
            self._db.execute("ROLLBACK")
            raise
        log.info("cache svuotata: %s (%d voci)", f"modulo {module}" if module else "tutti i moduli", len(entries))


class CacheTable:
    """Tabella SQLite di un modulo dentro la cache comune (``SharedCache.table``)."""

    def __init__(self, cache: SharedCache, module: str, sql_name: str, columns: dict[str, str]) -> None:
        self._cache = cache
        self.module = module
        self.sql_name = sql_name
        self.columns = columns
        if cache.available:
            cols = ", ".join(f'"{c}" {t}' for c, t in columns.items())
            cache._db.execute(f'CREATE TABLE IF NOT EXISTS "{sql_name}" (key TEXT PRIMARY KEY, {cols})')

    def put(self, key: str, row: Mapping[str, object], origin: str, retrieved_at: datetime) -> None:
        """Salva una riga con la sua provenienza; applica il limite (LRU)."""
        cache = self._cache
        key = _check_key(key)
        stamp = _check_provenance(origin, retrieved_at)
        if set(row) != set(self.columns):
            raise ValueError(f"colonne attese {sorted(self.columns)}, ricevute {sorted(row)}")
        size = sum(_value_size(row[c]) for c in self.columns)
        if not cache.available:
            warnings.warn(CacheWarning("CACHE_UNAVAILABLE", "cache disattivata: riga non salvata",
                                       {"reason": "row_not_saved"}), stacklevel=2)
            return
        cache._check_fits(size, key)
        cache._owner_check(self.module, key)
        names = ", ".join(f'"{c}"' for c in self.columns)
        marks = ", ".join("?" for _ in self.columns)
        cache._db.execute("BEGIN IMMEDIATE")
        try:
            cache._make_room(size, key)
            cache._db.execute(
                f'INSERT OR REPLACE INTO "{self.sql_name}" (key, {names}) VALUES (?, {marks})',
                (key, *(row[c] for c in self.columns)),
            )
            now = datetime.now(UTC).isoformat().replace("+00:00", "Z")
            cache._db.execute(
                "INSERT OR REPLACE INTO registry VALUES (?, ?, 'row', ?, ?, ?, ?, ?, ?)",
                (key, self.module, self.sql_name, origin, stamp, size, cache._next_use(), now),
            )
            cache._db.execute("COMMIT")
        except BaseException:
            cache._db.execute("ROLLBACK")
            raise

    def get(self, key: str) -> CachedValue | None:
        """Riga (dizionario) + provenienza, o ``None`` se assente."""
        cache = self._cache
        key = _check_key(key)
        if not cache.available:
            return None
        entry = cache._owner_check(self.module, key)
        if entry is None:
            return None
        _, kind, location, origin, stamp, _ = entry
        if kind != "row" or location != self.sql_name:
            raise CacheError("CACHE_FORBIDDEN", f"la voce {key!r} non appartiene alla tabella {self.sql_name}",
                             params={"reason": "wrong_table", "key": key, "table": self.sql_name})
        names = ", ".join(f'"{c}"' for c in self.columns)
        values = cache._db.execute(f'SELECT {names} FROM "{self.sql_name}" WHERE key = ?', (key,)).fetchone()
        if values is None:
            return None
        cache._touch(key)
        return CachedValue(
            module=self.module,
            key=key,
            data=dict(zip(self.columns, values, strict=True)),
            origin=origin,
            retrieved_at=_parse_time(stamp),
        )
