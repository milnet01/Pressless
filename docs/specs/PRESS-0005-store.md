# PRESS-0005 — The Store: one file per entry, drafts kept apart

**Status:** accepted (2026-08-27). Two cold-eyes loops, both folded in, nothing deferred — the run reached the spec cap of 2 and every verified finding is fixed. A calm cap: under half of the last loop's findings landed on text the run itself wrote, so the document held more defects than the cap held loops. Implementation is the third reviewer.
**Amended 2026-08-28, after implementation.** It was the third reviewer and it found two false claims: §3 decision 5 said nothing in the archive collides, and §10 said the round trip catches a collision. Both corrected. No line of the Store's contract changed, so the gate did not re-arm.
**Amended 2026-09-04, before implementation**, on a decision the user
took: the emitted header carries only the recognised fields the entry has,
so an entry never given a `Categories` line comes back without one. That
changes direction, so the gate re-armed and ran to the spec cap of 2. The
code and its test have since landed.
**Amended 2026-09-02, before implementation**, on two decisions the user
took: the legal slug set excludes Windows's reserved device names on every
system, and the file suffix is matched ignoring case. Both change direction,
so the gate re-armed and ran to the spec cap of 2 again. The code landed
the same day as PRESS-0067 items 2 and 3; § 10 names the tests, and the
row below them says what a suite running on Linux still cannot prove.
**Amended 2026-09-03, before implementation**, on a decision the user took
for PRESS-0067 item 6: a `Date` carrying a zone is refused, and one carrying
a fraction of a second is truncated. Measured first — an aware `datetime`
written at `21:32:00+02:00` read back as `21:32:00`, silently moving the
entry two hours. That changes direction, so the gate re-armed and ran to
the spec cap of 2, twelve verified findings, all fixed. **A cap on the
violent side**, and §12's last row says what that means here: half of
loop 6 landed on loop 5's own text, but in the rationale rather than in
the rule — what §4.2 decides survived both loops unchanged. Five of the
twelve fell inside the amendment; the other seven were audit. Routed to
implementation, which is the better third reviewer.
**Amended 2026-09-07, before implementation**, on three decisions the
user took: a listing returns only names the Store will accept back and
says what it skipped; a move that strands a second file reports it
rather than refusing; and a write onto a filesystem that granted a
wider mode says so and completes. All three change direction, so the
gate re-armed and ran to the spec cap of 2 — sixteen verified findings,
all fixed, none dismissed, and one filed against PRESS-0006
(PRESS-0103). **A VIOLENT cap**: every one of loop 11's eight landed on
text loop 10 wrote, so the review ends here and the document routes to
implementation, which is the better third reviewer. §12's last two rows
say what each loop found.
**§4.5 and INV-11 took two further fixes on 2026-09-07**, from
PRESS-0001's own gate rather than from a third loop here: that run's
lanes read this document's paired rule as a cross-reference and found
the wider-grant qualifier naming no observable, and "wider" itself
undefined. §11 requires the two documents to agree, so the fix landed in
both. PRESS-0001 §12 row 8 records it. **Amended 2026-09-11, before
implementation**, on two decisions the user took: no message names a
full path (PRESS-0117), and deleting moves a file into a bin through
`move_to_bin` (PRESS-0099). Both change direction, so the gate re-armed.
**Amended 2026-09-26, before implementation**, on two decisions the
user took for PRESS-0159: `exists` folds the case of the whole name,
not only the suffix's; and `read` drops a leading byte-order mark,
which `write` never emits. Both change direction, so the gate re-armed. It ran to
the spec cap of 2, five verified findings, all fixed; §12 rows 13
and 14.

**Kind:** implement.
**Source:** ROADMAP PRESS-0005 (`docs/design.md` § Persistence,
§ Where everything sits on disk; ADR-0001).

**Blocked by:** PRESS-0001.
**Blocker for:** PRESS-0006, PRESS-0007, PRESS-0008.

*Layman:* every entry becomes one ordinary text file in an ordinary
folder, openable in Notepad, and unfinished ones are kept in a
different folder that never reaches the web.

## 1. Goal

After this ships there is one part that turns an entry into a file and
a file back into an entry, and it keeps unfinished writing in a
different folder from finished writing. It is handed the folder it
works in, exactly as Settings is. Every entry is UTF-8 text a person
can read without Pressless, which is S3. Every line break the writer
typed is still there, which is S2. Nothing it writes into the
published folder is unfinished, which is where S7 starts.

This spec covers entries only. The rest of what the Store holds — the
fixed pages, the templates, the page furniture, the historical comments,
and where a photograph's original sits — is PRESS-0006. **A
photograph's NAME and everything else about it is PRESS-0016's**, which
`docs/standards/versioning-overrides.md` § The breaking surfaces already
says; PRESS-0006 settles only the place. **Two rules here reach that
surface anyway**, being properties of shared code rather than of what
is held: §4.5's permission rule, and INV-12's listing filter. §11
routes both, and PRESS-0006 gains its side in the same batch
(PRESS-0103).

## 2. Problem

Nothing can read or write an entry yet, and three items are waiting on
the answer. Import (PRESS-0007) has to write the whole archive out
once. The Builder (PRESS-0008) has to list and read the published
entries. PRESS-0006 adds the other file kinds beside them and needs
the entry's shape settled first.

The shape is also the thing hardest to change afterwards.
`docs/standards/versioning-overrides.md` names the entry file's format
a breaking surface, and the 1.0 promise is about it: a file written by
1.0 stays readable by every later version. Getting it wrong is
expensive in the literal sense — twelve years of writing would have to
be rewritten.

## 3. Scope decisions (agreed with the user)

Where a decision was already made elsewhere this section cites it
rather than restating the reasoning. The rest were made in this spec
and are marked so.

