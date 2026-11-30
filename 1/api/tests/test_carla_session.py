# -*- coding: utf-8 -*-
"""Offline contract tests for CARLA session ownership and process leases."""
import os
import subprocess
import sys

import pytest

API_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if API_DIR not in sys.path:
    sys.path.insert(0, API_DIR)

from carla_session import (  # noqa: E402
    CarlaSessionBusyError,
    CarlaSessionCoordinator,
    CarlaSessionError,
    CarlaTickOwnershipError,
    CarlaWorldLease,
)


class FakeSource:
    def __init__(self, connect_ok=True):
        self.connected = False
        self._synchronous = True
        self.connect_ok = connect_ok
        self.disconnect_calls = 0
        self.disconnect_error = False
        self.tick_calls = 0

    def is_connected(self):
        return self.connected

    def connect(self, host, port):
        self.connected = bool(self.connect_ok)
        return self.connected

    def disconnect(self):
        self.disconnect_calls += 1
        if self.disconnect_error:
            raise RuntimeError("simulated cleanup failure")
        self.connected = False

    def tick(self):
        self.tick_calls += 1
        return True


def _coordinator(tmp_path, source=None):
    source = source or FakeSource()

    def lease_factory(host, port, owner):
        return CarlaWorldLease(host, port, owner=owner, lock_dir=str(tmp_path))

    return CarlaSessionCoordinator(
        source_factory=lambda: source,
        lease_factory=lease_factory,
    ), source


def test_world_lease_is_exclusive_and_released(tmp_path):
    first = CarlaWorldLease("127.0.0.1", 2000, "first", str(tmp_path))
    second = CarlaWorldLease("127.0.0.1", 2000, "second", str(tmp_path))
    assert first.acquire() is True
    assert second.acquire() is False
    first.release()
    assert second.acquire() is True
    second.release()


def test_coordinator_owns_one_source_and_session_lifecycle(tmp_path):
    coordinator, source = _coordinator(tmp_path)
    assert coordinator.get_source() is source
    assert coordinator.get_source() is source
    assert coordinator.status()["state"] == coordinator.DISCONNECTED

    coordinator.connect()
    connected = coordinator.status()
    assert connected["connected"] is True
    assert connected["lease_held"] is True
    assert connected["session_id"]
    assert connected["tick_owner"] is None

    coordinator.start_perception()
    assert coordinator.status()["state"] == coordinator.PERCEPTION_RUNNING
    assert coordinator.status()["tick_owner"] == "realtime_detector"
    assert coordinator.tick("realtime_detector") is True
    assert source.tick_calls == 1
    with pytest.raises(CarlaTickOwnershipError):
        coordinator.tick("benchmark")
    with pytest.raises(CarlaSessionBusyError):
        coordinator.disconnect()

    coordinator.stop_perception()
    assert coordinator.status()["state"] == coordinator.CONNECTED
    assert coordinator.status()["tick_owner"] is None
    coordinator.disconnect()
    assert source.disconnect_calls == 1
    assert coordinator.status()["state"] == coordinator.DISCONNECTED
    assert coordinator.status()["session_id"] is None


def test_failed_connect_releases_world_lease(tmp_path):
    coordinator, _ = _coordinator(tmp_path, FakeSource(connect_ok=False))
    with pytest.raises(CarlaSessionError):
        coordinator.connect()
    contender = CarlaWorldLease(
        "127.0.0.1", 2000, "contender", lock_dir=str(tmp_path)
    )
    assert contender.acquire() is True
    contender.release()
    assert coordinator.status()["lease_held"] is False


def test_second_coordinator_is_rejected_while_first_owns_world(tmp_path):
    first, _ = _coordinator(tmp_path)
    second, _ = _coordinator(tmp_path)
    first.connect()
    with pytest.raises(CarlaSessionBusyError):
        second.connect()
    first.disconnect()


def test_disconnect_is_idempotent_before_connect(tmp_path):
    coordinator, source = _coordinator(tmp_path)
    coordinator.disconnect()
    assert source.disconnect_calls == 0
    assert coordinator.status()["state"] == coordinator.DISCONNECTED

def test_async_mode_does_not_claim_or_allow_manual_tick(tmp_path):
    coordinator, source = _coordinator(tmp_path)
    source._synchronous = False
    coordinator.connect()
    coordinator.start_perception()
    assert coordinator.status()["simulation_mode"] == "asynchronous"
    assert coordinator.status()["tick_owner"] is None
    with pytest.raises(CarlaSessionError):
        coordinator.tick("realtime_detector")
    coordinator.stop_perception()
    coordinator.disconnect()


def test_localhost_and_loopback_share_one_lease_identity(tmp_path):
    localhost = CarlaWorldLease("localhost", 2000, "a", str(tmp_path))
    loopback = CarlaWorldLease("127.0.0.1", 2000, "b", str(tmp_path))
    assert localhost.path == loopback.path


def test_disconnect_cleanup_failure_keeps_world_lease(tmp_path):
    coordinator, source = _coordinator(tmp_path)
    coordinator.connect()
    source.disconnect_error = True

    with pytest.raises(CarlaSessionError):
        coordinator.disconnect()

    failed = coordinator.status()
    assert failed["state"] == coordinator.ERROR
    assert failed["lease_held"] is True
    with pytest.raises(CarlaSessionError):
        coordinator.connect()
    with pytest.raises(CarlaSessionError):
        coordinator.ensure_connected()
    with pytest.raises(CarlaSessionError):
        coordinator.start_perception()

    contender = CarlaWorldLease(
        "127.0.0.1", 2000, "contender", lock_dir=str(tmp_path)
    )
    assert contender.acquire() is False

    source.disconnect_error = False
    coordinator.disconnect()
    assert coordinator.status()["state"] == coordinator.DISCONNECTED
    assert coordinator.status()["lease_held"] is False




def test_world_lease_excludes_another_process(tmp_path):
    child_code = (
        "import sys, time; "
        "from carla_session import CarlaWorldLease; "
        "lease = CarlaWorldLease('127.0.0.1', 2000, 'child', sys.argv[1]); "
        "sys.exit(2) if not lease.acquire() else None; "
        "print('READY', flush=True); "
        "time.sleep(0.8); lease.release()"
    )
    child = subprocess.Popen(
        [sys.executable, "-c", child_code, str(tmp_path)],
        cwd=API_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        assert child.stdout.readline().strip() == "READY"
        contender = CarlaWorldLease(
            "127.0.0.1", 2000, "parent", lock_dir=str(tmp_path)
        )
        assert contender.acquire() is False
        assert child.wait(timeout=5) == 0
        assert contender.acquire() is True
        contender.release()
    finally:
        if child.poll() is None:
            child.terminate()
            child.wait(timeout=5)


