"""The link the local web-server manager's Open button opens (PRESS-0496).

Where the manager starts Pressless it says so with LWSM_MANAGED=1 and names,
in LWSM_OPEN_URL_FILE, a file its Open reads at click time (its ADR-0006,
LWSM-1587). Pressless keeps a one-use link there: the launch's, then a fresh
one in each request that spends a link, so the next click still gets in. The
file goes when the Face stops.

The variables are hints anyone can set, so the link goes only into a folder
this user owns and no one else can enter (0700); anywhere else nothing is
written. The file itself is owner-only (0600), written whole and renamed.
"""
from __future__ import annotations

import os
import stat
from pathlib import Path
from typing import TYPE_CHECKING

from pressless import safe_write, tray

if TYPE_CHECKING:
    from pressless.face import Face

FILE_VARIABLE = "LWSM_OPEN_URL_FILE"


def hand_over(served: Face, link: str) -> None:
    """Keep `link`, then a fresh link each time one is spent, where the
    manager's Open reads it, and remove the file when `served` stops. Does
    nothing unless the manager started Pressless and named a file it may
    use."""
    target = _target(served)
    if target is None:
        return

    def leave(text: str) -> None:
        try:
            safe_write.write_whole(target, text + "\n", prefix=".pressless-")
        except OSError as exc:
            served.note(f"the manager's link could not be written: {type(exc).__name__}")

    leave(link)
    served.after_link_spent(lambda: leave(served.fresh_link()))
    served.at_stop(lambda: _remove(target))


def _target(served: Face) -> Path | None:
    """The file LWSM_OPEN_URL_FILE names, where the manager started
    Pressless, the path is absolute, and its folder is this user's own
    0700 folder; otherwise None."""
    if not tray.left_to_the_manager():
        return None
    named = os.environ.get(FILE_VARIABLE, "")
    if not named:
        return None
    target = Path(named)
    if not target.is_absolute():
        served.note("the manager's link file is not an absolute path")
        return None
    try:
        folder = os.lstat(target.parent)
    except OSError:
        served.note("the manager's link folder cannot be read")
        return None
    if (not stat.S_ISDIR(folder.st_mode) or folder.st_uid != os.getuid()
            or stat.S_IMODE(folder.st_mode) != 0o700):
        served.note("the manager's link folder is not this user's private folder")
        return None
    return target


def _remove(target: Path) -> None:
    target.unlink(missing_ok=True)
