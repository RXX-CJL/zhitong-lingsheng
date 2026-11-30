# -*- coding: utf-8 -*-
"""CARLA world/session ownership shared by the API and standalone benchmark.

The OS-level lease is held for the whole connected session. It prevents another
project entrypoint from changing the same CARLA world while the current owner
is connected. External CARLA clients that do not use this module are outside
this advisory lock's enforcement boundary.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
import threading
import uuid
from pathlib import Path
from typing import Any

logger = logging.getLogger("zhitong_api")


class CarlaSessionError(RuntimeError):
    """Base error for CARLA session lifecycle failures."""


class CarlaSessionBusyError(CarlaSessionError):
    """The requested CARLA world is already leased by another project process."""


class CarlaTickOwnershipError(CarlaSessionError):
    """A caller attempted to tick a world owned by another runtime component."""


class CarlaWorldLease:
    """Cross-process, non-blocking exclusive lease for one CARLA host/port."""

    def __init__(self, host="127.0.0.1", port=2000, owner="zhitong-api", lock_dir=None):
        self.host = str(host).strip().lower()
        if self.host in ("localhost", "::1"):
            self.host = "127.0.0.1"
        self.port = int(port)
        self.owner = str(owner)
        digest = hashlib.sha256(
            f"{self.host}:{self.port}".encode("utf-8")
        ).hexdigest()[:20]
        self.path = Path(lock_dir or tempfile.gettempdir()) / (
            f"zhitong_carla_world_{digest}.lock"
        )
        self._file = None

    @property
    def acquired(self):
        return self._file is not None

    def acquire(self):
        if self._file is not None:
            return True
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle = open(self.path, "a+", encoding="utf-8")
        locked = False
        try:
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(" ")
                handle.flush()
            handle.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            locked = True
            handle.seek(0)
            handle.truncate()
            json.dump({
                "owner": self.owner,
                "pid": os.getpid(),
                "host": self.host,
                "port": self.port,
            }, handle, ensure_ascii=False)
            handle.flush()
            self._file = handle
            return True
        except (OSError, ImportError):
            if locked:
                self._unlock(handle)
            handle.close()
            return False
        except Exception:
            if locked:
                self._unlock(handle)
            handle.close()
            raise

    @staticmethod
    def _unlock(handle):
        try:
            handle.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        except (OSError, ImportError):
            pass

    def release(self):
        handle = self._file
        if handle is None:
            return
        self._file = None
        try:
            self._unlock(handle)
        finally:
            handle.close()

    def __enter__(self):
        if not self.acquire():
            raise CarlaSessionBusyError(
                f"CARLA world {self.host}:{self.port} is already owned"
            )
        return self

    def __exit__(self, exc_type, exc, tb):
        self.release()


class CarlaSessionCoordinator:
    """Own one CarlaSource, one connected session and one in-process tick owner."""

    DISCONNECTED = "DISCONNECTED"
    CONNECTING = "CONNECTING"
    CONNECTED = "CONNECTED"
    PERCEPTION_RUNNING = "PERCEPTION_RUNNING"
    DISCONNECTING = "DISCONNECTING"
    ERROR = "ERROR"

    def __init__(self, source_factory=None, lease_factory=None):
        self._source_factory = source_factory or self._default_source_factory
        self._lease_factory = lease_factory or CarlaWorldLease
        self._lock = threading.RLock()
        self._source = None
        self._lease = None
        self._session_id = None
        self._state = self.DISCONNECTED
        self._host = None
        self._port = None
        self._tick_owner = None
        self._perception_active = False
        self._last_error = None

    @staticmethod
    def _default_source_factory():
        # Delayed import keeps CLI help and offline tests independent of CARLA.
        from carla_source import CarlaSource
        return CarlaSource()

    def get_source(self):
        """Return the single coordinator-owned source instance."""
        with self._lock:
            if self._source is None:
                self._source = self._source_factory()
            return self._source

    def connect(self, host="127.0.0.1", port=2000):
        host, port = str(host), int(port)
        with self._lock:
            if self._state == self.ERROR:
                raise CarlaSessionError(
                    "Previous CARLA cleanup failed; retry disconnect before reconnecting"
                )
            source = self.get_source()
            if source.is_connected():
                if self._lease is None:
                    raise CarlaSessionError(
                        "CARLA source is connected without this coordinator's world lease"
                    )
                return source
            lease = self._lease_factory(host, port, owner="zhitong-api")
            if not lease.acquire():
                self._last_error = f"CARLA world {host}:{port} is busy"
                raise CarlaSessionBusyError(self._last_error)
            self._state = self.CONNECTING
            try:
                if not source.connect(host=host, port=port):
                    raise CarlaSessionError(
                        f"Unable to connect to CARLA at {host}:{port}"
                    )
                self._lease = lease
                self._session_id = uuid.uuid4().hex
                self._host, self._port = host, port
                self._tick_owner = None
                self._perception_active = False
                self._last_error = None
                self._state = self.CONNECTED
                logger.info(
                    "[CarlaSession] connected session=%s endpoint=%s:%s",
                    self._session_id, host, port,
                )
                return source
            except Exception as exc:
                lease.release()
                self._state = self.DISCONNECTED
                self._last_error = str(exc)
                raise

    def ensure_connected(self, host="127.0.0.1", port=2000):
        with self._lock:
            if self._state == self.ERROR:
                raise CarlaSessionError(
                    "Previous CARLA cleanup failed; retry disconnect before reconnecting"
                )
            source = self.get_source()
            if source.is_connected():
                if self._lease is None:
                    raise CarlaSessionError(
                        "CARLA source is connected without an owned world lease"
                    )
                return source
        return self.connect(host=host, port=port)

    def start_perception(self):
        with self._lock:
            if self._state == self.ERROR:
                raise CarlaSessionError(
                    "CARLA session is in ERROR; retry disconnect before starting perception"
                )
            source = self.get_source()
            if not source.is_connected() or self._lease is None:
                raise CarlaSessionError("CARLA session is not connected and leased")
            if self._tick_owner not in (None, "realtime_detector"):
                raise CarlaTickOwnershipError(
                    f"CARLA tick is owned by {self._tick_owner}"
                )
            synchronous = bool(getattr(source, "_synchronous", False))
            self._tick_owner = "realtime_detector" if synchronous else None
            self._perception_active = True
            self._state = self.PERCEPTION_RUNNING
    def stop_perception(self):
        with self._lock:
            self._perception_active = False
            if self._tick_owner == "realtime_detector":
                self._tick_owner = None
            if self._lease is not None and self._state not in (
                self.DISCONNECTING, self.ERROR
            ):
                self._state = self.CONNECTED

    def tick(self, owner="realtime_detector"):
        with self._lock:
            if self._state == self.ERROR:
                raise CarlaSessionError(
                    "CARLA session is in ERROR; retry disconnect before ticking"
                )
            source = self.get_source()
            if not source.is_connected() or self._lease is None:
                raise CarlaSessionError(
                    "Cannot tick an unowned or disconnected CARLA world"
                )
            if not getattr(source, "_synchronous", False):
                raise CarlaSessionError(
                    "Manual world.tick is disabled in asynchronous CARLA mode"
                )
            if str(owner) != "realtime_detector":
                raise CarlaTickOwnershipError(
                    f"Unsupported in-process tick owner: {owner}"
                )
            if self._tick_owner is None:
                self._tick_owner = str(owner)
            elif self._tick_owner != str(owner):
                raise CarlaTickOwnershipError(
                    f"CARLA tick owner is {self._tick_owner}; caller {owner} was rejected"
                )
            return bool(source.tick())


    def disconnect(self):
        with self._lock:
            if self._perception_active or self._tick_owner is not None:
                raise CarlaSessionBusyError(
                    "Stop realtime perception and release its tick ownership before disconnecting CARLA"
                )
            source, lease = self._source, self._lease
            self._state = self.DISCONNECTING
            try:
                if source is not None and source.is_connected():
                    source.disconnect()
            except Exception as exc:
                self._state = self.ERROR
                self._last_error = f"CARLA disconnect cleanup failed: {exc}"
                logger.exception("[CarlaSession] disconnect cleanup failed")
                raise CarlaSessionError(self._last_error) from exc

            self._source = None
            self._lease = None
            self._session_id = None
            self._host = self._port = None
            self._tick_owner = None
            self._perception_active = False
            self._state = self.DISCONNECTED
            self._last_error = None
            if lease is not None:
                lease.release()

    def status(self):
        with self._lock:
            connected = bool(
                self._source is not None and self._source.is_connected()
            )
            return {
                "state": self._state,
                "connected": connected,
                "simulation_mode": (
                    "synchronous"
                    if connected and getattr(self._source, "_synchronous", False)
                    else "asynchronous" if connected else None
                ),
                "session_id": self._session_id,
                "host": self._host,
                "port": self._port,
                "lease_held": bool(self._lease is not None and self._lease.acquired),
                "tick_owner": self._tick_owner,
                "perception_active": self._perception_active,
                "last_error": self._last_error,
            }


_default_coordinator = CarlaSessionCoordinator()


def get_carla_session_coordinator():
    """Return the process-wide CARLA session coordinator."""
    return _default_coordinator
