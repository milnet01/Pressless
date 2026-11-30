"""PRESS-0496: the link the local web-server manager's Open button opens.

LWSM's ADR-0006 and LWSM-1587: with LWSM_MANAGED=1, LWSM_OPEN_URL_FILE names
a file in a 0700 folder of the manager's own. Pressless keeps a one-use link
there, owner-only, a fresh one after each is spent, and removes it on stop.
Each server is started inside the test that uses it.
"""
from __future__ import annotations

import os
import stat
import sys
from pathlib import Path

import pytest
from _face_session import follow_link

from pressless import face, manager_link, tray

pytestmark = pytest.mark.skipif(
    sys.platform == "win32", reason="the manager runs Pressless on Linux only")


def _private_folder(tmp_path: Path) -> Path:
    folder = tmp_path / "lwsm"
    folder.mkdir(mode=0o700)
    folder.chmod(0o700)    # mkdir's mode is masked by the umask
    return folder


@pytest.fixture
def managed(monkeypatch, tmp_path):
    """A start by the manager, naming a file in a private folder."""
    target = _private_folder(tmp_path) / "open-url"
    monkeypatch.setenv("LWSM_MANAGED", "1")
    monkeypatch.setenv(manager_link.FILE_VARIABLE, str(target))
    return target


def test_each_spent_link_leaves_a_fresh_one(managed, tmp_path):
    """The file holds the launch's link, owner-only; following it leaves a
    fresh link there, which admits once; the stop removes the file.
    Breaks when the file keeps a spent link (the next Open is refused), is
    readable by others, or outlives the stop."""
    served = face.serve(tmp_path / "own")
    try:
        manager_link.hand_over(served, served.url)
        assert managed.read_text(encoding="utf-8") == served.url + "\n"
        assert stat.S_IMODE(managed.stat().st_mode) == 0o600

        for _ in range(2):    # the fresh one is renewed in its turn
            link = managed.read_text(encoding="utf-8").strip()
            assert follow_link(link)[0] == 303
            fresh = managed.read_text(encoding="utf-8").strip()
            assert fresh != link, "the spent link was left for the next click"
            assert stat.S_IMODE(managed.stat().st_mode) == 0o600
        assert follow_link(fresh)[0] == 303, "the fresh link does not admit"
        assert follow_link(link)[0] == 403
    finally:
        served.stop()
    assert not managed.exists(), "the link outlived the stop"
    assert os.listdir(managed.parent) == [], "a temporary file was left behind"


def _refused(monkeypatch, tmp_path, case):
    """Set up one start in which nothing may be written; the folder to check."""
    folder = _private_folder(tmp_path)
    monkeypatch.setenv("LWSM_MANAGED", "1")
    monkeypatch.setenv(manager_link.FILE_VARIABLE, str(folder / "open-url"))
    if case == "not managed":
        monkeypatch.setenv("LWSM_MANAGED", "0")
    elif case == "windows":
        monkeypatch.setattr(tray.sys, "platform", "win32")
    elif case == "relative":
        monkeypatch.chdir(folder)
        monkeypatch.setenv(manager_link.FILE_VARIABLE, "open-url")
    elif case == "others may enter":
        folder.chmod(0o755)
    elif case == "a link to a folder":
        real = folder
        folder = tmp_path / "pointer"
        folder.symlink_to(real)
        monkeypatch.setenv(manager_link.FILE_VARIABLE, str(folder / "open-url"))
    elif case == "no folder":
        monkeypatch.setenv(manager_link.FILE_VARIABLE, str(folder / "gone" / "open-url"))
    return folder


@pytest.mark.parametrize("case", ["not managed", "windows", "relative", "others may enter",
                                  "a link to a folder", "no folder"])
def test_nothing_is_written_outside_the_managers_private_folder(
        monkeypatch, tmp_path, case):
    """The variables are hints anyone can set, so the link goes only to an
    absolute path in this user's own 0700 folder, on Linux, under
    LWSM_MANAGED=1. Breaks when any of those checks is dropped."""
    folder = _refused(monkeypatch, tmp_path, case)
    served = face.serve(tmp_path / "own")
    try:
        manager_link.hand_over(served, served.url)
        assert follow_link(served.url)[0] == 303
        assert os.listdir(folder) == [], f"{case}: the link was written"
    finally:
        served.stop()
