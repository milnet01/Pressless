# Working here — read when the task comes up

Notes `CLAUDE.md` points at, each by the task that needs it. They were
moved out of it, word for word, because it is read on every turn
(PRESS-0177). Read one section at a time: `read_region` with `section=`
and the heading below.

## Archive tests and a fresh clone's keys

**The archive test files are skipped in CI and they are the most
important ones.** `tests/test_marks_archive.py`,
`tests/test_store_archive.py` and `tests/test_store_extras_archive.py`
prove S2 against the real WordPress export, which is personal data and
cannot live in a public repository — so they run only where that file
is, and a green CI run says nothing about any of them. The gate points
`PRESSLESS_ARCHIVE` at a path held in a machine-local git config key:

```bash
git config ants.pressless.archive /path/to/wordpress-export.xml
```

**The first two need a second thing the third does not**, and it decides
what a green push proves. They load the sibling generator in a private
workspace, so they skip where no generator is found at all — which
includes the isolated checkout the pre-push hook builds, unless
`PRESSLESS_GENERATOR` is exported in the pushing shell. **Absence is the
only skip** (PRESS-0108): a generator that is present and will not load,
has been renamed, or is one of several candidates is a FAILURE naming
its cause. Set `PRESSLESS_GENERATOR` to pin which generator is read.
`test_store_extras_archive.py` keys comments by the export's own post id
and needs nothing but the export, so it DOES run at pre-push. Read the
skip reasons, not the exit code.

Or set it for one run:

```bash
PRESSLESS_ARCHIVE=<path to the WordPress export> python3 -m pytest
```

`tests/test_importer_archive.py` proves Import against the same export
(PRESS-0007). Its INV-6, INV-7 and INV-11 tests run the whole import, so
they also need the photograph originals, the live site's folder and
today's header and footer templates, each held the same way; its INV-2
and INV-3 tests need the sibling generator; INV-5's needs the export
alone:

```bash
git config ants.pressless.originals /path/to/originals
git config ants.pressless.liveSite /path/to/the/live/site
git config ants.pressless.templates /path/to/the/templates
```

`tests/test_builder_archive.py` proves the Builder against the live site
(PRESS-0008 INV-15). It imports the archive first, so it needs all of the
above, and it builds with the site's own name and address. Both identify
the writer, so they are machine-local values the gate exports as
`PRESSLESS_SITE_NAME` and `PRESSLESS_SITE_ADDRESS`. Read them off the live
site — its page titles and `sitemap.xml` — never from memory:

```bash
git config ants.pressless.siteName '<the name after the dash in a page title>'
git config ants.pressless.siteAddress '<the address sitemap.xml lists>'
```

**The suite also runs on the Windows box before a push** (PRESS-0192),
where a key names it as an ssh host. `scripts/windows-gate.sh` sends HEAD
as a git bundle plus the working tree's not-ignored files, runs pytest
there, and deletes its copy. A failing suite there fails the gate. The
box is not always on, so an unreachable box only warns, loudly, and
GitHub's Windows job is then the only Windows check (the user's ruling,
2026-10-01).

```bash
git config ants.pressless.windowsHost wintest
```

The box needs a portable Python at `%USERPROFILE%\pressless-gate\python`:
the `tools` folder of the NuGet `python` package for the version CI uses,
unpacked and never installed, so it is not on PATH. Run `python.exe -m
ensurepip` in it once. The script installs the dependencies on each run.
The box also has an installed Python, put there on 2026-08-05; the gate
does not use it.

**`run.sh` runs a released program where a key names one** (PRESS-0431),
so the local web-server manager starts what a new user gets. Unset, it
runs the practice copy. The manager's port reaches the program as
`PRESSLESS_PORT`:

```bash
git config ants.pressless.runProgram /path/to/Pressless-x86_64.AppImage
```

## Writing or changing tests

**Two test results mean less than they look.** `test_marks_is_pure`
(INV-7) passes against *any* module that imports and calls nothing
forbidden — an empty file included — so it is evidence about imports and
calls, never about the code working. And with `marks.py` absent the suite
errors at *collection*, so no assertion runs at all: a run that says
nothing failed may have run nothing. Read the collected count, not the
exit code.

