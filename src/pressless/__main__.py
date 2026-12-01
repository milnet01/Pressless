"""The program that gets packaged — PRESS-0022 § 4.5 and PRESS-0013 § 4.5.

`--assistant` is the AI helper's bridge (PRESS-0337 § 4.4): it prints no
report, since its stdout belongs to the protocol. The other two routes print
the same report first, one machine-readable line each. The
report's shape is a contract: the release job reads the exit code and
tests/features/packaging/ parses the lines.

    pressless: ok
    folder: <the folder, relative to the artefact's own folder>
    store: <keyring|file> <member name>

`--self-check` stops there. The double-click then serves the Face, with setup,
the editor, publishing, undo and the page editor on it, opens his browser,
and runs until the console window is closed or the tray icon's Stop is
chosen. Restart in Settings or the tray serves a fresh Face in the same
window (PRESS-0203, PRESS-0204). Every part is imported here at
module level, so a packaged `--self-check` proves each one loads in the bundle.
"""
from __future__ import annotations

import _thread
import ctypes
import errno
import os
import signal
import sys
import threading
import time
import urllib.parse
from collections.abc import Callable
from pathlib import Path
from typing import BinaryIO

from pressless import bridge


def _assistant(argv: list[str]) -> int | None:
    """`--assistant`'s bridge, run with the bridge's own code (PRESS-0337
    § 4.4); None where `argv` is not that route. A source run's may name the
    folder its Face uses; a packaged one finds its own, so a settings file
    cannot send its calls to another door."""
    told_folder = len(argv) == 2 and not getattr(sys, "frozen", False)
    if argv[:1] != ["--assistant"] or not (len(argv) == 1 or told_folder):
        return None
    return bridge.main(Path(argv[1]) if told_folder else None)


# The bridge needs no other part, so it starts before they load: an AI app
# starts one each time it opens (PRESS-0463).
if __name__ == "__main__" and (_routed := _assistant(sys.argv[1:])) is not None:
    raise SystemExit(_routed)

from pressless import (  # noqa: E402 -- after the bridge's route, above
    about,
    assistant,
    backups,
    cheatsheet,
    credentials,
    dashboard,
    domain,
    editor,
    face,
    files_screen,
    github_setup,
    google_setup,
    importing,
    installer,
    jpegxl_screen,
    languages,
    look_screen,
    manager_link,
    manual,
    netlify_move,
    netlify_setup,
    os_reason,
    overview,
    page_editor,
    paths,
    pressing,
    publishing,
    report,
    restarting,
    sendlog,
    settings,
    setup,
    shortcuts,
    sites,
    sites_screen,
    templates,
    tray,
    undo,
    updating,
    usage,
    votes_setup,
    words,
    youtube_screen,
)
from pressless.words import say  # noqa: E402

# Not `--assistant <folder>`: only a source run takes it (main's docstring),
# and a packaged one refuses it.
_USAGE = "usage: pressless [--self-check | --assistant]"
_LOCK_NAME = "pressless.lock"


