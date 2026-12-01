# Suite-wide settings. Keep this file to what every test needs.
from __future__ import annotations

import pytest

from pressless import face, github_signin, languages, netlify_signin, pressing, tray, usage, words

# Stopping a Face waits for its loop's next check, half a second in the app.
# The suite stops hundreds of them, and waited about a minute on that alone.
face._POLL_SECONDS = 0.02

# pytest puts each test's id in PYTEST_CURRENT_TEST, and Windows refuses a
# variable past 32,767 characters, so a long parameter errors there alone.
# Refused at collection on every system instead; give the case an id.
_LONGEST_ID = 1000


def pytest_collection_modifyitems(items):
    long = [item.nodeid[:120] for item in items if len(item.nodeid) > _LONGEST_ID]
    if long:
        raise pytest.UsageError(
            f"test ids over {_LONGEST_ID} characters (give them ids=): {long}")


@pytest.fixture(autouse=True)
def _no_registered_app(monkeypatch):
    """Every test runs as a copy without the GitHub or Netlify app, so setup asks for a
    key, unless it registers one itself (PRESS-0231). The shipped constants
    would otherwise send a key-path test to the sign-in, and to GitHub."""
    monkeypatch.setattr(github_signin, "CLIENT_ID", "")
    monkeypatch.setattr(github_signin, "APP_SLUG", "")
    # PRESS-0354: nor the Netlify app, so setup's step lists are today's; and
    # a test that signs in to Netlify listens on a port the system chooses.
    monkeypatch.setattr(netlify_signin, "CLIENT_ID", "")
    monkeypatch.setattr(netlify_signin, "RETURN_PORT", 0)


@pytest.fixture(autouse=True)
def _no_press_on_record(monkeypatch):
    """Every test starts with no press running or remembered (PRESS-0235). The
    record lives as long as the process, so one test's publish would otherwise
    change the words on a later test's page."""
    monkeypatch.setattr(pressing, "_running", None)
    monkeypatch.setattr(pressing, "_outcome", None)


@pytest.fixture(autouse=True)
def _no_usage_reports(monkeypatch):
    """Every test runs as a copy without the usage-report key, with nothing
    registered to send, unless it says otherwise (PRESS-0262). A key written
    into this checkout would otherwise add a setup step to every wizard test,
    and one test's registration would send another test's events."""
    monkeypatch.setattr(usage, "MEASUREMENT_ID", "")
    monkeypatch.setattr(usage, "API_SECRET", "")
    monkeypatch.setattr(usage, "_folder", None)
    monkeypatch.setattr(usage, "_transport", None)


class QuietIcon:
    """A tray icon that shows nothing, and the entries it was given."""

    made: list[QuietIcon] = []

    def __init__(self, entries, tooltip, run) -> None:
        self.entries, self.tooltip, self.run = list(entries), tooltip, run
        self.closed = False
        QuietIcon.made.append(self)

    def start(self) -> None:
        pass

    def close(self) -> None:
        self.closed = True


@pytest.fixture(autouse=True)
def _no_tray_on_the_desktop(monkeypatch):
    """Every launch a test runs gets a tray that shows nothing (PRESS-0204).
    The real one would put an icon on the desktop the suite runs on. The
    system halves' own tests make theirs directly, on a private bus. A suite
    the local web-server manager started would hide every icon (PRESS-0205),
    and write each launch's link into the manager's own file (PRESS-0496)."""
    QuietIcon.made = []
    monkeypatch.setattr(tray, "_Icon", QuietIcon)
    monkeypatch.delenv("LWSM_MANAGED", raising=False)
    monkeypatch.delenv("LWSM_OPEN_URL_FILE", raising=False)


@pytest.fixture(autouse=True)
def _an_english_computer(monkeypatch):
    """Every test runs on a computer set to English, with the screens in
    English and put back after it (PRESS-0241). CI's runners say C.UTF-8,
    which cannot be told, so every screen there would offer the list."""
    for name in ("LANGUAGE", "LC_ALL", "LC_MESSAGES"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("LANG", "en_GB.UTF-8")
    monkeypatch.setattr(languages, "_ui_language", lambda: 0x0809)   # English (UK)
    monkeypatch.setattr(words, "_current", ("en", {}))
    monkeypatch.setattr(words, "_unreadable", set())