**`spec_lint` does not check a spec's test surfaces here.** It resolves a
surface only in a `tests/features/<name>/` shape, which this project does
not use, so on a spec here it reports `surfaces_resolved: 0` with a
`surfaces_unresolved_hint` saying empty findings are not a pass.
`doc_citations` counts a citation `ok` when the cited
line exists, and `unchecked` when nothing on that line was compared. So
each `*Test:*` clause is resolved by hand before its item ships: the
named test must exist and must assert what the clause says.

**Probe after the code lands, and probe one mutation per route the
invariant's own *Breaks when* names.** `mutation_probe` refuses without a
green baseline, so it cannot run while the tests are red. Where a stub is
the only thing that exists, the probe needs a throwaway reference
implementation outside the tree.

**A `killed` verdict can still be a false kill.** A mutation that leaves
the file unparseable now reads `broken`, not `killed` (ANTS-5360,
checked here 2026-09-29). But a mutation naming something undefined
fails every test on a `NameError` and reads `killed`, which says nothing
about the rule it meant to break. Mutate with values that run. **And a batch of kills does not mean the suite is
sound** — the survivors are where the evidence is.

**A test double written before the implementation encodes a guess about
the request shape, and the guess can make a faithful implementation
impossible to pass.** Give the double a by-URL answer for each read
rather than bending the code toward the fixture. Watch for it whenever a
double answers positionally: an implementation that legitimately adds one
request shifts every later answer onto the wrong step.

**A test that pins a name must hold its own copy of the name.**
`tests/test_settings.py` writes `"settings.json"` out rather than
importing `FILE_NAME` from the module under test. Share the literal and
INV-5 compares the module against itself, so `path_for` could name any
file and stay green. Do not tidy this into an import.

**Every `PublishError` subclass needs a Face sentence, a private one
included.** `tests/test_face.py::test_every_failure_type_has_a_sentence`
walks every subclass, so a private type used only for internal control
flow reddens the gate.

## Releasing

**A release is a draft until it is signed.** The release workflow builds
it; `scripts/sign-release.py v<X.Y.Z>`, run on the maintainer's machine,
signs and publishes it (PRESS-0023 § 4.8). It reads each key's path from
a machine-local key. The key lives outside the repository and never
enters a session:

```bash
git config --add ants.pressless.signingKey <path to the key>
```

**A session may run the script** (user decision 2026-09-29): it reads the
key file and never prints it. It also publishes, so it runs last, after
the by-hand checks; `.claude/bump.json` lists it as the final step.

**Sign before the release run's artifacts expire** (the repository's
Actions settings set how long they are kept). The script signs only files
matching the SHA-256s that run kept as an artifact, and refuses once GitHub
has deleted it.

**A new libjxl version runs `scripts/publish-jpeg-xl.py` first**, before
the Pressless release that pins it (PRESS-0275 § 4.8). It publishes the
decoder's own pre-release, so a session warns the user before running it.

**A release needs the Actions secret `GOOGLE_CLIENT_SECRET`.** Both
release jobs write it into the program before building, and fail there
without it (PRESS-0122 § 4.7).

**The gate refuses an empty `update_key.TRUSTED`**
(`tests/test_sign_release.py`), so a tag nobody could sign is caught
before it exists.

**Before tagging, run `./scripts/local-ci.sh --release`** (PRESS-0495).
It runs the gate from `.venv-release`, made afresh from
`packaging/release-requirements.txt` alone, as the release jobs install.
The ordinary gate runs the newest versions, so it can pass what the
release build then fails. `.claude/bump.json` lists it.

**Before tagging, run `python scripts/translations.py --report`** and
bring each language up to date (PRESS-0241 § 4.5). The gate does not fail
on an out-of-date translation, which shows English until it is redone.

## Registering the Google client

Sign in with Google (PRESS-0122) needs one OAuth client, registered once
by the user in their own Google Cloud account. Until
`google_signin.CLIENT_ID` holds its id, Pressless offers no Google step.
PRESS-0122 § 4.6 owns the steps; in brief:

