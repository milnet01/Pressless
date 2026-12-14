<!-- ants-spec-format: 1 -->
# PRESS-0354 — Publish a site to Netlify, and move a GitHub site there

**Status:** accepted (2026-12-01). Gated for one round, the user's budget for
a new spec; every verified finding fixed.
**Kind:** feature.
**Source:** ROADMAP PRESS-0354 (user request 2026-11-13; host, sign-in and
moving decided by the user 2026-12-01).

**Amends:** PRESS-0001 (the Settings field set), PRESS-0231 (the wizard's
step lists) and PRESS-0224 (which account names an opened site re-points).
It also changes PRESS-0222's custom-address wizard, which has no spec. § 11
lists each edit.

Layman: a site can live on Netlify instead of GitHub. The person signs in to
Netlify in their browser, and Pressless publishes there. A site already on
GitHub can move to Netlify from Settings, and its GitHub copy is left as it
is. Netlify's free plan allows about 20 publishes a month, so Pressless shows
how many have been used.

## 1. Goal

After this ships, a copy of Pressless that carries a registered Netlify app
offers Netlify as a home for a site, both in first-run setup and as a move
from Settings. Publish, the publish preview, Undo and the custom-address
wizard work on a Netlify site with the same results a person sees on GitHub,
except where § 4.6 says Undo differs.
The publish preview says how many times the site was published to Netlify in
the last 30 days. A copy without a registered Netlify app behaves exactly as
today. Publishing goes through one host seam, so a third host is a new module
behind it rather than a change to every caller.

## 2. Problem

1. **GitHub is the only home.** `settings.Settings.repository` is "owner/name
   on GitHub", and `publisher.publish`, `publisher.plan`,
   `publisher.fetch_previous` and `publisher.set_domain` speak only GitHub's
   API. `publishing.publish`, `publishing.preview` and `undo.undo` call them
   directly. No interface sits between them where a second host could go.