def main(argv: list[str]) -> int:
    """Print the report, then serve unless this is --self-check.

    `--self-check` is non-zero only where a report question could not be
    answered at all -- NotPackaged, FolderUnusable, or choose() raising. A
    double-click also returns 1 where moving in, an Import's moves or the
    launch failed, an updated version could not be opened or the port
    PRESSLESS_PORT names is held, 2 where that names no port, 3 where another
    Pressless holds the folder, and 130 for an interrupt before the Face was
    waiting. An unknown argument exits 2, and `--assistant` returns the
    bridge's own code. A source run's `--assistant` takes the folder its Face
    uses (PRESS-0337 § 4.4); a packaged one finds its own, so a settings file
    cannot send its calls to another door. `store: file` is not a failure: this
    program cannot tell a machine with no store from a bundle that lost its
    metadata, and PRESS-0022 § 7 decides which by controlling the machine.
    """
    # PRESS-0428 § 4.3: out of the environment before anything starts a
    # program, so no browser, opener or helper inherits the session.
    resume = face.HandOver.read(os.environ.pop(installer.RESUME_VARIABLE, None))
    # PRESS-0337 § 4.4: before the report, since stdout is the protocol's.
    routed = _assistant(argv)
    if routed is not None:
        return routed
    if argv not in ([], ["--self-check"]):
        print(_USAGE, file=sys.stderr)
        raise SystemExit(2)

    _unbundle_environment()
    print("pressless: ok")
    try:
        own = paths.ensure(paths.own_folder())
        # Relative, so the report names no full path (docs/design.md
        # § Logging): a correct build prints Pressless-data, and anything else
        # is the misplacement PRESS-0022 INV-2 names.
        print(f"folder: {os.path.relpath(own, paths.artefact_path().parent)}")
    except (paths.NotPackaged, paths.FolderUnusable) as exc:
        print(f"folder: unanswered -- {exc}")
        return 1
    # PRESS-0241 § 4.3: before the Face, the tray or a translated line.
    words.choose(languages.for_screens(own)[0])

    try:
        choice = credentials.choose()
    except (credentials.NoStore, credentials.CredentialError) as exc:
        print(f"store: unanswered -- {type(exc).__name__}")
        return 1
    print(f"store: {choice.store} {choice.name}")

    if argv == ["--self-check"]:
        return 0
    named = os.environ.get(PORT_VARIABLE)
    try:
        port = port_from(named)
    except ValueError:
        print(say("main.port_unusable", name=PORT_VARIABLE, value=str(named)))
        return 2
    try:
        return _serve(own, port, resume=resume)
    except PortHeld as exc:
        told = face.sentence_for(exc, publishing=False)
        print(f"{told.what} {told.next}")
        return 1
    except KeyboardInterrupt:
        # Ctrl+C, or a closed terminal (_stop_on_close), before the Face was
        # waiting: he asked it to stop, so no words, and no traceback.
        return 130
    except Exception as exc:  # noqa: BLE001 -- the last resort at launch
        # A traceback names full paths, which the console must not carry
        # (PRESS-0011 § 4.5's rule, reached before handle_error exists).
        print(say("main.could_not_start", kind=type(exc).__name__))
        return 1


# PRESS-0431: the port a starter such as the local web-server manager names.
# Never a bare PORT, which any tool may export (PRESS-0011 § 8); run.sh
# passes the manager's PORT on under this name.
PORT_VARIABLE = "PRESSLESS_PORT"


class PortHeld(Exception):
    """The port PORT_VARIABLE named could not be bound. It reaches the
    console, never a page, but carries a sentence as every failure does."""

    def __init__(self, port: int) -> None:
        super().__init__(port)
        self.slots = {"port": str(port), "name": PORT_VARIABLE}


face.SENTENCES[PortHeld] = face.Sentence(
    "failure.main.PortHeld.what", face.Site.UNCHANGED, "failure.main.PortHeld.next")

# PRESS-0428 § 4.4: how long a Face that took a hand-over waits for an open
# tab to come back before opening a new one. A tab asks every two seconds.
RETURN_SECONDS = 6


class _Last:
    """What the last Face leaves the next (PRESS-0428 § 4.2): the site it
    served, None for one an update handed on, and its port and session."""

    def __init__(self, hand: face.HandOver | None) -> None:
        self.site: Path | None = None
        self.hand = hand


def port_from(text: str | None) -> int:
    """The port `text` names, or 0 for the system's choice. ValueError otherwise."""
    if text is None or text.strip() == "":
        return 0
    port = int(text.strip())   # ValueError for anything that is not a number
    if not 1 <= port <= 65535:
        raise ValueError(f"{port} is not a port number")
    return port


def _unbundle_environment() -> None:
    """Give every program Pressless starts the loader paths from before the
    bundle (PRESS-0146).

    PyInstaller points LD_LIBRARY_PATH at the bundle, keeping any earlier value
    as LD_LIBRARY_PATH_ORIG. A /bin/sh that is bash then loads the bundle's
    libreadline and dies, and the browser launchers are sh scripts. The loader
    read the variable when this process started, so changing it here moves
    only what children see.
    """
    if not getattr(sys, "frozen", False) or sys.platform == "win32":
        return
    installer.restore_loader_paths(os.environ)


def _lock_now(handle: BinaryIO) -> None:
    """Lock `handle` exclusively without waiting, or raise OSError.

    Chosen by which call the running system provides, never by sys.platform:
    tests set that to exercise another system's paths, and the lock must
    still be this system's (the Windows runner has no fcntl).
    """
    try:
        import fcntl
    except ImportError:  # Windows
        import msvcrt
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def _hold(own: Path) -> BinaryIO | None:
    """The lock on Pressless's own folder, held for the life of the process
    (PRESS-0023 § 4.11), or None where another Pressless holds it. Never
    waits."""
    handle = open(own / _LOCK_NAME, "a+b")  # noqa: SIM115 -- open while held
    try:
        _lock_now(handle)
    except OSError as exc:
        handle.close()
        # Only a lock someone else holds is "already running". Any other
        # refusal -- a file system with no locking, say -- is a failure, or
        # every launch there would say another copy runs (PRESS-0162).
        if exc.errno in _HELD:
            return None
        raise
    return handle