1. A project with the Google Analytics Data API and the Google Analytics
   Admin API enabled.
2. An OAuth consent screen, External, with the scope
   `https://www.googleapis.com/auth/analytics.readonly`, published to
   **In production**. Left in Testing, a sign-in dies after seven days.
3. An OAuth client of type Desktop app. Its id goes into `CLIENT_ID`.
   **Its secret is never committed** (§ 4.7): the user puts it in the
   repository's Actions secret `GOOGLE_CLIENT_SECRET`, and on a
   development machine runs `python3 scripts/write_google_secret.py`,
   which asks for it without showing it. Never paste it into a session.
4. One real sign-in, exchange and refresh through Pressless.

## Registering the GitHub App

Sign in with GitHub (PRESS-0231) needs one GitHub App, registered once by
the maintainer under their own GitHub account. Until
`github_signin.CLIENT_ID` and `github_signin.APP_SLUG` both hold its
values, setup asks for a hand-made key instead. PRESS-0231 § 4.1 owns the
settings; GitHub's words below were checked against its registration and
permission pages on 2026-10-05.

1. On GitHub: your picture, **Settings**, **Developer settings**,
   **GitHub Apps**, **New GitHub App**. Name it **Pressless App**: GitHub
   reserves **Pressless** for another account. The homepage is the
   repository's page. Leave the callback address empty.
2. Tick **Enable Device Flow**. Leave **Expire user authorization tokens**
   ticked: § 8 rejects a token that never expires.
3. Untick **Active** under the webhook.
4. Under **Permissions**, in the repository permissions, set **Contents**,
   **Pages** and **Administration** to **Read and write**. The form offers no
   **Repository creation**, though GitHub's permission list names it.
5. Under where it can be installed, choose **Any account**.
6. Create it. Its **Client ID** goes into `CLIENT_ID`, and the last part of
   its public page's address, `github.com/apps/<slug>`, into `APP_SLUG`.
   Neither is a secret. The device flow needs no client secret, so
   generate none.
7. Before trusting the install step's words, § 7's look at the install
   page from an account with no repositories. Before a release, § 7's
   whole-wizard run on both systems.

## Registering the Netlify app

Netlify sign-in (PRESS-0354 § 4.3) needs one Netlify OAuth application,
registered once by the maintainer. Until `netlify_signin.CLIENT_ID` holds
its client id, Pressless offers no Netlify choice, and behaves as before.

1. Register it at `https://app.netlify.com/applications`, with the redirect
   address `http://127.0.0.1:47613/netlify/back`. That port is
   `netlify_signin.RETURN_PORT`; change both together, or Netlify refuses
   the return.
2. Put its client id in `netlify_signin.CLIENT_ID`. It is not a secret.
3. Netlify also shows a client secret. Store it nowhere: the implicit flow
   needs none, and anything in the repository is public.
4. Before a release, PRESS-0354 § 7's by-hand run against a real account.

## Registering the Netlify app

Publishing to Netlify (PRESS-0354) needs one OAuth app, registered once by
the maintainer under their own Netlify account. Its id is
`netlify_signin.CLIENT_ID`.

1. On Netlify: your picture, **Account settings**, **Applications**
   (`https://app.netlify.com/user/applications`), **New OAuth app**.
2. Name it **Pressless**. The redirect address is
   `http://127.0.0.1:47613/netlify/back`.
3. Save. Its **Client ID** goes into `CLIENT_ID`; it is not a secret. The
   sign-in needs no client secret: never copy or store it.

## Registering the usage-report property

Usage reports (PRESS-0262) go to a Google Analytics property kept for
Pressless alone, never the site's own. Until a release is built with its
key, Pressless never asks. The steps, as the user first walks them:

1. In Google Analytics, a new property for Pressless, and in it a web
   data stream. Its measurement id, `G-…`, is half the key.
2. Under that stream, a Measurement Protocol API secret. That is the
   other half. Never paste either into a session.