2. **Undo is built on Git history.** `publisher.fetch_previous` reads the head
   commit's first parent (PRESS-0009 INV-8). Netlify keeps whole published
   versions ("deploys"), not commits, and cannot list the files of an older
   deploy. Source: https://raw.githubusercontent.com/netlify/open-api/master/swagger.yml
   (`listSiteFiles` lists only the live site's files).
3. **Netlify's free plan is metered.** It grants 300 credits a month as a hard
   limit; each production deploy costs 15 credits and each GB served costs 20.
   When the credits run out, "all of your web projects (sites/apps) are paused
   and visitors … will find a `Site not available` page". Rolling back to an
   earlier production deploy costs nothing. A person who publishes as freely
   as on GitHub can take their site offline without warning.
   Source: https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/
   Source: https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/how-credits-work/
4. **Netlify has no device flow.** Its OAuth is the implicit flow: the browser
   is sent back to a registered address with the pass in the address's
   fragment. Pressless's Face listens on a port the system chooses
   (`face.serve`), so it has no fixed address to register.
   Source: https://raw.githubusercontent.com/netlify/netlify-oauth-example/master/example/app.js

## 3. Scope decisions (agreed with the user)

1. **Netlify only, built so another host can be added.** The user, 2026-12-01.
2. **Sign-in through the browser; the maintainer registers Pressless with
   Netlify once.** The user, 2026-12-01. `docs/working-here.md` gains the
   registration steps (§ 11).
3. **A GitHub site can move to Netlify from Settings, and Pressless never
   deletes the GitHub copy.** The user, 2026-12-01.
4. **Count and warn; never stop.** The user, 2026-12-01, choosing between
   counting with a warning, counting and refusing at the limit, and pausing
   to look at another host. The preview shows the count; from 15 it warns.
   Publish is never refused for the count.
5. **Undo on Netlify uses Netlify's free rollback.** The user, 2026-12-01,
   with decision 4.
6. **(decided here) The implicit flow, returning to a fixed port opened only
   while a sign-in waits.** It needs no client secret, so nothing secret ships
   (PRESS-0231 § 3 decision 3's reason). The pass Netlify returns does not
   expire; the person can revoke it in Netlify's settings, and a password
   change revokes every pass. GitHub's spec rejected a never-expiring pass
   because GitHub offered a better one; Netlify offers none without a secret.
   Source: https://docs.netlify.com/api-and-cli-guides/api-guides/get-started-with-api/
7. **(decided here) Each Netlify deploy carries its own file list,
   `pressless-files.json`.** Undo needs the earlier deploy's `content/` files
   and Netlify cannot list them (§ 2 item 2).
8. **(decided here) The count is this site's ready production deploys created
   in the last 30 days.** The credits are the whole account's and Netlify's
   billing month may not be a calendar month, so the preview says "about" and
   "across your whole account".
9. **(decided here) A move publishes only what Pressless builds.** Files in
   the GitHub repository that Pressless did not make stay on GitHub; the move
   page names them first. `.nojekyll` and `CNAME` are GitHub's and are never
   copied.
10. **(decided here) Take-in (PRESS-0218) and take-over (PRESS-0333) stay
    GitHub-only.** Neither is offered on a Netlify site.

Every "(decided here)" is open to the maintainer to overturn.

## 4. Design

### 4.1 Settings and the keyring

`Settings` gains two optional fields and `Credentials` one:

```python
@dataclass(frozen=True)
class Settings:
    ...
    host: str = "github"                 # "github" or "netlify"
    netlify_site: str | None = None      # Netlify's site id; never a secret

@dataclass(frozen=True)
class Credentials:
    ...
    netlify_account: str | None = None   # keyring account name, as github_account
```

- A file without `host` loads as `"github"`; nothing is rewritten on load.
- `settings.check` requires, when `host == "netlify"`, a `netlify_site` and a
  `credentials.netlify_account`. `repository` may then be `""` (a site set up
  on Netlify) or keep its owner/name (a moved site names its GitHub copy).
- The keyring account is `sites.account("netlify", site)`, the naming
  PRESS-0223 INV-5 gives `github`.

### 4.2 The host seam, `src/pressless/hosts.py`

```python
class Host(Protocol):
    name: str                                   # "github" or "netlify"
    def plan(self, saved, folder, key, transport, *, named) -> publisher.Plan: ...
    def publish(self, saved, folder, key, message, transport) -> publisher.Outcome: ...
    def remote_paths(self, saved, key, transport) -> tuple[str, ...]: ...
    def fetch_previous(self, saved, key, into, prefix, transport) -> publisher.Fetched: ...
    def step_back(self, saved, key, fetched, transport) -> publisher.Outcome | None: ...
    def recent_publishes(self, saved, key, transport) -> int | None: ...

def for_site(saved: Settings) -> Host: ...
```

- `GitHub` wraps today's `publisher` functions unchanged. Its `step_back`
  sends nothing and returns `None`, and `undo.undo` then publishes the
  reconciled Store as today (`publishing.publish(emptying=True)`), so `hosts`
  never imports `publishing`. Its `recent_publishes` returns `None` (no limit
  to show).
- `Netlify` is `src/pressless/netlify.py` (§ 4.4).
- `publishing.publish`, `publishing.preview`, `publishing._guard` and
  `undo.undo` call `hosts.for_site(saved)` in place of `publisher`.
  `publishing._refuse`'s take-over and starter checks run on GitHub sites only.
- Both hosts raise `publisher`'s exception classes, so PRESS-0013's split
  between a definite failure and an unknown outcome holds unchanged. Netlify
  adds `UnsendablePath(Refused)`, naming the file (§ 4.4 step 3);
  `DeployFailed(Refused)`, carrying Netlify's `error_message`; and
  `PreviousGone(NoPreviousState)` (§ 4.6 step 3). A 401 is `SignInRefused`.
  The Face's sentence for each class comes from the words table (PRESS-0242);
  on a Netlify site it takes the key's `.netlify` variant where one exists,
  and `SignInRefused` links `/setup/netlify`.

### 4.3 Signing in, `src/pressless/netlify_signin.py` and `netlify_setup.py`

```python
CLIENT_ID = ""                 # filled when the maintainer registers the app
RETURN_PORT = 47613
RETURN_PATH = "/netlify/back"
AUTHORIZE_URL = "https://app.netlify.com/authorize"

def available() -> bool:       # CLIENT_ID is non-empty
```

1. The page `/setup/netlify` (behind the Face boundary, as `/setup/github`)
   makes a 32-byte random `state`, opens a listener on
   `127.0.0.1:RETURN_PORT`, and links to
   `AUTHORIZE_URL?client_id=…&response_type=token&redirect_uri=http://127.0.0.1:47613/netlify/back&state=…`.
2. The listener serves one page at `RETURN_PATH`. Its script reads the
   fragment, clears it with `history.replaceState`, and POSTs `access_token`
   and `state` back to the listener.
3. The listener accepts the pass only when `state` equals the waiting one, then
   closes. It closes too after 10 minutes, or when the person leaves the page.
4. Pressless asks `GET https://api.netlify.com/api/v1/user` with the pass.
   Only a 200 stores it (`credentials.write`) and shows "Signed in to Netlify
   as <full name>".
5. Each later request reads the pass from the keyring. A 401 says "sign in to
   Netlify again", links `/setup/netlify`, and sends nothing more.

If `RETURN_PORT` is taken, the page says another program is using it and
offers to try again. The pass is held in memory only between steps 3 and 4.

### 4.4 Publishing, `src/pressless/netlify.py`

`API = "https://api.netlify.com/api/v1"`. Requests go through
`publisher.Transport`, paced at `PACE_SECONDS = 0.2`, with `publisher`'s
retry and wait rules for 429 and `X-RateLimit-Reset`.

`publish`:

1. `GET /sites/{netlify_site}` gives `published_deploy`.
2. `GET /sites/{netlify_site}/files` gives the live paths and their SHA1s.
3. Hash every built file (plain SHA1 of its bytes, one file in memory at a
   time). Refuse before any write a path holding `#`, `?` or a control
   character, naming the file.
4. The map is: every built file; every live file whose root entry is in
   `saved.untouchable`, at its live SHA1; and `pressless-files.json`.
5. If the map equals the live files, stop: no write (PRESS-0009 INV-4's rule).
6. `POST /sites/{id}/deploys` with `{"files": map, "async": true}`. Poll
   `GET /deploys/{id}` until `state` is `prepared`, then upload each SHA in
   `required` once, `PUT /deploys/{id}/files/{path}` with
   `application/octet-stream`, using the first path carrying that SHA. Each
   file is hashed again before it is sent; a change refuses the publish.
7. Poll until `ready` (success) or `error` (`DeployFailed`, definite), up
   to 5 minutes.

Nothing goes live until every required file is uploaded, then the deploy goes
live at once. So a failure before the last required upload is definite, and
the live site is unchanged. Where `required` is empty, the `POST` is the last
write. A `POST` sent and not answered, and any failure or timeout after the
last write before `ready` or `error` is seen, is `OutcomeUnknown`.
Source: https://docs.netlify.com/deploy/deploy-overview/

`pressless-files.json` is `{"format": 1, "files": {"<path>": "<sha1>"}}`,
covering every other file in the map, keys sorted, written with
`separators=(",", ":")`. Its bytes depend only on the map, so an unchanged
site gives an unchanged list.

`plan` makes steps 1 to 5's reads and comparison, and no write. A `named`
path (PRESS-0345) counts by presence alone, as on GitHub. In `plan` and in
`publish`'s `Outcome`, `uploaded` is every map path whose SHA1 differs from
the live one or that the live site lacks, and `removed` every live path not in
the map. Neither lists `pressless-files.json`, and neither depends on
`required`.

`create_site(name, key)` sends `POST /sites` with
`{"name": name, "processing_settings": {"html": {"pretty_urls": false}}}`, so
files are served as built. A 422 naming `subdomain` means the name is taken.
It then sends `PATCH /sites/{id}` with `{"sso_login": false}`: an account
may keep every new site behind Netlify's team login, and this site exists to
be public. A failed `PATCH` still answers the site, and § 4.5's preview names
it private.

While a publish uploads, the progress gauge says "Sending your site to
Netlify"; a wait names no host.

### 4.5 The count

`recent_publishes` lists `GET /sites/{id}/deploys?production=true&state=ready`
and counts deploys whose `created_at` is within the last 30 days. The preview
(PRESS-0345) shows "Published to Netlify N times in the last 30 days. The free
plan allows about 20 publishes a month across your whole account, fewer when
your site is busy." From N ≥ 15 the line takes the warning style and adds "If
the allowance runs out, Netlify takes every site on the account offline until
next month." Publish and its button are unchanged (fixed layout). A failed
count raises a `PublishError`; the preview catches it, shows "Pressless
could not ask Netlify how many publishes are left", and carries on. `None`
means only that the host has no limit.

The preview also asks `kept_private`: one `GET /sites/{id}`, true where
`sso_login` or `has_password` is true. Then the line takes the warning style
and adds that Netlify is keeping the site private, and where to change it
(Site configuration, Access & security, Visitor access). A failed read adds
nothing. GitHub's `kept_private` is false and sends nothing.

### 4.6 Undo on Netlify

1. `GET /sites/{id}` gives the live deploy, D.
2. List ready production deploys. The previous deploy P is the one, other than
   D, with the latest `published_at`. None means `NoPreviousState`.
3. Fetch `P.deploy_ssl_url + "/pressless-files.json"`, then each `content/`
   path it lists, into the fetch area. Downloads go only to the host named by
   `deploy_ssl_url`, which must end `.netlify.app`. A 404 for the list is
   `PreviousGone` where `GET /deploys/{P}` also answers 404 (Netlify has
   deleted P), and `NoPreviousState` where it does not (P was not made by
   Pressless). `Fetched.commit` is P's id. A 401 or 403 from P's address is
   `SitePrivate`: the site is private on Netlify, and no API serves an
   earlier deploy's files, so Undo cannot read past it. Only the API's 401
   asks the person to sign in again.
4. Reconcile the Store as today (PRESS-0015 § 4).
5. `step_back`: `POST /sites/{id}/deploys/{P}/restore`, P being
   `fetched.commit`. A 200 or 201 is success; Netlify answered 200. A refusal is definite, and the Store is
   put back as on GitHub. A request sent and not answered is `OutcomeUnknown`,
   and the Store stays as Undo made it.

A restore puts back P's published files, not a build of the Store as Undo
leaves it. What the Store keeps that P lacks (PRESS-0015 § 4.4's files kept
untouched, such as a newer template) reaches the site with the next publish,
and the Undo page says so.

Because P is chosen by publish time, a second Undo restores D again
(PRESS-0015 § 3 decision 6). A restore updates the restored deploy's
`published_at`, so after an Undo and a later publish, the next Undo reaches
the deploy live before that publish. Netlify keeps a deploy for 30 days on the free plan, and
always keeps the published one and the latest one.
Source: https://docs.netlify.com/deploy/manage-deploys/manage-deploys-overview/

### 4.7 First-run setup

Where `netlify_signin.available()`, a `host` step follows `welcome` (and
`reports`), offering GitHub ("no publish limit") or Netlify ("about 20
publishes a month on the free plan"). GitHub continues with today's steps.
Netlify's steps are `welcome`, `[reports]`, `host`, `netlify`, `name`,
`site`. `name` proposes the site's name as a lowercase slug, calls
`create_site`, and asks again on a taken name. The created site's id goes in
the progress file (`wizards/setup.json`) so a retry reuses it. Settings are
written last, at `site` (PRESS-0212 INV-7).

Where `host` is offered, `welcome` names both hosts and asks for no GitHub
account; GitHub's sign-in step asks for one. On Netlify's path, `site`'s
last line and the done page name Netlify.

### 4.8 Moving a GitHub site, `/move/netlify`

Offered in Settings' `connection` section on a GitHub site, where
`netlify_signin.available()`. On a Netlify site that section is named
Netlify and holds only the link to sign in again; it asks for no
repository or key (`test_a_netlify_sites_settings_name_netlify_not_github`).
Its Settings sections save with a plain Save, as they check no repository.

1. **Explain.** The free plan's limit; that the GitHub copy stays live and
   unchanged until the person removes it; the files Pressless did not make,
   by name (from `hosts.for_site(saved).remote_paths` less what Pressless
   builds), which stay on GitHub; and, for a custom address, that its DNS
   must change after the move.
2. **Sign in** (§ 4.3) and **name** the Netlify site (§ 4.7's step).
3. **Publish** the built site to the new Netlify site (§ 4.4).
4. **Switch.** Only after `ready`: save Settings with `host = "netlify"`,
   `netlify_site`, `credentials.netlify_account`, and `site_address` set to
   the Netlify site's `ssl_url`, unless `site_address` is a custom address,
   which is kept. A kept custom address is then set on the Netlify site by
   § 4.9's `PATCH`, and the last page shows § 4.9's records.

The move sends no write to GitHub. Undo cannot step back past the move: the
first Netlify deploy has no earlier one.

### 4.9 Custom address on Netlify

`domain.records(domain, repository)` becomes host-keyed. On Netlify:

| Name | Record | Value |
|---|---|---|
| apex | A | `75.2.60.5` |
| `www` or another subdomain | CNAME | `<name>.netlify.app` |
| `netlify-challenge`, for a subdomain only | TXT | a random value Pressless makes |

Next sends `PATCH /sites/{id}` with `{"custom_domain": domain}`, adding
`txt_record_value` (that random value) for a subdomain. The DNS check passes
an apex whose only address is `75.2.60.5`, and a subdomain whose addresses
equal those `<name>.netlify.app` resolves to. HTTPS is Netlify's: the wizard
checks that `https://<domain>/` answers, then sends `{"force_ssl": true}`, and
writes no `CNAME` file.

The line before a records table says "this one" for one record and "these"
for more. Netlify's line naming "the records below" comes before the table.
Source: https://docs.netlify.com/domains-https/custom-domains/
Source: https://developers.netlify.com/guides/adding-your-domain-using-netlify-api

### 4.10 The site file

A Netlify site's `settings.json` carries `host` and `netlify_site` in the site
file with no change to `sitefile`. Opening re-points `netlify_account` as it
re-points `github_account` (PRESS-0224 INV-5). The pass never travels.

## 5. Invariants

No code exists yet, so every test surface is a test file to be written; none
carries an arrow.

- **INV-1** — A settings file with no `host` loads as a GitHub site, and
  `check` refuses a Netlify site lacking `netlify_site` or
  `credentials.netlify_account`.
  *Test:* `tests/test_settings.py::test_host_defaults_to_github`,
  `::test_netlify_site_needs_its_id_and_account`.
  *Breaks when:* `host` becomes required, or a Netlify settings file with
  `netlify_site: null` passes `check`.

- **INV-2** — The return listener stores a pass only when the POSTed `state`
  equals the waiting one; any other POST stores nothing and leaves it waiting.
  *Test:* `tests/test_netlify_signin.py::test_a_wrong_state_stores_nothing`.
  The fixture's pass is valid and `/user` answers 200, so only the state
  comparison can refuse it.
  *Breaks when:* the listener stores the first pass it is sent.

- **INV-3** — The return listener binds `127.0.0.1` only, exists only while a
  sign-in waits, and is closed after a pass is taken or 10 minutes pass.
  *Test:* `tests/test_netlify_signin.py::test_listener_lives_only_while_waiting`.
  *Breaks when:* it binds `0.0.0.0`, or a port is still bound after the pass
  is taken.

- **INV-4** — No Netlify pass reaches a page, the log, the progress file, an
  exception's text or a published file.
  *Test:* `tests/test_netlify_signin.py::test_the_pass_is_never_written`,
  with a sentinel pass, scanning every page served, the log, the progress
  file, every request body sent to `/deploys`, and the text of every
  exception raised.
  *Breaks when:* any of those holds the sentinel.

- **INV-5** — A publish whose map equals the live files sends no write.
  *Test:* `tests/test_netlify.py::test_nothing_changed_sends_no_write`.
  *Breaks when:* a `POST /deploys` is sent for an unchanged site.

- **INV-6** — A deploy's map holds exactly the built files, the live files
  under `untouchable` entries at their live SHA1s, and `pressless-files.json`;
  each SHA in `required` is uploaded once, and nothing outside `required` is
  uploaded.
  *Test:* `tests/test_netlify.py::test_the_map_and_uploads`. The fixture's live
  site holds one untouchable file, one stale built file, and two built files
  with equal bytes.
  *Breaks when:* the untouchable file is dropped or uploaded, the stale file
  stays, or the shared SHA is sent twice.

- **INV-7** — A deploy ending `error`, or a failure before the last required
  upload, is a definite failure. An unanswered `POST`, or a failure after the
  last write (the `POST` where `required` is empty) before `ready` or `error`
  is seen, is `OutcomeUnknown`.
  *Test:* `tests/test_netlify.py::test_failure_before_last_upload_is_definite`,
  `::test_failure_after_last_upload_is_unknown`,
  `::test_failure_with_nothing_required_is_unknown`.
  *Breaks when:* any of those cases is classified the other way.

- **INV-8** — A file that changes between hashing and upload refuses the
  publish, and no later upload is sent.
  *Test:* `tests/test_netlify.py::test_a_file_changed_mid_publish_is_refused`.
  *Breaks when:* the changed bytes are uploaded.

- **INV-9** — A path holding `#`, `?` or a control character refuses the
  publish before any write, naming the file.
  *Test:* `tests/test_netlify.py::test_unsendable_paths_are_refused`.
  *Breaks when:* a request is sent first, or the sentence omits the path.

- **INV-10** — `plan` sends only GETs, and its `uploaded` and `removed` equal
  `publish`'s `Outcome` for the same folder (§ 4.4).
  *Test:* `tests/test_netlify.py::test_plan_writes_nothing_and_agrees`.
  *Breaks when:* plan sends any non-GET, or the two disagree on the fixture.

- **INV-11** — `recent_publishes` counts only ready production deploys created
  in the last 30 days, and the preview shows the warning at 15 and not at 14.
  *Test:* `tests/test_netlify.py::test_the_count`,
  `tests/test_publishing.py::test_the_netlify_warning_starts_at_15`. The deploy
  list holds an `error` deploy and one 31 days old.
  *Breaks when:* either of those is counted, or the warning shows at 14.

- **INV-12** — Undo on Netlify restores the deploy with the latest
  `published_at` other than the live one, creates no deploy (its only write is
  the `…/restore` request), and pressing it twice restores the deploy the
  first press replaced.
  *Test:* `tests/test_undo.py::test_netlify_undo_restores_and_toggles`, run
  once with a fake that updates `published_at` on restore and once with one
  that does not. With the first it also runs publish, publish, Undo, publish,
  Undo, and the last Undo restores the deploy live before the third publish.
  *Breaks when:* the second press restores a third deploy, or a new deploy is
  created.

- **INV-13** — Undo on Netlify downloads only from the host named by the
  previous deploy's `deploy_ssl_url`, and only where it ends `.netlify.app`.
  *Test:* `tests/test_undo.py::test_netlify_undo_downloads_only_from_the_deploy`,
  with a list naming a path and a `deploy_ssl_url` on another host.
  *Breaks when:* any download goes to another host.

- **INV-14** — With no earlier deploy, no `pressless-files.json`, or a 404 for
  P itself, Undo raises `NoPreviousState` or `PreviousGone` and changes no
  Store file.
  *Test:* `tests/test_undo.py::test_netlify_nothing_to_undo`, three cases.
  *Breaks when:* any case writes the Store or restores a deploy.

- **INV-15** — A move sends no write to GitHub, and saves Settings only after
  its deploy is `ready`; a move that fails leaves Settings byte-identical.
  *Test:* `tests/test_netlify_setup.py::test_a_move_never_writes_to_github`,
  `::test_a_failed_move_leaves_settings`.
  *Breaks when:* a non-GET reaches `api.github.com`, or Settings change after
  a deploy ending in `error`.

- **INV-16** — Without a registered Netlify app, the wizard's step lists are
  PRESS-0231 INV-10's exactly. With one, `host` follows `welcome` (and
  `reports`), and the Netlify path is `welcome`, `[reports]`, `host`,
  `netlify`, `name`, `site`.
  *Test:* `tests/test_setup.py::test_wizard_steps_with_and_without_netlify`.
  *Breaks when:* either list differs.

- **INV-17** — The custom-address wizard on a Netlify site shows Netlify's
  records and sends no request to GitHub.
  *Test:* `tests/test_domain.py::test_netlify_domain_never_asks_github`.
  *Breaks when:* a GitHub record shows, or a request reaches `api.github.com`.

- **INV-18** — A site file made from a Netlify site carries `host` and
  `netlify_site`, holds no pass, and opens with `netlify_account` re-pointed to
  this computer's account name.
  *Test:* `tests/test_sitefile.py::test_a_netlify_site_travels_without_its_pass`.
  *Breaks when:* the sentinel pass is in the file, or the account is not
  re-pointed.

- **INV-19** — `create_site` sends `POST /sites` with `pretty_urls: false`, and
  a 422 naming `subdomain` is a taken name.
  *Test:* `tests/test_netlify.py::test_create_site`.
  *Breaks when:* the body lacks `pretty_urls: false`, or the 422 shows as any
  other failure.

- **INV-20** — `create_site` sends `PATCH /sites/{id}` with
  `{"sso_login": false}` after the site is made, and a failed `PATCH` still
  answers the site.
  *Test:* `tests/test_netlify.py::test_a_new_site_has_team_login_switched_off`.
  *Breaks when:* no `PATCH` follows the `POST`, or its failure loses the site.

- **INV-21** — `kept_private` is true where `sso_login` or `has_password` is
  true, from one `GET`, and the preview then warns, naming where to change it.
  *Test:* `tests/test_netlify.py::test_a_private_site_is_told_apart`,
  `tests/test_publishing.py::test_a_private_netlify_site_is_named_in_the_preview`.
  *Breaks when:* a private site goes unnamed, or a public one is named.

- **INV-22** — A 401 or 403 from a deploy's own address is `SitePrivate`,
  never `SignInRefused`, and Undo then changes no Store file.
  *Test:* `tests/test_undo.py::test_netlify_undo_on_a_private_site_says_it_is_private`.
  *Breaks when:* it reads as a refused sign-in, or the Store changes.

- **INV-23** — Before the host is chosen, and on Netlify's path, no step
  speaks as if the site were GitHub's: the welcome names both hosts, and the
  GitHub account is asked for on GitHub's sign-in step; the site step, the
  done page, Settings' save button and the publish gauge name Netlify or no
  host.
  *Test:* `tests/test_setup.py::test_wizard_steps_with_and_without_netlify`,
  `::test_the_github_account_is_asked_for_on_githubs_path`,
  `::test_a_netlify_sites_settings_name_netlify_not_github`,
  `tests/test_netlify.py::test_the_gauge_names_netlify`.
  *Breaks when:* any of them names GitHub on a Netlify site.

- **INV-24** — The line before a records table says "this one" or "these" as
  its rows number, and Netlify's verify line precedes the table.
  *Test:* `tests/test_domain.py::test_the_records_line_counts_its_rows`,
  `::test_netlify_domain_never_asks_github`.
  *Breaks when:* two records are called one, or the verify line follows the
  table.

## 6. Failure modes

| What breaks | What the person sees | State after |
|---|---|---|
| `RETURN_PORT` is in use | "Another program is using the port Netlify returns to"; Try again | nothing stored |
| They decline on Netlify, or the page times out | "Sign-in was not finished"; Try again | nothing stored |
| A stored pass is revoked (401) | "Sign in to Netlify again", linking `/setup/netlify` | nothing sent; files as before |
| The site name is taken | "That name is taken on Netlify"; the name box again | no site made |
| Netlify's rate limit (429) | a countdown, as PRESS-0471 shows for GitHub | waits, then carries on |
| A deploy ends `error` | "Netlify refused the publish" with its `error_message` | files put back (PRESS-0013 INV-3) |
| The connection drops after the last upload | the unknown-outcome sentence | files left as published |
| Credits run out | Netlify's own "Site not available" page | Pressless cannot tell; § 4.5 warned |
| The previous deploy is gone | "Netlify no longer keeps the earlier version" | nothing changed |
| The site is private (team login or a visitor password) | the preview's warning, naming Visitor access | publishing unchanged |
| Undo on a private site | "Netlify is keeping your site private", naming Visitor access | nothing changed |
| The move fails at any step | the step's sentence | Settings unchanged; the Netlify site stays, reused next time |

## 7. Tests

| File | Locks |
|---|---|
| `tests/test_settings.py` | INV-1 |
| `tests/test_netlify_signin.py` | INV-2, INV-3, INV-4 |
| `tests/test_netlify.py` | INV-5, INV-6, INV-7, INV-8, INV-9, INV-10, INV-11, INV-19, INV-20, INV-21, INV-23 |
| `tests/test_publishing.py` | INV-11 (the warning), INV-21 |
| `tests/test_undo.py` | INV-12, INV-13, INV-14, INV-22 |
| `tests/test_netlify_setup.py` | INV-15 |
| `tests/test_setup.py` | INV-16, INV-23 |
| `tests/test_domain.py` | INV-17, INV-24 |
| `tests/test_sitefile.py` | INV-18 |

`tests/test_netlify.py` gets
a recording fake built like `tests/test_publisher.py::_Transport`, holding a
site, its deploys and their files. Each test is seen failing against stubs
that raise `NotImplementedError` before the code is written.

Nothing here talks to Netlify. A by-hand run against a real Netlify account
is owed before release: sign in, publish, publish unchanged, Undo twice,
move a GitHub test site, add a custom address on a test subdomain.

## 8. Alternatives considered (and rejected)

- **The authorization-code flow.** It needs the client secret, which would
  ship inside Pressless, or a server of ours to hold it.
- **A personal access token pasted by hand.** Netlify says public integrations
  must use OAuth, and the user chose browser sign-in.
- **The Face's own port as the return address.** It changes on each start, and
  Netlify matches the registered address.
- **A page on the Hub site that hands the pass back to the Face.** It puts a
  second project's website in the sign-in path.
- **Undo by a fresh publish, as on GitHub.** Each one costs 15 credits;
  a rollback costs none.
- **Undo choosing the deploy before the live one by creation time.** After a
  restore, the next press would step further back, not toggle.
- **A local record of each deploy, in place of `pressless-files.json`.** It is
  lost on another computer or after a site file is opened.
- **Refusing to publish at the limit.** The user chose a warning (§ 3
  decision 4).
- **Uploading a zip.** One request must finish within 30 seconds, and nothing
  would skip unchanged files.

## 9. Out of scope

- Moving a site from Netlify back to GitHub — deferred; not yet queued.
- Taking in a site already on Netlify, made by something other than
  Pressless — deferred; not yet queued.
- Hosts other than GitHub and Netlify — deferred; not yet queued.
- Removing the GitHub copy after a move — never: § 3 decision 3.

## 10. What checks this

| Rule | What catches a breach |
|------|----------------------|
| INV-1 to INV-24 | the tests § 5 names |
| § 4.3 step 2: the fragment is cleared | **nothing** — a browser behaviour no unit test drives; the by-hand run in § 7 looks at the address bar |
| § 4.4: Netlify serves files as built | Partial: `create_site` sends `pretty_urls: false` (INV-19); that Netlify honours it, only the by-hand run |
| § 4.6: a restore costs no credit | **nothing** — Netlify's statement, which Pressless cannot observe |
| § 4.9: HTTPS comes up | Partial: the wizard's check that `https://<domain>/` answers; how long it takes, nothing |
| the move page lists the files left on GitHub | **nothing** — the page is read by the person |

## 11. Cross-doc impact

- **PRESS-0001:** INV-6's field set gains `host`, `netlify_site` and
  `credentials.netlify_account`.
- **PRESS-0231:** INV-10's step lists, read with this spec's INV-16.
- **PRESS-0224:** INV-5 re-points `netlify_account` too.
- **PRESS-0222's wizard (`domain.py`):** the records and the DNS check are
  host-keyed (§ 4.9).
- **PRESS-0009, PRESS-0013, PRESS-0015, PRESS-0345:** each gains one line
  saying its GitHub mechanism is the `github` host's, and naming this spec for
  Netlify's.
- **`docs/working-here.md`:** a new section, *Registering the Netlify app*:
  register at `https://app.netlify.com/applications` with the redirect address
  `http://127.0.0.1:47613/netlify/back`, and put the client id in
  `netlify_signin.CLIENT_ID`. Never store the client secret.
- **`CLAUDE.md`:** its list of sections in `docs/working-here.md` gains that
  one.
- **The manual and the words table:** the new pages' words, in English, then
  every language.
- **`CHANGELOG.md`:** an entry on ship.

## 12. Cold-eyes loop log

Rows live in `../reviews/PRESS-0354-netlify-publishing-loop-log.md`.

## 13. Resource cost

No new dependency: `hashlib`, `http.server` and `json` are the standard
library. One file in memory at a time while hashing and uploading. The file
list grows by one line per published file. The return listener lives at most
10 minutes.

## 14. Migration / compatibility

A settings file written before this ships has no `host` and loads as GitHub
(INV-1), and is not rewritten. A site file from an older Pressless opens as a
GitHub site. An older Pressless opening a settings file with `host:
"netlify"` ignores the field and would publish to GitHub; § 15 asks whether
that needs a guard.

## 15. Open questions

1. **Does a deploy uploaded through the API cost 15 credits?** The pricing
   pages do not say; § 4.5 assumes it does, which only over-warns.
2. **Should an older Pressless refuse a Netlify site?** An older copy ignores
   `host`. A site file is the only way one would meet it.

Settled against a real account on 2026-12-01: Netlify accepts the redirect
address and returns a pass to it, and a restore updates the restored
deploy's `published_at`.
