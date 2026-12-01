<!-- ants-spec-format: 1 -->
# PRESS-0483 — An entry links a kept file

**Status:** spec draft (2026-12-01).
**Kind:** feature.
**Source:** ROADMAP PRESS-0483 (review-2026-11-23, queued by PRESS-0453;
user, 2026-11-23: entries linking a kept file is a new feature with its own
spec and review, a contract and security boundary).
**Pairs with:** PRESS-0004, PRESS-0125, PRESS-0197.

Layman: a post can link to a file Pressless keeps, such as a PDF or a song,
and a brought-in WordPress post's links to its own files point at the copies
Pressless kept instead of the old site.

## 1. Goal

A new mark, `{file: report.pdf}the words{/}`, links an entry's words to a
file in Pressless's `files/` folder. The Builder gives it the file's address
on the page and publishes the file with the entry. The Files screen will not
remove a file an entry names. Import writes this mark for a post's link to a
non-picture file it kept, so the link reaches the kept copy.

## 2. Problem

1. **An entry cannot address `files/`.** The `link` row's `arg` is
   `marks._LINK_ADDRESS`, one absolute `http` or `https` address
   (PRESS-0004 § 4.2, INV-11). A relative address such as `../files/a.pdf`
   fails it and stays literal. Only fixed pages, furniture and the look name
   kept files (`builder._held_files`, PRESS-0197 § 4.6).
2. **Import keeps the file and drops the link.** `_bring._held` keeps a held
   non-picture file in `files/`. But its lookups answer only for pictures
   (`pressless_import._attachments` with `is_photograph`, PRESS-0125 § 4.5).
   So `_html._Converter._anchor` gets `None` for the file. A link on the old
   site's host becomes plain words and is listed as "a link to the old site".
   The writer gets the file but loses the link.
3. **A kept file nothing names is never published.** The Builder copies a
   file only when a page names it (`_Build.copy_what_is_named`,
   `_Build.file_copy`). So the file Import kept never reaches the site.
4. **The Files screen cannot see entries.** `builder.files_named` reads
   furniture, fixed pages and the look. Once entries can name a file, a file
   only an entry names could be removed and leave a dead link
   (PRESS-0197 § 3 decision 7).

## 3. Scope decisions (agreed with the user)

1. **A new feature with its own spec and review**, not a change to the
   import report's wording. User, 2026-11-23. The wording fix landed in
   de7e998.
2. **A new mark, not a wider `link` grammar.** *(decided here)* INV-11 stays
   exactly as it is. § 8 gives the reason.
3. **A paragraph holding a file mark is edited as marks, not typed on, in
   the visual view.** *(decided here)* This works the way `{rainbow}` does
   today (PRESS-0346 INV-6). § 8 gives the reason.
4. **A publish stops on a missing named file**, as it does on a missing
   photograph (PRESS-0016, user 2026-09-27: "a press still stops on it").
   *(decided here, by analogy)*

Every *(decided here)* is open to the user to overturn.

## 4. Design

### 4.1 The mark

`MARKS` gains one row after `link`:

| `name` | Written | Kind | Becomes |
|---|---|---|---|
| `file` | `{file: report.pdf}the words{/}` | wrap | `<a href="…">the words</a>`, the address coming from `file_src` |

- `opens` is `{file:` and `closes` is `{/}`. `content` is `"marks"`.
- `arg` is the **name part of the `photo` row's grammar, with no
  caption**: one plain file name, as PRESS-0004 § 4.2 lists. Whitespace on
  either side is stripped, and `|` is refused as it is there. It is spelled
  once in `marks.py` and shared by both rows, never copied.
- `example` is `{file: report.pdf}the report{/}`.
- `Mark` gains `needs_file_src: bool`, False by default and True on this
  row. § 4.6 reads it.

**A file mark's name is its `arg` stripped.** `marks.file_names(doc)`
returns the name of every file mark in a parsed body: in each paragraph, in
each quotation's paragraphs, and in every `Span`'s children. The Builder
(§ 4.3) and `files_named` (§ 4.5) both take names from it.

The name may not hold `}`, because the argument ends at the first one
(PRESS-0004 § 4.5). The Store accepts such a name (`a}b.pdf`), and § 4.4
handles it.

### 4.2 The public surface