3. Under the property's custom definitions, one event-scoped custom
   dimension per parameter in `usage.EVENTS` and `usage.COMMON`, except
   `engagement_time_msec` and `session_id`, which Google reads itself;
   it refused `session_id` as a custom dimension on 2026-10-13. `docs/usage-reports.md` lists them.
4. The repository's Actions secrets `PRESSLESS_USAGE_MEASUREMENT_ID` and
   `PRESSLESS_USAGE_API_SECRET`. The release jobs run
   `scripts/write_usage_key.py`, which fails the release where either is
   missing. On a development machine, run it by hand: it asks without
   showing what is typed.

The user walked these steps on 2026-10-13; Google's menu names matched.

## The log relay

Send my log (PRESS-0436) posts to a Cloudflare Worker, `relay/`, which
files each log in the private repository `milnet01/pressless-logs` as a
GitHub App. `relay/README.md` holds the setup and the tests.

- The Worker's address is `sendlog.RELAY`. `scripts/relay-setup.py` prints
  it after each deploy; a change of Cloudflare account changes it.
- The App's key is `~/.config/pressless/log-relay-app.pem`. Never copy it
  into the tree; `tests/test_no_private_key.py` and the pre-push hook's
  `gitleaks` scan each refuse a key header.
- A send that answers 502 means the relay cannot reach GitHub. Run
  `npx wrangler tail` in `relay/` to see the failing step's status, then
  run the setup script again.
- A log from Pressless 1.3 on is stored gzipped. Read one with
  `gh api -H "Accept: application/vnd.github.raw"
  repos/milnet01/pressless-logs/contents/logs/<reference>/pressless.log.gz | gunzip`.
- `npx wrangler tail --format json` prints each send's `cpuTime`; the free
  plan allows 10 ms.

## Windows and browser checks

**Windows is testable, and that is not obvious from anything else here.**
Development happens on Linux and the app must run on both. A Windows 10
test box is reachable over SSH from the maintainer's machine under the
host alias `wintest`; the connection details live in that machine's SSH
config and deliberately not in this public repository. Chrome and Edge
are both installed.

**Python is NOT installed on that box, and must not be.** A machine with
an interpreter cannot show that the packaged executable carries
everything it needs, which is the whole of S4. Anything the app needs at
runtime it must bring with it.

**A program started over SSH cannot reach the Windows credential vault.**
The packaged self-check answers `store: unanswered -- CredentialError`
there and `store: keyring Windows WinVaultKeyring` in the desktop session
(PRESS-0120). Run anything touching the keyring in the logged-on session:
a one-off `schtasks /Create ... /IT` then `/Run`, writing its output to a
file, and delete the task afterwards.

**A packaged run holds its output back when a script reads it through a
pipe.** Check the packaged program from a console, or with
`--self-check`, which prints and exits.

**A browser check runs through Playwright, from a venv of its own.** The
Claude-in-Chrome extension is not connected on this machine. The by-hand
scripts import the test modules, so they need the dev tools beside
Playwright. `.venv` stays what a fresh install resolves, so it holds no
Playwright. Make the gitignored `.venv-browsers` once, with the machine's
own Playwright version so its downloaded Firefox matches, as the Windows
gate does on the box:

```bash
python3 -m venv .venv-browsers
.venv-browsers/bin/python -m pip install -e '.[dev]' \
    "playwright==$(python3 -c 'import importlib.metadata as m; print(m.version("playwright"))')"
.venv-browsers/bin/python scripts/by-hand-browser-checks.py
```

It drives `/usr/bin/google-chrome` headless, or Playwright's own Firefox
build with `--browser firefox`. `scripts/by-hand-editor-races.py` runs
the same way.

**On the Windows box the same checks run unattended** (PRESS-0292):

```bash
scripts/windows-gate.sh wintest --browsers edge firefox
```

Edge is the box's installed one. Firefox is Playwright's build of it,
never the installed Firefox, which Playwright cannot drive. The
script's docstring names what still needs a person.

## Remaking the manual's pictures and videos

