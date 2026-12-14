"""Where a site is published: the one seam between publishing and a host's API
(PRESS-0354 § 4.2).

Publish, the publish preview and Undo ask `for_site` for the site's host and
call it, so another host is a new module behind this seam rather than a
change to each caller. Every host raises `publisher`'s exception classes, so
PRESS-0013's split between a definite failure and an unknown outcome holds
whichever host answers.
"""
from __future__ import annotations

from pathlib import Path
from typing import Protocol

from pressless import netlify, publisher
from pressless.settings import Settings


class Host(Protocol):
    name: str

    def plan(self, saved: Settings, folder: Path, key: str,
             transport: publisher.Transport | None, *,
             named: frozenset[str] = frozenset()) -> publisher.Plan: ...

    def publish(self, saved: Settings, folder: Path, key: str, message: str,
                transport: publisher.Transport | None) -> publisher.Outcome: ...

    def remote_paths(self, saved: Settings, key: str,
                     transport: publisher.Transport | None) -> tuple[str, ...]: ...

    def fetch_previous(self, saved: Settings, key: str, into: Path, prefix: str,
                       transport: publisher.Transport | None) -> publisher.Fetched: ...

    def step_back(self, saved: Settings, key: str, fetched: publisher.Fetched,
                  transport: publisher.Transport | None) -> publisher.Outcome | None:
        """Undo's last step. None tells Undo to publish the reconciled Store
        itself, which is GitHub's way; a host that can put an earlier version
        back does so here and returns what changed."""

    def recent_publishes(self, saved: Settings, key: str,
                         transport: publisher.Transport | None) -> int | None:
        """How many times the site was published lately, where the host
        limits it; None where it does not."""

    def kept_private(self, saved: Settings, key: str,
                     transport: publisher.Transport | None) -> bool:
        """Whether the host shows visitors a sign-in or password page in
        place of the site (PRESS-0503)."""


class GitHub:
    """Today's publisher, unchanged."""

    name = "github"

    def plan(self, saved, folder, key, transport, *, named=frozenset()):
        return publisher.plan(saved, folder, key, transport, named=named)

    def publish(self, saved, folder, key, message, transport):
        return publisher.publish(saved, folder, key, message, transport)

    def remote_paths(self, saved, key, transport):
        return publisher.remote_paths(saved, key, transport)

    def fetch_previous(self, saved, key, into, prefix, transport):
        return publisher.fetch_previous(saved, key, into, prefix, transport)

    def step_back(self, saved, key, fetched, transport):
        return None

    def recent_publishes(self, saved, key, transport):
        return None

    def kept_private(self, saved, key, transport):
        return False


def for_site(saved: Settings) -> Host:
    """The host `saved` publishes to."""
    if saved.host == "netlify":
        return netlify.Netlify()
    return GitHub()