# How each system refuses a lock another process holds: flock answers
# EWOULDBLOCK (EAGAIN), and msvcrt's non-blocking lock EACCES or EDEADLOCK.
_HELD = frozenset({errno.EAGAIN, errno.EWOULDBLOCK, errno.EACCES, errno.EDEADLK})


def _serve(own: Path, port: int = 0, *, resume: face.HandOver | None = None) -> int:
    """Serve behind the folder's lock until stopped. Where a Linux Update now
    put a new version in place, it then replaces this process (PRESS-0408),
    once the stop steps have run and the lock is let go, and hands it the
    last Face's port and session (PRESS-0428 § 4.3). `port` 0 lets the
    system choose; any other is every Face's, restarts included, or PortHeld.
    `resume` is what the version before handed on."""
    updates = updating.Updates()
    last = _Last(resume)
    code = _serve_behind_lock(own, updates, port, last)
    if updates.installed is None:
        return code
    program, version = updates.installed
    print(say("restarting.going.title"), flush=True)
    handed = last.hand.text() if last.hand is not None else None
    installer.reopen_linux(program, own, handed)   # returns only where it could not
    print(say("updating.not_reopened", version=version))
    return 1


def _serve_behind_lock(own: Path, updates: updating.Updates, port: int,
                       last: _Last) -> int:
    """PRESS-0013 § 4.5 steps 3 to 6, behind the folder's lock."""
    held = _hold(own)
    if held is None:
        print(say("main.already"))
        return 3
    try:
        # PRESS-0223 § 4.3: behind the lock, so no second Pressless moves it.
        failed = sites.move_in(own)
        refusal = None if failed is None else say(
            "main.moving_in", folder=own.name,
            reason=os_reason.of(failed))
        # PRESS-0125 § 4.7: an Import stopped part way through its moves
        # finishes before anything reads that site.
        for site in sites.all_sites(own):
            finished = importing.finish_moves(site)    # every site, though one stops
            refusal = refusal or finished
        backups.clear_leftovers(own)   # PRESS-0383: what a stopped save or open left
        if refusal is not None:
            print(refusal)
            return 1
        kept = _stop_on_close()
        stopped = threading.Event()
        unwatch = _watch_console(stopped)
        # PRESS-0204 § 4.4: one per process. Its Stop is Ctrl+C's way out.
        icon = tray.Tray(_thread.interrupt_main)
        try:
            return _serve_held(own, updates, icon, port, last)
        finally:
            icon.close()    # after the last Face's stop steps
            stopped.set()   # the stop steps have run: a closing console may end us
            unwatch()
            for number, handler in kept.items():
                signal.signal(number, handler)
    finally:
        held.close()


_CLOSE_SIGNALS = tuple(getattr(signal, name) for name in ("SIGTERM", "SIGHUP")
                       if hasattr(signal, name))


def _stop_on_close() -> dict[int, object]:
    """A closed terminal (SIGHUP) or a stop from the system (SIGTERM) takes
    Ctrl+C's way out, so the Face's stop steps run and the AI helper's door
    file goes with it (PRESS-0337 § 4.2). A handler another program set
    stays. Ctrl+C's way out itself is made sure of: a program started with
    SIGINT ignored (a script's `&`) has none, and the tray's Stop and a
    closed Windows console, which take it by _thread.interrupt_main, would
    do nothing. Returns the handlers to put back."""
    if threading.current_thread() is not threading.main_thread():
        return {}
    kept = {number: signal.signal(number, _interrupt) for number in _CLOSE_SIGNALS
            if signal.getsignal(number) == signal.SIG_DFL}
    if signal.getsignal(signal.SIGINT) in (signal.SIG_IGN, signal.SIG_DFL):
        kept[signal.SIGINT] = signal.signal(signal.SIGINT, signal.default_int_handler)
    return kept


def _interrupt(number: int, frame: object) -> None:
    # A second signal while stopping must not cut the stop short (PRESS-0208).
    for each in _CLOSE_SIGNALS:
        signal.signal(each, signal.SIG_IGN)
    raise KeyboardInterrupt


# The console events that end the process once their handler returns
# (PRESS-0407): CTRL_CLOSE_EVENT, CTRL_LOGOFF_EVENT and CTRL_SHUTDOWN_EVENT.
_CLOSE_EVENTS = frozenset({2, 5, 6})
# Windows ends the process itself a few seconds after a close; this bound only
# frees the handler's thread where the stop never finishes.
_CLOSE_WAIT = 30.0
# Every handler given to Windows, kept for the life of the process: Windows
# may still be running one after it is removed.
_ROUTINES: list[object] = []