1. **The Store is handed its folder and never derives one.** Same
   shape as Settings (PRESS-0001 §3 decision 2), and for the same
   reason: finding Pressless's own folder from the running program is
   PRESS-0022's job. Settings does not carry that path either — its
   field set (PRESS-0001 §4.1, locked by that spec's INV-6) has no key
   for it, so adding one would be a breaking change to Settings.
   *Decided in this spec.*
2. **Drafts and published entries live in separate folders, not in one
   folder distinguished by a header field.** `docs/design.md`
   § Where everything sits on disk requires them kept apart; which
   mechanism was open. A folder takes *parsing* out of S7: which
   folder a file sits in is a fact about the filesystem, where a
   header field would put S7 behind a correct read of every file. It
   does not make S7 automatic — §4.1 hands out one folder and a
   `draft` flag, so the Builder still has to ask for the published
   one, and §10 records that nothing here can check that it does.
   What the split buys is that the only remaining way to publish a
   draft is asking for the wrong folder: one visible decision, rather
   than a parser being wrong about one file.
   *Agreed with the user 2026-08-27.*
3. **Both folders sit inside Pressless's own folder, outside the site
   folder.** `docs/design.md` § Where everything sits on disk, on the
   measurement that everything in the repository is publicly
   fetchable. Published entries are also fetchable in `content/` once
   the Builder has written them there, and that is fine — they are the
   source text of writing already on the page.
4. **The entry's header carries the slug in the form the live site
   already uses**, rather than the raw WordPress one. A published
   address is `blog/YYYY/MM/DD/<slug>`: the date supplies every
   segment but the last, and the whole of it is a breaking surface.
   Storing the resolved slug keeps
   one place deciding it; storing the raw value would leave the rule
   that resolves it as a second place, where a change silently moves
   every address. Resolving it is a one-time job and belongs to Import
   (PRESS-0007). **The rule is the one the live addresses already came
   from** — the sibling workspace's `tools/build_blog.py::safe_slug`,
   which decodes percent-encoding, drops marks and control characters,
   folds to ASCII lower case and joins the rest with hyphens. Where
   nothing survives it returns the empty string and the CALLER falls
   back to the WordPress post id, as the generator's own `Post` does —
   so the rule is the pair, and it takes the export item rather than
   the raw slug alone. Naming it
   here is what stops §7's archive test and PRESS-0007 resolving slugs
   two different ways, which is the second deciding place this
   decision exists to prevent. *Agreed with the user 2026-08-27.*
   **For another alphabet's letters the rule departs from `safe_slug`**,
   decided by the user 2026-11-30 (PRESS-0175): `safe_slug` drops
   them, so a Cyrillic or Chinese blog's every address became its post
   id. `fold_name` keeps them. A name with none folds as `safe_slug`
   folds it, so a Latin site's addresses do not move.
5. **A slug is unique across the whole Store, which is stricter than
   the live site requires.** Dating the address means the site would
   allow one slug per day; the Store allows one altogether, because
   one flat folder per kind is what makes S3's "ordinary folder"
   something a person can browse. **The archive does not satisfy this
   rule**, which implementing the spec found: one slug is wanted both by
   a published entry and by a draft whose post-id fallback resolves to
   the same string. Both survive here, in different folders, so nothing
   is overwritten — but Import has one address for two entries.
   `tests/test_store_archive.py` reports it. The cost is that an entry
   cannot reuse a slug from an earlier year, and that Import must stop
   rather than overwrite — a case PRESS-0007 now has to handle rather
   than merely guard against.
   *Decided in this spec.*

## 4. Design

### 4.1 The public surface

*PRESS-0213 § 4.1 changes this section.*

*PRESS-0214 § 4.1: `move_to_bin` also takes `options/`.*

*PRESS-0196 § 4.1: `move_to_bin` also takes `look/`, and `copy_to_bin` bins a copy.*

*PRESS-0197 § 4.3: `move_to_bin` also takes `files/`.*

*PRESS-0175: `fold_name` and `own_letter`; a slug may hold another
alphabet's letters (§ 4.2).*

```python
@dataclass(frozen=True)
class Entry:
    slug: str                       # the address's last segment; never empty
    title: str                      # may be empty -- many entries have none
    date: datetime                  # date and time; ordering needs the time
    categories: tuple[str, ...]
    tags: tuple[str, ...]
    body: str                       # verbatim, every newline a line break
    extra: tuple[tuple[str, str], ...]   # unrecognised header fields, in file order

RECOGNISED_FIELDS = ("Title", "Slug", "Date", "Categories", "Tags")
LIST_SEPARATOR = ", "
FILE_SUFFIX = ".txt"
PUBLISHED_FOLDER = "published"
DRAFTS_FOLDER = "drafts"
BIN_FOLDER = "bin"

def path_for(folder: Path, slug: str, *, draft: bool) -> Path: ...
def exists(folder: Path, slug: str) -> bool: ...   # raises on an illegal slug
def list_slugs(folder: Path, *, draft: bool) -> tuple[str, ...]: ...
def read(path: Path) -> Entry: ...
def write(folder: Path, entry: Entry, *, draft: bool) -> Path: ...
def publish(folder: Path, slug: str) -> Path: ...
def unpublish(folder: Path, slug: str) -> Path: ...
def move_to_bin(folder: Path, path: Path) -> Path: ...
def own_letter(ch: str) -> bool: ...   # § 4.2
def fold_name(text: str) -> str: ...   # decision 4's rule after its percent-decoding; "" where nothing survives

class StoreError(Exception): ...
class EntryNotFound(StoreError): ...
class SlugInUse(StoreError): ...
class StoreNotice(UserWarning): ...
```

`write` is create-or-replace within its own folder: the slug
identifies the entry, so writing a slug that folder already holds
replaces that entry, and `write` consults no other folder but to
finish a move cut short (below). **Decision
5's Store-wide uniqueness is a rule callers keep, not one `write`
enforces.** `exists` answers across both folders: PRESS-0012 asks it
before offering a new entry, PRESS-0007 before writing an imported
one. **`exists` and `path_for` raise `StoreError` on a slug outside
§4.2's set rather than answering `False`**, so a caller handed a name
the writer typed validates it before asking. `write` is left alone deliberately — Import writes both folders
in one pass, and a `write` that consulted the other could not. Where
the Store does enforce it is the two moves, which have somewhere to
collide (INV-10).

`publish` moves a draft into the published folder, and `unpublish`
moves one back. The reverse is required rather than
symmetric: `docs/design.md` § What may depend on what has an undo turn
an entry the fetched state does not hold back into a draft. Either
raises `SlugInUse` rather than overwriting what the destination
already holds — **and the refusal cannot REST on an `exists()` check
before it: the move itself must refuse, whether or not a check
precedes one.** `os.rename` raises on Windows where the target exists
and silently replaces it on POSIX, so the move is `os.rename` there
and `os.link` then `os.unlink` here, both raising `FileExistsError`.
A check alone leaves a window in which a second copy of Pressless, or
a hand copy, creates the destination and the move destroys it — which
INV-10 says cannot happen. **On POSIX the move syncs both folders**
through `safe_write.sync_folder`, as `write_whole` syncs its one.

**A move killed between the link and the unlink is finished, not
refused.** It leaves one file in both folders, which `os.path.samefile`
tells from two entries. The next move of that slug unlinks the source
and succeeds; nothing is overwritten. **A `write` of that slug finishes
it first, into the folder written**, or replacing one name alone would
leave the other as a second entry with the same slug.

**Binning syncs too.** `move_to_bin` and `copy_to_bin` sync the binned
file's folder and the folder holding each bin folder they created, so
a power loss cannot keep the caller's replacement and lose the bin's
copy.

**The check is not redundant, and one case needs it.** On a filesystem
with no hard links `os.link` fails for its own reason before it can
raise `FileExistsError`, so the move alone would answer `StoreError`
where §6 requires `SlugInUse`. The check gives the ordinary occupied
case its stated type; the move gives the raced one its guarantee. Neither reads or writes a body, so neither can alter
one.

**`move_to_bin` is how anything the Store holds is deleted, and nothing
is ever unlinked** — but for `unplace_photograph`, which only a take-in
reversing its own placement into an empty Store calls (PRESS-0218 § 4.3). `docs/design.md` sends a deleted entry, its comments
file, and any file but an entry that undo sets aside, to a bin in
Pressless's own folder. The call moves exactly the one path it is
handed, so binning an entry's comments file is a second call. It takes
a file inside `published/`, `drafts/`, `pages/`, `furniture/`,
`templates/`, `comments/` or a waiting folder PRESS-0014 adds, and
refuses anything else with
`StoreError` — a photograph, the bin itself, or a file directly in
`folder` such as the settings file. It moves the file to
`bin/<stamp>/<the same relative path>` under `folder` and returns the new
path. `<stamp>` is the moment of the move, `YYYY-MM-DD-HHMMSS`, read
through a module-level `_now()` so a test can set it. **Keeping
the relative path is what lets the writer move a file back by hand**:
`drafts/seaside.txt` goes back into `drafts/`, and its name still matches
its `Slug` header. The move is `_move_without_overwriting`'s, so it never
overwrites (INV-10): binning one path twice within a second finds the
first copy there and is refused with `StoreError`. Where there are no
hard links it fails as `publish` does (§6). Nothing
in Pressless empties the bin.

**Three rules need the Store to tell the caller something without
failing, so it raises nothing and warns instead.** A `StoreNotice` is
emitted where a listing skipped a file (§4.4), where a move left a
second file naming one slug (§4.3), and where a write could not make
its file owner-only (§4.5). Each is the writer's own doing, none costs
him his writing, and refusing would take away something that works.
`warnings` is the mechanism because it needs no new return shape and a
caller that captures nothing is unaffected, which is why no signature
above changes.

**Each call emits one `StoreNotice` per occasion, and suppressing
repeats is the caller's.** Do not rest on the default filter's
once-per-location behaviour: measured, it shows a repeat once, but a
caller that CAPTURES the notice replaces that filter and sees every one
— and the Face must capture to render it, as `pytest.warns` does to
assert it. So the only callers that see a notice are the ones the
default does not reach. What the Face does with that is PRESS-0011's,
not this document's.

### 4.2 The entry file

UTF-8. A short `Key: value` header, one blank line, then the body
verbatim. ADR-0001 fixes this shape; what follows is the part ADR-0001
leaves to the Store.

```
Title: An example
Slug: an-example
Date: 2014-11-09 21:32:00
Categories: poetry
Tags: one, two

The body starts here.
Every single newline is a line break.
```

- **Five recognised fields: `Title`, `Slug`, `Date`, `Categories`,
  `Tags`.** Read off `tools/build_blog.py::Post` in the sibling
  workspace, which is what the live site is built from today. Losing
  any of them costs the site its categories, its tags or its by-year
  archive.
- **A slug is one or more of `a-z`, `0-9`, `-` and own letters; it is
  in NFC, and each own letter in it, case-folded and composed (NFC),
  is itself; and it is none of
  `con`, `prn`, `aux`, `nul`, `com1`–`com9` or `lpt1`–`lpt9`.**
  **An own letter** (`own_letter`) is a letter, mark or decimal digit
  (Unicode categories `L*`, `M*`, `Nd`) whose Unicode name, and the
  names in its `casefold()`, do not hold `LATIN`, and whose NFKD form
  holds no ASCII character: `п`, `λ`,
  `你`, `ع`, `א`, but not `é`, `ａ` (fullwidth) or `K` (U+212A,
  Kelvin sign), nor `Ↄ` (U+2183), which case-folds to a Latin letter.
  So no own letter is one a Latin name folds to, and none
  is `/`, `\` or `.`. Composed, because `ΐ` (U+0390) case-folds to
  three characters: plain `casefold()` would admit no spelling of it.
  Within `a-z`, `0-9` and `-` the set is what `safe_slug` already
  yields. The device names
  are a narrowing it does not make — decision 4's rule excludes
  nothing — so a resolved slug is not automatically an acceptable one.
  PRESS-0007 owns what happens next; §7's archive test, which may use
  decision 4's rule and no other, reports such an entry rather than
  renaming it. Pinned because the slug becomes
  a file name: an unpinned one admits `/`, `\` and `..`, which write
  outside the handed folder, and admits two slugs differing only in
  case, which are one file on Windows and two on Linux.
- **Those device names are refused on every system, not only on
  Windows.** Windows resolves them whatever the extension, so opening
  `nul.txt` there reaches the null device rather than failing: the
  write appears to succeed and the entry is gone, which is worse than a
  refusal. Refusing them everywhere is what makes an entry that saves
  on one machine save on the other, and it keeps one rule rather than a
  rule per system.
- **`Slug` and `Date` are always written and are never empty. `Title`,
  `Categories` and `Tags` are written only where the entry has a
  value.** An untitled entry is ordinary here, not an error — a large
  share of the archive has no title, which
  `tests/test_store_archive.py` measures. **A large share of what Import
  brings has no slug either**,
  WordPress rarely giving a draft one; supplying it is PRESS-0007's,
  by decision 4's rule, and the Store simply refuses an empty one.
- **The header carries what the entry has and nothing else.** A file
  the writer never gave a `Categories` line comes back without one.
  Writing the five unconditionally would add two empty lines to every
  entry of twelve imported years, which is Pressless editing files
  nobody asked it to change — and the design promises everywhere else
  that his files survive the round trip. Predictable shape is the
  argument the other way and it loses to that. Nothing is lost either
  way: the read rule below takes an absent `Title`, `Categories` or
  `Tags` as empty, so an omitted line and an empty one parse alike.
  *Agreed with the user 2026-09-02.*
- **A header name is matched with the whitespace around it ignored**, so
  `  Title: x` in a hand-edited file is the `Title`. Without that rule it
  routes to `extra`, and INV-9 then refuses the write because the name
  strips to a recognised one — so the file opens and can never be saved.
  **A name that strips to nothing is refused on read**, naming the file,
  for the same reason: INV-9 refuses an empty extra name on write.
- **On read, an absent `Title`, `Categories` or `Tags` is empty rather
  than an error.** Only `Slug` and `Date` missing is a parse failure.
  S3 invites hand-editing, and a file someone trimmed a blank `Tags:`
  line out of is still an entry.
- **`Date` is `YYYY-MM-DD HH:MM:SS`.** The time is carried because
  entries share a day often enough that ordering needs it, which the
  same archive test measures.
- **That format carries no zone and no fraction of a second, so the
  two are handled differently on write.** A `datetime` carrying a zone
  is refused (INV-9): the offset would come off in silence, and what is
  stored then reads back as a fact rather than as a loss. The refusal
  does not recover the offset — nothing can — it makes the caller decide.
  **Whoever holds one drops the offset and keeps the wall clock, never
  converting** — stated here, in decision 4's form, so that every caller
  decides alike: the refusal hands the question to Import and to §7's
  archive test at once, decision 4 makes the date supply every address
  segment but the last, and a conversion near midnight moves an entry to
  another day. A fraction of a second is truncated instead,
  because a second-resolution format dropping what falls below its own
  resolution misorders nothing, and refusing it would reject
  `datetime.now()` — the value the Face has when the writer saves.
- **`Categories` and `Tags` are separated by `LIST_SEPARATOR`, a
  comma and a space.** Reading splits on the comma and strips the
  whitespace around each value, so a file hand-edited without the
  space still reads. A value may not itself contain a comma; one that
  does is refused on write rather than written and silently split on
  the next read (INV-9). A comma anywhere else is ordinary — titles
  in the archive carry them.
- **A header line is one line — every value, and an unrecognised
  field's name as well as its value.** A wrapped one would be read back
  as a new field, so a newline in any of them is refused (INV-9). The rule
  reaches `extra` deliberately: preserving a field is ADR-0001's
  promise, and writing one back that the next read cannot parse would
  break that promise in the act of keeping it.
- **A field the Store does not recognise is never dropped or renamed,
  and two of them keep their order relative to each other.** Its value
  round-trips stripped of surrounding whitespace and the separator is
  re-spelled `": "`, exactly as a recognised field's is — one rule for
  every field rather than two — so the FIELD survives rather than the
  line's spacing. They are
  written after the recognised five rather than where they were
  found: `Entry.extra` carries no anchor into the recognised fields,
  and inventing one would buy an ordering nothing reads. ADR-0001's
  promise is that anything the parser does not recognise is *preserved
  byte-for-byte and never dropped*. The field is never dropped, and its
  name and value survive; what is not kept byte-for-byte is the
  surrounding spacing, which is the one place this format departs from
  that wording.
- **The header ends at the first blank line, spelled `\n\n` or
  `\r\n\r\n`, whichever comes first.** Everything after it is body,
  including a line that looks like a field. Both spellings are read
  because a Windows editor re-saves the whole file CRLF; the earlier
  wins because a body holds blank lines of its own. The body is
  returned exactly as found, unconverted (INV-5).
- **LF line endings, written explicitly.** Windows would otherwise
  write CRLF, and a changed line ending is a changed file to git — so
  every publish would look as though it had touched the whole site.
- **A byte-order mark is not part of the file.** Notepad offers to
  save UTF-8 with one: a `U+FEFF` before the first header line.
  Kept, it becomes part of the first field's name, so `Title` routes
  to `extra` and the entry loses its title in silence. `read` drops
  one leading mark and reads the rest as usual. `write` never emits
  one, so an entry saved that way loses the mark on its next save.
  The rule is the reader's, so it reaches every file read through
  `read`, a template included. *Agreed with the user 2026-09-26.*

### 4.3 Where the files sit

```
<Pressless's own folder>/
    published/<slug>.txt
    drafts/<slug>.txt
    forwards/forwards.json        PRESS-0182 § 4.1
    forwards/pages.json           PRESS-0195 § 4.1
    forwards/addresses.json       PRESS-0210 § 4.10
    bin/<stamp>/<the relative path it was moved from>
```

`.txt` so that double-clicking opens a text editor on Windows, which
is what S3 describes. The file name is the slug, and it is how the
Store finds an entry.

**`list_slugs` and `exists` match the suffix ignoring case; `path_for`
composes it exactly.** The Store only ever writes `.txt`, but S3
invites the writer into the folder, and a file hand-renamed to `.TXT`
is the same file on Windows and a different one on Linux. **The
divergence this removes is a Windows one**: there the platform
resolves `<slug>.TXT` for `exists` while a case-sensitive `list_slugs`
cannot see it, so the two disagree about whether an address is taken.
On Linux they were blind together — consistent, but the writer's file
discoverable by neither. Two names differing only in the suffix's
case — reachable on Linux only, never produced by the Store — name one
slug, and `list_slugs` returns it once.

**`exists` folds the case of the whole name, not only the suffix's.**
Windows keeps a file's name as typed and matches it ignoring case, so
a file hand-renamed to `Seaside.txt` is the file a write of `seaside`
replaces there. Measured on the Windows box: the renamed file's text
was replaced. So `exists` answers `True` for a file in either folder
whose name, folded, is `<slug>.txt`, and a caller asking before it
writes is told the address is taken. **Only `A`–`Z` and own letters
fold** (INV-15). Windows does not fold a look-alike
such as the Kelvin sign, `U+212A`, into `k` (measured), so folding it would
report an address taken that no write could reach. **The same answer
on every system**: on Linux the two files could coexist, but one rule
is what makes an entry that saves on one machine save on the other.

**`list_slugs` does not fold the stem, so the two now differ in one
direction only.** Every slug `list_slugs` returns, `exists` reports
taken. A file whose stem folds to a slug but is not one — `Seaside` —
is a name `path_for` refuses, so the listing passes it over and names
it (INV-12) while `exists` still reports its address taken. That is
the safe way round: the listing never offers a name `path_for`
refuses, and `exists` never offers an address a write would destroy.

**`publish` and `unpublish` compose both paths with `path_for`, so a
destination differing only in case under this fold, stem or suffix, is not a
collision they can see.** The move goes ahead, and **emits a
`StoreNotice` naming both files** (INV-13). §6's `SlugInUse` and INV-10 are about a
destination `path_for` can see; this is the case they cannot.

Refusing was the alternative and was rejected: it would let a file the
writer renamed himself block a publish, with nothing to do about it but
rename the file back. Reporting keeps §4.4's preference for loud
without taking the publish away.

**Before any move**, a hand-renamed `.TXT` alone on Linux leaves an
address `exists` reports as taken whose file `read` cannot open, since
`path_for` composes `<slug>.txt`, and `read` raises `EntryNotFound`
naming the slug it looked for. **After a move it is the other way
about**: the destination holds the moved `.txt`, which reads, and the
`.TXT` beside it is what the notice names. Either way nothing writes
over his file, and the repair is the writer's, as §4.4 already says of
a name that disagrees with its `Slug` header.

**A twin differing only in the suffix's case is not a file INV-12
passes over, and it is listed.**
Its slug is legal, `path_for` accepts it, and §4.3 returns it once, so
the listing rule has nothing to report — that rule is about a NAME the
Store will not accept, never about a file it cannot find. What the
writer meets is `read`'s `EntryNotFound` naming the slug it looked
for, which is §4.4's own carve-out, and INV-13's notice where a move
strands one.

Neither folder is the site folder. The Builder copies published
entries into `content/` when it runs; that is PRESS-0008's, and
nothing here writes into the site folder.

### 4.4 Reading

`read` opens one file and returns an `Entry`. It writes nothing —
not a repair, not a normalisation, not a re-save of a file whose
header it found untidy. A file that cannot be parsed raises
`StoreError` naming the file by its own name; it is never rewritten
into something parseable.

**No message raised, and no notice emitted, here names a full path.** `docs/design.md` § Logging
puts that on the part that RAISES rather than on the Face, so it is this
module's rule. An entry is named by its slug and any other file by its
own name, never by the folder it sits in. **An `OSError` is reported by
its reason and never by its own words** — a stock file error quotes the
path it failed on, which is the thing being kept out.

`list_slugs` returns the slugs in one folder, sorted, read off the
file names rather than by opening anything. **Every name it returns is
one the Store will accept back**, and for each file it passed over it
emits a `StoreNotice` naming that file and why (INV-12). A
hand-created `My_Entry.txt` is therefore not listed, and the writer is
told it was not.

**The same rule holds for `list_html` and `list_templates`**, and the
test is what THAT listing's own `path_for` accepts rather than the
shared name rule alone — for the furniture folder that is the furniture
set as well, so a legal-slug file which is not one of the three is
passed over and named. **Not `list_photographs`**, whose rule is that a
name is a single path component, which a directory listing cannot
breach.

Neither obvious answer was taken. Filtering in silence loses the
writer's file from the app's view while it sits in his folder, and S3
invites him into that folder. Raising lets one hand-dropped file abort
a whole build, which is what PRESS-0008's list-then-read loop is.
**A caller may hand any listed name straight back to the Store**, which
is what makes that loop safe to write; whether the file is still there
is a different question, and `read` answers it with `EntryNotFound`.

**The header's `Slug` is authoritative, and a file whose name does not
match it is a parse failure** naming both. The two cannot then drift:
`list_slugs` reads names and `read` reads headers, so letting them
disagree would have the same entry answer to two slugs — and the slug
is a breaking surface. Refusing is what keeps a hand-rename loud;
silently preferring either one moves an address or strands a file.

### 4.5 Writing

A temporary file in the destination folder, then `os.replace` over the
target, which is atomic on both Windows and Linux — so a crash
mid-save leaves the previous file rather than half an entry. This is
the shape `src/pressless/settings.py::save` already uses.

**The sync is part of that mechanism rather than a refinement of it.**
The temporary is flushed and fsynced before the replace: `os.replace`
orders the namespace and not the data, so without it a power loss can
commit the rename ahead of the blocks and leave an empty file where
the sentence above promises the previous one (PRESS-0039). PRESS-0001
§4.4 states it in the same terms, and has `write_whole` sync the folder
after the replace.

**On POSIX every file written this way is left readable by its owner
alone.** `mkstemp` creates the temporary with mode `0600`, and
`os.replace` carries that mode onto the target — so a file that was
wider before a write is narrower after it. Measured on Linux.
**Windows does not deliver this and no `chmod` makes it:** ADR-0003
records that the call sets only the read-only flag there. PRESS-0001
§4.4 states the same rule, with the same boundary, for the settings
file: one answer, written in both places rather than in neither.

**A move is not a write, and does not re-narrow.** `publish` and
`unpublish` carry the file's inode across, so a draft the writer
widened to `0644` himself is still `0644` once published. Measured.
INV-11 is about `write`, deliberately: re-narrowing on a move would
silently undo a choice he made.

The rule is also what the filesystem GRANTS rather than what `mkstemp`
asked: a mount that does not enforce POSIX modes ignores the request.
`write` reads the granted mode off the descriptor, as Credentials does
(PRESS-0042), and where it is **wider than owner-only — any group or
other bit set, which is Credentials' own `granted & 0o077` test** —
emits a `StoreNotice` and completes. Only the refusal is Credentials',
and this is not it: his own words are not a secret.

**Windows is suppressed by a PLATFORM test in the code, not by the
grant.** There `mkstemp` never grants `0600`, so the grant is identical
in the case that must notice and the case that must not, and no other
signal is available. **The discriminator is the platform, read at call
time through a `_is_windows()` helper**, as `credentials.py` already
does and for the reason its docstring gives — so a test can patch it.
Measured while implementing: `os.name` cannot be patched in a test
without breaking `pathlib`, which branches on it to choose a path
class. PRESS-0001 §4.4 names the same seam, and §11 requires the two to
agree.

The recognised fields the entry has are written first, in the order
§4.2 lists them, then any `extra` fields in their original order, then
the blank line, then the body. `Slug` and `Date` are always among
them; `Title`, `Categories` and `Tags` appear only where they carry a
value (§4.2). **The rule is the emitter's, so it reaches every entry
file written through it** — a template is an entry file written by the
same code, so its header omits an empty recognised field too. What else
is true of a template is PRESS-0006's (§9).

### 4.6 What the Store never does

- **It never produces HTML.** `docs/design.md` § What may depend on
  what rule 6: turning marked text into HTML is Marks' job. The Store
  does not import Marks.
- **It never reaches the network**, and never opens the site folder.
- **It never decides what is published.** It offers two folders and a
  move between them; the decision is the writer's, through the Face.

## 5. Invariants

- **INV-1** — `src/pressless/store.py` imports no network module and
  does not import `pressless.marks`.
  *Test:* `tests/test_store_extras.py::test_store_imports_nothing_forbidden`,
  which refuses any relative import too, walking the module's imports as
  `tests/test_marks.py::test_marks_is_pure` does.
  *Breaks when:* an implementer imports Marks to validate a body, or
  `urllib` to check that a slug is a legal address.

- **INV-2** — `read` and `list_slugs` open no path for writing and
  leave the folder's file list unchanged.
  *Test:* `tests/test_store.py::test_reading_never_writes` — patch the
  filesystem calls to record every mode a path is opened with, read
  and list a folder holding an entry with an unrecognised header
  field and an untidy one, then compare the folder listing and each
  file's bytes before and after.
  *Breaks when:* an implementer makes `read` normalise a header it
  finds untidy, or `list_slugs` build an index file. The untidy
  fixture is what makes it bite: against a well-formed file there is
  nothing a repairing implementation would rewrite, so the assertion
  would stay green.

- **INV-3** — After a write interrupted before completion, the file on
  disk is the previous one.
  *Test:* `tests/test_store.py::test_write_is_atomic` — patch
  `os.replace` to record its destination and then raise; assert the
  destination is `path_for(...)` and that `read` still returns the
  previous entry.
  *Breaks when:* an implementer opens the target file and writes into
  it — the patch never fires, the write completes, and the entry on
  disk is the new one. Asserting the destination as well pins the
  mechanism rather than only its effect.

- **INV-4** — A header field the Store does not recognise is present
  after a `read` followed by a `write`, with its stripped name and its
  stripped value unchanged, and two of them keep their order relative
  to each other — except where INV-9 refuses the name, which is a refusal
  rather than a breach of this rule.
  *Test:* `tests/test_store.py::test_unknown_header_fields_survive`.
  *Breaks when:* `write` is built from the dataclass's five known
  fields alone. This is ADR-0001's promise, and it is the one an
  implementation drops without noticing.

- **INV-5** — A body survives `read` then `write` byte-for-byte,
  including consecutive newlines, trailing newlines and a line that
  looks like a header field.
  *Test:* `tests/test_store.py::test_body_survives_a_round_trip` — a
  body containing a blank line, a `Looks: like a field` line, CRLF line
  endings in one case, no trailing newline in one and two in another.
  The CRLF case is what separates this rule from INV-6: §4.2 reads a
  file a Windows editor re-saved, so a CRLF body is reachable rather
  than hypothetical.
  *Breaks when:* an implementer strips, collapses or normalises the
  body, which is S2 broken. The `Looks: like a field` line is what
  catches a parser that re-reads the header past the blank line.

- **INV-6** — Files are written UTF-8 with LF line endings whatever
  the platform's defaults. **The rule governs the endings the Store
  itself emits** — the header lines, the blank line, and the
  translation the platform would otherwise apply. It never converts
  bytes the body already carries, which is INV-5's.
  *Test:* `tests/test_store.py::test_written_bytes_are_utf8_lf` —
  write an entry whose title carries an accented character and whose
  body carries an accented character and two line breaks, then assert
  on the raw bytes, not on decoded text. The newline belongs to the
  body: INV-9 refuses one in a title, so a fixture putting it there
  could never reach its assertion. **Then assert the call as well** —
  patch the open the module uses and require it named UTF-8 and an
  explicit newline.
  *Breaks when:* an implementer opens the file in text mode without
  naming either. **The byte half cannot catch that here, and this was
  measured rather than reasoned:** on Linux the unnamed defaults are
  already UTF-8 and LF, so the bytes come out identical and the test
  goes green against exactly the code it exists to reject. It is
  Windows that would write CRLF in cp1252, and §10 records that no
  test here runs there. Asserting the call is what makes the invariant
  bite on the platform the suite has.

- **INV-7** — `list_slugs(folder, draft=False)` never returns a slug
  whose file is in the drafts folder, and `write(..., draft=True)`
  never creates a file under `published/`.
  *Test:* `tests/test_store.py::test_a_draft_never_reaches_published`
  — write a slug as a draft, list the published folder, and assert
  where the file is; then `publish` it and assert the drafts folder no
  longer holds that slug. The second phase is what catches a `publish`
  that copies; the first cannot, because nothing has moved yet.
  *Breaks when:* the two folders are collapsed into one with a header
  field, or `publish` copies rather than moves and leaves the draft
  behind as well. This is where S7 starts.

- **INV-8** — `RECOGNISED_FIELDS` is exactly the five names §4.2
  lists, in that order, and `Entry`'s field names are exactly the set
  §4.1 lists.
  *Test:* `tests/test_store.py::test_field_names_are_the_documented_set`
  — compare against a literal set written out in the test.
  *Breaks when:* someone adds a sixth field, which changes the file
  format three other items bind to. Stated as the whole set rather
  than as "no extra field", because a rule about absence passes
  against every file that happens not to have one.

- **INV-9** — A value the format or the file system cannot carry is
  refused with `StoreError` and nothing is written: a newline in any
  header field, `extra` included; a comma in `Categories` or `Tags`, or
  a value there that is empty or has space at an edge (PRESS-0162); a
  slug outside §4.2's legal set, the empty slug and a reserved device
  name included; a `Date` carrying a zone; and an unrecognised field's
  NAME that is empty, carries a colon, or strips to one of
  `RECOGNISED_FIELDS`. The three name cases are refusals ADR-0001's
  promise requires rather than breaches of it: a name read back as `''`
  or split at its own colon is a field the next read cannot parse, and
  one colliding with a recognised name replaces the entry's own and
  then vanishes, the read being last-wins. A comma in `Title` is
  written unchanged — the header runs to the end of the line, so
  nothing splits it, and refusing one would reject archive entries that
  exist. A `Date`'s fraction of a second is truncated rather than
  refused, for the reason §4.2 gives.
  *Test:* `tests/test_store.py::test_a_value_that_would_break_the_format_is_refused`
  — a newline case for `Title`, for a `Categories` value, for a `Tags`
  value, and for an `extra` field's name and its value; a comma case for
  the two list fields; and a slug outside the legal set, the empty slug
  and one reserved device name, each asserting the folder is unchanged
  afterwards. **The three extra-name refusals carry their own tests** —
  `::test_a_colon_in_an_extra_name_is_refused`,
  `::test_an_extra_named_like_a_real_field_is_refused` and
  `::test_an_extra_name_that_is_only_spaces_is_refused` — because each
  is a silent data-loss route rather than a malformed file. A slug's newline needs no case of its own, being refused
  by §4.2's legal set before the format check runs; plus a title
  carrying a comma, which must be written and read back intact. That
  last case is what stops the rule being widened into one Import cannot
  satisfy. **`Date` needs two cases pointing opposite ways**, because
  the type alone refuses neither: an aware `datetime` must raise **and
  leave the folder unchanged**, as every other refusal case here does,
  and one carrying microseconds must be written and read back at whole
  seconds. Without the second the rule could be met by refusing every
  `datetime` the format cannot hold exactly, which is what §4.2 rules
  out.
  **A body UTF-8 cannot encode is a case of its own**, because the
  up-front check reads header values and cannot see it: the refusal has
  to come from the write. `tests/test_store.py::test_an_interruption_is_not_dressed_up_as_a_store_error`
  bounds it from the other side — an interruption escapes as itself
  rather than as a `StoreError`, so the rule cannot be met by catching
  everything.
  *Breaks when:* an implementer writes the value anyway. The
  written-nothing half is the load-bearing one: raising after a
  partial write leaves a file the next read cannot parse.

- **INV-10** — Neither `publish` nor `unpublish` overwrites a file at
  its destination: given a file at the destination that `path_for`
  composes exactly, each raises `SlugInUse`, moves nothing, and leaves
  both files byte-identical. A destination differing only in case
  under §4.3's fold is INV-13's case, never this one — §4.3 owns the split. A
  destination that is the source's own file is a cut-short move, which
  the move finishes (§4.1).
  *Test:* `tests/test_store.py::test_a_move_never_overwrites` — write
  different entries at one slug as a draft and as published, call each
  direction, and compare both files' bytes before and after.
  *Breaks when:* a move is written as `os.replace`, which is what §4.5
  prescribes for `write` and is silent about a destination that
  exists. Asserting both files is what makes it bite: asserting the
  exception alone passes against an implementation that raises after
  moving.

- **INV-11** — after `write` returns, the entry file is readable and
  writable by its owner and by nobody else, on a filesystem that
  enforces POSIX modes. **Where the mount granted a mode wider than
  owner-only — any group or other bit set — `write` emits a
  `StoreNotice` naming the entry by its slug, and completes.** His own words
  are not a secret, and refusing would stop him saving on a memory
  stick, which is the worse outcome; Credentials still refuses
  (PRESS-0042), because what it holds is one.
  *Test:* `tests/test_store.py::test_a_written_entry_is_owner_only` —
  write into a fresh folder and assert the mode is exactly `0600`; then
  widen the file to `0644`, write again, and assert it is `0600` again.
  **Both halves bite, for different reasons:** asserting only that the
  group and other bits are clear would pass against `0400` and against
  `0000`, leaving the owner half of this rule with no falsifier; and a
  fresh write inherits `mkstemp`'s mode whatever the code intends, so it
  is the widened write that catches an implementation carrying no
  rule.
  **Skip on the CAPABILITY, never on the platform.** This rule's own
  condition is the mount, so the test asks whether a fresh `mkstemp` in
  the fixture folder is granted exactly `0600` — read off the descriptor
  as Credentials reads it (PRESS-0042), though the PREDICATE differs and
  the difference matters: this guard asks for exactly `0600` because its
  question is whether the mount enforces modes at all, where §4.5's
  notice asks `granted & 0o077` because its question is whether the file
  is too open. `tests/_mode_support.py` holds the guard and is shared
  with PRESS-0001, because two copies of a probe are two probes that
  will disagree — and skips when it is not. A platform skip
  cannot see a mount, so run from exFAT or CIFS it would report a breach
  of a rule this document does not make there. Windows fails that same
  check, so it needs no clause of its own.
  **The notice half is tested separately and never skips.** The grant is
  read off the descriptor, so a test that makes that read report a wider
  mode exercises the branch on any filesystem. Without one, the half of
  this rule that fires on a non-enforcing mount would be unfalsifiable
  on exactly the machines that enforce modes correctly — which is every
  machine the suite normally runs on.
  **Every row below is required.** One patches the grant
  wider and asserts the notice. One writes ordinarily on an enforcing
  mount and asserts NO notice — without it a condition that is inverted,
  or keyed on anything but the grant, warns on every write and stays
  green. One patches the platform helper to report Windows with the
  grant wider and asserts no notice, which is §4.5's suppression: the
  discriminator is read at call time, so that BRANCH is observable here
  even though the Windows behaviour it exists for is not. **And one
  patches the grant to `0700` and asserts no notice** — the only case
  that separates the two candidate predicates, since a `0644` fixture
  passes against either. A mutation probe is what found that: with a
  `0644` case alone, `granted != 0o600` survived. **And one asserts what
  the notice SAYS** — the entry's slug, and neither its path nor its
  folder. Without it the naming clause above cannot fail.
  *Breaks when:* an implementer opens the target directly, or carries
  the old file's mode onto the new one to preserve what the writer
  chose; or refuses the write on a wider grant, which is the branch
  Credentials takes and this one does not. **Windows is outside the
  owner-only half:** §4.5 gives the outcome there, and PRESS-0022's
  Windows run is the only place it could be observed. **It is outside
  the notice half too**, and this is the reason: `mkstemp` never grants
  `0600` there, so a notice keyed on the grant would fire on every write
  and carry no information. §4.5 names the platform, read through
  `_is_windows()`, as the discriminator, since the grant cannot tell the
  two cases apart.

- **INV-12** — `list_slugs`, `list_html` and `list_templates` return
  only names their own `path_for` accepts, and emit one `StoreNotice`
  per file passed over, naming it.
  *Test:* `tests/test_store.py::test_a_listing_returns_only_usable_names`
  — beside a legal file in each listed folder put one that folder's own
  `path_for` refuses, **in that folder's own suffix**: `My_Entry.txt`
  for entries and templates, `My_Entry.html` for pages, and a
  legal-slug `banner.html` for furniture. Assert each listing carries
  the legal name and not the other, and that a notice named the file it
  passed over.
  **Two of those cases carry the rule and neither is optional.**
  Furniture is the only one that falsifies the furniture-set half:
  `banner` is accepted under `pages`, so the pages case passes against
  an implementation filtering on the name rule alone. And a file named
  exactly `.txt` — and `.html` — belongs in the fixture too, because
  `_slugs_in` drops it before any filter sees it: without that case an
  implementation built on the folded set satisfies every other
  assertion here while shipping the silent drop this rule exists to
  stop.
  **A file whose SUFFIX does not match is passed over in silence and is
  not this rule's.** It was never a candidate for that listing, so a
  `notes.md` in `drafts/` is not the writer's entry going missing — and
  a rule that warned on it would warn about every file he keeps beside
  his writing.
  **Both halves bite:** asserting the filter alone passes against an
  implementation that drops the file in silence, which is the answer
  this rule rejects; asserting the notice alone passes against one that
  warns and hands back the unusable name anyway.
  *Breaks when:* the NOTICE is emitted from `_slugs_in`, which `exists`
  shares — `exists` would then warn on a question that is not about
  listing. The notice belongs in the listing calls.
  **The filter and the notice are judged from the folder's raw names,
  not from `_slugs_in`'s folded set**, which already drops a file named
  exactly `.txt` — built on that set alone a listing passes it over in
  silence, the one unusable name reaching production today and the
  answer §4.4 rejects. **What is RETURNED is still one name per slug**,
  per §4.3: the raw names are what is judged, never what is handed
  back.
  **The filter never goes in `_list_names` either.** Its third caller is
  `list_photographs`, which this rule excludes, so a filter placed there
  reaches a listing the rule does not govern and still leaves
  `list_slugs` — which does not use that helper — unfiltered.
  **`list_photographs` is outside this rule**, and asserting it would be
  wrong: its name rule is that a name is a single path component, which
  a directory listing cannot return a breach of.

- **INV-13** — a move that leaves the destination folder holding a
  second file naming one slug emits a `StoreNotice` naming both, and
  moves anyway.
  *Test:* `tests/test_store.py::test_a_stranded_file_is_reported` —
  write a draft, create `published/<slug>.TXT` by hand, call `publish`,
  and assert it returned, that both files are present, and that a
  notice naming the stranded one was emitted.
  **Asserting the notice alone is not enough:** it passes against an
  implementation that warns and then raises `SlugInUse`, which is the
  branch §4.3 rejects. The return is what pins that the publish went
  through.
  *Breaks when:* the check is written against `path_for`'s exact
  composition, which is what cannot see the case difference to begin
  with. Comparing the destination folder's file names with §4.3's fold,
  `A`–`Z` and own letters, is what finds it. **`_slugs_in` is not that mechanism:** it returns
  slugs rather than file names, so it can say a twin exists and cannot
  say what it is called — and the notice has to name it.
  **Reachable on Linux only** and never produced by the Store: it needs
  a file the writer renamed himself. On Windows the two names are one
  file and INV-10 governs, so the test skips where one folder cannot
  hold both.

- **INV-14** — `move_to_bin` deletes nothing. After it returns, the
  file's bytes sit unchanged at the returned path under `bin/`, at the
  relative path it was moved from, and nothing remains where it was. A
  path outside the sub-folders §4.1 names is refused and nothing moves.
  *Test:* `tests/test_store.py::test_binning_keeps_the_bytes` — write a
  draft, bin it, and assert the returned path ends in `drafts/<slug>.txt`,
  holds the same bytes, and that the draft's own path no longer names a
  file. Then write the draft again, set `_now()` a second later, bin it
  again, and assert both copies survive under different stamps.
  `::test_binning_refuses_a_path_outside_the_store` hands in a file
  beside the folder, a file directly in it and a photograph, and asserts
  `StoreError` for each and that each file is still there.
  *Breaks when:* an implementer unlinks instead of moving, or names the
  bin's copy by the slug alone, so binning one slug twice overwrites the
  first.

- **INV-15** — `exists(folder, slug)` answers `True` where either
  folder holds a file whose name, with `A`–`Z` folded to `a`–`z` and
  each own letter case-folded and composed (§ 4.2), is `<slug>.txt`,
  and `False` where the
  only near match differs by a character that is neither.
  *Test:* `tests/test_store.py::test_exists_folds_the_whole_name` —
  create `drafts/Seaside.txt` by hand and assert `exists` reports
  `seaside` taken; the same for `published/SEASIDE.TXT`; then create
  `drafts/` + `"Kelvin.txt"` and assert `kelvin` is not taken; and
  `drafts/Привет.txt` makes `привет` taken and `drafts/Ταΰγετος.txt`
  makes `ταΰγετοσ` taken (PRESS-0175).
  *Breaks when:* `exists` compares the stem exactly, which is the
  shipped code and the Windows overwrite; or folds with `str.lower`
  or `str.casefold`, both of which turn `U+212A` into `k`.

- **INV-17** — `fold_name` keeps another alphabet's letters and folds
  a Latin name as `safe_slug` does, and every non-empty name it
  returns meets § 4.2's rule but its device names: `fold_name` gives
  `con` for `CON`, and `path_for` refuses it.
  *Test:* `tests/test_store.py::test_a_name_keeps_its_own_alphabet` —
  `fold_name` gives `привет-мир` for `Привет, мир!`, `λόγοσ` for
  `Λόγος`, `ταΰγετοσ` for `Ταΰγετος`, `你好-世界` for `你好，世界` and
  `cafe-ole` for `Café Olé!`, and `""` for `—`; `path_for` accepts each
  result and refuses `Привет`, `й` written as `и` and a combining breve,
  `é` and `a/b`. `::test_every_name_fold_name_gives_is_one_path_for_takes`
  folds every code point alone and asserts `path_for` accepts each
  non-empty result.
  *Breaks when:* a Cyrillic letter is dropped, a final sigma is kept,
  `path_for` admits an upper-case or NFD name, or the legal-name test
  asks for plain `casefold()`.

- **INV-16** — A file that begins with one UTF-8 byte-order mark
  reads as the same entry as the file without it, and `read` leaves
  the file's bytes unchanged. No file `write` produces begins with
  one.
  *Test:* `tests/test_store.py::test_a_byte_order_mark_is_not_part_of_the_header`
  — write an entry with a title, prefix its file with `EF BB BF`,
  and assert `read` returns that title with `extra` empty and the
  file's bytes as they were; then `write` the entry read and assert
  the new file does not begin with the mark.
  *Breaks when:* `read` decodes the mark as text, which routes
  `Title` to `extra`; or `write` encodes with `utf-8-sig`.

## 6. Failure modes

- **The handed folder does not exist.** `read` and `list_slugs` raise
  `EntryNotFound` and `StoreError` respectively; `write` raises
  `StoreError` rather than creating a tree, because a mistyped folder
  is not a folder to start filling. **`exists` answers `False` rather
  than raising**, because a caller asking whether a slug is taken on a
  fresh install has to be able to hear no — PRESS-0007 writes the whole
  archive in one go and asks first.
- **`published/` or `drafts/` is missing inside a handed folder that
  does exist.** `write` creates the one it needs, and `list_slugs`
  returns nothing rather than raising. They are the Store's own layout
  rather than the caller's, so a fresh install needs no setup step for
  them — which is what lets Import write the whole archive in one go.
- **A file that cannot be parsed** — no blank line, a header line with
  no colon, a missing `Slug` or `Date`. `StoreError` naming the file by
  its own name. Never repaired in place (INV-2).
- **A file whose name does not match its `Slug` header**, which a
  hand-rename produces. `StoreError` naming both, per §4.4. Nothing is
  moved and nothing is rewritten; the repair is the writer's, and it
  is either name.
- **A file whose `Slug` header is not a legal slug**, which a
  hand-created file produces. `StoreError` naming the file by its own
  name and the slug it carries. §4.2's rule is stated of a slug rather than only of one being
  written, so it is refused when the file is opened; without that the
  entry read and only its save was refused.
- **A slug whose file name is too long for the platform.** Distinct
  from §4.2's reserved device names, which are refused on every system
  before anything is written and so never reach here. The archive
  carries at least one slug long enough to threaten the Windows path
  limit once the folder path is added, which
  `tests/test_store_archive.py` measures. Binning adds `bin/` and a
  folder named for the second to the path, and a save's temporary file
  can be longer than a short entry's own name, so an entry near the
  limit can read and still fail to bin or to save. The write fails and says so;
  it is not silently truncated, because a truncated name could collide
  with another entry's and lose one. The remedy is a shorter path to
  Pressless's own folder, which the writer chooses when he chooses
  where the program file lives (`docs/design.md` § Where everything
  sits on disk).
- **`publish` on a slug that is not a draft, or `unpublish` on one
  that is not published.** `EntryNotFound`. Nothing is moved.
- **The folder is on a filesystem with no hard links** — an exFAT or
  FAT drive the writer chose. `os.link` fails, so the move answers
  `StoreError` carrying the system's reason and nothing is
  moved: `publish`, `unpublish` and `move_to_bin` cannot succeed there at all, and
  say so each time rather than failing quietly. The entry itself is
  readable and writable; only the moves are lost, deleting among them.
- **`publish` onto a slug the published folder already holds, or
  `unpublish` onto one the drafts folder holds.** `SlugInUse`.
  Nothing is moved and neither file is opened. §3 decision 5's
  uniqueness rule is what this protects; §4.3 owns HOW, and the answer
  is that the move itself refuses as well as the check preceding it.
- **A file in a listed folder whose name the Store will not accept**,
  which a hand-created or hand-renamed file produces. The listing passes
  it over and emits a `StoreNotice` naming it (INV-12). Nothing is
  raised and nothing is rewritten; the repair is the writer's, and it is
  a rename. Where the name folds to a slug, `exists` still reports that
  address taken (§4.3, INV-15).
- **A move that would leave two files naming one slug**, reachable on
  Linux where a hand-renamed `.TXT` or `Seaside.txt` sits at the
  destination. The move
  goes ahead and emits a `StoreNotice` naming both (INV-13).
  `SlugInUse` is for a destination `path_for` can see; this is the one
  it cannot.
- **A filesystem that granted a wider mode than `mkstemp` asked for** —
  an exFAT, NTFS, CIFS or FUSE mount the writer chose, on a system whose
  own filesystem does enforce modes. **Not Windows, where none does and
  INV-11 says why.** `write`
  completes and emits a `StoreNotice` naming the entry by its slug
  (INV-11). Distinct
  from the no-hard-links case above, which costs him the moves;
  this costs him nothing but a privacy the mount cannot give.
- **`move_to_bin` handed a path outside the sub-folders §4.1 names.**
  `StoreError`, and nothing moves (INV-14). A path naming no file is
  `EntryNotFound`.
- **Two own-letter names Windows folds together** where `casefold`
  does not. `exists` answers `False`, and the write lands on the other
  entry's file. No such pair is known; nothing checks for one.
- **A name longer than its system allows** — 255 bytes on Linux, where
  an own letter takes two to four. The write raises `StoreError` with
  the system's reason, as an over-long Latin name does (§4.4). The editor's cut to `LONGEST_ADDRESS`
  characters keeps its own names short enough.

## 7. Tests

Two files.

`tests/test_store.py`, unlabelled — it needs no fixture beyond a
temporary directory and must run everywhere. At least one test per
invariant in §5 — at least, because INV-9 also carries the test that
bounds it. Some rules here have no invariant and are covered by tests
§10's table names instead: §4.3's case-insensitive suffix, and §4.2's
rule that the header carries only what the entry has. The reserved
device names are not among them — INV-9 carries that case.

`tests/test_store_archive.py`, needing `PRESSLESS_ARCHIVE` and skipped
without it, as `tests/test_marks_archive.py` is. **It skips a second
time wherever the sibling generator decision 4 names is unreachable**,
which includes the isolated checkout the pre-push hook builds, so a
green push proves nothing about it either. It reads the real
WordPress export, writes every entry through the Store into a
temporary folder, reads them all back, and asserts the round trip is
faithful. **It covers everything Import brings — the published
entries, and the drafts and private posts that arrive as drafts — not
the published alone**, because the round trip is complete only over
everything Import brings. It REPORTS a cross-folder collision rather
than asserting its absence: decision 5 records that the archive holds
one, and §10 says why no round trip can fail on it. **It reports an
entry whose slug resolves to a reserved device name the same way**,
rather than failing on the `StoreError` `write` raises — §4.2 requires
it reported rather than renamed, and PRESS-0007 is where it is
resolved. It resolves slugs with the sibling generator's `safe_slug`,
decision 4's rule for a name with no own letter.
`tests/test_importer_archive.py::test_slugs_match_the_live_rule`
asserts Import's `resolve_slug` gives the same slug on every item of
the export. It also prints the
archive's measurements this spec relies on rather than stating them
here: how many entries carry no title, how many carry no slug, how
many share a day, the longest slug, and whether any two resolve to
one slug. Those numbers are evidence and they move; the test is where
they live.

**For the FIRST implementation, the red run is made against a stub
`store.py`, never against an absent one.** With the module absent the
suite errors at collection and no assertion runs, which this project's
`CLAUDE.md` records as a trap. The stub declares every name in §4.1 and raises
`NotImplementedError`, so every test is collected. **A later
amendment reds its new test against the shipped module instead** —
stubbing the module out would destroy work the amendment does not
touch.

**Not every test then goes red, and that is expected.** A stub that
declares §4.1's names and imports nothing forbidden already satisfies
INV-1 and INV-8, whose tests read the module rather than run it. Their
going red against the stub means the stub is wrong, not the test. Read
the collected count, not the exit code.

**INV-1's test is weak in a way this project has already met.**
Reading an import list proves what a module imports, never that it
works — `CLAUDE.md` records `test_marks_is_pure` passing against an
empty file. It is worth having because the rule it locks is about
imports.

## 8. Alternatives considered (and rejected)

- **One folder, with a `Status: draft` header field.** Fewer moving
  parts, and `publish` becomes an edit rather than a rename. Rejected
  because it puts S7 behind a correct read of every file: one parsing
  mistake and an unfinished poem is on the live site, which is the
  failure `docs/design.md` calls the worst kind — a draft appearing
  and nobody noticing.
- **JSON or TOML for the whole entry.** Both survive any value without
  an escaping rule, which INV-9 would not then need. Rejected because
  S3 is the point of the format: opened in Notepad a JSON entry is
  quoted, escaped and one line, and the body's line breaks stop being
  line breaks in the file. ADR-0001 already settled that the body is
  verbatim text.
- **Storing the raw WordPress slug and resolving it at build time.**
  Rejected in §3 decision 4 — it leaves two places deciding an
  address.
- **Naming files `<date>-<slug>.txt`.** Sorts chronologically in a
  file manager, which is genuinely nice. Rejected because it makes the
  longest names longer, against a platform limit this design already
  has to name, and buys nothing the `Date` field does not already
  carry.
- **Truncating a slug that is too long for the platform.** Rejected
  because two truncated slugs can collide, and a collision here loses
  an entry silently. Failing loudly is recoverable and says what to do.
- **Folders per date, mirroring the address —
  `published/YYYY/MM/DD/<slug>.txt`.** Removes the collision question
  entirely, since it is exactly the site's own key. Rejected because
  it buries every entry several folders deep, which is the opposite of
  the ordinary folder S3 promises, and because it lengthens the path
  this design already has to fail on. §3 decision 5 takes the cost
  instead, where it is one stated rule.
- **The Store reading Settings for its folder.** Permitted by
  `docs/design.md` rule 6, and rejected in §3 decision 1: Settings has
  no such key, and adding one is a breaking change to a spec that
  locks its field set.

## 9. Out of scope

- The fixed pages, templates, page furniture, historical comments and
  photographs the Store also holds — PRESS-0006. **§4.5's permission
  rule and INV-12's listing filter reach that surface anyway**, being
  properties of the shared write and of what every listing promises its
  caller, rather than of what is held; §1 says so and §11 routes both.
- Turning the WordPress export into Store files — PRESS-0007.
- Copying published entries into the site folder — PRESS-0008.
- Choosing a slug for a new entry, and what the writer is shown when a
  write fails — PRESS-0011 owns the error contract, PRESS-0012 the
  editor.
- Finding Pressless's own folder from the running program —
  PRESS-0022.

## 10. What checks this

| Rule | What catches a breach |
|------|----------------------|
| INV-1 | `tests/test_store_extras.py::test_store_imports_nothing_forbidden` |
| INV-2 | `tests/test_store.py::test_reading_never_writes` |
| INV-3 | `tests/test_store.py::test_write_is_atomic` |
| INV-4 | `tests/test_store.py::test_unknown_header_fields_survive` |
| INV-5 | `tests/test_store.py::test_body_survives_a_round_trip` |
| INV-6 | `tests/test_store.py::test_written_bytes_are_utf8_lf` |
| INV-7 | `tests/test_store.py::test_a_draft_never_reaches_published` |
| INV-8 | `tests/test_store.py::test_field_names_are_the_documented_set` |
| INV-9 | `tests/test_store.py::test_a_value_that_would_break_the_format_is_refused`, plus `::test_a_colon_in_an_extra_name_is_refused`, `::test_an_extra_named_like_a_real_field_is_refused` and `::test_an_extra_name_that_is_only_spaces_is_refused` for the three extra-name refusals, each a silent data-loss route rather than a malformed file |
| INV-10 | `tests/test_store.py::test_a_move_never_overwrites`, and `::test_a_move_cut_short_between_its_link_and_unlink_is_finished` for the finished move |
| An empty header name is refused on read (§4.2) | `tests/test_store.py::test_a_header_line_with_no_name_is_refused_on_read` |
| A POSIX move syncs both folders (§4.1) | `tests/test_store.py::test_a_move_syncs_both_folders` |
| INV-11 | `tests/test_store.py::test_a_written_entry_is_owner_only`, plus `::test_a_wider_grant_is_reported`, `::test_an_ordinary_write_emits_no_notice` and `::test_no_notice_where_the_platform_is_windows` for the notice half. None of the three skips — each patches what it needs. The second is what stops an inverted or over-broad condition passing; the third exercises §4.5's platform discriminator, and `::test_a_grant_wider_only_for_the_owner_is_not_reported` pins the predicate as any group or other bit. `::test_the_notice_names_no_path` holds the naming clause |
| INV-11's owner-only outcome on Windows, and that `mkstemp` never grants `0600` there | **nothing** — neither can be observed from Linux, and PRESS-0022's Windows run is the only place they could be. The suppression BRANCH is checked by the row above; its premise is not |
| INV-12 | `tests/test_store.py::test_a_listing_returns_only_usable_names` |
| INV-13 | `tests/test_store.py::test_a_stranded_file_is_reported`, plus `::test_a_stem_case_twin_is_reported` for a `Moved.txt` twin and `::test_a_look_alike_is_not_a_stranded_twin` for a look-alike the fold leaves alone |
| INV-14 | `tests/test_store.py::test_binning_keeps_the_bytes` and `::test_binning_refuses_a_path_outside_the_store` |
| INV-15 | `tests/test_store.py::test_exists_folds_the_whole_name` |
| INV-16 | `tests/test_store.py::test_a_byte_order_mark_is_not_part_of_the_header` |
| INV-17 | `tests/test_store.py::test_a_name_keeps_its_own_alphabet` and `::test_every_name_fold_name_gives_is_one_path_for_takes` |
| That the file INV-15 reports taken is the one Windows would overwrite | **nothing** — this suite runs on Linux, where the two names are two files. Measured by hand on the Windows box for PRESS-0159; PRESS-0022's Windows run is where it could be observed |
| §4.4's rule that no message or notice names a full path | `tests/test_failure_messages.py::test_no_store_failure_names_a_path`, which triggers each raising route and each notice under a temporary folder and asserts none names it |
| The whole archive surviving a round trip (§7) | `tests/test_store_archive.py` — **but it skips wherever the export is absent OR no sibling generator is found at all (§7), so neither a green CI run nor a green push says anything about it. A generator that is present and will not serve — unloadable, renamed, or one of several candidates — FAILS rather than skipping (PRESS-0108)** |
| That the slug stored here is the last segment of the address the live site serves (§3 decision 4) | **half** — the archive test proves the Store keeps whatever it was handed; nothing proves Import hands it the resolved value. PRESS-0007 is where that is decided |
| That no two entries in ONE folder want one slug (§3 decision 5) | `tests/test_store_archive.py` — `write` is create-or-replace within its own folder, so a same-folder collision loses an entry and the round trip comes back short |
| That no two entries want one slug ACROSS the folders (§3 decision 5) | **nothing can** — both files survive in different folders, so no round trip can fail on it. The archive test reports the one the archive has; PRESS-0007 is where it is resolved |
| That Import stops rather than overwriting if two entries ever do collide (§3 decision 5) | **nothing here** — `write` is create-or-replace by design, so the Store cannot tell a correction from a collision. PRESS-0007 is where that check belongs |
| That the Builder reads only the published folder (§3 decision 2) | **nothing here** — the Store cannot check who reads it. PRESS-0008 is where a breach would show, and S7 rests on it |
| That callers keep decision 5's Store-wide uniqueness | **half** — INV-10 catches a move onto an occupied slug, which is where the Store can see one. `write` does not look across folders by design, so a caller that never asks `exists` collides silently; PRESS-0007 and PRESS-0012 are where that is kept |
| That a file's name and its `Slug` header agree (§4.4) | **nothing** — no invariant covers it, and the archive test cannot: it writes through the Store, so its names always match. Worth an invariant the first time a hand-rename is seen |
| LF endings and atomic replace behaving this way on Windows | **nothing** — this suite runs on Linux, and `os.replace` is documented atomic on both. PRESS-0022 stages the built executable to a Windows box, which is the only place it would be observed |
| The Windows path limit (§6) | **nothing** — same reason. The failure mode is named so that it is recognised rather than diagnosed |
| §4.2's reserved device names | `tests/test_store.py::test_every_windows_device_name_is_refused_and_near_misses_are_not`, which asserts the whole set rather than one member, plus six near misses; and `::test_a_reserved_name_is_refused_before_anything_is_written` for `path_for` and `exists`. INV-9's own test carries the case §5 names |
| §4.2's rule that the header carries only what the entry has | `tests/test_store.py::test_an_absent_recognised_field_is_not_written_back`, which asserts the emitted bytes rather than a re-read — a re-read cannot see the difference, since an omitted line and an empty one parse alike, so an assertion on the round-tripped `Entry` passes against either |
| §4.5's sync before the replace | `tests/test_store.py::test_write_reaches_the_disk_before_the_rename`, which records `mkstemp`, `fsync` and `os.replace` in the order the code performs them. Asserting the ORDER is the whole of it: the bytes on disk are identical whether or not the temporary was synced |
| §4.2's rule that a header name is matched with its whitespace ignored | `tests/test_store.py::test_a_header_name_is_matched_with_its_spaces_ignored` |
| §4.3's case-insensitive suffix | `tests/test_store.py::test_the_suffix_is_matched_ignoring_case_and_the_two_views_agree`, which asserts `list_slugs` and `exists` TOGETHER — the defect was the pair disagreeing, so either alone passes against a half-fix |
| That a reserved name is refused on WINDOWS rather than merely refused | **nothing** — this suite runs on Linux, so what is proved here is that the Store refuses the name, not what Windows would have done with it. PRESS-0022 is where that becomes observable |

## 11. Cross-doc impact

- `CLAUDE.md` — the state block. § Build and test already names
  `tests/test_store_archive.py` among the files skipped in CI, so
  nothing is owed there.
- `docs/standards/versioning-overrides.md` — already updated: its Store
  bullet records this spec's half of the layout as a breaking surface.
  PRESS-0006 still chooses the rest, which is PRESS-0006's to record.
- `CHANGELOG.md` — an entry when it ships.
- `docs/specs/PRESS-0001-settings.md` — §4.4 and INV-8 carry the same
  write-permission rule as §4.5 and INV-11 here, and move with them.
  Neither document may state it alone. **INV-11's wider-grant notice is
  part of that rule**, so PRESS-0001 gains its own and is amended in the
  same batch (PRESS-0097).
- **PRESS-0011 owns what a `StoreNotice` looks like to the writer.**
  §4.1 fixes the category and the moment one is emitted; nothing here
  decides how the Face renders one, and no notice's wording is a
  contract.
- PRESS-0006's writers share this module's atomic write, so §4.5's
  permission rule reaches their files too; PRESS-0006 is where their
  side is recorded. **INV-12 reaches it the same way** — `list_html` and
  `list_templates` are PRESS-0006's surface and share `_raw_names` with
  `list_slugs` — not `_list_names`, whose callers are
  `list_photographs` and `list_files` (PRESS-0197) — so
  that document gains the listing filter and the notice for them, and is
  amended in the same batch (PRESS-0103). Neither document may state
  either rule alone. ADR-0001 is
  implemented, not amended.
- PRESS-0006's files are binned by `move_to_bin` too, and that document
  names it.

## 12. Cold-eyes loop log

Rows live in `../reviews/PRESS-0005-store-loop-log.md`.

## 13. Resource cost

No new dependency; the standard library alone. The Store holds files
and no memory state, and `list_slugs` reads names rather than bodies,
so listing does not grow with what an entry contains. The archive is
the largest population this will ever hold in one folder and it is
small enough that no cap or eviction rule is needed —
`tests/test_store_archive.py` is what would show that changing.