**The kit is `scripts/manual-media/`** (PRESS-0361), and PRESS-0219 § 4.6
says what it makes. Linux only. It needs Playwright under the system
`python3`, `/usr/bin/google-chrome`, `ffmpeg`, and the project's `.venv`.

```bash
python3 scripts/manual-media/shots.py [name ...]   # pictures
python3 scripts/manual-media/video.py [name ...]   # videos and captions
scripts/manual-media/frozen-check.sh               # § 7's by-hand check
```

With no name, each of the first two makes everything. Each starts its own
throwaway instance: a made-up site, the tests' pretend GitHub, made-up
visitor figures. Nothing real is reached.

**Nothing is written into the tree.** Results land under
`scratch/manual-media/`, which is gitignored, or under the folder
`PRESSLESS_MANUAL_WORK` names. Look at each result, then copy the ones
wanted into `src/pressless/manual_files/media/`.
`tests/test_manual.py` then checks the folder against `en.txt`.

**Run one at a time, on a quiet machine.** The videos are timed from the
run. The publishing video timed out once, 2026-11-13, while the freeze ran
beside it; it passed alone. The cause was not established.

**A remade picture is not byte-for-byte the old one.** The visitor figures
follow today's date, so `who-is-reading.png` always differs. Compare with
ImageMagick's `compare -metric AE` to see which pictures a screen change
moved.

**Gotchas.** A `<select>` does not draw open headless, so `shots.py` sizes
it. The AI helper screen shows the machine's paths, so its picture is cut
above them. A paragraph line in `en.txt` must not start with `picture`,
`video`, or a number and a dot.

`frozen-check.sh` freezes the program with the release's pinned packages,
runs it with the network cut, and prints what the manual did. A person
reads the lines against § 7. The Windows half of § 7 is not covered.

## Editing the roadmap

`roadmap_log op:"amend_field"` corrects a bullet's `Layman:` after
creation. It writes the store column, so it works wherever the render
composes that trailer — the bold-style bullets. Where the body declares
`Layman:` at a line start it refuses `field_shadowed_by_body` and names
`op:"amend_body"` as the route, because a declaration wins at render and
would be re-parsed back over the column.

**What stays one-way is the declaration itself**: deleting it does not
hand the column back, because the render gate refuses a bullet left
carrying no `Layman:` at all. **Leave the two styles as they are** —
reconciling them changes nothing anyone reads.

**A section intro is amendable.** `roadmap_log op:"set_intro"` replaces
one. A hand edit to `ROADMAP.md` is still discarded by the next render,
so the verb is the only route. **Still avoid a count, an id list or a
date in an intro** — the Milestones intro carries all three and every one
has gone stale (PRESS-0136). Amendable is not the same as maintained.

## Editing documents and building reviews

**Prose here hard-wraps at about 70 columns, and that breaks exact-match
editing.** A replacement string retyped from a sentence you just read will
not match, because the line breaks fall in places you did not notice — it
fails as a zero-count assertion, not as a wrong edit, so it is safe but it
costs a round trip every time. Build the `old` string from the file's
actual bytes (`sed -n 'A,Bp'`), never from memory of the sentence. The
same wrap is why a plain `grep` returns false negatives on a quoted
phrase: use `workspace_search` with `match_wrapped: true` before believing
a miss.

**Building a review packet trips the global config lock, and the message
names the wrong cause.** A gate assembles its brief from `~/.claude`
files; one shell command that both reads those paths and redirects to a
file is refused with *"the ~/.claude instruction surface is edited from a
session whose cwd is ~/.claude"* -- although nothing under `~/.claude` is
being written. The hook matches the command text, not its direction.
Split the read from the write, or reuse the brief half of the previous
packet. Do not reach for the bypass token or relaunch with the unlock
variable: neither is warranted, because no edit to that surface is
intended.

**Sweep a packet with the gate's own pattern before a lane reads it.**
A packet sits outside the tree, so `--docs` never reads it. Run
`./scripts/local-ci.sh --sweep <file>...` instead. It applies the
script's pattern and the machine-local `leakPatterns` key to the files
named, and nothing else, so the pattern is never retyped by hand.