```python
FileSrc = Callable[[str], str]     # a kept file's name -> the address for href

def to_html(doc: Document, photo_src: PhotoSrc, today: date | None = None,
            *, file_src: FileSrc | None = None) -> str
def render(body: str, photo_src: PhotoSrc, today: date | None = None,
           *, file_src: FileSrc | None = None) -> str

Renderer = Callable[[Span | Photo | Quote | Value, str, PhotoSrc, FileSrc | None], str]
```

- The `file` renderer passes the name to `file_src` and writes
  `<a href="{address}">{children}</a>`. The address is escaped by
  PRESS-0004 § 4.6's rule for an address, as `_link` escapes its address.
- **With `file_src` None, a file mark raises `ValueError` naming the
  file.** It never renders the words alone, and never guesses an address.
  The Builder's entry page and Import's self-check pass one (§ 4.3). Every
  other caller of `to_html` or `render` renders text that holds no file
  mark, so its call stays unchanged. A direct `row.render` call passes
  `None` as the fourth argument.
- Marks still builds no path (PRESS-0004 INV-7).

### 4.3 The Builder

- **`_Build.entry_page`** passes `file_src`: `up + web_file(name)` (from
  `builder.web_file`). It does this both when publishing and in a preview.
  A preview page sits under `/preview/`, and `/preview/files/` serves the
  kept files (`files_screen.register`), so the same relative address works
  in both.
- **When publishing**, `entry_page` calls `file_copy` once for each name
  `marks.file_names` gives, beside its existing `web_copy` call for each
  `Photo`.
- **A missing file** stops the build with `BuildStopped`: "the file
  `<name>` is not in the files folder". `_Build.original` says the same
  for a photograph. `file_copy` checks this before its `stat`, so the
  operating system's own reason is not what the user sees. A preview does
  not stop: the link answers 404, as a missing photograph shows as a
  broken image.
- The other bodies Marks turns into HTML hold no file mark, so they need
  no change. `_as_text_html` and `_comment_html` build `Text`-only
  documents. Listings and excerpts read `_entry_text`, which keeps a span's
  words. The Builder writes no feed.
- The import self-check (`pressless_import._differences`) renders with
  `file_src=lambda name: name`. It compares visible lines only.

### 4.4 Import