def _watch_console(stopped: threading.Event) -> Callable[[], None]:
    """Windows' closed console (PRESS-0407). It sends no SIGHUP: it calls a
    console handler on a thread of its own and ends the process once that
    returns. So the handler takes Ctrl+C's way out, as _interrupt does, and
    returns only once `stopped` is set, after the stop steps. Ctrl+C itself
    is left to Python. Returns the handler's removal."""
    closing = threading.Event()

    def on_event(kind: int) -> bool:
        if kind not in _CLOSE_EVENTS:
            return False
        if not closing.is_set():   # a second event must not cut the stop short
            closing.set()
            _thread.interrupt_main()
        stopped.wait(_CLOSE_WAIT)
        return True

    return _console_handler(on_event)


def _console_handler(on_event: Callable[[int], bool]) -> Callable[[], None]:
    """Give `on_event` to Windows as a console handler; return its removal.
    Chosen by whether the system has the call, never by sys.platform, as
    _lock_now is. Elsewhere it does nothing."""
    windll = getattr(ctypes, "windll", None)
    if windll is None:
        return lambda: None
    routine = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_uint)(on_event)
    _ROUTINES.append(routine)
    windll.kernel32.SetConsoleCtrlHandler(routine, True)
    return lambda: windll.kernel32.SetConsoleCtrlHandler(routine, False)


def _serve_held(own: Path, updates: updating.Updates, icon: tray.Tray,
                port: int, last: _Last) -> int:
    # `updates` and `icon` are one per process: a restart keeps the update
    # offer and a Later, and does not check again (PRESS-0023 § 4.9), and
    # keeps the one tray icon (PRESS-0204 § 4.4). `last` carries each Face's
    # port and session to the next (PRESS-0428 § 4.2).
    while _serve_once(own, updates, icon, port, last):
        print(say("restarting.going.title"))
    return 0


def _serve_once(own: Path, updates: updating.Updates, icon: tray.Tray,
                port: int, last: _Last) -> bool:
    """One Face, from start to stop. True where he asked for a restart
    (PRESS-0203): the caller then serves a new one, behind the same lock.
    Each pass opens the site sites.json names now, so opening another site is
    a restart (PRESS-0223 § 4.4): the machine's parts take Pressless's own
    folder, and the site's take the site's. The same site takes the last
    Face's port and session, and another site neither (PRESS-0428 § 4.2)."""
    restart = threading.Event()
    stopping = threading.Event()
    again = False
    folder = sites.current_site(own)
    offered = last.hand if last.site in (None, folder) else None
    served, taken = _start(own, folder, port, offered)
    last.site, last.hand = folder, served.hand_over()
    try:
        setup.register(served, folder, own=own)
        github_setup.register(served, folder)
        netlify_setup.register(served, folder)              # PRESS-0354
        netlify_move.register(served, folder)
        google_setup.register(served, folder)
        votes_setup.register(served, folder)
        youtube_screen.register(served, folder)
        domain.register(served, folder)
        dashboard.register(served, folder)
        editor.register(served, folder)
        overview.register(served, folder)                   # PRESS-0353
        cheatsheet.register(served)
        manual.register(served)                             # PRESS-0219
        report.register(served)
        sendlog.register(served, own)                       # PRESS-0436
        about.register(served)
        usage.register(served, own, site=folder)
        templates.register(served, folder)
        publishing.register(served, folder)
        undo.register(served, folder)
        page_editor.register(served, folder)
        look_screen.register(served, folder)
        files_screen.register(served, folder)
        pressing.register(served)
        updating.register(served, own, state=updates, stop=restart.set)
        jpegxl_screen.register(served, own)
        restarting.register(served, restart.set)
        sites_screen.register(served, own, restart.set)
        importing.register(served, folder)
        assistant.register(served, folder, own=own)         # PRESS-0337

        first = "/"
        with served.capture():
            moved = setup.carry_name_across(folder)          # PRESS-0213 § 4.3
            if moved is not None:
                print(moved)
            setup.follow_the_folder(folder)
            try:
                settings.load(folder)
            except settings.NotSetUp:
                first = "/setup"
            except settings.SettingsError as exc:
                # A file carried from another machine is first run (PRESS-0021 § 4.8).
                if exc.key == "site_folder":
                    first = "/setup"

        # The tab first where none is handed: the tray's first start takes a
        # fifth of a second (measured on Linux), and a moved shortcut starts
        # PowerShell on Windows. PRESS-0428 § 4.4: a tab that came back is
        # his, so none opens; the tray follows this Face before that wait.
        link = _first_link(served, first)
        manager_link.hand_over(served, link)                # PRESS-0496
        if taken is None:
            _open_tab(link)
        icon.serve(served, restart.set)                     # PRESS-0204
        if taken is not None and not _came_back(served):
            _open_tab(link)
        _refresh_shortcuts(served)
        print(say("main.running"))
        # PRESS-0225: today's backups, then a look every hour, behind this Face.
        backups.start(own, stopping, served.note)
        try:
            # An update stops the Face as a restart does, but serves no new
            # one: _serve opens the new version in this process's place. A
            # Restart during an Update now waits for it, holding off another
            # until this Face has stopped: the update runs on this Face's
            # thread and takes editor.LOCK for good (PRESS-0023 § 4.9).
            again = _wait(restart) and updates.hold()
        except KeyboardInterrupt:
            updates.stand_down()   # he asked it to stop: it stays stopped
    finally:
        stopping.set()
        try:
            if again:
                # A save, publish or undo under way ends before its Face
                # does, since the next Face serves the same files. A plain
                # stop does not wait (PRESS-0013 § 4.5 step 6): the process
                # ends with it. A stop arriving during that wait is a plain
                # stop (PRESS-0427).
                stopped = False
                try:
                    with editor.LOCK:
                        served.stop()
                        stopped = True
                except KeyboardInterrupt:
                    if not stopped:
                        served.stop()
                    raise
            else:
                served.stop()
        finally:
            if again:
                updates.busy.release()
    return again