- `_attachments` returns a third lookup, `file_by_address`. It answers
  with a held attachment's Store name where the attachment is **not** a
  photograph by `is_photograph`, and `None` otherwise. Where
  `is_photograph` is None (the maintainer's run), it always answers None.
  It reads the upload path as `by_address` does. **It answers only for an
  address whose host is empty or the old site's**, as `_bring._addresses`
  checks for a page.
- `_bring.bring_in` keeps only the files `_held` kept in `files/`. It
  passes them to `convert` as `file_by_address`, a new keyword-only
  argument that defaults to None, so the maintainer's run is unchanged.
- `_Converter._anchor`, for a link with no picture inside, checks
  `file_by_address` first. On a name, it carries `_Style.file = name` to
  the words. `_wrapped` writes `{file: name}…{/}` outermost, where it
  writes a link. A run carries `link` or `file`, never both: an anchor
  sets one.
- **Before writing it, Import checks the mark reads back.**
  `marks.parse` of `{file: name}x{/}` must give one `Span` whose mark is
  `file` and whose stripped `arg` is `name`. A name that fails this keeps
  its words plain. It is listed as "a link to one of the site's own files,
  kept as plain words: `<href>`".
- A link to a held **picture** without an `img` inside stays plain words
  and listed, as today. The file mark addresses `files/`, and a picture
  lives in `photographs/`.

### 4.5 The Files screen

- `builder.files_named` also reads each entry, published
  (`store.list_slugs(draft=False)`) and draft (`draft=True`). A draft
  still being edited keeps its files, as a waiting page does. A body
  without the text `{file:` is skipped unparsed. The others are parsed, and
  each name `marks.file_names` gives that is a held file adds
  `FileUser(store.PUBLISHED_FOLDER, slug)` or
  `FileUser(store.DRAFTS_FOLDER, slug)`.
- `files_screen._page_words` says an entry user as the words
  `files_screen.entry` with its slug, whether it is published or a draft.
  The refusal (`FileInUse`) and the list's "named by" column take that
  without other change.

### 4.6 The visual view

The `file` row is never typed on (scope decision 3). Each place that picks
the wrap rows whose content is marks also leaves out a row whose
`needs_file_src` is True. Today those are:

- `editor._TYPED`, so `editor._typed` treats a file `Span` as not typed
  and `outline` marks its block `typed=False`.
- `marks._TYPED_MARKS`, so `from_inline` never makes a file mark.
- `editor._colours`, whose probe renders each such row with no
  `file_src`, which a file row would refuse (INV-3).

## 5. Invariants

- **INV-1** — A file mark's name reaches `file_src` only after matching
  § 4.1's grammar in full.
  *Test:* `tests/test_marks.py::test_a_file_name_cannot_escape_its_folder`.
  `{file: ../x.pdf}y{/}`, `{file: a/b.pdf}y{/}`, `{file: a\b.pdf}y{/}`,
  `{file: con.pdf}y{/}` and `{file: https://e.org/a.pdf}y{/}` stay
  literal, with a `file_src` that raises if called. `{file: report.pdf}y{/}`
  calls it with `report.pdf`. Only the `arg` rule refuses these
  fixtures: the scanner forms the mark for each, so with the grammar
  deleted every one reaches `file_src`.
  *Breaks when:* the `link` grammar is reused, or the argument is searched
  rather than matched in full. That is how `../` reaches the Store's
  folder.

- **INV-2** — A file mark's `href` is what `file_src` returned, escaped by
  PRESS-0004 § 4.6's address rule, and nothing else.
  *Test:* `tests/test_marks.py::test_a_file_address_is_escaped`. A
  `file_src` returning `a"b&c` gives `href="a&quot;b&amp;c"`.
  *Breaks when:* the address is inserted unescaped, or the name is written
  in place of the address.

- **INV-3** — Rendering a file mark with no `file_src` raises
  `ValueError` naming the file.
  *Test:* `tests/test_marks.py::test_a_file_mark_needs_a_file_src`.
  *Breaks when:* the renderer falls back to the words alone, or to a
  guessed `files/` address.

- **INV-4** — A published entry naming a kept file links it relative to
  its own page, and the build copies the file once.
  *Test:* `tests/test_builder.py::test_an_entry_links_a_kept_file`. An
  entry five folders deep names `My Song.mp3`. The page holds
  `href="../../../../../files/My%20Song.mp3"`, and the site folder holds
  `files/My Song.mp3` byte for byte. Two entries naming it write it once.
  A file named only inside a `>` quotation is copied too.
  *Breaks when:* `entry_page` misses a file mark inside a span or a
  quotation, so the link answers 404. It also breaks when the address is unquoted or not
  relative.

- **INV-5** — A publish whose published entry names a file the folder
  lacks stops with `BuildStopped` naming the file, and the site folder is
  unchanged.
  *Test:* `tests/test_builder.py::test_a_missing_kept_file_stops_a_publish`.
  *Breaks when:* the build writes the page with a dead link, or stops
  with the operating system's reason in place of the sentence.

- **INV-6** — `files_named` counts an entry naming a file, published or
  draft, and removing that file is refused with a sentence naming the
  entry.
  *Test:*
  `tests/test_files_screen.py::test_an_entry_naming_a_file_keeps_it`.
  This is run once for a published entry and once for a draft. A file
  named by no page and no entry still goes to the bin (PRESS-0197 INV-9).
  *Breaks when:* entries are not read, only published ones are read, or
  `_page_words` meets an entry user it has no words for.

- **INV-7** — Import turns a post's link to a held non-picture file it
  kept into a file mark naming its Store name, and no longer lists the
  link. A link to the same upload path on another host is not turned into
  a file mark.
  *Test:*
  `tests/test_importer.py::test_a_link_to_a_kept_file_becomes_a_file_mark`.
  A post links `https://<old host>/wp-content/uploads/2019/05/notes.pdf`
  and `/wp-content/uploads/2019/05/notes.pdf`. Both become
  `{file: notes.pdf}…{/}`. `https://elsewhere.example/wp-content/uploads/2019/05/notes.pdf`
  does not.
  *Breaks when:* the lookup ignores the host, or answers for pictures, so
  that a file mark names a `photographs/` name.

- **INV-8** — Import writes a file mark only where it reads back as that
  name. Otherwise the words stay plain and are listed.
  *Test:*
  `tests/test_importer.py::test_a_file_name_marks_cannot_hold_stays_words`.
  The test holds a kept file `a}b.pdf`, which the Store accepts.
  *Breaks when:* the mark is written by string formatting alone. Then
  `{file: a}b.pdf}…{/}` forms a file mark naming `a`, a file Pressless
  does not hold, and the next publish stops on it.

- **INV-9** — A block holding a file mark is never typed on, and
  `from_inline` never makes one.
  *Test:* `tests/test_editor.py::test_a_file_mark_is_not_typed_on`. The
  outline of `see {file: a.pdf}this{/}` marks the block `typed=False`.
  `marks.from_inline('<a href="a.pdf">x</a>')` is None. It is None
  today, because `a.pdf` fails the `link` grammar. A file row left in
  `_TYPED_MARKS` would read it as a file mark naming `a.pdf`.
  *Breaks when:* the row joins `_TYPED` or `_TYPED_MARKS` because it is a
  wrap row whose content is marks. A typed save would then read the
  preview's address back and refuse the paragraph.

**Trust boundary.** An entry body is writer-supplied, and for Import it is
the old site's text. The file name leaves Marks through `file_src` before
any escaping. INV-1 defends it, and so does `store.file_path_for`'s own
refusal when `file_copy` reads it. The address reaches `href` only escaped
(INV-2). `builder.web_file` percent-encodes every character of the name
outside the unreserved set, so no scheme can form. PRESS-0004 INV-11 is
unchanged.

## 6. Failure modes

| When | What happens |
|---|---|
| A name outside § 4.1's grammar — `{file: ../x}y{/}` | Literal text (INV-1). The writer sees his own characters in the preview. |
| The named file is not in `files/` | A preview links to a 404. A publish stops with a sentence naming the file (INV-5). The editor flags it as he writes (PRESS-0502). |
| `file_src` raises | Marks does not catch it, as with `photo_src` (PRESS-0004 § 6). |
| A body rendered with no `file_src` holds a file mark | `ValueError` (INV-3). It is a programming error. No user route reaches it once § 4.3's callers pass one. |
| A Store name holding `}` | Import keeps the words plain and lists them (INV-8). The writer cannot write such a mark either. He can rename the file. |
| A file removed outside Pressless while an entry names it | The next publish stops (INV-5). |
| An existing body already holds the literal text `{file: x}y{/}` | It now renders as a link (§ 14). |

## 7. Tests

INV-1, INV-2 and INV-3 are in `tests/test_marks.py`, and INV-4 and INV-5
in `tests/test_builder.py`. INV-6 is in `tests/test_files_screen.py`,
INV-7 and INV-8 in `tests/test_importer.py`, and INV-9 in
`tests/test_editor.py`. All are pure or use a temporary folder, and all
run in CI. `tests/test_marks.py::test_every_table_row_parses` (PRESS-0004
INV-6) covers the new row's `example` with no change.
`tests/test_words.py::test_every_key_is_in_the_table` requires
`files_screen.entry` in the English table. `mark.file` and
`mark.file.example` come from the row itself (`english_words`).

Each test is to be seen failing before the code exists (`testing.md`
§ 1). `write-test` performs that run.

## 8. Alternatives considered (and rejected)

| Rejected | Why |
|---|---|
| **Widening `link`'s grammar to admit `files/…`** | It changes INV-11's security boundary for every link, and a relative address in an entry depends on the entry's depth. The writer would write `../../../../files/a.pdf`, which breaks when the entry's date or folder changes. A name is depth-free. |
| **`{link: files:report.pdf}`, a pseudo-scheme** | It is a second grammar hidden inside `link`'s `arg`, so INV-11's regex would have to admit it. One row, one rule. |
| **Making `PhotoSrc` take a folder as well as a name** | It changes every `photo_src` in the code and the tests to carry a case only one row uses. A keyword-only `file_src` leaves the existing callers alone. |
| **Typing on file links in the visual view** | The rendered `href` is the page's address, not the name. Reading it back needs a second attribute carrying the name on every published link, and a panel control to pick a file. That is new UI for a rarely edited mark. A marks box is what `{rainbow}` already gets. |
| **Rendering the words alone when `file_src` is None** | It would silently drop a link on any route that forgot to pass one. Raising finds the route in a test. |
| **Pointing Import's link at the old site** | That is today's defect: the old site may go away, and the kept copy is never published. |
| **Letting the file mark name a photograph too** | A photograph's original is never published, only its web copy (PRESS-0016), and the two folders' names may clash. A link to a held picture stays plain words (§ 9). |

## 9. Out of scope

- A link from an entry to a held picture's web copy — deferred; not yet
  queued.
- Typing on a paragraph holding a file link in the visual view, and a
  panel control to add one — deferred; not yet queued.
- The editor flagging a named file it lacks as he writes — PRESS-0502
  builds it.
- The maintainer's archive run (PRESS-0007). Its lookups answer for every
  held attachment, and nothing here changes it.

## 10. What checks this

| Rule | What catches a breach |
|------|----------------------|
| INV-1 | `tests/test_marks.py::test_a_file_name_cannot_escape_its_folder` |
| INV-2 | `tests/test_marks.py::test_a_file_address_is_escaped` |
| INV-3 | `tests/test_marks.py::test_a_file_mark_needs_a_file_src` |
| INV-4 | `tests/test_builder.py::test_an_entry_links_a_kept_file` |
| INV-5 | `tests/test_builder.py::test_a_missing_kept_file_stops_a_publish` |
| INV-6 | `tests/test_files_screen.py::test_an_entry_naming_a_file_keeps_it` |
| INV-7 | `tests/test_importer.py::test_a_link_to_a_kept_file_becomes_a_file_mark` |
| INV-8 | `tests/test_importer.py::test_a_file_name_marks_cannot_hold_stays_words` |
| INV-9 | `tests/test_editor.py::test_a_file_mark_is_not_typed_on` |
| § 4.3: a preview's file link reaches `/preview/files/` | **Partial:** PRESS-0197 INV-5 checks that the route serves a file. Nothing follows an entry preview's link to it. |
| § 4.1: one name rule shared by `photo` and `file` | **nothing** — INV-1 and PRESS-0004 INV-9 each test their row's behaviour. Neither notices a second copy of the pattern that still agrees today. Review catches it. |

## 11. Cross-doc impact

Amendments this contract needs. The implementer makes them in the same
change, through `write-spec`'s `references/amending.md`, and labels each
loop-log row as an amendment from PRESS-0483:

- **PRESS-0004** — § 4.1's surface gains `FileSrc` and the keyword
  `file_src` and `file_names`. `Renderer` gains its fourth parameter.
  § 4.2's table gains the `file` row, `Mark` gains `needs_file_src`, and
  § 5's trust-boundary paragraph names this spec.
  INV-11 is unchanged.
- **PRESS-0125** — § 4.5's sentence "The lookups return `None` too for a
  held file `builder.photograph_format` refuses" gains a clause: the file
  lookup answers for it, and an entry's link to it becomes a file mark
  (PRESS-0483 § 4.4).
- **PRESS-0197** — § 4.6's `files_named` reads entries too, and § 3
  decision 7's "a page names" covers an entry (PRESS-0483 § 4.5).
- **PRESS-0346** — § 4.5's `from_inline` and INV-6 name the `file` row
  among those never typed on.

Elsewhere:

- `src/pressless/language_files/*.json` — the three new keys,
  translated. Until then each language shows the English
  (`tests/test_languages.py::test_stale_or_missing_shows_english`).
  Another job is editing these files now, so the implementer waits for it
  to commit first.
- `CHANGELOG.md` — an Added entry when it ships.

## 12. Cold-eyes loop log

Rows live in `../reviews/PRESS-0483-entries-link-kept-files-loop-log.md`.

## 13. Resource cost

`files_named` now reads every entry each time the Files screen opens or
a removal is asked for. A body without the text `{file:` is skipped
without parsing, so the added cost for a site with no file marks is one
read and one substring test per entry. No new state and no new
dependency.

## 14. Migration / compatibility

No on-disk format changes shape. A body already holding the literal text
`{file: <name>}…{/}` with a valid name used to show those characters. It
now renders as a link. PRESS-0004 INV-5's archive run would show any such
entry in the archive as a divergence. A site imported before this ships
keeps its plain-words links. Import does not revisit them.

## 15. Open questions

1. **Should the editor flag a named file Pressless lacks, as it flags a
   missing photograph?** (`photographs.missing`, the
   `#photograph-missing` line.) Recommendation: yes, as a follow-up item.
   PRESS-0016's decision was "flagged as he writes; a press still stops on
   it". This spec gives files only the stop. **Answered 2026-12-01: yes;
   PRESS-0502 builds it.**