def _start(own: Path, folder: Path, port: int,
           handed: face.HandOver | None) -> tuple[face.Face, face.HandOver | None]:
    """Serve a Face as PRESS-0428 § 4.1's table says, and the hand-over it
    took, or None. A session goes only to the port it came from: elsewhere
    the cookie's name differs, so no tab could present it."""
    session = handed.session if handed is not None and port in (0, handed.port) else None
    wanted = port or (handed.port if handed is not None else 0)
    try:
        served = face.serve(own, port=wanted, site=folder, session=session)
    except OSError as exc:
        if port:   # a port he named is never swapped for another
            raise PortHeld(port) from exc
        if not wanted:
            raise
        # The handed port is held: the system's choice, and a new session.
        return face.serve(own, port=0, site=folder, session=None), None
    return served, handed if session is not None else None


def _came_back(served: face.Face) -> bool:
    """Whether a tab holding the handed session asked within RETURN_SECONDS.
    In short spells, as _wait waits, so an interrupt on Windows is not held
    until the end."""
    deadline = time.monotonic() + RETURN_SECONDS
    while not served.returned.wait(0.25):
        if time.monotonic() >= deadline:
            return False
    return True


def _first_link(served: face.Face, first: str) -> str:
    """The Face's one-use link, leading to `first`."""
    return urllib.parse.urlunsplit(
        urllib.parse.urlsplit(served.url)._replace(path=first))


def _open_tab(link: str) -> None:
    """Open the launch's `link`, or print it where no browser opens
    (PRESS-0013 § 4.5 step 5). The local web-server manager opens what it
    runs with its own button, so a start it makes only prints the link, into
    the log it shows (user, 2026-11-28)."""
    if tray.left_to_the_manager():
        print(say("main.open_link", link=link), flush=True)
    else:
        tray.open_link(link)


def _refresh_shortcuts(served: face.Face) -> None:
    """Point a shortcut he kept at where the program is now (PRESS-0183).
    Best effort: a launch never stops over a shortcut. A shortcut that is
    already right costs one read, so only a launch after a move waits."""
    try:
        where = shortcuts.places()
        if where is not None:
            shortcuts.refresh(where)
    except (shortcuts.ShortcutError, OSError) as exc:
        served.note(f"a shortcut could not be refreshed: {type(exc).__name__}")


def _wait(restart: threading.Event) -> bool:
    """Block until `restart` is set, then return True. An interrupt raises,
    a closed terminal or console included (_stop_on_close, _watch_console),
    so it never returns False. It waits in short spells because on Windows
    one long wait takes no interrupt until it ends (PRESS-0407, measured on
    the box). Its own function so the tests can replace it (PRESS-0013 § 4.5
    step 6)."""
    while not restart.wait(0.25):
        pass
    return True


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
