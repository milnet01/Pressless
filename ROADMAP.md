<!-- ants-roadmap-format: 1 -->
<!-- Generated from the Ants Terminal roadmap store. Edit it with roadmap_log; hand edits are discarded by the next write. -->
<!-- ants-roadmap-id-high-water: PRESS=508 -->
# Pressless — Roadmap

> What is planned, in progress and shipped. [CHANGELOG.md](CHANGELOG.md)
> is the user-facing record of what shipped; released items stay here and
> flip to ✅.
>
> **Format:** `~/.claude/standards/roadmap-format.md`. Theme emojis
> (§ 3.4), priority bands (§ 3.12) and the full bullet field set (§ 3.5)
> are defined there and deliberately not restated here.

**Legend**

- ✅ Done · 🚧 In progress · 📋 Planned · 💭 Considered
- 🚫 Dropped (closed, not done)

## 0.1.0 — twelve years survived

He installs the packaged file, points it at the WordPress export, and looks at
his whole archive rendered on his own machine. There is no Publisher yet, so
nothing can reach the live site: the one irreversible step, Import, is exercised
while the stakes are zero. Holds S2, S3, S4.

- ✅ [PRESS-0001] **Settings holds what is true of this machine, and nothing else.**
  Where the site folder is, which repository to publish to, the Daily
  Prompt tag filter, the untouchable-path list, and a pointer to where
  both credentials are kept. It depends on nothing, and every other part
  reads it.
  The untouchable list is DERIVED from the live repository root at setup
  -- every entry the Builder does not produce -- never typed from the
  design document. A list is only that rule's output on the day it was read; the rule is the contract.
  Serves no sign of success on its own; nothing else can run without it.
  Blocked-by: nothing.
  Layman: The settings file: where the site sits on this machine, and which site to publish to.
  Progress (2026-08-25): Settings gains the rule for where Pressless's
  own folder lives -- beside the program file, not under the home
  directory. Decided with the user so that drafts, photograph
  originals and the log do not land on a system drive short of space.
  The path is derived, not typed: Settings records nothing a move of
  the program file would invalidate. PRESS-0022 owns finding the
  program file's real location, which on an AppImage is not the
  running process's own path.
  Picked 2026-08-25. Root of the graph: PRESS-0002, 0003, 0005, 0008, 0009, 0011 and 0019 all name it in Blocked-by, and it names nothing. Spec required -- spec-format.md § 1, first trigger: every other part binds to these keys, and the untouchable-path list is a safety boundary rather than a preference.
  Spec accepted 2026-08-25: docs/specs/PRESS-0001-settings.md, two cold-eyes loops, nothing deferred. Four decisions worth knowing without opening it. Settings is HANDED its folder and never derives one, which is what keeps its design row's "depends on nothing" true and leaves the AppImage location question inside PRESS-0022. The file is JSON and the writer never opens it -- asked and answered by the user that day, which is what removed the argument for TOML and its bundled dependency. An absent untouchable list is an error where an empty one is valid, so a half-finished setup cannot delete the CNAME and detach the domain. And daily_prompt_filter is an fnmatch glob rather than a regex: measured, the two readings are INVERTED on both live tag shapes, so a regex reading would publish what was asked to be filtered and filter the writer's own entries. The gate also proved section 6 false by running it -- os.replace onto a read-only file in a writable directory succeeds on Linux -- so the failure mode is the folder's permissions, not the file's.
  Progress (2026-08-25): tests/test_settings.py written and red — one
  test per invariant, INV-1 to INV-7, against a stub declaring §4.1's
  surface. Seven collected, five failing on behaviour; INV-1 and INV-6
  pass against a correct stub by design. Checked against a disposable
  reference implementation (not committed): green, and eleven mutations
  probed, ten killed. The survivor was INV-7's own named breach, a
  fallback searching the parent folder, and the test was strengthened
  until it died. The implementation is next.
  Resolved (2026-08-25): src/pressless/settings.py implements §4's
  surface; the seven invariant tests pass and the suite is green. Every
  case in §4.3's outcome table, §4.2's two declinable fields, §4.4's
  saving rules and §6's failure modes was executed rather than reasoned
  about, including §6's measured read-only-file behaviour. Eleven
  mutations probed: the eight that break an invariant all died. The
  three that survived are the three §10 already names as guarded by
  nothing — the version row and the two shape rows — so that gap is now
  measured rather than predicted, and it is unchanged rather than new.
  Every read and write names UTF-8, because Python's default is the
  locale's and the app must run on Windows too.
  Progress (2026-08-26): the Analytics field is renamed to analytics_property_id and the spec took a second cold-eyes run, two loops, thirteen verified and thirteen fixed, a calm cap. Three things changed behaviour or contract rather than prose. load() now rejects a relative site_folder -- it was accepted silently, and the Builder would have resolved it against whatever directory the process started in; test_relative_site_folder_is_rejected locks it. INV-7 was an over-broad cleanup claim over the folder that also holds ADR-0003's fallback credentials file and Insights' cache, so a literal implementer would have deleted the publishing key; it is now an addition rule. And INV-5 claimed save() never leaves a file load() rejects, which is false by execution -- save() validates nothing, and §4.4 now says so.
  Amended (2026-09-13): site_name and site_address join the field set,
  for PRESS-0008, whose page titles and sitemap need them and whose code
  may not hold them. Gated one loop by the amendment budget, two found and
  both fixed, not converged. Built test-first: the field-set test and the
  new shape tests went red, then green; the gate passed. PRESS-0021 owns
  asking for the two values at setup.
  Kind: implement.
  Source: design-2026-08-24 § The parts.
  Lanes: Settings.

- ✅ [PRESS-0003] **One rolling plain-English log, and no credential anywhere in it.**
  Beside the settings file in Pressless's own folder, never in the site
  folder. A test proves neither credential reaches it, not even shortened.
  The Face's Show details toggle names its location, for whoever helps him
  rather than for him.
  Serves no sign of success on its own; the error contract leans on it.
  Blocked-by: PRESS-0001.
  Progress (2026-08-25): the design gate found this bullet AND docs/design.md
  section What Import brings across both silent on the export's photographs,
  while rule 9 makes Import unrepeatable -- so on the bullets as written the
  originals stay on WordPress for good and every imported entry goes on
  pointing at the old site. design.md now carries a fifth bullet: Import
  carries the originals into Pressless's own folder and rewrites each entry's
  image references to the picture mark. PRESS-0016 does not cover this -- it
  owns the picture mark through to the web-sized copy, not the one-time
  migration. Scope here widens accordingly.
  Two decisions from the user (2026-09-08), both needed before this is built.

  ROLLING is by SIZE, keeping exactly one old copy. Past a set size the log is renamed to a .1 file and a fresh one started. Bounded on disk forever, needs no clock, and the two files together always cover the recent past. Not by day: a single busy day is unbounded and it drags in date handling this does not otherwise need.

  WHERE IT IS is shown as a LABEL, never as a full path. design.md's Errors section has the Face's Show details name the log file's location, and PRESS-0087's rule (decided 2026-09-07, with PRESS-0068 item 4) forbids a full path in anything printed or recorded -- because a full path can name the writer. The two collide, and the settlement is: Show details says something like "the Pressless folder, beside the program", with a button that copies the real path or opens the folder. The helper reaches it in one click, nothing identifying is on screen or in the log, and a screenshot he sends a stranger leaks nothing.

  Owed with the build: design.md's Errors section says Show details holds "the technical text and the log file's location", which is now the label rather than the path. That is a direction change for PRESS-0011's builder, so design.md needs its own gate for it.
  Resolved (2026-09-08). src/pressless/log.py and tests/test_log.py,
  thirteen tests over seven invariants; the gate is green at 242.

  Both user decisions are built: it rolls by size keeping exactly one old
  copy (RotatingFileHandler with backupCount=1, which is the standard
  library's own version of the decided policy), and docs/design.md § Errors
  now has Show details name the location as a LABEL with copy and open
  buttons rather than a path.

  Three gates ran. docs/design.md took three cold loops and closed at a
  violent cap -- it found that NO part of Pressless was permitted to write
  the log at all, rule 3 denying Marks a disk and rules 5 and 8 spending the
  Publisher's and Insights' one disk write elsewhere. The Face owns it now,
  derived rather than chosen. The spec took two and closed calm.

  The mutation probe against the shipped module found three clauses no test
  could see, two of them pinned in the spec with reasoning and held by
  nothing: note's guard sits behind logging's own try/except, and the
  encoding and errors handler had no test at all. INV-7 covers the last two.

  What this item did NOT do, deliberately: clean up the shipped failure
  messages that carry a path or an account. That is PRESS-0068 item 4 and
  PRESS-0087, both still open, and folding them in here would have left
  both ids pointing at nothing.
  **Layman:** A plain diary of what the app did, kept in Pressless's own folder, with nothing secret in it.
  Kind: implement.
  Source: design-2026-08-24 § Logging.
  Lanes: Settings, Face.

- ✅ [PRESS-0004] **Marks: one table, one parser, one renderer, used by everything that renders.**
  The marks of ADR-0001: bold, italic, the site's own two colours, any
  colour he picks down to a single letter, run-wide effects such as
  rainbow, and the picture mark. Text in, structure out, structure to
  HTML. It touches no disk and no network, which is what makes it cheap to
  test exhaustively -- and it is the part every poem passes through.
  Every single newline in the body is a line break, so a poem keeps the
  lines it was typed with. Claims S2.
  Anything it does not recognise is preserved byte-for-byte and never
  silently dropped. That is a promise about twelve years of writing, not a
  parser detail.
  One table of every mark it understands, which is the single source the
  cheat sheet is generated from.
  Blocked-by: nothing.
  Progress (2026-08-25): `docs/specs/PRESS-0004-marks.md` is written and
  accepted. Two cold-gate loops, three lanes each, eighteen verified
  findings, all fixed; the cap for a spec is two and it bound.
  What the spec settles that the design left open: the two named site
  colours are `{accent}` and `{muted}` and they render as CSS variables
  so a repaint reaches old entries; an incomplete mark is literal text,
  which is what keeps the archive's self-censored words out of italics;
  `<` and `>` are always escaped while a valid character reference is
  left alone, so the entities in the existing entries survive; a picture
  mark owns its line and renders outside the paragraph; and the mark
  table carries its own renderer, so nothing renders from a second
  hidden table.
  The contract other parts bind to is `parse` / `to_html` / `render` plus
  a `photo_src` callable the caller supplies -- that callable is how the
  no-disk rule is kept while the picture mark still works. PRESS-0008 and
  PRESS-0012 pass different ones.
  Next: `write-test` for the failing tests, then the code. The archive
  conformance run is the proof of S2 and is skipped unless
  `PRESSLESS_ARCHIVE` names an export, because that file is personal data
  and cannot live in a public repository.
  Progress (2026-08-25): tests first. write-test is authoring the invariant tests for INV-1..INV-8; no implementation exists yet.
  Progress (2026-08-25): tests written and proven to fail. With the module
  absent the suite errors at collection, which proves nothing about the
  assertions, so the red run was repeated against throwaway stubs: all nine
  tests were collected and each reached its own assertion. INV-7 was the one
  that passed against stubs, so it was mutated (an added disk import) to prove
  it can fail, then restored. INV-5 was run against the real export and
  reached the comparison. Stubs deleted; no implementation exists.

  Owed when the module lands: a mutation probe. Q3 -- would a test still fail
  if the defect returned another way -- is answered only for INV-7, because a
  probe needs a green baseline and there is none yet. Run it against
  src/pressless/marks.py once the suite is green, one mutation per route each
  invariant could be broken by.
  Progress (2026-08-25): `src/pressless/marks.py` is written and the suite is
  green — 8 pure tests, plus the archive run, which passes over 556 raw-text
  entries with zero mismatches against today's generator and both of INV-5's
  divergence sets empty. That run is the proof of S2.

  The mutation probe this bullet owed has been run: 16 mutations against the
  real module, one per route each invariant could be broken by. Twelve were
  killed. Four survived and they split two ways.

  Two are a real gap and are owed to `write-test`: INV-2's fixtures measure
  NEITHER adjacency clause. Drop the opener clause or the closer clause and
  `b**bs`, `f*cking` and the asterisk divider all still render literally,
  because each fixture is carried by the other clause or by having no partner
  at all. Two inputs do separate them, both verified by rendering against
  hand-mutated copies — `**x*` for the opener (`*<em>x</em>` as written,
  `<em>*x</em>` without) and `*x **` for the closer (literal as written,
  `<em>x *</em>` without). Until those land, INV-2 has a passing test that
  does not measure it.

  Two survivors are correct rather than gaps. The archive cannot measure the
  bare-`&` rule because it contains no bare `&` — INV-5 asserts that emptiness
  itself, and INV-4's own test kills that mutation. And the body-level strip
  is provably redundant with the per-paragraph strip: every chunk reaches
  `_paragraph`, which strips it, so no body whitespace can survive by another
  route. It is kept because §4.4 step 2 pins it and it mirrors the generator.

  The spec was amended three times by the implementation, no re-gate (it is at
  its cold-eyes cap and this is the tail rule 14 routes to the build): §4.5's
  adjacency clauses are a `wrap`'s alone, or they reject §4.2's own
  `{photo: seaside.jpg}`; an argument runs from the end of `opens` to the next
  `}`, which nothing had said; and the gloss "so ***...*** opens nothing" was
  false of its own rule, since scanning resumes one character on.
  Resolved (2026-08-25): the INV-2 gap the probe found is closed, and the
  item is done. `write-test` Route 4 — no reachable broken state, since the
  module was never wrong here — so the fixtures are proven by mutation
  rather than by a historical red run, and that is the honest label: they
  have never been observed to fail against a defect that actually shipped.

  The gap was worse than first reported. Each adjacency clause has two
  independent halves, a space half and an asterisk half, so there were four
  uncovered routes and the first pass covered two. The probe itself found
  the third by surviving; checking the closer for the same split found the
  fourth. INV-2 now carries one fixture per route — `* a*` and `*a *` for
  the space halves, `*x **` and `**x*` for the asterisk ones. Five mutations
  killed, and a control mutation survives, so the test discriminates rather
  than reddening at anything.

  `**x*` is the one that is not a literal fixture: that clause decides where
  the boundary falls rather than whether a mark forms, so it asserts the
  exact output `<p>*<em>x</em></p>`. An assertion that merely looked for the
  absence of a tag could not see it — which is how the original fixtures
  missed it.

  `write-test` Step 2 dispatches a `test-writer` agent to author the test.
  It did not run: this session carries an explicit no-agents instruction,
  which global rule 15 says governs, and rule 14's carve-out reaches only
  the review gates. The fixtures were authored inline and the red run —
  which that skill says may never be delegated — was performed here.
  Progress (2026-09-11): the link and quote marks of §3 decision 4 are
  built in src/pressless/marks.py, held by INV-11 and INV-12. One
  mutation per Breaks-when route, all killed; the blank-line route
  first survived, because the test's only blank line followed a plain
  line, and the test gained a fixture with a blank line directly
  between two quotations.
  **Layman:** The small styling language -- bold, italic, colours -- written once so the editor and the live page can never disagree.
  Kind: implement.
  Source: design-2026-08-24 § The parts, ADR-0001.
  Lanes: Marks.

- ✅ [PRESS-0005] **The Store: one file per entry, with drafts kept apart from published.**
  UTF-8 with LF line endings written explicitly, because Windows would
  otherwise rewrite them and every publish would look as though it touched
  the whole site. A short header, a blank line, then the body verbatim.
  The header carries title, slug, date, categories and tags -- read off
  build_blog.py's Post, and losing any of them costs the live site its categories, its tags and its by-year archive.
  Never rewritten in place: write a temporary file, then rename it over
  the old one, which is atomic on both Windows and Linux, so a crash
  mid-save cannot leave half an entry.
  Drafts live in Pressless's own folder, OUTSIDE the site folder, because
  everything in his repository is publicly fetchable -- measured, HTTP 200
  on a file nothing links to. The cost is real and he is told it:
  unfinished work is not backed up.
  Claims S3 and S7.
  Blocked-by: PRESS-0001.
  Progress (2026-08-27): contract accepted at
  docs/specs/PRESS-0005-store.md. Two cold-eyes loops to the spec cap,
  three lanes each, 22 verified findings all fixed. Status stays planned
  -- no code yet.
  Resolved (2026-08-28): src/pressless/store.py, with
  tests/test_store.py and tests/test_store_archive.py. All ten invariants
  green. The whole archive round-trips with no field changed.
  mutation_probe killed nine of ten routes; the survivor is the
  file-name-against-Slug-header gap the spec's own coverage table already
  records as covered by nothing.
  **Layman:** Every entry is an ordinary text file in an ordinary folder, openable in Notepad, and unfinished ones are kept off the web.
  Kind: implement.
  Source: design-2026-08-24 § Persistence, § Where everything sits on disk.
  Lanes: Store.

- ✅ [PRESS-0006] **The Store also holds the fixed pages, the page furniture, the templates and the historical comments.**
  Home, About, Music and Privacy, stored as HTML and never generated from
  marks, so the plain box and the code view cannot fight. Privacy is named
  because leaving it out is a legal exposure rather than a missing page --
  the site discloses its visitor counting there.
  Exactly one copy of the header, footer and navigation, inside content/
  so that undo brings them back. One edit there reaches every page on the
  site, the whole journal included.
  The historical comments in a file BESIDE the entry rather than inside
  it, read-only, so an entry file stays his prose.
  Templates are entries that are never published, in the same marks as
  everything else.
  Blocked-by: PRESS-0005.
  Progress (2026-08-31): spec accepted at
  docs/specs/PRESS-0006-pages-furniture-comments.md. Two cold-eyes loops,
  21 verified findings, all fixed; the run reached the spec cap of 2 and
  the tail is empty. Two decisions worth knowing before building. The
  comments file is JSON in a folder of its own rather than text beside the
  entry, because a comment body may hold any line and a delimiter would
  need inventing; replies are preserved, and the export spells a top-level
  parent `0` where the Store wants it empty. And this spec settles only
  WHERE a photograph's original sits -- loop 2 withdrew the naming rule to
  PRESS-0016 after measuring that most of the archive's attachment names
  cannot satisfy a slug. Status is not flipped: a spec being accepted is
  not work having started.
  Resolved (2026-09-02). Twelve calls added to src/pressless/store.py, not
  a second module -- they share the name rule, the atomic write, the error
  types and the folder handle with the entry code. Three pieces of that
  code are now shared rather than copied: the slug rule, the entry
  serialisation and the atomic write, so a template is written by the same
  code that writes an entry. write() lost 39 lines with its behaviour
  unchanged.

  Eleven invariants in tests/test_store_extras.py, proven red against a
  stub before the code existed. The conformance run writes all 78 of the
  archive's real comments through the Store and reads them back: 0 fields
  changed, all 18 replies resolve, and no email address or IP address the
  export carries reaches a file the Store writes.

  Probed after the code landed: 14 mutants, one per route the invariants'
  own Breaks-when clauses name, 13 killed. Two gaps the probe found are
  closed here rather than filed. INV-10 could not fail on Linux at all --
  os.linesep is LF, so a write leaving the newline to the platform produces
  the same bytes as one naming it, and newline=None survived the byte
  assertions; the test now also asserts what the Store named at the open,
  and test_store.py's open-watcher moved to tests/_open_watch.py so both
  files share one. INV-11 had no backslash case, so dropping that guard
  survived; a backslash is one name on Linux and two on Windows.

  The surviving mutant is os.path.basename's guard in photograph_path_for
  -- redundant on Linux given the two separator checks, load-bearing on
  Windows for a drive-relative name, and unreachable by any test here.

  The name rule was run over the archive's own 193 attachment names and
  refused none, which is the evidence for decision 10 that a slug rule
  could not have been met by the files it was written for.
  **Layman:** His About page, the bits that appear on every page, his starting templates and the old readers' comments all live beside his entries.
  Kind: implement.
  Source: design-2026-08-24 § Where the fixed pages live.
  Lanes: Store.

- ✅ [PRESS-0007] **Import carries twelve years across, once, and declines nothing it could not get back.**
  The WordPress export becomes Store files: every published post with its title, slug, date, categories and tags; the drafts and the private posts as drafts, because they are his writing and he never deleted them; the trashed ones skipped, because he did. The published comments with commenter names only -- email addresses and IP addresses must never
  enter the Store at all.
  The Daily Prompt entries come across WITH their tag. Filtering here
  would delete that writing permanently; the filter stays in
  Settings and the Builder goes on excluding them, so his decision
  stays reversible by changing one setting.
  Nothing may depend on Import and it runs once, so anything it declines
  to carry is outside Pressless for good. It is a prerequisite for S1:
  without it the first publish rebuilds a site that has forgotten the old
  entries.
  Blocked-by: PRESS-0005, PRESS-0006.
  Progress (2026-08-28): PRESS-0005's archive run found one slug wanted
  by two entries -- a published entry, and a draft with no slug whose
  post-id fallback resolves to the same string. They land in different
  folders, so the Store loses neither, but Import has one address for two
  entries and must stop rather than overwrite. Deciding which entry keeps
  the slug is this item's. PRESS-0005 §3 decision 5 said nothing in the
  archive collides; that claim is now corrected.
  Decided by the user (2026-09-11), before the spec:
  1. The maintainer runs Import once, on the machine that holds the export,
  the photograph originals and the live site's own files, checks the
  result, and hands the writer a finished Pressless-data folder. Setup
  does not run it. docs/design.md says setup invokes it, so that changes,
  and design.md is re-gated.
  2. Marks gains a link mark and a quote mark, so the WordPress-HTML
  entries convert with nothing lost. Links to his old WordPress posts are
  pointed at the new site. PRESS-0004 is amended and re-gated first.
  Review budget: up to two rounds for this spec.
  Correction (2026-09-11): the note above says links to his old WordPress
  posts are pointed at the new site. There are none. Measured: every link
  to the old site wraps a picture, and those links are dropped with the
  picture kept (the spec's §3 decision 7). The link mark carries the
  external links.
  Spec accepted (2026-09-11): docs/specs/PRESS-0007-import.md, two cold
  loops, eight and ten findings, all fixed; the tail is empty. Build order:
  PRESS-0004's link and quote marks first (tests for INV-11 and INV-12 are
  written in tests/test_marks.py and tests/test_marks_archive.py, uncommitted
  and red until marks.py gains them), then pressless_import, test-first, then
  the fixed pages and furniture after PRESS-0008's spec.
  Decided by the user (2026-09-11), after an export census: the spec is
  amended so a paragraph, link or heading coloured on the element keeps
  its hex colour as a colour mark, with other styling still dropped and
  listed, and so each list item becomes its own line. One review round,
  per the amendment budget. PRESS-0004's link and quote marks are built.
  Correction (2026-09-11): the note saying no link points at the old
  site's own posts is wrong for pages. Three links in WordPress pages
  point at other pages on the old site. The spec's review added a row for
  them: their words are kept and the link is listed in the report.
  Progress (2026-09-11): built, test-first, in src/pressless_import/.
  Over the real export and originals it carries every published entry,
  draft, comment and photograph, and its archive tests pass: the slug
  rule, the markup test, every plain body, no line a reader sees lost,
  every photograph byte for byte, and no contact value written. Every
  Breaks-when route was mutation-probed and killed. Still owed:
  decision 10's fixed pages and furniture, after PRESS-0008's spec.
  Open for the user (2026-09-11): picture descriptions. Import lists a
  picture's alt text rather than carrying it, since Marks has only the
  caption, which shows on the page. Over the real archive that is most of
  the report's alt lines. Carrying alt text as a caption would change what
  readers see, so it waits on the user's decision.
  Decided by the user (2026-09-13), two amendments owed before decision
  10's half is built: (1) Import copies the live site's assets/ folder once
  into Pressless's own folder, as a read-only copy the Face serves for
  previews and never publishes; (2) picture alt text is carried as a hidden
  description on the picture mark rather than listed and dropped, which
  needs PRESS-0004's picture mark to gain an optional description first.
  Each amendment gets one review round.
  Revised by the user (2026-09-13), superseding this item's earlier note
  on alt text: a count of the export's pictures found real descriptions on
  a handful and file names, camera codes, a generic word or nothing on the
  rest. So alt text stays listed in the report and is not carried, and no
  Marks amendment is owed. After the one-time import the maintainer adds a
  caption by hand to the few pictures whose alt text was a real
  description. The assets/ copy for previews still stands.
  Shipped (2026-09-17): the spec was amended for decision 10's fixed
  pages and furniture, decision 12's preview copy of assets/ (named by
  pressless.paths.PREVIEW_ASSETS) and decision 13's alt listing, then gated
  for one loop (four verified, four fixed), and built test-first. Over the
  real export, originals, live site and templates every archive test
  passes. INV-7 was narrowed while building to files written from the
  export, since the carried footer holds the site's own contact address.
  Next, the maintainer runs Import once after PRESS-0008 is built.
  **Layman:** A one-time job that turns his 616 WordPress entries into files -- and carries everything, because it only ever runs once.
  Kind: implement.
  Source: design-2026-08-24 § What Import brings across.
  Lanes: Import.

- ✅ [PRESS-0008] **The Builder turns the Store and Settings into a finished site folder.**
  build_blog.py re-homed and separated from the writer: pagination, the by-year
  archive, the categories and the tags, sitemap.xml and robots.txt. It
  renders through the same Marks part the editor uses and never grows a
  rendering path of its own.
  It may read the Store and Settings and may NEVER touch the network, so
  S2 is provable without anything reaching GitHub. It writes only
  published entries into the site folder, which is where S7's guarantee
  lives -- the Publisher has nothing to decide with, so it cannot hold
  that line.
  It copies the Store's published files into content/ as ordinary output,
  and it owns the naming rule for web-sized photograph copies -- the one
  place that rule is written down.
  Blocked-by: PRESS-0001, PRESS-0004, PRESS-0005, PRESS-0006.
  Surfaced by the design.md gate, loop 15 (2026-09-11), for a decision:
  a Daily Prompt entry the filter excludes is published but on no page.
  Does the Builder copy it into content/, where its text is publicly
  fetchable, or leave it out, so that an undo demotes it to a draft and
  the filter stops being reversible? The Builder and undo (PRESS-0015)
  must agree.
  Decided by the user (2026-09-11): the Builder copies a Daily Prompt
  entry the filter excludes into content/ like any other published
  entry. It is on no page, but an undo then keeps it published, so the
  filter stays reversible. It was public on the old site already.
  Spec accepted (2026-09-13): docs/specs/PRESS-0008-builder.md. Two
  cold review loops, both folded in; the tail is empty. It settles
  PRESS-0007 decision 10: a fixed page keeps its header and footer
  markers, emptied, and the Builder fills them from the furniture.
  Before it is built, PRESS-0001 gains site_name and site_address,
  which page titles and the sitemap need and this public repository
  cannot hold. Open for the maintainer (spec section 14): a preview page
  links the site's assets/ folder, which the Builder does not produce and
  nothing on his machine holds, so a preview is unstyled until that is
  decided.
  Decided by the user (2026-09-13): category labels stay derived from the
  category's short name (spec decision 7); the first-publish run prints
  every label that differs from today's, checked before the first publish.
  And the preview question in the spec's section 14 is settled: Import
  copies the live site's assets/ once into Pressless's own folder, and the
  Face serves that copy for previews only. The Builder still does not
  produce assets/.
  Shipped (2026-09-17): src/pressless/builder.py, built test-first.
  tests/test_builder.py carries INV-1 to INV-13, test_failure_messages.py
  INV-14, and test_builder_archive.py INV-15, which imports the real
  archive, builds it and compares against the live site: no address moved,
  and every title, heading, date line, pager link and chip address matches.
  Its one printed label difference is uncategorized (decision 7). Mutation
  probe: every mutation killed by a real test failure, except one
  equivalent mutation and one gap spec §10 already marks partial (the
  listing excerpt's escaping). One survivor was a real gap and got a test:
  a build that fails right after an interrupted swap must still restore
  the site folder.
  Found by diffing the whole build against the live site, for the
  maintainer: an untitled entry whose only text is a photograph caption
  now shows its date on listing cards rather than its caption, because
  spec §4.3 cuts a teaser from text and a caption is not text. Everything
  else that differs is Import's conversion, the missing stamps, or
  invisible (a blank line in the home page header, an apostrophe written
  plainly).
  PRESS-0022: Pillow is now a runtime dependency, but nothing __main__
  imports reaches builder.py yet, so the packaged program will not carry
  Pillow until the Face is wired in (PRESS-0013).
  Amended and built (2026-09-17), by the user's decision: an entry whose
  only words are picture captions shows those captions on its cards and
  in its description, as today's site does (spec section 4.3, INV-16).
  Gated one loop: one verified finding, fixed. Over the real archive the
  journal page now matches the live site apart from the removed stamps.
  **Layman:** The part that makes the actual web pages -- his existing site generator, re-homed and no longer needing anyone technical.
  Kind: implement.
  Source: design-2026-08-24 § The parts, § What may depend on what.
  Lanes: Builder.

- ✅ [PRESS-0011] **The Face: the local server, and the error contract every message keeps.**
  The standard library's own web server, opening in his normal browser and
  reachable only from his machine.
  Every message says what happened in his words, what it means for his
  site, and what to do next. The middle one is what a technical error
  always omits, and it is what stops him being left unsure whether it went
  out.
  Parts raise typed failures; only the Face turns them into sentences.
  Nothing raw reaches the screen -- anything unforeseen becomes a plain
  apology saying his site has not changed, with a Show details toggle
  holding the technical text and the log's location, for whoever helps
  him.
  A test walks every failure type and fails if one has no sentence, or a
  sentence that omits what it means for his site. Claims S6.
  Blocked-by: PRESS-0001, PRESS-0003.
  Amended by the PRESS-0026 design gate (2026-08-27). This body describes the last-resort message as an apology saying his site has not changed. docs/design.md no longer allows that unconditionally: an unforeseen failure raised after the reference update has landed would be telling him the site is unchanged when it is not. The message now says what it can honestly say -- unchanged where nothing was in flight, outcome unknown where a publish had reached its last step -- and it carries a next-step clause, because the three-part rule has no exception for point 3. The design's Errors section is the contract; build from it rather than from this line. The same gate also corrected the check: the test walks every failure type for all three parts, not for point 2 alone.
  Amended by the PRESS-0003 design gate (2026-09-08). This body says
  Show details holds "the technical text and the log's location". Both
  halves have moved. The location is now a LABEL with copy and open
  buttons, never a full path. And the technical text is a typed failure's
  own words, or for an unforeseen failure its TYPE alone -- never a raw
  traceback and never a stock file error's message, both of which quote
  absolute paths. docs/design.md sections Errors and Logging are the
  contract; build from them rather than from this line.

  The same gate settled two things this item needs. The Face writes the
  rolling log -- rule 3 denies Marks a disk and rules 5 and 8 spend the
  Publisher's and Insights' one disk write elsewhere, so no other part
  may. And a part's typed failure must not carry the credential, either
  secret's account name, or a full path, so the Face has nothing to strip
  except in the unforeseen case.
  Both blockers are now clear (2026-09-08): PRESS-0001 and PRESS-0003 are
  shipped. This item is ready to pick up.

  Three things it inherits, all settled and none of them guesses. The Face
  writes the rolling log -- src/pressless/log.py, whose open_log takes the
  folder and whose note never raises. It shows Show details' location as a
  LABEL with copy and open buttons, never a path. And for a failure nothing
  in Pressless raised, it records the TYPE alone, because a stock file error
  quotes the path it failed on; docs/design.md § Logging is the contract and
  PRESS-0003 § 2 says why the raise-site rule does not cover that class.
  For the error contract (2026-09-11, from the PRESS-0022 gate): docs/design.md
  § Errors gives the location label as "the Pressless folder, beside the
  program". On disk that folder is `Pressless-data` (PRESS-0022 scope
  decision 5), and on Windows it sits beside the program's own `Pressless/`
  folder -- so that label points a helper at the wrong one. Choose a label
  naming `Pressless-data` when the Face's sentences are written; that edit
  to design.md re-arms its gate.
  Decided by the user (2026-09-11): the location label is "the
  Pressless-data folder, beside the program", so a helper on Windows
  cannot open the program's own Pressless/ folder instead. design.md
  § Errors is amended to match and re-gated. Spec drafted as
  docs/specs/PRESS-0011-face.md.
  Started (2026-09-11). Spec accepted: docs/specs/PRESS-0011-face.md,
  gated for one loop by user instruction, with eleven verified and eleven
  fixed. Building src/pressless/face.py test-first against it.
  Resolved (2026-09-11). src/pressless/face.py and tests/test_face.py,
  one test per invariant, each seen failing against a stub first. Every
  route the invariants' Breaks-when names was mutation-probed and killed.
  One survivor showed INV-8's test repeated a notice from two lines, which
  the default warnings filter never suppresses; it now repeats from one
  line and the re-probe kills it. Not yet reached by a double-click:
  PRESS-0013 wires pressless.__main__ to face.serve.
  **Layman:** The app opens in his normal browser, and every message tells him what happened, what it means for his site, and what to do next.
  Kind: implement.
  Source: design-2026-08-24 § Errors.
  Lanes: Face.

- ✅ [PRESS-0022] **One double-clickable file per system, built by CI from the first release.**
  PyInstaller packages Pressless into one file per system. It does not
  cross-compile, so the Windows file must be produced by a Windows runner:
  releases go through GitHub Actions from the very first one, not later
  (ADR-0004). The repository is public, so the minutes cost nothing.
  The written install steps must be the same on Windows and on Linux apart
  from which file is double-clicked. Claims S4.
  The built executable is staged to a Windows test box over SSH and run
  there before release, so his double-click is not its first exercise.
  That box has no Python installed and must not be given one: a machine
  with an interpreter cannot show that the executable carries everything
  it needs, which is the whole of S4.
  Blocked-by: PRESS-0013.
  Layman: Pressless installs on Windows by following the same steps as on Linux, apart from which file is double-clicked.
  Progress (2026-08-25): the packaging shape is decided with the user.
  Linux ships one AppImage. Windows ships a zip that is extracted and
  run. So this bullet's headline is now true of Linux only, and the
  Windows install gains an extract step that Linux does not have --
  which is a departure from S4 as discovery words it, and needs
  settling there rather than here.
  Pressless's own folder is created BESIDE the program file, never
  under the home directory. It holds drafts, photograph originals and
  the log, so on a small system drive the default location is the
  wrong one; choosing where the AppImage sits is how the drive gets
  chosen.
  An AppImage runs from a temporary read-only mount, so the running
  process's own path is not the AppImage's path. Finding the file's
  real location is a step of this item and must be verified against a
  built AppImage. It could not be verified from the sources on this
  machine and is therefore not recorded as a fact anywhere.
  Where that folder cannot be created -- a read-only or unwritable
  location -- Pressless stops and says so, in the three-part form the
  design requires. It must never fall back to the home directory
  silently: that fills the drive this rule exists to protect, and
  nobody would see it happen.
  Correction (2026-08-25): the note above says the AppImage's own path
  could not be verified from the sources on this machine. It can be, and
  now is. The sibling project finbreak ships an AppImage updater that
  resolves it from the `APPIMAGE` environment variable, and its
  `tests/features/auto_update/spec.md` pins the behaviour both ways --
  with the variable unset, the feature detects no installer and turns
  itself off. So the mechanism is sourced from working code rather than
  assumed, and the open question is closed.
  Windows is a zip that is extracted and run, which also settles what the
  data folder sits beside there: the extracted folder, not an installed
  program. PRESS-0023 depends on this item and its Windows half differs
  from finbreak's for the same reason.
  Deferred from the docs/design.md gate, 2026-08-25 (loop 6, filed not fixed).
  The design says Pressless's own folder sits beside the program file, and that
  folder holds all his writing, the drafts nothing backs up, the settings file
  and the fallback credential file. Every release ships a NEW artefact
  (ADR-0004), and the design never says what happens to the old folder. Resolve
  it as part of this item: the folder moves with the program, or Pressless
  finds and migrates a previous one, or setup detects an existing one and
  offers it. Left unresolved, a writer who unzips version 2 somewhere else gets
  a first-run setup, no writing, and unbacked-up drafts stranded beside the old
  artefact. PRESS-0001 section 4.5 already assumes the opposite is handled.
  Shape decided by the user (2026-08-26), and it is NOT one file per
  system. Linux gets a single AppImage, which keeps its settings beside
  itself where it is run from rather than under the home directory --
  the system drive is short of space, which is the reason. Windows gets
  a ZIP holding the app plus a batch file that starts it; the writer
  extracts it and double-clicks the batch file. So this item's headline
  overstates Windows: two artefacts, one shape each, not one shape twice.
  docs/design.md § The stack and ADR-0004 both say one artefact per
  system and need the amendment before this is built -- a direction
  change, so that amendment owes its own cold-eyes gate.
  Progress (2026-09-02): chosen by the user as the next block of work,
  over writing the Setup spec and over finishing the rest of PRESS-0067.
  Nothing is started.

  The reason it was chosen, which is the reason to keep it next: it is
  the only item that turns the Windows test box into EVIDENCE. Nothing
  can run there today — the box deliberately has no Python, which is what
  makes it a fair test of a packaged artefact — so every Windows claim
  this project has made so far is reasoned rather than measured. Three
  items shipped today (PRESS-0047, and PRESS-0067 items 2 and 3) address
  Windows-only defects that no test here can execute; PRESS-0005 § 10
  carries a row saying so.

  Treat a difference in behaviour between Windows and Linux as a defect
  rather than a platform nuance. That is a standing priority, not a
  judgement call per item.

  Inherit before starting: PRESS-0068 item 1. Every keyring backend is
  discovered through the keyring distribution's entry-point metadata, and
  a PyInstaller bundle that does not collect it registers NO backend — so
  the probe raises and Pressless tells EVERY Windows user their machine
  has no credential store. The discriminator cannot tell "no metadata"
  from "no store". The fix belongs to this item: --copy-metadata keyring,
  plus pywin32-ctypes. That item records it here for exactly this reason.
  Progress (2026-09-02, second note): prerequisites checked before
  planning. Nothing built.

  The design amendment this item says is owed has ALREADY LANDED, so the
  note above is stale. docs/design.md § The stack names an AppImage on
  Linux and a zipped extracted folder on Windows; § Where everything sits
  on disk carries the beside-the-program-file rule and resolves the Linux
  path through the APPIMAGE variable; ADR-0004 § Decision names both
  shapes. That text sits inside a document gated to its cap, so rule 14
  is discharged and this item is not waiting on it.

  Recorded nowhere but here: the batch file. The decision gives Windows a
  zip holding the app plus a batch file the writer double-clicks. Neither
  document mentions it, and it is the whole of what S4 asks a Windows
  user to do.

  Blocked-by PRESS-0013 is real and measurable, not bookkeeping. The
  package holds library modules only -- no entry point, no project
  scripts table, no Face. There is nothing to package into a
  double-clickable file today, and PRESS-0013 is itself blocked by four
  items. The CI workflow runs the gate alone; no release build exists.

  It NEEDS a spec. spec-format.md § 1 is hit three ways: a new on-disk
  shape that is hard to reverse, a real design choice this item's own
  body defers into it (what becomes of a previous data folder when a
  release ships a new artefact), and a contract PRESS-0001 already
  assumes.
  Two decisions taken by the user (2026-09-02), both changing what this
  item builds:

  1. Build the packaging pipeline NOW, against a deliberately minimal
     program, rather than waiting for PRESS-0013. That program starts,
     resolves where its own folder goes, probes the credential store and
     reports what it found. It is a real double-clickable artefact, so
     the Windows box can answer the three questions packaging exists to
     answer: does the bundle carry what it needs, does the Windows
     credential store work through it, does the folder land beside the
     artefact. The Face replaces the placeholder when PRESS-0013 lands.
     The Blocked-by therefore constrains when this item can be CLOSED,
     not when it can be started.

  2. A new version does not migrate anything. The written install steps
     say to extract over the old copy, so the folder is already beside
     the new artefact. Nothing is remembered outside the app and nothing
     is moved. The residual risk is accepted and must be stated to the
     writer rather than engineered away: extracting elsewhere gives a
     first-run setup with the drafts stranded beside the old artefact,
     and drafts are the one thing nothing backs up. This closes the
     question deferred here from the design gate.
  Started (2026-09-02): writing the packaging spec, per the two
  decisions above.
  Spec accepted (2026-09-02): docs/specs/PRESS-0022-packaging.md.
  Two cold-eyes loops, three lanes each, 22 verified findings, all fixed,
  none deferred. The run reached the spec cap of 2 and the cap was
  VIOLENT -- about ten of loop 2's twelve landed on text loop 1 wrote --
  so the document is routed to implementation rather than a third gate.

  What the spec settles, so it is not re-litigated: one-folder freezes on
  both systems, wrapped as an AppImage on Linux and zipped with a batch
  file on Windows; a new paths.py resolving the folder beside the
  artefact, injected downward and never imported by Settings or
  Credentials; a release workflow whose Windows job runs the suite, which
  ADR-0004 requires and which is what finally puts this project's tests
  on a Windows machine; and a self-check whose output shape and exit rule
  are pinned, because three things bind to them.

  Still open for the user, in section 15: whether Pressless-data is the
  right name for the folder he will see, and whether Windows needs the
  batch file at all now that one-folder puts the executable at the top of
  the extracted folder.

  Not started: no code, no workflow, no tests. Nothing in section 4 is
  built.
  Progress (2026-09-11). Built: paths.py (§ 4.2), the self-check program
  (§ 4.5), scripts/freeze_flags.py, the Linux and Windows build scripts,
  .github/workflows/release.yml, the INV-6 test, README § Install, and the
  interpreter fix in local-ci.sh. Every invariant red first; paths and the
  self-check mutation-probed, every route killed.

  Proven on Linux, locally: the AppImage builds with a pinned runtime,
  self-checks "folder: Pressless-data" and "store: keyring kwallet
  DBusKeyring", and runs in the env -i clean room (INV-7). INV-6 passed
  against it and failed, for its own reason, against a bundle with
  keyring's metadata withheld. No keyring probe was left behind.

  Not yet run anywhere: the release workflow, and all of the Windows half.
  Their first run is the first tag, which follows the rest of v0.1.0.
  Stays in progress until then, and until the staged Windows box run.
  Shipped (2026-09-17) for what is built and proven: paths.py, the
  self-check, the flag list, both build scripts, the release workflow and
  the Linux AppImage, proven locally. Split by the user's decision: the
  first release run and the Windows evidence are PRESS-0120, because this
  item could close only after a release and the release check refuses
  notes citing an unfinished item. The release workflow now publishes the
  version's CHANGELOG section as its notes.
  Kind: package.
  Source: design-2026-08-24 § The stack, ADR-0004.
  Lanes: Packaging.

- ✅ [PRESS-0098] **list_slugs hands back names path_for then refuses, so one hand-dropped file can abort a whole build.**
  Measured 2026-09-06: with published/My_Entry.txt present,
  list_slugs returns 'My_Entry' and path_for on that same value raises
  StoreError. _slugs_in filters only the empty-slug case, and its own
  comment gives the reason -- "which path_for refuses, so a listing
  carrying one cannot be handed back to the Store" -- without applying
  that reasoning to any other illegal name.

  So the decision is half-made. PRESS-0008's natural loop, list then read
  each, dies on one stray file; an implementer who instead filters inside
  list_slugs makes the writer's file silently invisible. Both satisfy the
  contract as it stood.

  PRESS-0005 4.3 now records what the code does today and points here, so
  nothing is unstated while this is open. What is NOT settled is whether
  loud-per-slug is the right trade: 4.4 prefers loud for a hand-rename,
  and S3 invites the writer into the folder, so this is his file rather
  than a corruption.

  Deliberately not fixed inside the gate that found it: filtering, or
  raising, changes what PRESS-0008 and PRESS-0012 see, and neither is
  built yet.
  Decided by the user (2026-09-07): list_slugs returns the usable slugs
  and names what it skipped. Neither of the two options as filed — a
  silent filter loses his file from view, and raising lets one stray file
  abort a build. Naming the skipped file is loud per 4.4 without being
  fatal.
  Milestone: v0.1.0. Blocks S2 and S3 by way of the Builder, which is
  that release's: one hand-dropped file aborts the build, so the archive
  does not render at all.
  Contract settled 2026-09-07: PRESS-0005 INV-12, gated to the spec cap.
  Widened past this bullet's own scope to `list_html` and
  `list_templates` — verified they share the defect, and that
  `list_photographs` does not. PRESS-0103 carries PRESS-0006's half.
  Code next.
  Resolved (2026-09-07). PRESS-0005 INV-12, over three listings rather
  than the one this bullet named: `list_html` and `list_templates` shared
  the defect and `list_photographs` does not, all three verified rather
  than assumed.

  The filter judges the folder's RAW names and returns one name per slug.
  It sits in each listing call — never in `_slugs_in`, which `exists`
  shares, and never in `_list_names`, whose third caller is the excluded
  `list_photographs`. Each notice carries the file NAME, which the first
  implementation lost: a file called exactly `.txt` strips to the empty
  string and named the folder.

  Five mutations killed. One survived first: the assertion searched for
  `.txt`, which occurs inside `My_Entry.txt`'s path, so it passed whether
  or not the empty-slug file was named at all. PRESS-0103 carries
  PRESS-0006's half.
  **Layman:** Drop a file with the wrong sort of name into the folder and the app may stop building the site, or quietly ignore it -- nothing says which.
  Kind: investigate.
  Source: review-contract 2026-09-06 PRESS-0005 loop 2, two lanes.

- ✅ [PRESS-0120] **The first release run and the Windows test box prove both downloadable programs.**
  Split from PRESS-0022 by the user (2026-09-17), because that item
  could only close after a release and the release check refuses notes
  citing an unfinished item. What remains is evidence, not code:
  - the release workflow's first run, on the v0.1.0 tag, goes green on
    both jobs and publishes an AppImage and a zip;
  - the Windows job's suite passes, the first time this project's tests
    run on Windows (ADR-0004);
  - the zip, unpacked on the staged Windows box that has no Python,
    self-checks (PRESS-0022 INV-7's Windows evidence).
  A red job is fixed in a patch release; the v0.1.0 tag is never moved.
  Blocked-by: nothing.
  Shipped (2026-09-17). All three proofs are in:
  - v0.1.0's release run failed on Windows (Linux passed, nothing was
    published); the causes were tests, fixed as PRESS-0121, and ci.yml
    now runs the gate on Windows on every push.
  - v0.1.1's release run went green on both jobs and published
    Pressless-0.1.1-windows.zip and Pressless-0.1.1-x86_64.AppImage, its
    notes the CHANGELOG section.
  - On the Windows test box, with no Python (the store alias only offers
    to install one), the unpacked zip self-checks "folder: Pressless-data"
    and "store: keyring Windows WinVaultKeyring", exit 0, when run in the
    desktop session. Run over SSH the same program answers "store:
    unanswered -- CredentialError": an SSH logon cannot reach the Windows
    credential vault, and the writer never starts it that way.
  The test folder and the one-off scheduled task were removed afterwards.
  **Layman:** The two downloadable programs have been built on Linux but never run on Windows; the first release is where that is finally checked.
  Kind: test.
  Source: user-decision-2026-09-17, split from PRESS-0022.
  Lanes: Packaging.

- ✅ [PRESS-0121] **Tests written with Linux assumptions failed on Windows, and CI never ran Windows until a release.**
  Found by PRESS-0120's first release run: the v0.1.0 Windows job's
  suite failed while Linux passed, so nothing was published. No app
  code was at fault. Four causes, all in tests:
  - test_settings.py's example site_folder had no drive, so Settings
    rightly refused it on Windows before any test reached its point;
  - the wide-grant helpers in test_settings.py, test_store.py and
    test_store_extras.py faked the mode read but not the platform, and
    the report is POSIX-only by design;
  - test_failure_messages.py patched os.link for a failing move, and
    Windows moves with os.rename;
  - the unreadable-site-file test used chmod 000, which Windows ignores;
    it now refuses the read itself.
  Verified on Linux, and with store and settings forced onto their
  Windows branch. ci.yml now runs the gate on windows-latest beside
  ubuntu-latest on every push, so the fix is proven on Windows there.
  Shipped (2026-09-17).
  Progress (2026-09-17): the first Windows CI run on these fixes left one
  failure, which the earlier failures in the same test had hidden. The
  failure-message walk staged twin.TXT beside twin.txt, and a
  case-folding filesystem makes them one file, so the Store refuses the
  move with SlugInUse rather than reporting a stranded twin. The walk now
  asks the filesystem first, as test_store.py's own twin test does, and
  checks whichever message results; both branches ran here.
  **Layman:** The first run of the tests on Windows failed because some tests assumed Linux; they now hold on both, and every push checks Windows.
  Kind: fix.
  Source: v0.1.0 release run 2026-09-17, windows job.
  Lanes: Packaging, Settings, Store, Publisher.

## 0.2.0 — it reaches the live site

Adds the keyring, the Publisher and setup, so the archive he imported reaches
the live site. He is asked for his publishing key once. When a publish fails he
is told so in a sentence he understands, the site is unchanged, and clicking
Publish again after fixing it works. Holds S1, S5, S6.

- ✅ [PRESS-0002] **Both credentials live in the operating system's keyring.**
  The GitHub publishing key and the Google authorisation, through one
  library covering Windows Credential Manager and Linux Secret Service.
  Where no keyring exists, an owner-readable file in Pressless's own
  folder, and Pressless says plainly that it fell back -- ADR-0003, whose
  scope design widened on 2026-08-24 to cover both.
  Neither is ever written to the log, echoed to the screen, or placed in
  the site folder. The fallback path is the weaker one and is tested
  deliberately, because on this Linux machine the keyring will normally be
  there.
  Claims S5 together with PRESS-0021, which is where he is asked.
  Blocked-by: PRESS-0001.
  Layman: The publishing key and the Google permission are kept where the operating system keeps other passwords, not in a file we wrote.
  Progress (2026-08-25): the contract is written and accepted --
  docs/specs/PRESS-0002-credentials.md, two cold-eyes loops, eighteen
  verified findings all fixed, reached the spec cap of 2. Status stays
  planned: no code exists yet.

  Two scope choices were put to the user and answered. Windows never falls
  back to a file, because os.chmod there sets only the read-only flag and
  cannot make a file private to one user, so a fallback would leave a key
  that can rewrite the live site readable by anyone using that machine.
  And the store that answered is always named, because the keyring can
  turn out to be a plaintext file and nothing else would distinguish it.

  BLOCKED ON A DECISION THAT IS NOT THIS ITEM'S. design.md rule 5 lets the
  Publisher read Settings and a folder of finished files and nothing else,
  and rule 8 says the same for Insights. This module is neither, and
  The parts does not list it, so as those rules stand neither part may
  call the thing both depend on -- and PRESS-0001 refuses to hold the
  secret, so routing through Settings is not open either. Either name this
  module in both rules, or make the Face fetch the secret and hand it
  over. PRESS-0009 and PRESS-0019 wait on that choice; the spec's
  cross-doc section records both routes and picks neither.
  Resolved 2026-08-25. src/pressless/credentials.py and
  tests/test_credentials.py, one test per INV-1..9. Red run made against a
  stub, and it came out as spec §7 predicted -- nine collected, seven failing
  on assertions, INV-1 and INV-6 green against a stub by design. Suite after:
  24 passed, 1 skipped (the archive test, correct without PRESSLESS_ARCHIVE);
  ruff clean.

  The tests were then checked by mutation rather than trusted: eight
  deliberate breaks -- deleting the probe before the member walk, naming the
  nominated chain instead of the answering member, catching every exception as
  "no store", returning the store's answer unexamined, writing the file
  directly and chmodding after, reporting a Windows refusal as the wrong type,
  rebuilding the file from the one secret in hand, and naming the secret in a
  failure message -- were each caught by the invariant that names them. INV-1
  was not probed; §5 says outright it is weak by design.

  pyproject.toml gains keyring>=25, the project's first runtime dependency,
  pinned at the major version §4.6 was measured on. CLAUDE.md § Build and test
  no longer says the project has none.

  Still owed from spec §11, and NOT done here: docs/design.md's amendment (a
  row for this part, plus the hand-off sentence) and ADR-0003's three
  corrections. Both are contract edits that re-arm rule 14's cold-eyes gate.
  Kind: security.
  Source: design-2026-08-24 § Where everything sits on disk, ADR-0003.
  Lanes: Settings.

- ✅ [PRESS-0009] **The Publisher makes GitHub match the folder it was handed.**
  Through GitHub's own web interface rather than git, so there is nothing
  for him to install (ADR-0002). It reads the current state, works out
  which files differ, and writes one commit of those -- deletions
  included, so a page he removes actually goes.
  It never writes or removes a path on Settings' untouchable list.
  Deleting CNAME detaches his domain; deleting the Search Console file
  silently un-verifies the site months later.
  It cannot tell an entry from a stylesheet, and does not need to.
  Blocked-by: PRESS-0001, PRESS-0002.
  Layman: Sends the finished site to GitHub without git being installed, and never touches the few files that are not ours.
  Blocked (2026-08-25) on a design.md decision, not on PRESS-0002's
  contract, which is written and accepted. design.md rule 5 lets this part
  read Settings and a folder of finished files and nothing else. The
  publishing key lives in a separate module (see
  docs/specs/PRESS-0002-credentials.md), which is not Settings and is not
  listed in The parts -- and PRESS-0001 refuses to hold the secret, so
  reaching it through Settings is not open either. So as rule 5 stands
  this part cannot legally fetch the key it needs. Either name that module
  in rule 5, or make the Face fetch the secret and hand it over. Section 11
  of the PRESS-0002 spec records both routes and deliberately picks
  neither. Do not work around it by importing anyway.
  Routing decided 2026-08-25 (user deferred the choice): the Face fetches
  the secret from the credentials module and hands it to the Publisher as an
  argument. Design rules 5 and 8 are NOT widened -- rule 1 already gives the
  Face the sequence, being handed a value is not reading a module, and a
  Publisher that takes a token argument is testable without touching a real
  keyring. Still blocked until docs/design.md carries the amendment (a row
  for the credentials part in The parts, plus the hand-off sentence) and that
  amendment passes its cold-eyes gate.
  Progress (2026-08-25): UNBLOCKED. The docs/design.md decision this waited on
  is made -- rule 10 has the Face fetch a secret and hand it to the Publisher
  as an argument, so rules 5 and 8 stand unchanged. Two things the same gate
  added to this item's scope: the Publisher now also lists what sits at the
  repository root when asked (that is how the untouchable list gets derived,
  and nothing could derive it before), and at publish it removes a root entry
  absent from the handed folder unless that entry is on the list -- it never
  re-evaluates the rule there, or it would protect every page just deleted.
  Deferred from the same gate (loop 6, filed not fixed): undo publishes a new
  commit, so after one undo "the previous state" is the state undo just
  replaced. A second undo then restores the broken site. Settle which state the
  fetch names -- the commit before the current one, or the last state before
  the change being undone -- before building the fetch-back way in; the Face's
  undo sequence binds to whichever it is.
  Spec accepted (2026-08-26): docs/specs/PRESS-0009-publisher.md, after two
  cold-eyes loops that reached the spec cap. The deferred undo question above
  is SETTLED by the user: undo steps back one publish, so pressing it twice
  returns the site to the version the first undo replaced. The spec records
  that as decided behaviour, not a defect, and says nothing checks it.
  The spec is an umbrella also covering PRESS-0010 -- the gate found that this
  item had absorbed that one's scope silently.
  Surfaced rather than fixed: design rule 5 permits the Publisher to READ
  Settings and a folder and names no write, while fetch-back writes a fetched
  state to disk. Rule 8 shows the form the design uses when a part writes.
  That amendment is the design document's own gate and is not yet made.
  Progress (2026-08-27): the nine invariant tests are written and
  committed red, with a stub declaring the section 4.1 surface --
  tests/test_publisher.py and src/pressless/publisher.py. INV-1 passes
  against the stub, as the spec's section 7 says it will; the other nine
  fail where they call into it. The implementation is what remains.
  What that red run does NOT prove: every failure lands at the call into
  the stub, so no assertion has executed yet. It is evidence the tests
  reach the right entry points, not that any assertion catches a breach.
  A mutation probe settles that and needs a green baseline, so it is owed
  once the code lands.
  Resolved (2026-08-27): src/pressless/publisher.py implements section 4.1's
  surface -- publish, root_entries and fetch_previous. All nine invariants
  green; the suite is 35 passed, 1 skipped; the gate passes.
  Proved rather than asserted: a mutation probe ran 19 mutations, one per
  route each invariant's Breaks-when names. 18 were killed. The one that
  survived is why the probe was run -- forcing the reference update changed
  nothing the suite measured, because INV-5's clause stripped spaces from the
  request body and then searched it for a needle carrying a space, so it could
  never match. The red run could not have seen that. Fixed and re-probed.
  Carried out of this item as PRESS-0026: design rule 5 permits this part to
  read and names no write, while fetch-back writes to disk.
  Kind: implement.
  Source: design-2026-08-24 § The parts, ADR-0002.
  Lanes: Publisher.

- ✅ [PRESS-0021] **Setup asks for the publishing key once; the same page reopens as Settings.**
  He is asked for his publishing key exactly once, during setup, and never
  sees it again in normal use. Claims S5.
  Reading Analytics is a separate Google authorisation, so setup grows a
  second step -- and the dashboard is the one feature whose setup he can
  decline and lose nothing else by declining.
  Setup is also where the untouchable list is derived from the live
  repository, and where Import runs, once.
  Blocked-by: PRESS-0002, PRESS-0007, PRESS-0011, PRESS-0019.
  Added 2026-09-08 by the PRESS-0078 contract gate, loop 2, two lanes.

  This item owns the untouchable list's derivation -- PRESS-0001 9 names
  it as the owner -- and that derivation now has a requirement it did not
  have before.

  PRESS-0009 4.4 matches the list IGNORING CASE from 2026-09-08, folded
  with str.casefold(), and 4.4's closure protects both directions. So
  Setup's filter, which removes everything the Builder produces, must
  fold the same way. An exact-cased filter against a case-folding
  Publisher leaves a stale entry such as Index.html on the list, after
  which index.html is never uploaded and never removed -- the home page
  silently stops updating, with nothing raised and no remedy from the app.
  Executed, not reasoned: uploaded [] and removed [] for that fixture.

  The fold is pinned by NAME in 4.4 rather than left as "ignores case"
  because str.lower() and str.casefold() differ on non-ASCII names --
  straße and STRASSE casefold together and lower apart -- so two
  conformers could pick differently and both believe they conform.

  PRESS-0009 11 records the requirement and points here.
  Changed by the user's decision on PRESS-0007 (2026-09-11): setup no
  longer runs Import. The maintainer runs Import once on the machine that
  holds the photograph originals and hands the writer the finished
  Pressless-data folder, so "where Import runs, once" is no longer this
  item's. docs/design.md rule 9 records it.
  Decided by the user 2026-09-17, before the spec was written:
  1. The Google step is split off to PRESS-0122 (0.7.0). This item
     builds the publishing half and records the dashboard as not set up.
  2. He types the repository, the site's name and its address himself,
     on one form checked before anything is saved.
  3. The same page reopens later as Settings: his answers filled in, an
     empty key box keeps the saved key, and a button derives the
     untouchable list again. This is the "in Settings" the Face's
     existing sentences already point at.
  4. The site folder is chosen for him, inside Pressless's own folder.
     He is never asked.
  The item needs a spec: it spans Face, Settings, Credentials, Publisher
  and Builder, and has partial-failure cases.
  Progress (2026-09-17): spec accepted, docs/specs/PRESS-0021-setup.md.
  Two review loops, the spec cap: seventeen verified findings, all
  fixed, empty tail. A violent cap, so the document is not re-gated as
  it stands; implementation is the next reviewer. Not yet built.
  Progress (2026-09-17): spec amended for PRESS-0124. Setup never reads
  the Store, and the Daily Prompt filter is an optional form field
  (INV-5 rewritten, INV-15 added). One review loop, the amendment
  budget: two verified, two fixed. Ready to build.
  Resolved (2026-09-17): built test-first. src/pressless/setup.py,
  settings.check with SettingsError.key, and the Face sentence changes
  of section 4.8. tests/test_setup.py carries INV-1 to INV-10 and
  INV-12 to INV-15, red against a NotImplementedError stub first;
  tests/test_settings.py carries INV-11. Mutation-probed: 29 mutations
  across both files, all killed with exit 1; the one survivor (the
  printable half of the key rule) got two more test inputs and was then
  killed. Full local gate green. Not yet checked: the real keyring
  prompt on the Windows box, which needs the page wired to a launch
  (PRESS-0013).
  **Layman:** He pastes his publishing key in once when he first runs Pressless, and never sees it again.
  Kind: implement.
  Source: design-2026-08-24 § The dashboard, ADR-0003.
  Lanes: Face, Settings.

- ✅ [PRESS-0028] **S6 is stated absolutely in discovery, and the system admits one case.**
  docs/discovery.md S6 reads that he is never left unsure whether it went
  out. The PRESS-0009 spec settles the exception: a failure during the
  reference update is the one case where the site's state is genuinely
  unknown, and confirming it would mean reaching GitHub, which is by
  definition what has just failed. docs/design.md now says the same after
  this gate.

  So the sign of success is the only document left stating it absolutely.
  That matters because a sign of success is what delivery is checked
  against: as written, S6 either cannot be met or is met by a sentence
  that contradicts it.

  Amending a sign of success is a policy choice rather than a wording fix,
  and discovery.md owes its own gate, so this was filed rather than
  applied.
  Milestone: v0.5.0. Blocks S6 — discovery states the sign absolutely and
  the system admits a case it does not cover.
  Decided by the user (2026-09-11): S6 is reworded to admit the case
  rather than the system growing a re-check. Where the outcome of the
  final step cannot be known, he is told plainly that it is unknown and
  what to do next. Worded to cover both routes PRESS-0096 names, not the
  dropped-connection route alone.
  Resolved (2026-09-11). S6 admits the unknown-outcome case and says
  publishing again is still safe; gated, record in
  docs/reviews/discovery-loop-log.md. A crash of Pressless mid-publish is
  filed as PRESS-0118.
  **Layman:** One promise says he is never left guessing whether his site went out. There is a single failure where nobody can tell, so the promise needs to say so.
  Kind: doc.
  Source: PRESS-0026 design gate 2026-08-27, loop 7, filed not fixed.
  Lanes: Publisher, Face.

- ✅ [PRESS-0073] **Four more untyped escapes and a library config path that can execute code, none of them covered by the typed-failure items.**
  Residue from two lanes' dim-7 findings that PRESS-0040 (the
  http.client family) does not cover.

  PUBLISHER
  1. :280 -- f"git/blobs/{entry['sha']}" raises a bare KeyError on a
  tree entry lacking sha. _blobs_in:386 correctly uses .get; this site
  does not. Use _required.
  2. :284 -- target.write_bytes in fetch_previous raises a bare OSError
  on a full disk.
  3. :397 -- path.read_bytes in _local_files raises a bare OSError on an
  unreadable local file.
  All three escape PRESS-0009 4.1's "every failure ... is one of the
  types above".

  CREDENTIALS
  4. keyring's core._load_keyring_path prepends a keyring-path value
  from ~/.config/python_keyring/keyringrc.cfg to sys.path before
  importing the named class. So keyring.get_keyring() can execute code
  from a user config file. Inherited from the library and nothing this
  module can prevent beyond PRESS-0050's guard, which converts the
  failure into a typed one but does not stop the import. Recorded so it
  is a known property rather than a surprise.

  5. OPEN, and it decides whether PRESS-0051 is live or latent: does
  the Face format __cause__ when it logs a CredentialError? PRESS-0011
  and PRESS-0003 own the answer. If it does, a backend message quoting
  the secret reaches the rolling log.
  Progress (2026-09-02): items 1, 2 and 3 are fixed and tested -- the
  bare KeyError on a tree entry with no sha, the bare OSError writing a
  fetched file, and the bare OSError reading a local one. Three
  mutations killed. The disk-full case is arranged as a folder that is
  really a file, which is the same OSError by a route that works on both
  systems.

  In progress rather than shipped, because two items are not code this
  item can write.

  Item 4 is a property of the keyring library, not a defect here: its
  config file can prepend a path to sys.path before importing the
  backend it names. PRESS-0050's guard now converts the resulting
  failure into a typed one, which is all this module can do; it does not
  stop the import. Recorded, which was this item's own stated purpose
  for it.

  Item 5 is the open question, and it is the reason this stays open:
  does the Face format __cause__ when it logs a CredentialError?
  PRESS-0011 and PRESS-0003 own the answer, and it decides whether
  PRESS-0051 was live or latent. PRESS-0051 raises from None now, so the
  answer no longer changes what is safe -- only what was true before it.
  Milestone: v0.5.0. Blocks S6 — items 1 to 3 are bare KeyError and
  OSError escapes from the Publisher, and a bare exception is not a
  sentence he understands.
  Item 5 answered by the PRESS-0011 spec (2026-09-11, § 3 decision 4):
  the Face never formats a failure's cause, context or traceback. It shows
  and logs a typed failure's own words and an unforeseen one's type alone,
  so a backend message quoting a secret cannot reach the log by that route.
  Resolved (2026-09-11). Item 5 is built: the Face never formats a
  failure's cause, context or traceback, and
  tests/test_face.py::test_details_carry_no_cause holds it, mutation-probed.
  Items 1 to 3 were fixed earlier and item 4 is recorded as the keyring
  library's own property, so nothing here is left open.
  **Layman:** A few more ways the app can fail with an unexpected error instead of a clear message.
  Kind: review-fix.
  Source: review-code 2026-08-31 lanes publisher/credentials -- residue.

- ✅ [PRESS-0078] **The untouchable list matches case-sensitively, and on Windows the local filesystem does not.**
  Raised as an open question by the publisher lane and not filed by
  the first pass.

  Verified in source:
    untouchable=("CNAME",) protects remote "CNAME" -> True
    untouchable=("CNAME",) protects local  "cname" -> False

  _is_protected compares exactly. GitHub's paths are case-sensitive;
  the Windows local filesystem is not. So a writer whose site folder
  holds "cname" while the repository holds "CNAME" produces two
  distinct paths: the local one is uploaded as a new file, and the
  remote one appears in no local listing, which puts it in `removed`
  unless the untouchable entry happens to match its exact casing.

  That is the deletion PRESS-0009 2 calls unrecoverable, reached by a
  difference in capitalisation.

  Distinct from PRESS-0044, which is about the two diverged matchers
  and fires on entry SHAPE. This one fires on entry CASE and would
  survive that fix.

  Not decided here because answering it needs the Setup spec
  (PRESS-0021), which does not exist yet: whether Setup normalises what
  it writes, and whether matching should be case-insensitive on Windows
  only or everywhere, is a decision that belongs with the code that
  derives the list.

  Related and already filed: PRESS-0067 records the same
  case-sensitivity shape in store.py, where a .TXT suffix makes
  exists() true and list_slugs blind.
  Milestone: v0.5.0. Blocks S1 — a capitalisation difference reaches the
  deletion PRESS-0009 § 2 calls unrecoverable, which can take the domain
  off the live site.
  Investigated 2026-09-08. Still open: the decision is the user's and is
  put to them below. The claim itself is no longer a reading -- it was
  EXECUTED against the shipped functions.

  _is_protected("CNAME", ("cname",)) is False, and so is the mirror.
  settings.load validates an entry's SHAPE and does not normalise its
  case, so nothing upstream closes this.

  Run through publish()'s own two lines, with the repository holding
  CNAME and the writer's folder holding cname:

    unprotected = ["CNAME", "index.html"]
    removed     = ["CNAME"]

  The domain file is deleted from the live site. That is the deletion
  PRESS-0009 2 calls unrecoverable.

  A SECOND failure this item did not name, found by running the mirror
  case. With the list written in the repository's casing, CNAME survives
  -- and the local cname is uploaded as a NEW file. Two files then claim
  the domain, neither tool reports it, and which one GitHub honours is
  not something this project decides.

  So both castings fail, differently. There is no casing of the
  untouchable list that is correct on a case-folding client.

  The decision this needs is narrower than the item assumed. It is not
  "what does Setup write" (PRESS-0021, which does not exist) but "how is
  the list MATCHED", and that is separable. The asymmetry decides it: a
  missed protection is an unrecoverable deletion that takes the domain
  off the site, and an over-match only leaves a file undeleted, which the
  writer can remove himself. Recommending case-insensitive matching in
  _is_protected on every platform -- the remote is case-sensitive whether
  or not the client is, so a platform-conditional rule answers the wrong
  question.

  Not taken unilaterally: it changes behaviour PRESS-0009 4.4 states, so
  it needs a spec amendment and re-arms that contract gate.
  Decided 2026-09-08 (user): the untouchable list matches IGNORING CASE,
  on every platform.

  Decided on the asymmetry, not on which behaviour is tidier. A missed
  protection deletes the domain file and takes the site off its address,
  which PRESS-0009 2 calls unrecoverable. An over-match leaves a file
  undeleted, which the writer removes himself. When one side of the
  mistake cannot be undone, the rule leans that way.

  Platform-conditional matching was rejected as answering the wrong
  question: the remote is case-sensitive whether or not the client is.
  Normalising in Setup was rejected because _is_protected's own docstring
  already records that a hand-written settings file reaches it without
  passing through the writer of the list -- which is the same reason that
  docstring gives for tolerating a trailing slash.

  The item assumed this needed PRESS-0021. It does not. "What does Setup
  write" and "how is the list matched" are separable, and only the second
  is being decided.

  Order of work: PRESS-0009 4.4 and its invariant are amended first, the
  contract gate runs on the amendment, and the code follows. A conformer
  reading 4.4 today writes an exact comparison, so this is a change of
  direction under CLAUDE.md rule 14 and the gate is owed.
  Contract gate run 2026-09-08, two loops, cap reached. Seven verified,
  seven fixed, none dismissed. Loop-log rows 5 and 6 on the spec.

  Loop 1, five findings, three of them in the amendment written an hour
  earlier. INV-2's Breaks-when described the UPLOAD route and called it
  the deletion -- a fixture built from it passes green against the exact
  comparison it exists to catch, which is the unfalsifiable-clause shape
  PRESS-0107 had just finished removing. INV-2's three fixtures are all
  case-matching, so its named test cannot observe the clause. 4.4 stated
  the over-protection on the removal side only; folding case suppresses an
  UPLOAD too, so a stale entry differing only in case leaves a Builder
  output never published and never removed. The Status line still read
  Implemented. design.md states the tolerance exhaustively and names one
  -- filed as PRESS-0112.

  Loop 2, two findings, both found by two lanes. 4.5 characterised 4.4's
  tolerances as trailing-slash-and-nothing-else, which produces the exact
  comparison INV-2 calls a breach. LOOP 1 HAD THAT SENTENCE IN HAND AND
  DISMISSED IT as immaterial, reasoning about who implements
  _within_prefix rather than who reads 4.5 to implement _is_protected --
  and filed the identical shape against design.md in the same pass. The
  cold re-read caught both. And loop 1's own 11 bullet stated a
  requirement with no route; PRESS-0001 9 already assigns it to
  PRESS-0021, now named and annotated there.

  The fold is pinned as str.casefold() rather than left as "ignores case":
  straße and STRASSE casefold together and lower apart, so two conformers
  could diverge and both believe they conform.

  STILL OPEN, and it is code: publisher.py::_within_prefix's docstring
  carries the same stale sentence loop 2 removed from 4.5. A docs gate
  does not edit code. It goes with this item's implementation.

  Next: _is_protected folds case, plus the falsifier 10 now cites --
  test_an_untouchable_entry_protects_whatever_its_casing, which does not
  exist yet. Both directions need a fixture; the existing INV-2 test
  cannot carry them, because its own breach assertion is exact membership.
  Resolved 2026-09-08. Spec amended, gated over two loops, then built.

  _is_protected folds case with str.casefold(). The falsifier PRESS-0009
  10 cites now exists and was proven red first, Route 1, failing on both
  directions at once.

  THE PROBE FOUND A GAP THE TEST WAS WRITTEN TO CLOSE. Directions A and B
  are both ASCII, where lower() and casefold() agree, so str.lower()
  SURVIVED the first probe -- the operation 4.4 pins by name was
  unenforceable by the test named against it, and the test's own docstring
  already called lower() a breach while observing nothing about it. That
  is the same unfalsifiable-clause shape PRESS-0106 and PRESS-0107 closed
  elsewhere this session, arrived at from a third direction. Direction C
  (straße against STRASSE) closes it; the second probe killed all four.

  Also fixed here, surfaced by the gate rather than by it:
  publisher.py::_within_prefix's docstring carried the same stale sentence
  loop 2 removed from 4.5.

  Not carried into this item, and still open: PRESS-0112 (design.md states
  the tolerance exhaustively and names one) and PRESS-0021 (the list's
  derivation must fold the same way, annotated there today). Both are
  other documents' gates.

  Gate green at 216.
  **Layman:** A protected file could be missed on Windows because the app and GitHub disagree about whether capital letters matter.
  Kind: investigate.
  Source: review-code 2026-08-31 lane publisher -- open question.

- ✅ [PRESS-0092] **The first publish looked as though it needed more content-creating requests than GitHub allows in an hour; measured, it does not.**
  Not a credentials problem, and no token raises this. The Publisher
  already authenticates (publisher.py sends Authorization: Bearer on every
  request), so the PRIMARY limit is 5,000 requests an hour and is not what
  bites. The SECONDARY limit is, and it is per-account behaviour rather
  than quota.

  MEASURED AGAINST THE DOCUMENTATION (2026-09-04,
  docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api):
  "no more than 80 content-generating requests per minute and no more than
  500 content-generating requests per hour are allowed."

  Against publish()'s own shape: one POST /git/blobs per changed file, then
  one tree, one commit, one reference update. ADR-0002 fixes the first
  publish at roughly 862 files, so about 865 content-creating requests.

  The per-minute cap is already satisfied -- PACE_SECONDS spaces writes a
  second apart, which is 60 a minute against a cap of 80, and matches the
  documentation's own "wait at least one second between each request".

  The hourly cap is not. The budget runs out after roughly eight minutes of
  writing, short by around 365 requests.

  WHY A RETRY DOES NOT RESCUE IT. INV-3 makes the reference update the last
  write, so nothing has been committed when the limit hits: the site is
  correctly unchanged, which is the invariant working. But the blobs
  written are referenced by no commit, and the next attempt computes what
  differs against the repository's tree -- which is still empty of them. So
  the retry re-uploads from the beginning, spends its new budget, and stops
  in the same place. The first publish never completes.

  WHAT WOULD ACTUALLY FIX IT is fewer requests, not more quota. The tree
  endpoint accepts inline content, which would collapse every blob POST
  into the single tree call -- about three content-creating requests for
  the whole first publish. PRESS-0009 4.3 rejected that, and its stated
  reason was re-checked today and still holds: the documentation for
  tree[].content says only "The content you want this file to have. GitHub
  will write this blob out and use that SHA for this entry", and states
  nothing about encoding, size limits or binary support -- which matters
  because photographs are binary. That is now a trade against a first
  publish that cannot finish, which is not the trade that was made.

  ONE RESIDUAL UNCERTAINTY, stated rather than assumed: GitHub does not
  enumerate which endpoints count as content-generating. Blob, tree and
  commit creation are the obvious reading and the conservative one. If
  blob creation is not counted, this item is void -- so establishing that
  is the first step, and it is cheap against a scratch repository.

  SMALLER, SEPARATE: the documentation prescribes exponentially increasing
  waits between retries and an error after a bounded number. PRESS-0046
  gave the retry a fixed wait and a bound; the backoff is not implemented.
  The same page warns that "Continuing to make requests while you are rate
  limited may result in the banning of your integration."
  Approved (2026-09-04): the user agreed to a throwaway GitHub repository
  for step one, on the PRESS-0072 precedent. Step one is unchanged and is
  the cheap decisive one -- establish whether blob creation counts as
  content-generating. If it does not, this item is void. gh is
  authenticated as the main account with repo scope; it still lacks
  delete_repo, so the scratch repository from PRESS-0072 is still there
  and a new one will persist too. Not started.
  Milestone: v0.5.0. Blocks S1 — as designed the first publish cannot
  finish, so the entry never reaches the live site.
  Queued next, chosen by the user 2026-09-08 over the remaining
  test-quality items (PRESS-0087, PRESS-0108, PRESS-0110) and over
  PRESS-0011.

  The reason it was ranked first: as designed the very first publish
  cannot finish, so it blocks the app's headline promise, and it is a
  DESIGN question rather than a bug. Settling it before the Builder and
  the Face are written against it is cheaper than settling it after.

  Nothing has been done on it. This note records the choice so a fresh
  session does not re-derive it.
  Resolved (2026-09-08) by execution against a throwaway private
  repository. The premise is false, and this item is void by its own
  test.

  550 POST git/blobs inside one hour, serial, stopping on the first
  non-2xx: every one 201. That is past both documented thresholds -- 80
  content-generating requests a minute and 500 an hour -- at a sustained
  136 a minute, and no secondary limit fired at any point. So blob
  creation is NOT counted as content-generating. The first publish is
  bounded by the PRIMARY limit of 5,000 instead, which its writes sit
  well inside; the primary counter was watched climbing one per request
  throughout.

  NOT EXECUTED, stated rather than glossed: the run reached 550, not the
  first publish's full write count. Past 500 the documented limit is
  refuted; that the whole first publish completes follows from that
  rather than from a measurement. A further run was refused by this
  machine's own tool policy.

  THE PROPOSED FIX WOULD NOT HAVE WORKED, which is the more useful half.
  The tree endpoint's inline content field was measured the same day:
  handed the base64 text of a PNG it stores that TEXT verbatim rather
  than decoding it, and arbitrary bytes cannot be expressed in a JSON
  string at all. So it carries UTF-8 text only and photographs cannot go
  through it. PRESS-0009 4.3 and 8 rejected it for an unstated encoding;
  the encoding is now measured, and the rejection is firmer than the
  reason originally given.

  ONE OBSERVATION, not acted on: pacing writes a second apart is now
  known to be self-imposed for blobs rather than required, so the first
  publish spends most of its wall clock waiting. Whether to relax it is
  a design call and nobody has made it.

  SEPARATE, rehomed rather than closed with this: the retry still waits
  the same interval each time where GitHub prescribes an exponentially
  increasing one. Filed as PRESS-0113.
  **Layman:** The very first publish asks GitHub to accept more new files in an hour than it will accept, so it would stop part way and never get through.
  Kind: investigate.
  Source: user question 2026-09-04, verified against GitHub's REST documentation the same day.

- ✅ [PRESS-0096] **design.md admits one unknown-outcome case and the Publisher now reaches that state by two routes.**
  docs/design.md section Errors says the unknown-outcome sentence covers
  the reference update being sent and no result coming back, and calls
  that the one case S6 admits.

  PRESS-0009 section 6 reaches the same state by a second route: a server
  error answering that update, which IS a result coming back. PRESS-0046
  established the route and design.md was not amended with it.

  A Face built from design.md reports the site unchanged for a publish
  that may have gone out -- the S6 breach both documents say the design
  exists to prevent.

  PRESS-0009 section 11 names this as another document's gate. design.md
  is gated as an ADR, so the amendment re-arms that gate.
  Milestone: v0.5.0. Blocks S6 — the sign says he is never left unsure
  whether it went out, and the Publisher reaches an unknown-outcome state
  by two routes.
  Resolved (2026-09-11). design.md § Errors names both routes to an
  unknown outcome; gated, loop 13.
  **Layman:** The design document promises the writer a clear answer in a case where the app can no longer give one.
  Kind: doc-fix.
  Source: review-contract 2026-09-05, PRESS-0009 gate loop 2.

- ✅ [PRESS-0099] **Nothing in any contract can remove an entry, though the design says a deleted entry is pruned from the site.**
  The Store's surface is path_for, exists, list_slugs, read, write,
  publish and unpublish. There is no removal call, and the words delete
  and remove appear nowhere in PRESS-0005 except inside the move.

  docs/design.md Where everything sits on disk assumes the act exists:
  content/ is "uploaded, updated, and pruned when he deletes an entry",
  and it says why that matters -- "on the untouchable reading, a deleted
  poem's source text would have stayed on the web forever".

  No roadmap item owns it either; a query for delete returns nothing that
  does. So PRESS-0012 and PRESS-0007 would each have to invent it: either
  a Store call that does not exist, or an unlink on a path composed
  outside the Store, which design.md rule 7 forbids.

  Renaming an entry's slug has the same shape -- write the new, remove the
  old -- and no remove.

  PRESS-0005 9 now names this as a gap rather than a routing, and points
  here. What it needs is a decision: does removal belong to the Store, and
  what happens to a published entry's fetched copy.
  Milestone: v0.5.0. Blocks S9 — no contract can remove an entry, and
  design.md has a deleted entry pruned from the site.
  Decided by the user (2026-09-11): removal belongs to the Store, and a
  deleted entry is moved into a bin in Pressless's own folder rather than
  unlinked, so a deleted draft can be recovered as well as a published
  one. The site loses it on the next publish, because the Builder no
  longer copies it into content/ and the Publisher prunes what it was not
  handed. Lands as amendments to docs/design.md and PRESS-0005.
  Resolved (2026-09-11). move_to_bin moves one file into
  bin/<stamp>/<its relative path> and unlinks nothing (PRESS-0005 INV-14,
  design.md). Built and tested, each Breaks-when route mutation-probed and
  killed. The Face's delete control is PRESS-0012's.
  **Layman:** The app has no way to delete a post, yet the design promises a deleted post disappears from the website.
  Kind: investigate.
  Source: review-contract 2026-09-06 PRESS-0005 loop 2, lane 2.

- ✅ [PRESS-0117] **Every part's failure messages meet the no-paths rule, not just Credentials and Settings.**
  docs/design.md § Logging forbids a credential, an account name or a
  full filesystem path in anything Pressless shows or writes down, and
  puts the obligation on the part that RAISES rather than on the Face.
  That rule was gated and settled 2026-09-08.

  PRESS-0068 item 4 records the rule as applying to credentials.py and
  settings.py. Measured 2026-09-09: store.py, publisher.py and
  insights.py interpolate a path into failure messages too, so the
  surface is every part that raises. A rule stated absolutely and applied
  to two of five modules cannot be read by anyone.

  Four specs pin the path INTO the contract and must be amended before
  the code changes: PRESS-0001 § 4 and its INV-8, PRESS-0002 § 4.3,
  PRESS-0005 and PRESS-0009 INV-10 each say a failure names the path or
  the file. PRESS-0019 pins nothing, so Insights is a code change alone.

  Substitution decided by the user 2026-09-09: name the thing, not where
  it is. An entry is named by its slug, the settings file and the
  credentials file by what they are, a repository by its short name. The
  typed failure carries no hidden path field either -- a path stashed on
  an exception object is PRESS-0087's shape, and the Face's copy and open
  buttons are about the Pressless folder, which the Face knows without
  being told.

  Closes PRESS-0068 item 4, which is that item's last open half.
  Progress (2026-09-09). Publisher, Insights, Credentials and
  Settings now meet the rule; Store, pages and packaging are the
  remainder. PRESS-0001 and PRESS-0002 were amended and gated;
  PRESS-0009 and PRESS-0019 needed no amendment because no clause
  pinned a path.

  The surface was wider than a variable per site. Every OSError site
  leaked twice -- the variable, and the error's own words beside it,
  which quote the path they failed on. `_why` reports strerror alone,
  duplicated per module because INV-1 forbids a shared part.

  Two decisions the gate forced. A shape refusal names the KEY and
  never the value: site_folder is a path and repository is owner/name,
  so quoting what he typed puts both forbidden things into the message
  reporting them. And Credentials names no secret at all -- it is
  handed an opaque account and cannot tell the publishing key from the
  Google sign-in, so it says "that secret" and the Face supplies the
  noun.

  Three tests now hold the rule, each proved red against the shipped
  messages first: tests/test_failure_messages.py walks Publisher and
  Insights, INV-6's walk gained the account and path clauses, and
  ::test_the_notice_names_no_path is INV-8's new fifth row. That last
  one replaced an assertion requiring the path to BE in the notice.

  The gate ran one loop, not two, by user instruction. Eleven verified
  findings, all fixed, none dismissed. No cold read has seen the fixes.
  KNOWN COLLATERAL, unfixed (2026-09-09). Loop 1 fixed PRESS-0001 INV-8's
  claim that "§4.4 names `os.name` as the discriminator". PRESS-0005 states
  the identical sentence about its own §4.5, and PRESS-0001 § 11 says the
  two carry one rule and "Neither document may state it alone" -- so the
  documents now disagree, and the disagreement was introduced by fixing one
  side. store.py ships `_is_windows()`, whose docstring says `os.name`
  cannot be patched because pathlib branches on it, so PRESS-0005 is the
  wrong half. (store.py's `os.name == "nt"` in the rename path is a
  different question and is not this.)

  Not fixed here because correcting it changes what a conformer builds and
  re-arms rule 14's gate on PRESS-0005, which this session had no budget
  for. A lane raised it as collateral it could not verify; the check was
  run afterwards and it holds.

  Also unfixed and smaller: PRESS-0001 § 11 says "§ Build and test's note
  about the one test that does" -- the project CLAUDE.md names three
  archive tests needing PRESSLESS_ARCHIVE, not one. Nothing builds
  differently, so it is a check-doc-facts item rather than a gate one.

  Both belong with this item's remainder -- Store, pages and packaging --
  since fixing PRESS-0005's message rule and this sentence is one gate
  rather than two.
  Resolved (2026-09-11). Store, pages and packaging specs amended and
  gated; every built part now meets the rule. The Store's messages name a
  file by its own name and an entry by its slug, and report an OSError by
  its reason. The Publisher's messages no longer carry repos/<account>/
  <name>, which a review lane found the earlier pass had missed. Held by
  tests/test_failure_messages.py's Store and account walks, each proved
  red first and mutation-probed. Packaging's code does not exist yet; its
  spec now requires the rule. One review round per document, by user
  instruction, so no second cold read has seen the fixes.
  **Layman:** Error messages currently include the folder path on his computer, which names him. They will name the thing that failed instead.
  Kind: review-fix.
  Source: in-session-2026-09-09, widened from PRESS-0068 item 4.
  Lanes: Credentials, Settings, Store, Publisher, Insights.

- ✅ [PRESS-0118] **S6 says nothing of a publish cut short by Pressless itself stopping during the last step.**
  S6's exception covers GitHub taking the last step without confirming
  it, and he is told plainly. If Pressless or his machine stops while
  that request is in flight, the answer goes to nobody and nothing tells
  him on the next launch. PRESS-0009 § 6 covers a stop BEFORE the
  reference update and nothing after it.

  Publishing again is safe either way -- a publish against a site that
  already matches sends nothing -- so no writing is at risk. What is open
  is the promise: widen S6's exception to his own machine stopping, with
  something shown at next launch, or state that such a stop is outside
  S6. That is a decision about a sign of success, so it was surfaced
  rather than fixed inside the gate.
  Decided by the user (2026-09-11): leave it outside S6. S6 says that
  Pressless or his machine stopping during the last step is not covered,
  and that publishing again settles it. No in-progress marker is built.
  Lands as one sentence in docs/discovery.md, which owes a review round.
  Resolved (2026-09-11). S6 in docs/discovery.md now says that Pressless
  or his machine stopping partway through a publish is outside it, and that
  clicking Publish again is safe and settles it (commit dd27683). Its review
  round is docs/reviews/discovery-loop-log.md row 2 (commit 95a55a6). No
  in-progress marker is built, as decided. The flip was missed at the time.
  **Layman:** If Pressless crashes while the last step of a publish is on its way, nothing tells him afterwards whether his site changed.
  Kind: investigate.
  Source: review-contract 2026-09-11 discovery.md loop 1, lane 3.
  Lanes: Publisher, Face.

- ✅ [PRESS-0124] **Four places the design serves only the first writer, decided before setup is built.**
  The user, 2026-09-17: Pressless is built for general users as well
  as the first writer, so no design should cater only for him. Found the
  same day, each NOT yet decided -- ask the user, recommendation first:

  1. design.md rule 9 offers setup only once the Store holds a published
     entry. A fresh install with no imported writing can therefore never
     be set up, and never publish. Recommended: offer setup on an empty
     Store, and move the guard to publishing, which refuses to replace a
     live site from a Store holding no published entry -- the harm rule
     9 exists to stop. Changes design.md rule 9 and PRESS-0021 section
     4.2, NoWriting and INV-5.
  2. PRESS-0021 section 4.5 writes daily_prompt_filter as dailyprompt-*
     on first run, hiding every WordPress Daily Prompt entry for anyone.
     Recommended: first run writes an empty filter, and the Settings page
     offers the filter as an optional field, which the first writer's
     setup fills in. Changes PRESS-0021 sections 4.3 and 4.5.
  3. Import runs only on the maintainer's machine and needs the sibling
     generator's templates, so no general user can bring a WordPress
     blog in. Recommended: file a backlog item for an Import anyone can
     run; leave PRESS-0007 as shipped.
  4. Documents say "he" and "the writer" throughout. Recommended: new
     text addresses any user; existing specs stay as written, since
     rewording them costs a review gate each. The README's "Moving an
     existing blog in" section is worded for a handover to one person and
     should be reworded now.

  1 and 2 amend the accepted PRESS-0021 spec: one review loop, the
  amendment budget.

  Blocker for: PRESS-0021.
  Decided by the user 2026-09-17, each as recommended:
  1. Setup is offered on an empty Store. The guard moves to publishing:
     a publish refuses to replace a live site while the Store holds no
     published entry. That guard is PRESS-0013's to build; design.md
     rule 9 records it.
  2. First run writes an empty Daily Prompt filter. Settings offers the
     filter as an optional field.
  3. A backlog item is filed for an Import anyone can run. PRESS-0007
     stays shipped as it is.
  4. New text addresses any user. Accepted specs stay as written. The
     README's "Moving an existing blog in" section is reworded now.
  Review gate on the amendment, 2026-09-17, raised three more; the user
  decided each as recommended:
  5. An install that never ran Import cannot build: no header, footer,
     navigation, fixed pages or templates. Pressless ships a plain
     starter set (PRESS-0126).
  6. The publish guard refuses only when no published entry would
     remain, counting the entry being published. Binning or
     unpublishing entries, and undo, still publish.
  7. A GitHub repository with no commits may stop setup. Filed to test
     later (PRESS-0127).
  Resolved (2026-09-17): every fork decided and acted on. design.md
  rule 9 and the PRESS-0021 spec amended and gated one loop each
  (commits 6c9609b, 1b01f55); README reworded; PRESS-0125, PRESS-0126
  and PRESS-0127 filed.
  **Layman:** Someone starting Pressless fresh, with no blog to bring in, must be able to set it up and use it too.
  Kind: investigate.
  Source: user-direction-2026-09-17.
  Lanes: Face, Settings, Import.

## 0.3.0 — he writes in Pressless

The editor box, styled as the finished page, with the preview beside it, and one
button that writes, builds and publishes. A word he styles while typing looks
the same on the live site as it did in the box, and an entry he has not finished
is not on the live site. Holds S7, S10.

- ✅ [PRESS-0012] **The editor box, styled as the finished page, with the preview beside it.**
  What he sees is what he gets, because the box renders through the same
  Marks part the Builder uses. Two rendering paths would diverge, and the
  first person to find out would be the writer, after publishing. Claims S10.
  The disk is the truth and nothing is held between requests: he can close
  the app mid-sentence, come back tomorrow, and the draft file is the
  whole of what survives. That is S7 from the writing side.
  Blocked-by: PRESS-0004, PRESS-0005, PRESS-0011.
  Decided by the user (2026-09-13): a preview page gets the site's look from
  a copy of the live assets/ folder that Import writes into Pressless's own
  folder; the Face serves it for previews and it is never published
  (PRESS-0008 section 14).
  Progress (2026-09-17): Import now writes the preview copy of the live
  assets/ folder into Pressless's own folder under the name
  pressless.paths.PREVIEW_ASSETS (PRESS-0007 decision 12). The Face reads
  the name there rather than writing it out, and never publishes the copy.
  Decided by the user (2026-09-17), before the spec:
  1. The preview is the real finished page, built one page at a time so
     it keeps up with typing. Measured the same day: a whole-site preview
     build took 1.4 s here; one render of an entry's words took 3 ms.
     The Builder addition is specified in this item's spec, with a pointer
     from PRESS-0008, so one review covers both.
  2. Editing a published entry saves to a separate working copy. The live
     version is unchanged until he publishes that entry.
  3. In scope: a list of entries, New entry, and title, category and tag
     fields. Deleting an entry and renaming a published one are a separate
     item.
  4. The preview blocks anything from outside his computer, so previews
     never count as visits.
  5. A new entry with no title gets the address untitled, then untitled-2.
  Needs a spec: the working copy's file shape and the Face's file serving
  bind PRESS-0013, PRESS-0014, PRESS-0015 and PRESS-0016.
  Resolved (2026-09-17): shipped to docs/specs/PRESS-0012-editor.md,
  accepted after two review loops (sixteen verified findings, all
  fixed). src/pressless/editor.py, with builder.preview and the Face's
  Reply, add_files and within. All eighteen invariants seen red against
  stubs first; 34 mutations all killed on a test failure. Driven in
  headless Chrome on a throwaway folder: the preview takes the site's
  stylesheet, typing saves into a working copy, a followed outside link
  is refused by frame-src, and leaving mid-sentence saves. Not checked:
  Edge and Chrome on the Windows box, and a page carrying Google's
  script (§ 10's by-hand rows). PRESS-0013 wires the launch.
  **Layman:** He types into a box that already looks like the finished page, so what he sees is what he gets.
  Kind: implement.
  Source: design-2026-08-24 § The parts, § State.
  Lanes: Face.

- ✅ [PRESS-0013] **One button: write, build, publish.**
  The Face owns the order; no lower part calls the next one along. He
  clicks once and within a few minutes it is on the live site, with nobody
  else touching anything. Claims S1.
  When it fails -- no internet, wrong key, GitHub down -- the site is
  unchanged, he is told so in a sentence he understands, and clicking
  Publish again after fixing it works. Claims S6 with PRESS-0011.
  The first publish writes the whole site and is slow; every one after it
  writes a handful of files. Worth saying out loud before he meets it.
  Blocked-by: PRESS-0007, PRESS-0008, PRESS-0009, PRESS-0012.
  Owns a guard from 2026-09-17 (PRESS-0124 fork 1). Setup is now
  offered on an empty install, so publishing carries the check setup
  used to: while the Store holds no published entry, a publish refuses
  and changes nothing on the live site. An empty Store builds a site with
  nothing in it, and publishing that would delete the live one.
  docs/design.md rule 9 records it.
  Corrected 2026-09-17 by the design gate and the user's decision. The
  guard refuses a publish only when no published entry would remain,
  counting the entry being published. A publish that follows binning or
  unpublishing entries, and undo's publish, are not refused. The check
  runs before the build: an install holding no Store does not build an
  empty site, it fails at the build (StoreError on header.html), so the
  earlier note's reason was wrong. This item also opens /setup when a
  launch meets a SettingsError whose key is site_folder (PRESS-0021
  section 4.8).
  Decided by the user (2026-09-17, PRESS-0012 questions): a new entry's
  date is the moment he first publishes it, as WordPress dated his
  entries. This item sets it. It also publishes a working copy of a
  published entry over that entry (PRESS-0012 decision 2).
  Decided by the user (2026-09-17), before the spec:
  1. The Publish button sits on the editor page and publishes the entry
     open there; the rebuilt site carries any other finished change.
  2. A publish that fails puts the entry back as it was in his files: a
     draft stays a draft and a working copy stays waiting. Where the
     outcome is unknown, it stays published and he is told to publish
     again.
  3. On Windows the console window stays, saying to keep it open and to
     close it to stop Pressless (PRESS-0022 decision 4 revisited).
  4. While publishing he sees a plain waiting message; no live file count.
  Needs a spec: the publish sequence binds PRESS-0015's undo, and the
  launch replaces pressless.__main__ under PRESS-0022's contract.
  Resolved (2026-09-17): shipped to docs/specs/PRESS-0013-publish.md,
  accepted after two review loops (seventeen verified findings, all
  fixed; a violent cap, so not gated again as it stands).
  src/pressless/publishing.py, editor.save and editor.LOCK, and a new
  __main__ that serves after the report. All nine invariants seen red
  against stubs first; 17 mutations all killed on a test failure. A
  frozen build's --self-check answers all three lines, so every part
  loads in the bundle. Not checked here: a real publish to GitHub
  through the button, the console window on the Windows box, and the
  page's publish script in a browser (spec section 10's by-hand rows).
  **Layman:** He clicks Publish once and his new entry is on the live site a few minutes later, with nobody else involved.
  Kind: implement.
  Source: design-2026-08-24 § What may depend on what rule 1.
  Lanes: Face.

- ✅ [PRESS-0030] **Nothing says which part builds the preview page.**
  docs/design.md requires the preview show a real page built with the
  change before it is published -- the promise that makes a footer edit
  safe, and it calls that the highest-blast-radius edit in the app. The
  same document has the preview show a photograph's original scaled in the
  browser, which is a Face-rendered view rather than a built page.

  Rule 1 lets the Face call the Builder and rule 2 requires only shared
  Marks, not shared page assembly, so the dependency rules settle neither.

  An implementer who invokes the Builder gets real page furniture and a
  write into the site folder that the next publish then carries. One who
  assembles inside the Face gets originals inline and writes nothing. Only
  the first keeps the real-page promise.

  Filed rather than fixed: choosing between them is a design decision, and
  whether a preview build writes into the site folder changes what publish
  sends.
  Milestone: v0.5.0. Blocks S10 — seeing it before publishing is what the
  preview is for, and no part owns building it.
  Settled 2026-09-11 by derivation, stated to the user and not
  overridden: the Builder builds the preview into a throwaway folder in
  Pressless's own folder. design.md promises a real page built with the
  change, which only the Builder produces, and S7 forbids unfinished work
  in the site folder, which the next publish would carry. No other option
  keeps both. Lands as an amendment to docs/design.md.
  Resolved (2026-09-11). design.md: the Builder builds the preview into a
  preview folder in Pressless's own folder, handed the Face's photograph
  rule; gated, loop 13.
  **Layman:** Before he publishes, Pressless shows him the page. Nobody has decided which part of the app makes that page, and the two answers behave differently.
  Kind: investigate.
  Source: PRESS-0026 design gate 2026-08-27, loop 8, stop condition -- needs a decision.
  Lanes: Face, Builder.

## 0.4.0 — he can undo

The Publisher can fetch back a previous state of the repository, and undo runs
it in one step, ending with the site and his own files agreeing. After a change
that made the site wrong he gets it back the way it was, and can see for himself
that it is back. Holds S9.

- ✅ [PRESS-0010] **The Publisher can fetch back a previous state of the repository.**
  Read a previous commit's files back out of GitHub. On its own this is
  not S9: the Store still holds the text that caused the trouble, so his
  next publish would put it straight back. It is deliberately a capability
  rather than a feature, and PRESS-0015 is the sequence that uses it.
  Blocked-by: PRESS-0009.
  Covered by docs/specs/PRESS-0009-publisher.md (2026-08-26), which is an
  umbrella naming both ids per spec-format section 2. This bullet stays its
  own unit of work and closes with the code that spec governs; nothing about
  its scope moves. Section 4.5 and INV-8 are its half of the contract, and
  the user settled its undo semantics on the same day.
  Progress (2026-08-27): its half of the umbrella contract is under test.
  INV-8's two tests -- test_fetch_previous_names_its_source and
  test_first_commit_has_no_previous_state -- are committed red in
  tests/test_publisher.py, against a stub. fetch_previous is unimplemented.
  Resolved (2026-08-27): fetch_previous ships with PRESS-0009, its umbrella.
  It reads the current commit's FIRST parent -- not the branch's second-newest
  commit, which differs as soon as anything is merged -- writes that state
  under the folder it is handed, and names the sha it fetched. A path prefix
  selects and never strips, matched on segment boundaries, so "content" cannot
  also select "contents.html". INV-8's two tests cover it and both mutations
  aimed at them were killed.
  Still only a capability, as the bullet says: PRESS-0015 is the sequence that
  uses it.
  **Layman:** Reads an earlier version of the site back out of GitHub -- half of what undo needs.
  Kind: implement.
  Source: design-2026-08-24 § What undo actually does.
  Lanes: Publisher.

- ✅ [PRESS-0015] **Undo in one step, ending with the site and his own files agreeing.**
  A revert alone is not enough: the Store would still hold the text that
  caused the trouble, so the site would be right for an hour and wrong
  again without him doing anything wrong. Undo is therefore a sequence the
  Face owns -- fetch the previous state, write its content/ back into the
  Store, rebuild, publish.
  He can see for himself that it is back. Drafts are untouched, since they
  were never in the repository to fetch back, so an unfinished poem can
  never be lost to an undo.
  Offered in the same breath as the edit rather than found later in a
  menu. Claims S9.
  Blocked-by: PRESS-0010, PRESS-0013.
  Surfaced by the design.md gate, loop 15 (2026-09-11), for a decision:
  the state before the writer's first publish is the site today's
  generator built, and it holds no content/ folder. Undoing that first
  publish would demote every imported entry to a draft. Either the first
  publish cannot be undone, or undo does something else when the fetched
  state holds no content/.
  Decided by the user (2026-09-11): the writer's first publish cannot
  be undone. The Face offers no undo for it and says why in one plain
  sentence, so his files and the site always agree. The maintainer is on
  hand for that first publish instead.
  Decided by the user 2026-09-19, for the spec:
  1. A definite failure (GitHub refuses, the build fails) puts his
  files back as they were before Undo, as Publish does. An unknown
  outcome stays undone.
  2. Undo is offered beside the Published message on the editor page
  and as "Undo the last publish" on the front page.
  3. The button always shows. After a first publish, pressing it
  changes nothing and says why in one sentence. No GitHub check
  before showing it.
  4. A saved working copy of an entry Undo demotes is kept; publishing
  it later puts the entry back on the site with his changes.
  Contracts the spec had to honour, listed here before it was written: design.md "What
  undo actually does"; PRESS-0009 sections 3.1, 3.4 and 4.5;
  PRESS-0008 section 4.7; PRESS-0005 publish, unpublish and
  move_to_bin; PRESS-0012 decision 6 (a demoted entry needs a date
  mark); PRESS-0013 sections 4.1 and 4.3 (emptying=True); PRESS-0127
  section 9.
  Spec accepted (2026-09-21): docs/specs/PRESS-0015-undo.md. Status stays
  planned -- the contract exists, the work has not started.

  Two review loops, the spec cap. Thirteen findings verified, thirteen
  fixed, none dismissed and none left in the tail. Loop log in
  docs/reviews/PRESS-0015-undo-loop-log.md.

  The cap was VIOLENT: three of loop 2's four findings landed on text loop
  1 wrote, each anchor checked with git log -S rather than recalled. Per
  review-contract's cap rule the review of this document as it stands ends
  there; it is not re-gated and goes to implementation, which exercises the
  contract against real code.

  Twelve invariants. The two that cost the design: a demoted entry carries
  an Undone mark so publishing it again keeps its date rather than taking
  today's, and publishing._move is widened so a working copy whose Replaces
  names a demoted draft still publishes over it. Both change
  publishing.py, which PRESS-0013 owns; section 11 records it.

  Owed by this item and filed separately: PRESS-0134, the design.md
  amendment for the comments decision.
  Resolved (2026-09-21): built to the accepted spec. New
  `src/pressless/undo.py` runs § 4.3's sequence -- empty the fetch area,
  fetch the previous state, refuse a first publish, read the whole
  fetched state before writing anything, reconcile, publish with
  `emptying=True`, empty the fetch area again however it ends. A definite
  failure runs the reversals recorded so far, in reverse order; an
  `OutcomeUnknown` leaves the Store as undo made it.

  `publishing.py` gained `UNDONE`, `undone_stamp()` and § 4.5's two
  `_move` changes: a marked draft keeps its date and is stripped of the
  mark when published, and a draft whose `Replaces` names a MARKED draft
  publishes over that address with the demoted draft's date. `_Moved.copy`
  is a list, so both drafts are binned at the finish step.
  `__main__._serve` registers `undo.register`; both pages gained the Undo
  button and a shared script (§ 4.6).

  All 12 invariants have the test § 5 names, under those names.
  `tests/test_undo.py` carries nine; INV-3, INV-4 and INV-5 are in
  `tests/test_publishing.py`, being about `_move` rather than the
  sequence. Gate green: 448 passed, 1 skipped.

  **The tests were proved to CATCH, not just to pass.** 19 mutations
  across both modules, every one killed and every one exit 1 -- no false
  kill from an unparseable file. The first pass had FOUR honest
  survivors, all closed rather than noted: nothing failed if the
  template, comment or page restore was skipped entirely, if a superseded
  file was overwritten instead of binned first, or if a kept draft kept a
  `Replaces` naming the entry just put back. INV-6's assertion was the
  worst -- vacuous, because its fixture carried no `Replaces` for the
  clause to strip. Its fixture now carries the case that would refute it.

  § 4.6 checked end to end in a real browser through
  `scripts/by-hand-browser-checks.py`, now 19 checks: both pages carry the
  button, it shows "Putting your site back… this can take a few minutes.
  Keep this page open.", and the reply replaces the box with the Face
  sentence and a link back without reloading.

  One judgement call the spec's § 4.3 table does not state outright. For
  the branch where a DRAFT holds the fetched slug, the forward pass bins
  his draft, and the table's reversal rows would leave `drafts/` short of
  it -- which INV-10 requires to read back equal. The reversal therefore
  also writes his draft back from the value held in memory. That is what
  makes § 4.3's "a file the forward pass binned stays binned, as a spare
  copy of what is now back in place" true: something has to be back in
  place for the binned copy to be spare. Flagged rather than assumed.
  **Layman:** After a change that made the site wrong, one step puts it back -- and he can see that it worked.
  Kind: implement.
  Source: design-2026-08-24 § What undo actually does.
  Lanes: Face.

- ✅ [PRESS-0031] **Undo has no stated answer for an edit made since the last publish.**
  Undo is sourced entirely from the repository: fetch the previous state,
  write its content/ back into the Store, rebuild, publish. Persistence
  keeps one file per entry, renamed over the old one, so no local prior
  version exists.

  fetch_previous reads the current commit's first parent. So for an entry
  edited but not yet published, undo overwrites the unpublished text with
  the state before the last publish -- and the design says an undo deletes
  nothing of his, which is then false for exactly that entry.

  The gate narrowed the recoverability claim to published edits, which is
  what S9 itself is scoped to. What it did not do is decide the behaviour:
  undo could refuse while unpublished edits exist, keep them beside the
  fetched text the way it keeps a fixed page, or warn and proceed.

  Filed rather than fixed: the document cannot state a behaviour nobody
  has chosen.
  Milestone: v0.5.0. Blocks S9 — getting the site back in one step has no
  stated answer for an edit made since the last publish.
  Decided by the user (2026-09-11): undo still goes ahead in one step.
  An entry edited since the last publish keeps his unpublished text as a
  separate draft beside the restored entry, the way a kept fixed page
  sits beside the fetched state, so an undo deletes nothing of his. Lands
  as an amendment to docs/design.md.
  Resolved (2026-09-11). design.md: undo keeps an edit that differs from
  the fetched state -- an entry's as a new draft under a slug the Face
  chooses, any other file's in the bin; gated, loop 13.
  **Layman:** Undo brings the site back to how it was. If he changed something and has not published it yet, nobody has said what undo does to that change.
  Kind: investigate.
  Source: PRESS-0026 design gate 2026-08-27, loop 8, stop condition -- needs a decision.
  Lanes: Face, Store.

- ✅ [PRESS-0134] **The design says a demoted entry's comments move with it, and PRESS-0015 decided they stay.**
  docs/design.md section What undo actually does says an entry's
  comments file follows its entry -- demoted, published, binned or
  renamed with it. PRESS-0015 section 3 decision 8, taken by the user
  2026-09-21, narrows the demoted case: the comments stay filed under the
  entry's own address and are simply not built while it is a draft.

  Both lanes that found it reasoned the same way. A builder reading
  design.md bins the comments file on demotion, so a later republish
  comes back without them. A builder reading PRESS-0015 leaves it alone.

  Not carried into PRESS-0015 by the gate that found it: the rule's home
  is design.md, the change is a decision rather than a correction, and
  design.md is gated as an ADR. PRESS-0015 section 11 records the
  amendment as owed.

  Route: amend the sentence, then re-gate design.md only if the amendment
  changes direction for work still to come -- CLAUDE.md rule 14 decides
  that. Recording what was already decided does not re-arm the gate.
  Resolved (2026-09-21): docs/design.md § What undo actually does now
  says the comments file is filed under the entry's own address and moves
  only when that address does, and that demotion leaves it where it is.
  It cites PRESS-0008 §4.7 for the Builder writing comments for published
  entries only, which is what makes a demoted entry's comments unbuilt
  rather than binned. Checked: the cited line reads "content/comments/
  <slug>.json for every published entry that has one".

  No gate. CLAUDE.md rule 14: the edit does change what a conformer
  reading design.md would build, but the decision it records was already
  cold-reviewed inside PRESS-0015's two loops, and the undo feature is
  built from that spec rather than from design.md. Grey zone goes to No,
  and a wrong No is picked up by the next real gate on this document.
  Decided with the user 2026-09-21.
  **Layman:** One sentence in the design disagrees with what was decided about reader comments when an entry is put back.
  Kind: doc-fix.
  Source: review-contract loop 1 on PRESS-0015, 2026-09-21 -- two lanes.

## 0.5.0 — the rest of the site is his too

The fixed pages are edited in the same box as an entry, with the code behind a
show-me-the-code view. He changes the wording on his About page himself, without
writing an entry to do it. Holds S8.

- ✅ [PRESS-0014] **Editing a fixed page: the words in the same box, the code behind a show-me-the-code view.**
  The plain box shows only the page's visible words and writes them back
  in place, leaving every tag around them byte-for-byte as it was. The
  code view edits the file entire. Neither regenerates the page, so Marks
  is not involved in a fixed page at all and nothing he hand-writes can be
  silently reformatted.
  The box offers no styling on a page -- that is done in the code view,
  where the tags already are. It keeps one honest sentence for him: the
  box changes words, the code view changes anything.
  The same code view edits the header, footer and navigation, which is the
  highest-blast-radius edit in the app. So the preview must show a real
  page built with the change before it is published, and Pressless must
  say plainly that editing a header inside a page is wasted work, because
  the next build overwrites it from the single copy.
  Claims S8.
  Blocked-by: PRESS-0006, PRESS-0012, PRESS-0013.
  Spec accepted (2026-09-25): docs/specs/PRESS-0014-fixed-pages.md.
  The user's four calls: changes wait in a copy until he publishes that
  page; one box with fixed paragraphs; furniture previews on the home
  page with a picker; a warning when text lands between the markers.
  Gated for two loops, the spec cap: twelve verified, twelve fixed,
  none in the tail. Next: build it test-first, from section 5.
  Shipped (2026-09-25), test-first from section 5. All sixteen tests
  were seen failing against stubs, then passing. One mutation per route
  each Breaks-when names: 26 mutations, every one caught, every one
  parsed. INV-15 has no mutation to try: the Face offers only add_page
  for a route that saves. Two points the spec left open: the picker spells
  the newest entry as show=_newest, which no page name can hold; and a
  missing page raises EntryNotFound. The box treats every blank line as a
  paragraph break, as section 4.2 says, so an extra blank line is refused
  with the hint. By-hand rows are in PRESS-0133.
  **Layman:** He can change the wording on his About page himself, and open the page's own code when he wants to.
  Kind: implement.
  Source: design-2026-08-24 § Where the fixed pages live.
  Lanes: Face, Store.

- ✅ [PRESS-0135] **A full code review before the 0.5.0 milestone ships.**
  Decided by the user 2026-09-21: a code review runs just before the
  0.5.0 milestone ships. Concretely that is after PRESS-0015 and
  PRESS-0014 are built.

  Why it is worth a whole pass rather than a diff review. The only
  review-code sweep on record ran 2026-08-31. Every source module has
  changed since, and four did not exist then at all -- face.py appeared
  2026-09-11, and publishing.py, editor.py and setup.py all appeared
  2026-09-17. So the milestones that shipped in 0.1.1 and 0.1.2 (Publish,
  the editor, Setup) are precisely the code no cold reviewer has ever
  read. Measured with git log --diff-filter=A on each module.

  Route: review-code, a lane per subsystem, each briefed against the
  specs that subsystem is bound by. Not /code-review, which takes a diff
  or one PR.

  Worth handing the session that runs it: the archive tests need
  PRESSLESS_ARCHIVE, and two of them also need PRESSLESS_GENERATOR, or a
  green run proves less than it looks; docs/reviews/ is review run state
  rather than subject, so it belongs in exclude_glob; and PRESS-0133's
  by-hand checks are delivery gaps rather than code-review findings.

  Note on the version: the user said "v0.5.0", and 0.5.0 is a ROADMAP
  MILESTONE rather than a release number. Feature work on the 0.x line
  ships as a PATCH here -- the 0.2.0 and 0.3.0 milestones went out inside
  0.1.1 and 0.1.2. Confirm which number cut-release is given when the
  time comes.
  Decided by the user 2026-09-25: the release carrying the 0.5.0
  milestone is numbered 0.1.3. Also decided: the user's own steps come as
  one batch before tagging. They make the signing key
  (scripts/make-signing-key.py), paste its line into update_key.TRUSTED
  and set ants.pressless.signingKey, then run the PRESS-0133 by-hand
  checks. Ask before tagging.
  Shipped 2026-09-26. review-code ran ten cold lanes, one per
  subsystem, each briefed against its specs (about 1.66M tokens):
  0 Critical, 3 High, 37 Medium, about 58 Low. Every High and Medium
  has a disposition: 25 fixed test-first in commits 694a2df to f4ba32b,
  each new test red on the old code; 15 queued as PRESS-0151 to
  PRESS-0161 because each changes a spec or rests on a decision. The
  Windows claims were confirmed on the Windows box before fixing. Lows
  are PRESS-0162. Full gate after the batch: 533 passed, 1 skipped.
  **Layman:** Someone reads the whole codebase with fresh eyes before the next big step, because a lot of it has never been read that way.
  Kind: review-fix.
  Source: user-decision-2026-09-21.

- ✅ [PRESS-0023] **Pressless updates itself, and installs nothing it cannot prove we signed.**
  Asked for by the user 2026-08-25. Modelled on the sibling project
  finbreak, which ships this and has already paid for the mistakes: read
  `tests/features/auto_update/spec.md` there before designing anything, and
  the modules it names under `src/finbreak/services/`.

  What to carry across, and why each one is not optional:

  The download is verified against an Ed25519 signature before it is
  installed, and a tampered blob or signature installs nothing. An updater
  without this is a way to run someone else's code on his machine. The
  private key never enters the repository, and a test scans for one.

  Network access lives in a single module, with a test that fails if any
  other module imports a network library. The design already forbids Marks
  and the Builder from touching the network; this is how that stays true
  once an updater exists.

  On Linux the AppImage is swapped in place, staging the temporary file on
  the same filesystem so the replace is atomic. finbreak finds the running
  AppImage through the `APPIMAGE` environment variable -- which is also the
  answer PRESS-0022 needs, and it is now sourced rather than assumed.

  The relaunch spawns a detached process and exits; it must not re-exec in
  place. finbreak hit exactly that bug between two releases and the app
  closed without reopening.

  Windows cannot overwrite its own running program, so the swap happens
  out of process after Pressless exits. Our Windows build is an extracted
  folder rather than one file, so what gets replaced differs from
  finbreak's and the shape needs deciding.

  A failed check is silent and changes nothing. A failed verification is
  shown, in the three-part form the design requires, and leaves the
  installed version alone.

  Two things are open and are not decided here: whether updating is on by
  default -- finbreak's is off, and its user is technical, which he is not
  -- and what he is offered besides Update now.

  Blocked-by: PRESS-0022.
  Milestone: v0.5.0. It rides with the Publisher and the one button,
  because that is when he starts using Pressless daily and a fix needs a
  way to reach him. The hop from v0.1.0 to v0.5.0 is therefore the one
  download he still does by hand, and every hop after it is automatic.
  Recorded here rather than in the Milestones section because that
  section's intro is store-owned prose and no verb amends it -- so its
  sentence naming the item count was already stale when this item was
  filed, and could not be corrected. Filed as Ants MCP feedback.
  Lessons from finbreak's own session (2026-09-25), to design against.
  Ids are finbreak's (FIBR-).

  Relaunch. A detached waiter polls until the old process is gone
  (about 60s cap), then starts the new one; spawn-and-exit raced the
  teardown (FIBR-0107). Keep a relaunch log from day one. Restore
  LD_LIBRARY_PATH and LD_PRELOAD from their _ORIG copies before
  spawning, or the waiter loads the bundle's libraries (FIBR-0122). Pass
  the install path as an argument, never spliced into script text
  (FIBR-0327). A relaunch fix proves out only on the update AFTER the
  one that ships it.

  Download. Every redirect hop must be https (FIBR-0167). Install
  exactly the bytes verified: write the verified buffer to a fresh temp
  (FIBR-0170). Check Content-Length first, so a short download reads
  as "ended early", not as tampering. A single-instance guard stops a
  relaunch racing a manual start (FIBR-0189).

  Windows. finbreak is one file; ours is one folder. Its helper is a
  detached powershell.exe from %SystemRoot%. It waits on the IMAGE PATH,
  not a PID (FIBR-0131), and swaps with Move-Item retries. finbreak's
  suggestion for a folder, not proven: wait on any process whose image
  is under the folder, swap by directory rename with rollback, and sign
  an archive or a per-file manifest.

  Signing. A raw Ed25519 public key in one module. A per-asset .sig
  verified before install. CI never signs: the release script signs
  locally, then verifies against the committed key and refuses to
  attach on failure. After upload, read the asset list back
  (FIBR-0275). Require the CI run's commit to equal the tag's
  (FIBR-0318). The private-key test should match
  `BEGIN [A-Z ]*PRIVATE KEY`; finbreak's matches one spelling only.

  Decide early; open in finbreak: anti-rollback, since a signature
  covers bytes, not the version (FIBR-0169); a signing-key rotation
  stranding installed updaters (FIBR-0301).
  One more from finbreak (FIBR-0355, 2026-09-25): the private-key scan
  reads every tracked file, prose included, and finbreak's caught its
  own roadmap note quoting a key header. Describe a header in words;
  never spell one out, here or in a spec or a test fixture. Build the
  test's marker at run time, so the test does not match itself.
  Progress (2026-09-25): the user decided the two open calls. Updating
  is on by default and can be turned off; the offer is Update now, Later
  and Skip this version. Spec docs/specs/PRESS-0023-self-update.md
  accepted after two review loops, every finding fixed. Build next,
  test-first.
  Built 2026-09-25, test-first: every test in section 10 seen red
  against stubs, then green. One mutation per route in each invariant's
  Breaks-when, 42 in all: every one killed on an assertion. Two survived
  at first (INV-9, INV-14) because their tests read only the end state;
  both now watch the moment that matters. Gate: 492 passed, 1 skipped
  (the built-artefact test, as before).

  Found while building: a Windows desktop's default script policy is
  Restricted (read on the Windows box), so the spec's -File alone would
  never have run the helper; -ExecutionPolicy Bypass added and recorded
  in section 4.7. The Windows helper script ran on the Windows box
  against dummy folders: swapped, replaced the batch file, relaunched it,
  and cleaned up. FIBR-0320 does not apply: a live onedir AppImage runs
  Python in one process.

  Before any release: the maintainer makes the key
  (scripts/make-signing-key.py), pastes the public line into
  update_key.TRUSTED and sets ants.pressless.signingKey. Until then
  TRUSTED is empty and nothing is offered (INV-3). The two-cycle check
  on each system is a PRESS-0133 row.
  Packaged check 2026-09-25, on that local AppImage: --self-check
  loads every part (cryptography and certifi are in the bundle); the
  start-up check reached GitHub over TLS and logged "stopped at step
  3" (0.1.2 is not newer than itself); a second start printed "already
  running" and exited 3. The swap and relaunch still need the two-cycle
  release check.
  **Layman:** Pressless tells him when there is a newer version and installs it for him, so he never has to download anything again.
  Kind: feature.
  Source: user-request-2026-08-25.

- ✅ [PRESS-0136] **The Milestones intro is rewritten to the sign-of-success mapping alone.**
  Three claims in that intro are false, and they disagree with the
  section headings a reader sees first.

  1. "Every one of the 22 items above belongs to exactly one milestone
     below." The roadmap holds 135 items (roadmap_query, 2026-09-21).
  2. It names three milestones -- v0.1.0, v0.5.0, v1.0.0 -- and assigns
     ids to each by hand. The `##` headings run 0.1.0, 0.2.0, 0.3.0,
     0.4.0, 0.5.0, 0.6.0, 0.7.0, 1.0.0.
  3. Its v0.5.0 is "he publishes without a phone call" and holds
     PRESS-0015. The heading for 0.5.0 is "the rest of the site is his
     too", and PRESS-0015 sits under 0.4.0 -- "he can undo".

  So a reader asking which milestone PRESS-0015 belongs to gets two
  answers depending on where they look.

  What is still true and should survive any rewrite: a version number
  here says which of the eleven signs of success hold, not how many
  items are done, and `docs/discovery.md` § Signs it is working owns
  S1-S11. The per-milestone S-mappings are the part worth keeping.

  Why it sat: the intro was unamendable by any verb when it was written,
  and a hand edit to ROADMAP.md is discarded by the next render.
  `roadmap_log op:"set_intro"` (ANTS-4949) closes that -- verified
  2026-09-21 by a dry run reporting `replaced_intro_chars: 1981`. So
  this is now fixable, which is why it is filed rather than endured.

  Route: rewrite the intro through `op:"set_intro"`, dropping the item
  count and the hand-kept id lists entirely -- both go stale by
  construction, and the section headings plus each item's own section
  already carry the mapping. Keep the S1-S11 assignment per milestone
  and the ADR-0004 note about CI building every release.
  Rescoped (2026-09-21). The re-sectioning that put every open item under
  the version heading naming the release it reaches supersedes the other
  half of this item: the item count and the hand-kept id lists are gone
  from the scope, because the headings and each item's own section now
  carry the mapping. What is left is the part worth keeping -- which of
  the eleven signs of success each version makes true, per
  `docs/discovery.md` § Signs it is working -- plus the note that CI
  builds every release. Route unchanged: `roadmap_log op:"set_intro"`.
  Resolved (2026-09-21): rewritten through `op:"set_intro"`. The item
  count and the hand-kept id lists are gone — each heading's own items are
  its list. What is left is the S1-S11 assignment per heading, re-derived
  from the items each heading actually holds rather than carried over from
  the abandoned three-milestone scheme, plus the ADR-0004 note on CI
  building every release. The eleven are accounted for exactly once:
  S2, S3, S4 at 0.1.0; S5, S6 at 0.2.0; S1, S7, S10 at 0.3.0; S9 at
  0.4.0; S8 at 0.5.0; S11 at 0.7.0. 0.6.0, 0.8.0 and 0.9.0 name none, and
  say so. The intro now also says all eleven hold from 0.7.0, so what
  1.0.0 adds is the format promise — which is PRESS-0138.
  **Layman:** The summary at the bottom of the roadmap describes a plan the rest of the roadmap no longer follows.
  Kind: doc-fix.
  Source: in-session-2026-09-21, found while confirming roadmap_log op:set_intro.

- ✅ [PRESS-0139] **Seven test-review findings were recorded and never filed.**
  PRESS-0075's review filed PRESS-0106 to PRESS-0110 from its lanes.
  These are the rest. Each was checked against the current tests on
  2026-09-25 and is still as the review describes.

  1. tests/test_store_extras_archive.py -- the contact-details test
     claims to fail on a widened `Comment`. It cannot: `_comment` fills
     six named fields, so a new field stays empty. The field-name check
     is test_store_extras.py's. PRESS-0006 section 10 repeats the claim.
     Fix: say what the archive run does prove -- no contact value the
     export holds reaches the six fields a comment carries.
  2. tests/test_store_archive.py -- `LEGAL_SLUG` omits the Store's
     reserved device names, so a slug `nul` passes a test named "slugs
     the Store can hold". Fix: ask `store.path_for`.
  3. tests/test_marks_archive.py -- the header says the `render_body`
     classification lives in the sibling workspace; `_raw_text_only`
     re-implements it here. Fix: the header says which half is local.
  4. tests/test_publisher.py -- the header still says the stub raises
     `NotImplementedError`. Fix: the header.
  5. tests/test_publisher.py -- `assert retried_once.waits` is true from
     pacing alone. The behaviour is covered elsewhere. Fix: assert the
     hint's own wait.
  6. `_snapshot` in test_store.py and test_store_extras.py keeps files
     only, so a path function that makes a folder is unseen. Fix: keep
     folders too.
  7. tests/test_settings.py INV-7 phase 2 has no guard that the watch
     fired, and a parent search by `Path.exists` records nothing. Fix:
     the guard, and watch `os.stat`.

  Not carried: the round trip leaving out `extra` (lane 5, LOW).
  PRESS-0060 ruled ADR-0001's keep-unknown-fields promise is about the
  marks parser, and the archive fixture builds no extra fields.
  Resolved (2026-09-25): all seven, as the fix lines say. Each
  strengthened check was seen red against a mutation breaking its rule:
  the hint wait removed (item 5), `html_path_for` making its folder
  eagerly (item 6), and `load` probing the parent folder with
  `Path.exists` (item 7). Item 2 was run against the real export, and
  the new check refuses `nul` and `com1` where the old copy accepted
  them. Items 1, 3 and 4 correct claims. Item 3's comparison was made
  against the generator's own `render_body`. Gate green: 448 passed,
  1 skipped.
  **Layman:** A few tests claim to check more than they can, or carry stale notes, and one test's description promises a protection it cannot give.
  Kind: test.
  Source: review residue 2026-09-25, from docs/reviews/PRESS-0075-test-review-2026-09-07.md.
  Lanes: tests.

- ✅ [PRESS-0140] **The undo spec leaves out a reversal the undo code performs.**
  When a draft holds the slug the fetched state publishes, the forward
  pass bins that draft. On a failure, `undo.py::_restore_over_draft`
  writes it back. docs/specs/PRESS-0015-undo.md section 4.3 step 5's
  reversal table has no row for this, and its prose says a file the
  forward pass binned stays binned. PRESS-0015's Resolved note flagged
  it and nothing routed it.

  Route: write-spec step 8. The code exists and is tested, so the
  amendment records what was built and re-arms no gate (CLAUDE.md rule
  14). An implementation row goes in the loop log.
  Resolved (2026-09-25): one row in section 4.3 step 5's table --
  binned a draft to free its slug, reversed by writing the remembered
  draft back. The prose beside it already holds: the binned file does
  stay binned, as a spare copy. INV-10's test covers the case with its
  `tideline` draft. An implementation row, 2-impl, is in the loop log.
  **Layman:** The written plan for Undo misses one step the finished Undo really does, so anyone rebuilding it from the plan would lose a draft on a failure.
  Kind: doc-fix.
  Source: review residue 2026-09-25, from PRESS-0015's own Resolved note.
  Lanes: Face.

- ✅ [PRESS-0142] **The Linux AppImage verifies GitHub's and Google's certificates on any distribution.**
  Measured 2026-09-25: the released v0.1.2 AppImage bundles a libcrypto
  whose OPENSSLDIR is /usr/lib/ssl (strings over the extracted
  _internal/libcrypto.so.3). openSUSE has no such directory, and the
  bundle carries no certifi. So publisher.py and insights.py, which use
  urllib's default TLS context, very likely fail certificate checks from
  the AppImage here. Not yet proven by a live publish from the AppImage.
  finbreak shipped the same bug and fixed it with certifi
  (update_fetch.py::_ssl_context there). PRESS-0023 section 4.5 already
  builds its own certifi context and names this item's scope as out of
  it (section 9). Prove it first with a packaged run, then fix. Add a
  row to the PRESS-0133 by-hand checks.
  Proven 2026-09-25 with the released v0.1.2 AppImage on this openSUSE
  machine. Setup was posted a fake key for a public repository. As
  shipped: "Pressless could not reach GitHub" (publisher.Unreachable).
  The same run with SSL_CERT_FILE=/etc/ssl/ca-bundle.pem: "GitHub would
  not accept your publishing key" (publisher.Refused, the 401). The
  same request from source: HTTP 401. So the bundled OpenSSL finds no
  certificates here, and Publish and Insights both fail from the
  AppImage. The proof row for PRESS-0133 is now this probe, repeatable
  with any fake key. User decision 2026-09-25: fix it right after
  PRESS-0023.
  Shipped 2026-09-25 (dd7d442): publisher and insights build their TLS
  context from certifi.where(), as the Updater does. Proven on an
  AppImage built locally from that commit with the release's pinned
  tools, on openSUSE: the fake-key Setup probe now answers "GitHub would
  not accept your publishing key" (the 401), where v0.1.2 answered
  "could not reach GitHub". test_certificates covers all three clients.
  **Layman:** Publishing and the dashboard work from the Linux download on every kind of Linux, not only the kind it was built on.
  Kind: fix.
  Source: in-session-2026-09-25 PRESS-0023 spec research.
  Lanes: publisher, insights, packaging.

- ✅ [PRESS-0143] **The words box forgives an extra blank line between paragraphs.**
  Decided by the user 2026-09-25. put_words splits the box on every
  empty line, so two blank lines in a row make an empty paragraph and
  the save is refused as PiecesChanged. A run of blank lines becomes
  one gap, and an empty part is dropped.

  Side effect, accepted: a paragraph emptied in the box is then always
  refused, where today it slips through as an empty paragraph when only
  one blank line surrounds it. That matches PRESS-0014 scope decision 2.

  Changes PRESS-0014 section 4.2 step 2, so it re-arms that spec's gate.
  Shipped 2026-09-25. put_words drops every empty part. PRESS-0014's
  review gate re-ran (loop 3) and converged with no edit to the spec.
  test_a_changed_paragraph_count_writes_nothing holds both cases; the
  old end-only drop was restored as a mutation and killed.
  **Layman:** Leaving an extra empty line between paragraphs in the words box no longer stops the page saving.
  Kind: enhancement.
  Source: user-decision-2026-09-25 PRESS-0014 open question.
  Lanes: page_editor.

- ✅ [PRESS-0144] **An unknown publish outcome says when a page's waiting copy was left.**
  PRESS-0014 section 4.7 step 5 runs on an OutcomeUnknown too, and says
  the reply notes a waiting copy that could not be binned. page_editor's
  _publish calls finish() on that path and drops its answer, so the
  note shows only after a publish that succeeded. The page then says
  "changes not on your site yet" with no word about the copy.
  Shipped 2026-09-25. The unknown path now adds its own notice, which
  does not claim the changes were published.
  test_a_copy_left_behind_is_said covers both paths; dropping the note
  and reusing the success wording were each killed. The notice's
  second part is still wrong on both paths: PRESS-0145.
  **Layman:** If Pressless cannot tell whether a page went live and also cannot tidy away its saved changes, it now says so.
  Kind: review-fix.
  Source: review-contract 2026-09-25 PRESS-0014 loop 3.
  Lanes: page_editor.

- ✅ [PRESS-0145] **A notice after a publish no longer says his site has not changed.**
  face.render_notices gives every notice the same second part,
  Site.UNCHANGED ("Your site has not changed."). page_editor's kept-copy
  notice follows a publish that succeeded, so its reply reads "Your
  changes were published ..." and then "Your site has not changed." The
  PRESS-0144 notice follows an unknown outcome, where the true second
  part is PRESS-0011's UNKNOWN wording.

  A notice carrying its own Site changes PRESS-0011 section 4.4, so this
  costs a review gate on that spec. Check every notice source
  (StoreNotice, SettingsNotice, page_editor's) for which Site is true.
  Shipped 2026-09-25. PRESS-0011 amended and gated (loop-log rows 2
  and 3, cap reached, empty tail): Site.UPDATED, a Notice carrying its
  own site part, render_notices taking either. The kept-copy notices
  in publishing.py and page_editor.py now say "Your site has been
  updated." after success and the unknown sentence after
  OutcomeUnknown. Tests: test_face INV-6 and INV-8 gain Notice cases;
  test_publishing and test_page_editor test_a_copy_left_behind_is_said
  check each caller's site part. Five mutations, all killed.

  Correction to PRESS-0011 loop-log row 3, which is not edited: it says
  one of its two findings landed inside the armed change's span.
  Neither did. Both, the cookie rule and the page-raises row, lie
  outside what 47cb4c0 changed; the share is 0 of 2.

  Publish's own unknown-outcome path is PRESS-0147.
  **Layman:** After publishing a page, Pressless can show "your changes were published" beside "your site has not changed"; only one of those can be true.
  Kind: fix.
  Source: in-session-2026-09-25 while building PRESS-0144.
  Lanes: face, page_editor.

- ✅ [PRESS-0146] **The Linux AppImage opens his browser and his folder on any distribution.**
  Measured 2026-09-25 with the released v0.1.2 AppImage on openSUSE.
  PyInstaller's bootloader points LD_LIBRARY_PATH at the bundle's
  _internal, with no LD_LIBRARY_PATH_ORIG when none was set. Every
  program Pressless starts inherits it. /bin/sh here is bash, which then
  loads the bundle's libreadline and dies: "symbol lookup error: /bin/sh:
  undefined symbol: rl_full_quoting_desired". A BROWSER script recorded
  nothing until wrapped in env -u LD_LIBRARY_PATH.

  webbrowser tries /usr/bin/firefox first here, and it and xdg-open are
  both sh scripts. webbrowser counts a launcher that started as success,
  so the link is not printed either: he sees only "Pressless is
  running". The Open folder button (face._open_folder) is the same path.
  CI builds and runs on Ubuntu, where /bin/sh is dash, so nothing there
  could see it.

  Fix: on a frozen Linux run, restore LD_LIBRARY_PATH and LD_PRELOAD in
  os.environ from their _ORIG copies, dropping each where there is none,
  before anything is started. The loader read the variable at exec, so
  the running process keeps its libraries. Add a row to PRESS-0133: the
  double-click opens a browser from the AppImage on openSUSE.
  Shipped 2026-09-25 as __main__._unbundle_environment, run first in
  main() on a frozen non-Windows run.
  test_programs_it_starts_do_not_load_the_bundle holds both the _ORIG
  and the no-_ORIG case for both variables; removing the call, keeping
  the variable without an _ORIG, and dropping LD_PRELOAD were each
  killed. Not yet seen in a built AppImage: that is a PRESS-0133 row.
  Proven 2026-09-25 on a locally built AppImage (same build as
  PRESS-0142's proof), openSUSE: a plain #!/bin/sh BROWSER script ran
  and recorded the link, with no env wrapper. v0.1.2 crashed on it.
  **Layman:** On some kinds of Linux the downloaded Pressless starts but never opens the browser, so he sees nothing to click; this makes it open.
  Kind: fix.
  Source: in-session-2026-09-25 measuring FIBR-0320 against a packaged run.
  Lanes: main, face, packaging.

## 0.6.0 — pictures and helpers

Photographs from the picture mark through to the web-sized copy, a list of
templates to start something new from, and a cheat sheet generated from the same
table the app parses with. This version adds no sign of success. It is the one
that makes daily use pleasant rather than merely possible.

- ✅ [PRESS-0016] **Photographs, from the picture mark to the web-sized copy.**
  A picture mark naming the file, with an optional caption, so the cheat
  sheet generates it like every other mark.
  The Store keeps the original in Pressless's own folder, never in the
  site folder: originals are never modified and never published, and the
  existing ones would not fit under GitHub Pages' size limit anyway. The
  Builder writes the web-sized copy and owns its naming rule; Marks
  renders the address from that rule without touching a disk.
  The preview shows the original scaled in the browser, so a photograph in
  an unbuilt draft is visible at once rather than a broken image. That is
  what S10 asks for.
  Pillow is already proven by resize.py in the sibling workspace.
  Blocked-by: PRESS-0004, PRESS-0008, PRESS-0012.
  Decided by the user 2026-09-27: an Add a photograph button in the
  editor opens the file picker; Pressless keeps the original and puts the
  picture mark in the box where he was typing. A name already taken by a
  different photograph keeps both, the new one as name-2. A photograph an
  entry names that Pressless does not have is flagged in the editor as he
  writes; a press still stops on it. Already built before this item:
  the mark, the Store's place for originals, the Builder's web copy and
  the preview's /originals/ address. What is left is adding one, its
  name rule, and the missing-photograph note.
  Decision (user, 2026-09-29): no spec and no review rounds. Most of it is built; the naming rule
  and keep-both (name-2) go in this bullet and are locked by tests.
  Resolved (2026-09-29): src/pressless/photographs.py, the editor's Add a
  photograph button, builder.photograph_format.
  The naming rule, held by tests/test_photographs.py in place of a spec:
  the chosen file's name, lower-cased, ASCII-folded, reduced to a-z, 0-9,
  `_` and `-`, at most 60 characters, "photograph" where nothing is left;
  the ending is the one its format is served under (.jpg/.jpeg, .png,
  .webp, .gif), replaced where it lies. A name holding a different
  photograph gives name-2, name-3; a device name (con.jpg) skips to
  con-2.jpg; the same bytes added twice keep one file. Refused on adding:
  anything web_copy would refuse, and a file whose frames do not all
  decode. Checked: tests/test_photographs.py, a mutant per rule all killed (a
  survivor showed a cut-off GIF passing; every frame is now decoded),
  headless-Chrome rows
  in scripts/by-hand-browser-checks.py. Linux only; Windows and Edge are
  PRESS-0133's hand checks.
  **Layman:** He can put a photograph in an entry, and it is shrunk for the web without his originals ever being touched.
  Kind: feature.
  Source: design-2026-08-24 § Where photographs live.
  Lanes: Marks, Store, Builder, Face.

- ✅ [PRESS-0017] **Starting something new picks from a list of templates.**
  A poem, a lyric with verses, an entry built around one photograph, a
  plain journal entry. Picking one copies its text into a new draft.
  Templates are Store files in the same marks as everything else, so he
  edits one in the same box and adds his own. Nothing in the parts changes
  to support them, which is the test that this is the right shape rather
  than a feature.
  They retire COPY-ME-new-page.html as a way of working. The file itself
  stays on the site: it is untouchable, so the Publisher never removes it.
  Blocked-by: PRESS-0006, PRESS-0012.
  Resolved 2026-09-27: docs/specs/PRESS-0017-templates.md accepted
  after two review loops (five findings, all fixed), then built in
  src/pressless/templates.py and the editor's New form. Tests lock INV-1
  to INV-6; a headless-Chrome row picks the poem. Not yet usable: the
  photograph starter, until PRESS-0016 can put an original in the Store.
  Not checked: Edge.
  **Layman:** New entries start from a shape he chooses -- a poem, a lyric, an entry around a photograph -- rather than an empty box.
  Kind: feature.
  Source: design-2026-08-24 § A template is an entry he never publishes.
  Lanes: Store, Face.

- ✅ [PRESS-0018] **The cheat sheet is generated from the same table the app parses with.**
  The in-app panel and the printable page, both generated from Marks' one
  table. Neither is written by hand: a hand-written card drifts the first
  time a mark changes, and then it teaches him something that does not
  work.
  Blocked-by: PRESS-0004, PRESS-0011.
  Resolved 2026-09-27: src/pressless/cheatsheet.py builds the panel
  below the editor's box and the printable page at /cheat-sheet from
  marks.MARKS. No spec (spec-format.md section 1 skip case). Tests in
  tests/test_cheatsheet.py and test_editor.py; three headless-Chrome rows
  in scripts/by-hand-browser-checks.py pass. Not checked: Edge, and
  printing to paper.
  **Layman:** The card telling him how to write bold or a colour is made from the app's own rules, so it can never be out of date.
  Kind: implement.
  Source: design-2026-08-24 § Where the cheat sheet comes from.
  Lanes: Marks, Face.

- ✅ [PRESS-0123] **A mark carries a value Pressless works out when he publishes.**
  Asked for by the user 2026-09-17: some values on the site are
  calculated from a formula, so he needs a way to define them.

  Decided by the user the same day:
  1. Ready-made calculations, not a formula language. Pressless offers a
     short menu of sums it already knows -- a span of years since a
     date, how many entries are published -- and he names one and uses
     the name.
  2. Worked out when he publishes. The built page holds plain text, so
     it works for every reader and carries no script. The cost he
     accepted: a value that moves with the calendar changes only on his
     next publish.
  3. In his entries only. Fixed pages and the page furniture are
     published exactly as written (docs/design.md), and changing that is
     not part of this item.

  Still open, for the spec: the mark's spelling, which the cheat sheet
  (PRESS-0018) binds to; where his named values are kept -- they shape
  the site, which points at the Store rather than Settings; and the
  menu's first members. Marks touches no disk and no clock (design
  rule 3), so the Builder works a value out and hands it in, the way it
  hands in the photograph naming rule. The preview must show the same
  value the build would (S10, design rule 2).

  His real example has not been given yet. Ask for it before the spec
  is written.
  Example given by the user (2026-09-18). The writer makes music and now
  music videos. He wants a mark such as <music_total> that writes how
  many songs he has, and the same for his music videos. The count comes
  from Spotify, YouTube, Amazon Music or Apple Music. It is a variable
  rather than a formula; the user's view is that more variables make
  formulas likelier to be wanted. The sources are the ones PRESS-0080
  asks about and PRESS-0081 to PRESS-0084 would read, so this depends on
  what PRESS-0080 finds.
  Decided by the user 2026-09-27: ship the mark with the date and count
  calculations in 0.6.0; music counts join the menu once PRESS-0080 finds
  how to read them. The writer's real example is still needed for the spec.
  Resolved (2026-09-29): user decisions that day -- years since a date
  is the first calculation, and the date is typed in the mark:
  {years_since: 2010-01-01}. Spec docs/specs/PRESS-0123-worked-out-values.md,
  gated for one loop (six verified, six fixed); it amends PRESS-0004,
  0008, 0012 and 0014 by pointer. Built with every part mutation-checked;
  gate green and the archive tests pass. Music counts still join the menu
  once PRESS-0080 finds how to read them.
  **Layman:** He can write something like "years since" into an entry, and the published page shows the number worked out for him.
  Kind: feature.
  Source: user-request-2026-09-17.
  Lanes: Marks, Builder, Store, Face.

- ✅ [PRESS-0128] **Throwing away an entry.**
  Split off PRESS-0012 by the user's scope decision (2026-09-17). The
  Store already moves anything it deletes to the bin (PRESS-0099), and
  docs/design.md says renaming writes the new file and bins the old one.
  What is not decided: what he is told before a published entry's address
  changes, since links people shared stop working.
  Blocked-by: PRESS-0012.
  Decided by the user 2026-09-27: changing a published entry's address
  warns first, then leaves a small page at the old address that forwards
  readers to the new one.
  Decided by the user 2026-09-27: binning a published entry moves it to
  the bin at once, and it leaves the site at the next press, like any
  other change; undo can bring it back.
  Split (user, 2026-09-29): changing a published entry's address,
  with the forwarding page, is now PRESS-0182, which gets a spec. This
  item keeps throwing an entry away, built with no spec: the bin, the
  next press and undo already exist, so it is one button on them.
  Shipped (2026-09-29), no spec, as the user chose. POST /throw in
  editor.py bins the entry the window shows. That is a draft, or a
  published entry and any working copy of it, with its comments file.
  The published file goes first. A stale window, or a published page
  whose entry has gained a working copy, throws nothing away. The button
  asks first, and says so when the entry is on the site. Held by three
  tests in tests/test_editor.py and one in tests/test_undo.py, which
  proves undo brings a thrown entry back with its comments. A mutant per
  guard and per bin step was killed. Four rows in
  scripts/by-hand-browser-checks.py; one of them caught the button still
  saying "draft" after a press without a reload, since fixed. Gate: 660
  passed, 1 skipped. Linux only: Edge and the Windows box are
  PRESS-0133's.
  **Layman:** He can throw away an entry he no longer wants; it goes to the bin and undo can bring it back.
  Kind: feature.
  Source: user-decision-2026-09-17 PRESS-0012 scope.
  Lanes: Face.

- ✅ [PRESS-0182] **Changing a published entry's address warns, then forwards the old one.**
  Split from PRESS-0128 by the user 2026-09-29. The user's 2026-09-27
  decision: warn first, then leave a small page at the old address that
  forwards readers to the new one.
  Needs a spec (user, 2026-09-29): the old address must keep forwarding
  after every later press, so a lasting old-to-new record is a new
  on-disk shape, and it reaches the Store, the Builder, undo and the
  editor. Open cases: renaming twice, renaming back, a new entry taking a
  forwarded address, binning an entry that has forwards. Amends
  docs/design.md, which says a rename bins the old file.
  Review budget: one round (user, 2026-09-29).
  Spec accepted 2026-09-29: docs/specs/PRESS-0182-published-address.md.
  One review round (the user's budget): seven verified findings, all fixed.
  Shipped 2026-09-29 (b3961a2): the address change, forwarding pages,
  reserved addresses, throw and undo. 19 new tests, one mutant per guard
  all killed; gate 679 passed, 1 skipped; browser checks 39/39. Linux
  only: the Windows row is on PRESS-0133.
  **Layman:** He can change the web address of an entry already on his site, and links people shared still reach it.
  Kind: feature.
  Source: user-decision-2026-09-29 PRESS-0128 split.
  Lanes: Face, Store, Builder, Undo.

## 0.7.0 — he can see who is reading

Insights asks Google Analytics how the site is being read, and the dashboard
shows it with a bundled flag picture beside each country. He does not log in to
anything and does not leave the app. Holds S11, and with it every sign of
success.

- ✅ [PRESS-0019] **Insights asks Google Analytics how the site is being read.**
  The live property already on the site, through Google's reporting
  interface, handing back plain numbers: how many people, and which
  countries. Province was dropped -- what was asked for is visits by
  country.
  It may read Settings and talk to Google, and nothing else. Nothing about
  writing or publishing may depend on it, so if Google is unreachable, or
  he never sets it up at all, everything else still works (ADR-0005).
  It keeps the one cache in Pressless, because Google limits how often it
  will answer: the last reply with the time it was fetched. Deleting that
  file costs nothing but a fresh fetch.
  Blocked-by: PRESS-0001, PRESS-0002.
  Blocked (2026-08-25) on the same design.md decision as PRESS-0009, by
  rule 8 rather than rule 5: this part may read Settings and talk to
  Google and nothing else, and the Google authorisation lives in the
  separate credentials module described by
  docs/specs/PRESS-0002-credentials.md. That contract is written and
  accepted; what is missing is permission for this part to call it.
  Section 11 of that spec records the two routes and picks neither.
  Note the authorisation is optional per ADR-0005, so whichever route is
  taken must still let a writer decline the dashboard and lose nothing
  else.
  Routing decided 2026-08-25 (user deferred the choice): the Face fetches
  the secret from the credentials module and hands it to Insights as an
  argument. Design rules 5 and 8 are NOT widened -- see PRESS-0009 for the
  reasoning. Still blocked until docs/design.md carries the amendment and
  that amendment passes its cold-eyes gate.
  Progress (2026-08-25): UNBLOCKED. The docs/design.md decision this waited on
  is made -- rule 10 has the Face fetch the Google authorisation and hand it
  to Insights as an argument, so rule 8 stands unchanged and Insights stays
  testable without a real keyring. Two things to settle before building: rule
  8 now names the one cache file explicitly, and WHICH Analytics identifier
  Settings holds is open -- the reporting interface is queried by a numeric
  property id, the footer tag carries a G- measurement id, and the shipped
  field is named analytics_measurement_id. Passing the wrong one fails every
  fetch.
  Settled (2026-08-26) by the user: Settings holds the NUMERIC property id, and no measurement id. The field is renamed analytics_property_id across the module, its tests and PRESS-0001; docs/design.md's two-identifier bullet records the decision. Pressless never writes the site's footer tag, so it has no use for the G- form. This item's remaining blocker is gone -- it is startable.
  Started (2026-08-27). No spec: spec-format.md § 1's test comes back no -- one subsystem, and design rule 8 forbids anything depending on Insights, so a wrong shape is cheap to undo. Google's reporting surface verified against its own reference rather than recalled: countryId is ISO 3166-1 alpha-2, which is what the flag lookup binds to; activeUsers is the metric; the total is asked for rather than summed, because a visitor seen in two countries is counted in both rows.
  Resolved (2026-08-27). src/pressless/insights.py, one entry point, no new
  dependency. Sixteen invariants locked in tests/test_insights.py, proven red
  against a stub before the code existed and then probed: nine mutations, one
  per route the invariants name, all nine killed against a verified green
  baseline. Decisions taken here rather than left implicit -- the token is an
  argument and setup owns refreshing it, so design rule 10 stays literally
  true; the window is a parameter defaulting to four weeks; a failed refetch
  answers from the cache with the reply marked stale rather than raising,
  which is what the dashboard's own "as of" line makes safe.
  **Layman:** Fetches the visitor numbers Google already collects for his site, and hands back how many people and which countries.
  Kind: implement.
  Source: design-2026-08-24 § The dashboard, ADR-0005.
  Lanes: Insights.

- ✅ [PRESS-0020] **The dashboard, with flags as bundled pictures rather than flag characters.**
  He opens Pressless and sees how many people read his site and which
  countries they came from, each country shown with its flag, without
  logging in to anything and without leaving the app. Claims S11. The
  dashboard says when the numbers were last updated.
  Windows has no glyphs for flag emoji and draws the two letters instead.
  It looks right on the Linux machine this is built on and wrong on the
  only machine he uses, so a small set of flag images ships with the
  app, keyed by country code.
  Measured 2026-08-25 on a Windows 10 22H2 box over SSH, in Chromium 151:
  the flag sequence renders identically to its two letters forced apart,
  while a control emoji rendered normally. So it is flags specifically
  that are missing, and the images are needed rather than merely prudent.
  Blocked-by: PRESS-0011, PRESS-0019.
  Owed from PRESS-0019 (2026-09-25): that spec's section 11 says this
  item must record the set of time spans the dashboard offers, and its
  section 4.2 requires it. Its section 10 says nothing else can enforce
  that, so this item's spec states the set.
  Decided by the user (2026-10-01): the dashboard offers three time
  spans, 7 days, 4 weeks and 12 months, with 4 weeks shown first. Flags
  come from a free open flag set copied into the app (flag-icons, MIT,
  or an equal), not from flag characters.
  Built (2026-10-01) with no spec: the user's two decisions settled the
  only design choices, so the roadmap item plus tests is the contract.
  src/pressless/dashboard.py: GET /visitors offers 7, 28 and 365 days
  and answers any other days value as 28, which is the fixed set
  PRESS-0019 section 4.2 requires (dashboard.WINDOWS, locked by
  test_only_the_three_windows_are_ever_asked_for). A card above the list
  reads only the cache. When no token can be had because Google is
  unreachable, the page shows the kept numbers marked stale. Flags are
  flag-icons 7.5.0 (MIT), packed into src/pressless/_flag_data.py by
  scripts/make_flags.py, so no packaging flag changed. 11 tests, 9 hand
  mutants all killed; gate green on Linux and the Windows box.
  Still owed before shipping: one live read against Google, which also
  answers PRESS-0132.
  Progress (2026-10-01): live read done on Linux, 6 people / 4
  countries, matching the Website session's own GA dashboard.
  User decision same day: the visitor page matches the Website's
  tables (lib/ga.mjs in the Hub repo) and must look good: flags, top
  pages, how visitors found the site, a per-day strip, bars that grow
  in once. Plan: (1) look approved on a made-up-data preview; (2) fetch
  daily (by month for 365 days), pages and sources in ONE Google
  request (batchRunReports, up to 5 reports); (3) amend
  docs/specs/PRESS-0019-insights.md (one request, Report shape, cache
  version) with one review-contract loop; (4) check against the
  writer's real numbers from the signed-in scratch folder, then
  delete it. Step 1's renderer and Report fields (Day, Page, Source,
  default empty) are written, uncommitted, 62 tests green.
  Step 1 done (2026-10-01): the user approved the look on the made-up
  preview as it stands, with no changes asked for.
  Steps 2 to 4 done (2026-10-01). docs/specs/PRESS-0019-insights.md
  amended (one batchRunReports request of four reports, Report tables,
  cache version 3, INV-28 to INV-32) and gated for one loop: five
  verified, five fixed. Built in 02d1438; gate green on Linux and the
  Windows box; five hand mutants killed. Live read on both properties
  the signed-in account sees, at 7, 28 and 365 days: Google answered
  the reports in request order, days as YYYYMMDD and months as YYYYMM,
  and left quiet days out, which the page now fills as zero. The
  scratch sign-in folder is deleted.
  **Layman:** He opens Pressless and sees how many people read his site and which countries they came from, each with its flag.
  Kind: feature.
  Source: design-2026-08-24 § The dashboard.
  Lanes: Face.

- ✅ [PRESS-0122] **Setup's second step: the Google sign-in the dashboard reads with.**
  Split from PRESS-0021 by the user on 2026-09-17. PRESS-0021 builds
  the publishing half of setup and records the dashboard as not set up,
  which PRESS-0001 already allows: google_account and
  analytics_property_id are both optional.

  What moved here: obtaining the Google authorisation, storing it under
  its own account name (ADR-0003), asking for the numeric property id,
  and declining. PRESS-0019 section 9 leaves obtaining AND refreshing the
  token to setup; both land here, and refreshing is a per-read job rather
  than a once-only one.

  The mechanism is undecided and needs research first. Google's own
  rules found 2026-09-17: a consent screen left in Testing issues refresh
  tokens that expire in 7 days, and an installed app's client secret is
  not a secret. A service account avoids both and adds a signing
  library. Neither is chosen.

  Blocker for: PRESS-0020.
  Research (2026-09-30), read from Google's pages that day. Waiting on
  the user's choice of route; nothing is built.
  Route A, sign in with Google (installed-app OAuth, one client shipped
  with Pressless):
  - Desktop apps on Windows and Linux use the loopback redirect, which
    Google recommends for them; PKCE is supported; copy-and-paste codes
    are no longer supported.
  - The client secret ships in the app and "is obviously not treated as a
    secret".
  - Left in Testing, a refresh token expires in 7 days and only listed
    test users may sign in. So the project must be In production.
  - In production and unverified, a sensitive or restricted scope shows
    an unverified-app warning people can click through, and a user cap
    applies over the project's whole life and cannot be reset. Google's
    help puts personal use at fewer than 100 users.
  - A refresh token also dies after six months unused, or when revoked.
  - It is about 100 to 200 characters, so it fits the Windows vault.
  Route B, a service account each person makes in their own Google Cloud
  project:
  - No consent screen, no verification, no expiry, no user cap. Google's
    help names service accounts as needing no verification.
  - The token request is a JWT signed RS256, posted to
    oauth2.googleapis.com/token. cryptography is already a dependency
    (PRESS-0023), so this adds no library; the item's earlier note that
    it would is out of date.
  - Each person must make a Cloud project, enable the API, make the
    account, download its key and add it to their Analytics property.
  - Windows Credential Manager caps a secret at 2560 bytes, which keyring
    stores as UTF-16, so about 1280 characters. An RSA-2048 key is longer
    and would have to be split across entries. From keyring issues 355
    and 540; not tried on the box.
  Not confirmed: that analytics.readonly is classed sensitive (the list
  is shown only in the Cloud console), and what verification asks for.
  Read: developers.google.com/identity/protocols/oauth2 and its
  native-app and service-account pages; support.google.com/cloud answers
  13464323 and 15549945.
  Decided (2026-10-01): route A, sign in with Google, one installed-app
  OAuth client shipped with Pressless. The user registers it in their
  own Google Cloud account. Route B is not built.
  Progress (2026-10-01): spec docs/specs/PRESS-0122-google-signin.md
  accepted after one review loop; built in 763b336, gate green, every
  part mutation-checked. Still owed before it ships: the user registers
  the Google client (docs/working-here.md, Registering the Google
  client) and fills CLIENT_ID; then one real sign-in proves Google
  exchanges without a secret, plus spec section 7's browser checks on
  Linux and the Windows box.
  Progress (2026-10-01, later): client registered by the user in
  Google Cloud (project Pressless, consent screen In production, Desktop
  client); CLIENT_ID filled. First real sign-in failed: Google answers
  "client_secret is missing." The user chose to add the secret at
  packaging; the spec amendment (§3 decision 3, §4.7, INV-16, INV-17) was
  re-gated and accepted. Still to build: scripts/write_google_secret.py,
  the .gitignore line, both release.yml steps, CLIENT_SECRET in
  google_signin (sent on exchange and refresh), INV-4/7/15/16/17 tests,
  and no refresh on a failed or empty return. Owed by the user: add the
  secret as the repository's GitHub Actions secret GOOGLE_CLIENT_SECRET,
  and run scripts/write_google_secret.py locally (it prompts, no echo).
  Then retry the real sign-in with the throwaway folder
  /mnt/Games/Scripts/Linux/pressless-signin-check (settings store "file";
  delete it once the sign-in works). Open question for the user: the
  white panel at the right of their screenshot of /setup/google, is it
  Pressless or the browser?
  Progress (2026-10-01): the client-secret amendment is built.
  scripts/write_google_secret.py, the .gitignore line, both release
  jobs' step, the secret on exchange and refresh only and scrubbed
  everywhere, available() needing both values, and a failed or empty
  return that stays on screen. INV-4, INV-7, INV-15, INV-16 and INV-17
  each seen red with its part broken. Still owed: the user adds the
  Actions secret GOOGLE_CLIENT_SECRET before the next release; the real
  sign-in retry; and the white panel on /setup/google, which the user
  says is Pressless's, goes to PRESS-0187.
  Real sign-in retry (2026-10-01): PASSED. Built from source with the
  client secret present, against a throwaway folder (store "file").
  Google granted access; /setup/google/choose said "Visitor numbers
  are ready."; settings.json got credentials.google_account "google"
  and an analytics_property_id. Folder deleted afterwards. Still owed:
  the GitHub Actions secret GOOGLE_CLIENT_SECRET before the next
  release.
  Progress (2026-10-01): .claude/bump.json's publish_precheck now
  fails while the Actions secret is missing (9178e6a). The user was given
  a one-line route that pipes the local src/pressless/_google_secret.py
  into `gh secret set GOOGLE_CLIENT_SECRET --repo milnet01/Pressless`,
  so the value is never shown. Not yet confirmed done; re-run the
  precheck to check.
  Progress (2026-10-01): the Actions secret GOOGLE_CLIENT_SECRET is set,
  piped from the local file with the user's consent and never shown;
  publish_precheck now exits 0.
  Shipped (2026-10-01, user decision): built, gate green, real sign-in
  passed on Linux, Actions secret set. Spec section 7's remaining
  by-hand rows (sign-in in Firefox, Chrome and Edge on the Windows box,
  from the packaged release) move to PRESS-0133 and are run on the 0.6.2
  draft before it is signed.
  **Layman:** He can let Pressless read his visitor numbers from Google, or say no and lose only the dashboard.
  Kind: implement.
  Source: user-decision-2026-09-17, split from PRESS-0021.
  Lanes: Face, Credentials, Insights.

- ✅ [PRESS-0132] **Two Insights questions are marked open and owned by no item.**
  PRESS-0063 marked both open rather than answered, and closed without
  routing either.

  1. The zero-visitor reading is unverified against the live API
     (PRESS-0056 item 5).
  2. Whether the aggregate row _total reads is separated out could not be
     measured: the analytics MCP exposes no metric_aggregations argument
     (PRESS-0074 item 8).

  Neither can be settled from the tests -- both need the live Google
  Analytics API. Route: answer them while building PRESS-0020, which is
  the first work that reads the real service.
  Resolved (2026-10-01), by a live read against the writer's own
  property. 1: a window nobody read comes back with no rows and
  "totals": [{}], which raised; fixed in insights._total, held by
  test_an_empty_total_with_no_rows_reads_as_zero. 2: the aggregate
  row came back in totals as RESERVED_TOTAL, never among the country
  rows. PRESS-0019 spec's two OPEN items now record both.
  **Layman:** Two questions about the visitor figures still need checking against Google's real service.
  Kind: investigate.
  Source: review residue 2026-09-21, from PRESS-0063's own note.

- ✅ [PRESS-0193] **No page links to Settings, so the Google step cannot be found after setup.**
  Found 2026-10-01 during the 0.6.2 Windows sign-in check: the user
  looked for Settings on the list page and there is none. The Face's
  top bar holds only the name and the theme picker, and no page links
  to /setup except the dashboard's own "Set up Pressless first" line.
  So /setup/google is reachable only from the end of first setup, or by
  typing the address. A writer who skipped the Google step, or anyone
  needing Sign in again or Turn off, has no route. Needs a Settings link
  reachable from every page (the top bar is the obvious place).
  Widened (2026-10-01, PRESS-0194): the user wants to change site
  settings from a Settings page he can find, so the fix is the link plus
  checking that every setup answer can be changed there afterwards.
  Resolved (2026-10-01): the Face's top bar carries a Settings link
  on every page, failure pages included (test_every_page_links_to_settings,
  red before the fix). Every setup answer was already changeable
  afterwards: name, address, repository, tag filter and key on /setup;
  Google sign-in, property and Turn off on /setup/google, linked from
  /setup. The key's store is chosen automatically, not asked.
  **Layman:** Pressless has no Settings button, so after the first setup there is no way to find the Google sign-in or change settings.
  Kind: fix.
  Source: in-session-2026-10-01, Windows sign-in check.
  Lanes: Face.

## 0.8.0 — a stranger can start from nothing

S12 and S18. Someone with no site downloads Pressless, is walked through
GitHub, and publishes a starter site that is theirs, visitor numbers
included. The design rewrite for a full website editor comes first, since
it decides how pages, the menu and the look are held.

- ✅ [PRESS-0126] **A plain starter site for an install that never ran Import.**
  An install that never ran Import has no furniture, no fixed pages
  and no templates. Executed 2026-09-17: builder.build on a folder
  holding no Store raises StoreError, "there is no file header.html".
  So an empty install can set up (PRESS-0021) but cannot preview or
  publish.

  Decided by the user 2026-09-17: Pressless ships a plain starter set
  -- header, footer, navigation, Home and About, and a few templates --
  and copies it into an empty install. Which part copies it, and when,
  is this item's to design. docs/design.md rule 9 points here.
  Needs a spec: it touches the Store, the Face and the package.
  Seen (2026-09-30) on a real empty install of 0.6.1 on Windows: the
  editor answers every save with "Pressless could not use one of your
  files" and an empty proof, and the list's Header, Footer and Navigation
  links each open "Pressless could not find that entry". Both are what a
  stranger meets first; the starter set should leave neither.
  Progress (2026-10-02): spec drafted at docs/specs/PRESS-0126-starter-site.md.
  User decisions 2026-10-02: the starter is a ticked choice in setup, not
  automatic; its stylesheet is a Store file the Builder publishes; the
  journal switch (PRESS-0214) is built first, and this item is blocked by it.
  Resolved (2026-10-02): built to docs/specs/PRESS-0126-starter-site.md
  (accepted after one review round). Sixteen invariants, each with its
  test; 31 mutations, all killed. Gate green on Linux and the Windows box.
  By-hand checks owed before release are on PRESS-0133.
  **Layman:** Someone starting fresh gets a simple header, footer, menu, Home and About pages and a few templates, so they can preview and publish.
  Kind: feature.
  Source: user-decision-2026-09-17 PRESS-0124 design gate.
  Lanes: Store, Face.

- ✅ [PRESS-0183] **First launch offers a Start Menu entry and a desktop icon.**
  Two tick boxes on the first-launch page, on Windows and Linux: a
  Start Menu / app-menu entry, and a desktop icon. Settings offers the
  same later, and can take them away again.

  Decided with the user 2026-09-29:
  - No automatic taskbar or panel pinning. Windows lets only the person
    pin (to confirm before building); Linux panels differ per desktop.
    Instead, after adding the menu entry, one line says how to pin it:
    right-click, then Pin to taskbar / Add to panel.
  - The desktop icon is its own tick box, not bundled with the menu.

  To settle while building:
  - Linux: a .desktop file under ~/.local/share/applications, with the
    icon copied out of the AppImage, since the menu cannot read inside it.
  - Windows: a .lnk in the user's Start Menu Programs folder.
  - The shortcut names the program's current path. The Updater replaces
    the program in place, so a shortcut should survive an update; test
    it. If the person moves the file and said yes, refresh the path on
    the next launch rather than leave a dead shortcut.
  - Hand checks on both systems, from a released build.
  Found 2026-10-02 while starting it: the packaged app carries no icon a
  menu entry can use (the Linux build generates a flat placeholder square;
  Windows has none), and the item's own hand checks need a released build
  on both systems. Decision for the user, not yet asked: use the existing
  Pressless logo (docs/screenshots/pressless-logo.svg) as the app icon,
  rendered to PNG and ICO. Recommendation: yes, and build this item
  alongside the next release so the hand checks run on that build.
  Settled 2026-10-03: the user said to go ahead with the
  recommendations, so the Pressless logo becomes the app icon (PNG and
  ICO), and this is built alongside the next release so its hand checks
  run on that build.
  Shipped (2026-10-03), e3eb000 and 419ffe2: src/pressless/shortcuts.py,
  the /setup/shortcuts form on the done page (ticked) and in Settings (as
  they are), a refresh at each launch, and the logo icon in
  packaging/icons/. No spec (cheap to redo). Settled while building: a
  shortcut's presence is the record that he said yes; Linux compares only
  the Exec line, so his own edits stay; the refresh is in line, not a
  thread. Real .lnk tests passed on wintest. The by-hand checks on
  released builds are recorded in PRESS-0133.
  **Layman:** The first time Pressless opens, it offers to put itself in the Start Menu and on the desktop, so nobody has to hunt for the downloaded file again.
  Kind: feature.
  Source: user-request-2026-09-29.
  Lanes: setup, packaging.

- ✅ [PRESS-0212] **Setup walks a stranger through GitHub: an account, a repository, and Pages switched on.**
  S12, and discovery's Help row: automate what can be automated,
  step-by-step instructions for the rest. Today setup assumes the
  repository exists. Covers making the repository, switching GitHub
  Pages on, and, optionally, pointing their own domain at it.
  Decision for the user (2026-10-02), not yet asked: should Pressless
  create the repository itself? That needs a GitHub key allowed to manage
  repositories, which could also delete them. Recommendation: no.
  Pressless walks the person through making the account and the
  repository with exact clicks, then checks each step itself (the
  repository reachable, Pages switched on) and says plainly what is
  missing. Why: the publishing key stays limited to one site's contents.
  Settled 2026-10-03: the user said to go ahead with the
  recommendations. Pressless does not create the repository; it walks
  the person through it with exact clicks and checks each step itself.
  2026-10-03: build this as the first wizard of PRESS-0220, one step per
  screen with Back and Next, sharing that item's pattern. PRESS-0213's
  site identity and PRESS-0183's shortcut offer become its last steps.
  Spec 2026-10-03: docs/specs/PRESS-0212-setup-wizard.md, which also holds
  PRESS-0220's shared wizard pattern (its section 4.1). Decided there:
  Pressless switches Pages on itself, so the key asks for Pages permission
  on that one repository too.
  Built 2026-10-03 (commit 1113ff3): six-step wizard in src/pressless/setup.py,
  publisher.account_exists / public_repository / pages / switch_pages_on.
  Gate green: 929 collected, 926 passed, 3 skipped; Windows box 856 passed,
  73 skipped. Still owed before shipped: spec section 7's by-hand run, a new
  GitHub account and Public repository on Linux and on the Windows box,
  ending with a publish whose page answers at the address the wizard found.
  CI cannot reach GitHub, so nothing else checks the real API answers.
  Shipped 2026-10-05 after spec § 7's by-hand run, packaged builds of
  the current code on both systems. Linux: an existing account (GitHub
  refused a new sign-up from the user's network) and a new Public
  repository; the run found PRESS-0229 and PRESS-0230 and four smaller
  gaps, all fixed in ae526b7. Windows box: a NEW account and a new Public
  repository, walked with those fixes; Pressless wrote .nojekyll, switched
  Pages on itself, and the publish answered 200 at the address the wizard
  found. Not covered: the account step's sign-up instructions on Linux.
  **Layman:** Someone who has never used GitHub is taken through getting their site's free home there, step by step, with Pressless doing what it can itself.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198.
  Lanes: setup, Publisher.

- ✅ [PRESS-0213] **Site identity: its name and a short description.**
  S12. WordPress offers these on every site; a stranger's starter site
  needs them to look like theirs. Settings or the Store holds each, as
  PRESS-0198's design decides.
  Decision for the user (2026-10-02), not yet asked: the icon and the
  sharing picture need file uploads, which PRESS-0197 brings in 0.10.0, and
  the design gives identity drafts, which nothing has built yet.
  Recommendation: do the name and the short description in 0.8.0 (moved
  into the Store, the name carried across from Settings), and move the icon
  and the sharing picture to 0.10.0 beside PRESS-0197. Why: a stranger's
  site gets its own name and description now, with no upload work pulled
  forward.
  Settled 2026-10-03: the user said to go ahead with the
  recommendations. Name and short description in 0.8.0, moved into the
  Store with the name carried across from Settings; the icon and sharing
  picture move to 0.10.0 beside PRESS-0197.
  Resolved (2026-10-03): docs/specs/PRESS-0213-site-identity.md, one
  review round. The name and description live in identity/identity.json,
  carried across from Settings at launch; the wizard's site step and the
  Settings page ask for both; {{SITE_NAME}} and {{SITE_DESCRIPTION}} fill
  the header and footer. The icon and sharing picture are PRESS-0227.
  All ten invariants mutation-checked.
  **Layman:** They set their site's name and a one-line description, and a rename reaches every page's header and footer.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198.
  Lanes: Settings, Builder, Face.

- ✅ [PRESS-0214] **A site need not have a journal.**
  User, 2026-10-02: Pressless builds any kind of site, and a journal
  is one thing a site can hold. Check what the Builder and the starter
  set assume about entries, and let a site turn its journal on or off.
  User decision 2026-10-02: build this before PRESS-0126, whose starter
  site turns the journal off through this item's switch and cannot publish
  without it (the publish guard refuses a site with no entries).
  Resolved (2026-10-02): built to docs/specs/PRESS-0214-journal-switch.md
  (accepted after one review round). Nine invariants, each with its test;
  17 mutations, all killed. Gate green on Linux and the Windows box.
  **Layman:** A business or band site with no dated posts works just as well; the journal is something a site can have, not something it must have.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198.
  Lanes: Builder, Store, Face.

- ✅ [PRESS-0198] **Rewrite discovery and design for a full WordPress replacement.**
  First item of this milestone (user decision 2026-10-01, PRESS-0194).
  docs/discovery.md and docs/design.md describe a writing app that edits
  a fixed set of pages; the aim is now a full website administration
  tool: he builds a new homepage, adds and removes pages, changes the
  site's look, menus, headers and footers, and uploads any file. Update
  the purpose, the signs of success and the parts, with the user, then
  gate design.md (CLAUDE.md rule 14). PRESS-0195 to PRESS-0197 are
  designed after this.
  Order (user decision 2026-10-01): finish 0.7.0 (PRESS-0193's Settings
  link, PRESS-0020's live read), then this item straight away, before any
  0.8.0 or 0.9.0 work, since the new plan may reshape those milestones.
  Principle for the rewrite (user, 2026-10-01): automate as much as can
  be automated; whatever cannot be must come with detailed step-by-step
  instructions for the user. First applied to Google Analytics
  (PRESS-0199) and Google's review (PRESS-0200).
  Decided by the user 2026-10-02, each as recommended:
  1. Pressless is for the first writer and any stranger equally; every
     feature must work from an empty install.
  2. Building a homepage or page needs no code; the code view stays
     for anyone who wants it.
  3. The site's look: ready-made choices with a live preview, plus the
     style code for anyone who wants more.
  4. Hosting stays GitHub Pages, with Pressless doing what setup it can
     and step-by-step help for the rest.
  5. Reader comments and a newsletter stay out for now, as "not now"
     rather than "never".
  6. One site per copy of Pressless.
  7. Discovery and design are reworded to speak about any user.
  Also 2026-10-02: this item comes before PRESS-0125, as decided
  2026-10-01; the user confirmed it still stands.
  Progress (2026-10-02): docs/discovery.md rewritten and agreed by the
  user. The user's clarification: Pressless is a full website creator
  and editor for any kind of site, from nothing or from an existing site
  (WordPress, or a folder of web pages), and the first writer's site is a
  whole site that includes a journal, not a blog. S11 gains provinces or
  states, never cities; S12 to S18 added. Filed PRESS-0209 (provinces),
  PRESS-0210 (import a folder of web pages), PRESS-0211 (likes). Next:
  docs/design.md, then its review gate.
  Decided by the user 2026-10-02 for the design:
  1. Page editing works as WordPress's does — a visual block editor that
     edits the page as it looks, and a code editor — but friendlier.
  2. Import directs people, step by step, to export their media from
     WordPress, as was done for the first writer. The first writer's
     site already sits in its own GitHub repository, so for him setup
     simply takes the site in from that repository.
  3. The menu follows pages automatically: a new page joins it, a
     removed one leaves, a renamed one updates; a list lets them reorder,
     hide a page, or add a link to another site.
  The user asked the same day for the roadmap to hold every item needed
  to reach 1.0.0 as a full website creator and editor.
  Progress (2026-10-02): docs/design.md rewritten (9ac2354) and gated,
  one cold loop by the user's budget (bb0df99): fifteen findings, all
  fixed, not converged. New part Blocks; pages, header, footer, menu,
  look, identity and site-wide script have drafts; the menu is a list;
  Import runs into an empty Store as one of setup's three starts. User
  decisions the same day: page drafts; Import and take-in only into an
  empty copy; site identity in the Store; Privacy added and kept while
  counting is on. Left for later items: the copied preview assets/ in
  today's code is replaced by the Builder's preview stylesheet
  (PRESS-0196); site_name moves from Settings to the Store (PRESS-0213).
  Next: the user agrees the design, then this item ships.
  Resolved (2026-10-02): the user agreed the rewritten design.
  **Layman:** Rewrite the project's plan so it describes a complete replacement for WordPress, before building the new pieces.
  Kind: doc.
  Source: user-decision-2026-10-01.

- ✅ [PRESS-0199] **Pressless puts the Google Analytics tracking code on the site, with step-by-step help for the rest.**
  User decision 2026-10-01: automate as much as can be automated, and
  give detailed instructions for what cannot. Overturns design.md's
  2026-08-26 settlement that Pressless never writes the footer tag and
  Settings holds no measurement id; PRESS-0198's design rewrite carries
  that change. Automate: asking for the G- measurement id and writing
  the tag into every page it builds. Instructions: making a Google
  Analytics account and property for the site, and finding the two ids.
  Without it a new user's dashboard reads nothing, because Google
  counts only pages that carry the tag.
  Resolved (2026-10-02): built to docs/specs/PRESS-0199-counting-code.md
  (accepted after one review round). Eight invariants, each with its test;
  21 mutations, all killed. Gate green on Linux and the Windows box.
  By-hand checks owed before release are on PRESS-0133.
  **Layman:** Pressless switches on Google's visitor counting for the site itself, and walks him through the parts it cannot do for him.
  Kind: feature.
  Source: user-decision-2026-10-01.

- ✅ [PRESS-0200] **Get the Google sign-in verified, and say in the app while it is pending.**
  User decision 2026-10-01: releases do not wait for Google's review.
  Until Pressless's OAuth client is verified, the Google step tells the
  user plainly that Google's review is still pending, and what the
  unverified-app warning means (google_setup already explains the
  Advanced / Go to Pressless clicks). Verification needs at least a
  privacy-policy page; the project website could host it. Research of
  2026-09-30 (PRESS-0122 body) found unverified apps capped at about
  100 users over the project's life; that cap is why it is started
  before 1.0 rather than when needed.
  Progress (2026-10-05): the in-app half is built. The Google step says
  Google is still checking Pressless while `google_signin.APPROVED` is
  false; set it true once Google approves and the notice goes. Test:
  test_the_page_says_while_google_has_not_approved_pressless. Still owed:
  the privacy-policy page and the verification request itself, which
  need the user's Google Cloud console.
  Decided (user, 2026-10-08): this item is done for 0.8.0 once the
  verification request is sent. Setting google_signin.APPROVED true after
  Google says yes is a later release's one-line change.
  Progress (2026-10-08): the privacy-policy text is written, each claim
  checked against the code (the analytics.readonly scope, the account
  summaries, data streams and report figures read, the keyring, the
  cache kept outside the site folder, Turn off revoking at Google), and
  sent to the website session (message 531) to publish. Still owed: its
  address, then the user's verification request in the Google Cloud
  console.
  Progress (2026-10-10): the privacy policy is live at
  https://antsprojectshub.co.za/p/pressless/privacy.html (website
  session, message 539; fetched, 200), linked from the project page.
  Still owed: the user's verification request in the Google Cloud
  console.
  Resolved (2026-10-10): verification request sent. Branding verified
  and published (home page and privacy policy on antsprojectshub.co.za,
  domain verified in Search Console). analytics.readonly declared as a
  sensitive scope with its justification and a demo video, unlisted at
  https://youtu.be/fj0ICfnetsk; Verification Center says data access is
  under review. The video kit is kept outside the repository. Still to
  do in a later release: set google_signin.APPROVED true once Google
  approves.
  Progress (2026-10-12): Google's review asked the policy to state data
  access, use, sharing, protection and retention/deletion. New section
  live on the Hub page (website commit b6d26b8, checked live). Owed by
  the user: save/resubmit in Cloud Console and reply to Google's email.
  Progress (2026-10-12): the user replied to Google's email confirming
  the fix. Nothing was resubmitted in Cloud Console: the policy address
  is unchanged, so Save stays disabled. Waiting on Google.
  Progress (2026-10-13): Google's automated verification checklist
  arrived, asking for a reply confirming an audit. Audited: one scope,
  analytics.readonly, read-only and sensitive (no CASA); the policy covers
  the five disclosures; test access needs only free GitHub and Google
  accounts. A reply was drafted for the user. Owed by the user: confirm the
  demo video shows the scope expanded and Cloud Console lists only that
  scope, then send the reply. Still waiting on Google.
  **Layman:** Ask Google to approve Pressless's sign-in, and meanwhile tell users in the app that the approval is still on its way.
  Kind: chore.
  Source: user-decision-2026-10-01.

- ✅ [PRESS-0133] **By-hand checks three shipped items recorded as not run are owed before a release.**
  Each is a section 10 row in its own spec reading "nothing in CI -- by
  hand", and each item's shipped note says it was not run. PRESS-0120
  delivered the packaging and self-check evidence on the Windows box and
  not these.

  - PRESS-0012: Edge and Chrome on the Windows box, and a page carrying
    Google's script.
  - PRESS-0013: a real publish to GitHub through the Publish button; the
    console window on the Windows box; the page's publish script in a
    browser.
  - PRESS-0021: the real keyring prompt on the Windows box, which needed
    the page wired to a launch -- PRESS-0013 wired it and did not run the
    check.

  The browser half is reachable here through Playwright and the system
  Chrome; the Windows half is the Windows box's, in the logged-on session.
  Progress (2026-09-21): the browser half is run and now repeatable.
  `scripts/by-hand-browser-checks.py` drives a throwaway instance --
  temp folder, the Publisher tests' recording transport double -- with
  Playwright and the system Chrome. Fourteen checks, all passing. It is
  deliberately outside the gate and outside CI, so each spec's § 10 row
  stays true.

  Run by hand: `python3 scripts/by-hand-browser-checks.py`.

  Proved, against a real browser rather than read:
  - PRESS-0012 § 4.7 script row, whole: the save waits about a second
    after the change (measured 1.18-1.22s across runs); four changes
    inside the window coalesce to one POST, so no two saves are in
    flight; `pagehide` saves an unsaved change. The box is a `textarea`
    and the preview an iframe sandboxed `allow-same-origin
    allow-scripts`.
  - PRESS-0012 § 10 policy row, the Chrome half only: a preview page
    carrying Google's tag script and a YouTube embed reports
    `script-src-elem <- googletagmanager.com` and `frame-src <-
    youtube.com` as violations, while a same-origin script file on the
    same page still runs. `FILES_POLICY` is the policy that does it; the
    editor page's `frame-src 'self'` is a different one and blocks no
    script, which is correct.
  - PRESS-0013 § 4.4 script row: the Publish button shows "Publishing…
    this can take a few minutes the first time. Keep this page open.",
    the Publish button is disabled while that shows, the message is then
    replaced by "Published. Your site shows it within a few minutes.",
    and the address bar carries the slug.

  Two probe defects found and fixed before believing a result, both of
  which had read as code defects: the first sample targeted the page's
  first `button`, which is Change address rather than Publish; and the
  first policy probe tested the editor page and used an inline marker
  script, which `script-src 'self'` correctly blocks.

  Still owed, and still this item: Edge; the Windows box's console
  window; the real keyring prompt in the desktop session; and a real
  publish to GitHub through the button. The last is additionally blocked
  on the GitHub account problem recorded 2026-09-07.
  No version (2026-09-21): an obligation owed before every release is not
  a milestone item. Pinned to one version it becomes false the moment that
  version ships without it, which is how three shipped items each came to
  record "by hand, not run". The obligation is recorded in
  `.claude/bump.json` under the release recipe's own steps, where
  `cut-release` reads it; this item stays open for the checks still owed.
  PRESS-0014 rows (2026-09-25), from its spec's section 10. A one-off
  headless Chrome run proved: the list's pages section; the words view;
  an edit auto-saving into the waiting copy and the preview showing it;
  Show me the code saving an unsaved change before it switches; the
  paragraph-count hint; no view switch on the furniture; the picker's
  newest-entry link. Not yet in scripts/by-hand-browser-checks.py.
  Still owed: the save timing measured as PRESS-0012's was; Edge on the
  Windows box; a real page publish through the button; and the words
  view read against the live site's About, Music and Privacy.
  Rows added 2026-09-25, all on the next built AppImage, on openSUSE:
  the double-click opens a browser tab, and Open folder opens the
  folder (PRESS-0146); Setup with a fake key answers "would not accept
  your publishing key", not "could not reach GitHub" (PRESS-0142, once
  fixed). And PRESS-0023's two-cycle update check on each system.
  2026-09-25: the PRESS-0142 and PRESS-0146 Linux rows passed on a
  locally built AppImage. Still owed on the release build itself, and
  nothing yet on Windows for either.
  Added 2026-09-27, from PRESS-0169's shipped note: in Edge on the
  Windows box, a preview keeps its stylesheet and photographs with
  sandbox="allow-same-origin" (measured in Chrome only), and PRESS-0012
  § 10's script row is checked by opening a /preview/... address
  directly, since inside the frame no script runs.
  Progress (2026-09-28): v0.5.0 is tagged and GitHub holds it as a
  DRAFT (both artefacts built, notes match CHANGELOG). The user chose to
  run the Windows rows on the draft's own zip before signing: Edge and
  Chrome, the console window, the keyring prompt in the desktop session,
  one real Publish. Then the user runs scripts/sign-release.py v0.5.0.
  by-hand-browser-checks.py passed 23/23 the same day.
  Added (2026-09-28, PRESS-0178): look at the new styling in Chrome and
  Edge on the Windows box, light and dark (Windows Settings, Colours).
  Check the editor's box and proof sit side by side on a wide window.
  Decision (user, 2026-09-29): 0.5.0 stays an unpublished draft. The next public release
  is 0.5.1, carrying PRESS-0178's look; the Windows hand checks and signing run once, on 0.5.1.
  Added 2026-09-29 (PRESS-0182): on the Windows box, change a published
  entry's address, press, and open the old address in Edge and Chrome;
  it should land on the entry.
  Open (2026-09-29): every 0.6.0 item is shipped (PRESS-0123 last). The
  user is asked whether 0.6.0 replaces 0.5.1 as the next public release,
  so these hand checks run once, on whichever it is. Ask before tagging.
  Added the same day (PRESS-0123): on the Windows box, an entry holding
  {years_since: 2010-01-01} shows the number in the preview and on the
  published page.
  Decision (user, 2026-09-29, later that day): 0.6.0 replaces 0.5.1 as the
  next public release. The Windows hand checks and signing run once, on
  0.6.0. 0.5.0 stays an unpublished draft.
  Progress (2026-09-29): v0.6.0 is tagged and GitHub holds it as a
  DRAFT, both artefacts built, notes match CHANGELOG. Next: the Windows
  rows above, run on the draft's own zip; then the user runs
  scripts/sign-release.py v0.6.0.
  Superseded (2026-09-29, later): 0.6.0 cannot be signed. It was built
  with update_key.TRUSTED empty, because the signing key had never been
  made. The user made the key the same day; 0.6.1 carries it and is now
  the DRAFT to check. Run the Windows rows on 0.6.1's zip, then
  python3 scripts/sign-release.py v0.6.1. The v0.6.0 draft is never
  published.
  Progress (2026-09-29, evening): the user signed v0.6.1, and it is
  public and Latest, before the Windows rows ran. Those rows are still
  owed, now against the public 0.6.1. Run on the box's desktop the same
  day: the self-check reaches the keyring (WinVaultKeyring); double-
  clicking Start Pressless.bat opens Edge on /setup, dark, with the
  console window alongside; a second browser reaching the page through
  an SSH tunnel is refused 403 (the one-time link, PRESS-0151). Waiting on
  the user to finish Setup in Edge on the box, against the throwaway
  repository milnet01/pressless-publish-test.
  Progress (2026-09-30): Windows rows run on the public 0.6.1, on the box,
  driven from Linux over the browser's debugging port (BROWSER set to a
  wrapper, so the admitted browser is the driven one). Passed in Edge:
  Setup against the throwaway repository, key kept in WinVaultKeyring;
  light and dark on Setup, the list and the editor; box and proof side
  by side at the box's full window width; the preview keeps its
  stylesheets under sandbox=allow-same-origin (PRESS-0169); years_since
  shows 16 in the preview and on the published page (PRESS-0123); one
  real Press to site; Change address, press, and the old address lands
  on the entry (PRESS-0182); throwing away a draft and a published entry
  (PRESS-0128). Passed in Chrome after a relaunch: light and dark, the
  preview and its stylesheets, years_since, the old address, throwing a
  draft away. Dark was the browser's emulated preference, not the
  Windows Colours setting.
  Not run, still owed on Windows: PRESS-0142's fake-key sentence,
  PRESS-0146's Open folder, PRESS-0169's direct /preview script row,
  PRESS-0023's two-cycle update check, PRESS-0173's installer batch fix.
  Still owed anywhere: the save timing, and the words view read against
  the live site.
  The box is cleaned: key deleted from the vault, folder and task gone.
  The throwaway repository still exists.
  Later (2026-09-30): the throwaway repository is deleted, on the user's
  word. A later Windows row that needs a publish makes a new one.
  Added (2026-09-30): PRESS-0185 and PRESS-0186 are fixed on main and
  seen in headless Chrome on Linux only. The next Windows run presses a
  draft and a proof in Edge and Chrome and reads the line above the form
  and the Address field, without a reload.
  Owed on the 0.6.2 draft (2026-10-01), from PRESS-0122 spec section 7:
  a real Google sign-in from the packaged release in Firefox, Chrome and
  Edge on the Windows box, confirming the continue step keeps the
  cookie. Needs the user at the box to enter the Google password.
  Progress (2026-10-01): the Windows box has no Firefox, so the PRESS-0122
  sign-in row runs in Edge and Chrome only there. Edge round launched on
  the 0.6.2 zip; Chrome round next. Which browser the Linux sign-in used is not recorded.
  0.6.2 draft (2026-10-01): PRESS-0122's real Google sign-in PASSED on
  the Windows box from the packaged zip, in the user's own Chrome and
  then own Edge: each saved credentials.google_account "google" and a
  property id, the refresh token going to the real Windows keyring in
  the desktop session, launched through Start Pressless.bat. Firefox is
  not installed there. Still not run: a real publish through the
  button.
  0.7.0 (2026-10-02), on the draft's own Windows zip, fresh install on
  the box, then published with sign-release.py. Passed: the self-check
  reaches WinVaultKeyring in the desktop session; Setup against a new
  private throwaway repository, key kept in WinVaultKeyring; a real
  Press to site through the button, commit landed (first time this row
  ran); the console window owns Pressless; the Settings link; Google
  sign-in and the visitor page with picture flags and all three periods
  in the user's own Edge, Chrome and Firefox (Firefox installed that
  day; its sign-in re-saved settings, so the continue step kept the
  cookie). The press needed the starter files seeded first: an empty
  install still cannot press (PRESS-0126). Found: the site picker's
  radios sat centred above their names (PRESS-0201, fixed for 0.7.1).
  Box cleaned: keys, tasks and helpers gone, throwaway repository
  deleted; an empty pressless-check folder stays until the browsers
  started from it close. Still never run: PRESS-0142's fake-key
  sentence, PRESS-0146's Open folder, PRESS-0169's direct /preview
  script row, PRESS-0023's two-cycle update check, PRESS-0173.
  0.7.1 (2026-10-02): PASSED on the draft's zip. Self-check ok
  (store line fails over SSH by design). Setup in the desktop session,
  key in the keyring. Google sign-in by the user in Edge; Choose a
  different site then listed both properties with the radios beside
  their names, and switching saved, in Edge (driven), Chrome (driven)
  and the user's own Firefox (settings.json read back the chosen property's id).
  Signed and published. Box cleaned: no Pressless lines in cmdkey,
  task deleted; %TEMP%\pressless-check is empty but held by the
  user's Firefox, delete next visit. Publish was not re-run: nothing
  in 0.7.1 touches it.
  Placed in 0.8.0 on 2026-10-02: the rows still never run are owed
  before 0.8.0's release.
  Owed (2026-10-02) for PRESS-0126, its spec section 7: on the Windows
  box, an empty install with the starter box ticked, then the editor, the
  page editor's preview and a publish to a new repository; and setup's
  derived list over the first writer's repository root, which must keep
  every entry it kept before "look" joined the Builder's output. The
  stylesheet's contrast was computed by the WCAG formula (17.4, 7.8 and
  11.4 to 1) and the pages were seen rendered in Chrome.
  Owed (2026-10-02) for PRESS-0199, its spec section 7: a real
  property's web streams read through the Google step on the Windows box,
  and Google's Realtime report showing a visit to a page published with
  the counting code.
  Owed (2026-10-03) for PRESS-0183, on the released build of each
  system: after first-run setup, both boxes ticked, the menu entry and
  the desktop icon appear with the Pressless icon and start Pressless in
  its console window; Settings shows them ticked, and unticking removes
  each. Then move the AppImage (Linux) or the extracted folder (Windows)
  and start it from the new place: the shortcuts follow. On Windows, also
  a OneDrive-redirected desktop if the box has one, and pinning from the
  Start Menu. On GNOME the desktop icon may need Allow Launching.
  Owed (2026-10-08) for PRESS-0239, on the 0.8.0 draft, both systems:
  the wizard's site step shows the three looks with their pictures, one
  per row; a fresh install filled with each look builds and publishes in
  that look; and PRESS-0237's Your pages reads About, not about.
  Owed (2026-10-08) for PRESS-0236, on the 0.8.0 draft: a press from
  the entry editor (draft to published) and a save after it leave the
  press row where it was; the GitHub sign-in code appearing leaves Next
  where it was; a failure opens in a box with OK, in Edge and Chrome.
  Owed (2026-10-10) for PRESS-0231, now shipped: the whole-wizard
  GitHub sign-in run with the packaged build on the Windows box (the
  user signs in to GitHub there). User decision 2026-10-10: tag 0.8.0,
  then run every owed row on the release draft the same day, together
  with the user, and sign the draft only if they pass.
  2026-10-10, 0.8.0 Linux round (draft AppImage, then rebuilt from the
  fixes), as milnet02, new repository milnet02/pressless-test-080.
  Passed: whole wizard with GitHub sign-in (an expired code is replaced
  on the next Next); the code appearing leaves Next in place; the three
  looks with pictures, one per row; "Your pages" reads About; menu entry
  and desktop icon made, shown ticked in Settings, follow a moved
  program, removed on untick; a press and a save after it leave the
  press row in place from the page editor and the entry editor; a
  failure opens in a box with OK; a starter site replacing a site asks
  first. Each look built and went live: Harbour from first run, Sunrise
  and Meadow from a copy holding only settings.json (no second sign-in).
  by-hand-browser-checks.py 46 passed on the fixed code.
  Defects found and fixed: a moved copy built into its old site folder
  (1e18e79); the list's journal switch showed the opposite state
  (64dba26, from PRESS-0236); the Meadow look laid out the editor in two
  columns (cc7f71d). Filed: PRESS-0245, PRESS-0246, PRESS-0247.
  The 0.8.0 draft predates the fixes, so it is not to be published.
  Still owed: the Windows round on a build carrying them.
  Windows round on the 0.8.1 draft zip, 2026-10-10, part 1 (driven Edge):
  - passed: the wizard as milnet02 into a NEW repository with the
    Harbour look, live with that look
  - passed: "Your pages" reads About
  - passed: page editor and entry editor, where a press and a save
    after it leave the press row in place
  - passed: the journal switch matches options.json
  - passed: the Start Menu and desktop shortcuts are made, shown
    ticked, and removed on untick
  - passed: a failed press, caused by a draft file locked on Windows,
    opens in a box with OK
  - correct as specified: Undo is a toggle (PRESS-0015 decision 6),
    so it never reaches the first-publish refusal
  - filed: PRESS-0248 (looks have no dark version) and PRESS-0249
    (Drafts shows two same-named entries)
  - still owed on Windows: the Chrome start, PRESS-0199's visitor
    numbers, the console window, and the never-run rows (PRESS-0142,
    0146, 0169, 0023, 0173)
  Windows round on the 0.8.1 draft zip, 2026-10-10, part 2 (driven
  from Linux; the user was not at the box):
  - passed: a second start in Chrome; an entry edited, pressed live in
    11 s, and saved after, the press row in place
  - passed: the console window shows the self-check and "Pressless is
    running", keyring WinVaultKeyring
  - passed: PRESS-0146, Open folder opens Explorer on Pressless-data
  - passed: PRESS-0142, a fake key in Settings answers "GitHub would not
    accept your publishing key"
  - passed: PRESS-0169 in Chrome and Edge, a page's own Google script is
    blocked on its /preview address while the site's own script loads
  - FAILED: PRESS-0023 two-cycle, cycle 1 (public 0.6.1 offered 0.7.1):
    Update now closed Pressless and nothing came back. Fixed as
    PRESS-0250 (eeb2d55) for 0.8.2, so 0.8.1 is not to be published
  - filed: PRESS-0251 (a failed press's box reopens on every page)
  - still owed: PRESS-0199's visitor numbers with the user's Google
    sign-in; the 0.8.2 draft's self-check on Windows; a real update from
    a fixed version once one is published (PRESS-0023 and PRESS-0173)
  0.8.2 draft, Windows box (2026-10-12):
  - passed: the draft's zip --self-check in the desktop session: ok,
    folder Pressless-data, keyring WinVaultKeyring
  - passed: PRESS-0199. The user's Google sign-in in Edge (over VNC),
    then a property chosen; Pressless read its one web stream and saved
    its measurement id. A press from driven Chrome published; the live
    home page carried that id and the footer's Privacy link; a visit from
    the box's Chrome showed in Google's Realtime report as the test site.
  - found: PRESS-0252 (a choice from a stale list is dropped silently)
    and PRESS-0253 (switching property keeps the old counting code). The
    test went on after clearing the held id by hand.
  Every row owed on the 0.8.2 draft has now run.
  0.8.3, 2026-10-12, the last owed row (PRESS-0023 and PRESS-0173):
  - passed: the 0.8.3 draft's --self-check, Linux AppImage (keyring
    SecretService) and Windows zip in the desktop session (WinVault)
  - passed: a real update, public 0.8.2 to public 0.8.3, on both systems.
    0.8.2 offered 0.8.3; Update now swapped the file, closed, and opened
    again by itself (update.log: swapped, waiting, started). The reopened
    copy offered nothing and showed PRESS-0255's Privacy link, which only
    0.8.3 has.
  - harness note: started under cc-job, the Linux helper died before
    "started", because the job's unit ends with its main process. Started
    as a plain detached process, it passed. Not a defect.
  - not re-run for 0.8.3: Edge and Chrome, the console window, the
    keyring prompt, a real Publish. All passed on 0.8.2; 0.8.3 changed
    only credential error paths, Turn off, and the Privacy link.
  Every row this item tracked has now run.
  2026-10-14, 0.9.0 pre-release browser round, driven rather than by
  hand (7159894): scripts/by-hand-browser-checks.py passed 86/86 in
  Chrome 155, Firefox 146 (Playwright's build) and Edge 155 on the
  Windows box over CDP. Firefox found PRESS-0269 and PRESS-0270, both
  fixed; both fixes also checked in the installed Firefox 157 through
  Selenium. That covers the Firefox and Edge rows owed by PRESS-0216,
  0217, 0260, 0261, 0263, 0264 and 0265. Still owed, on the 0.9.0
  draft before sign-release.py: the Windows console window, the real
  keyring prompt in the desktop session, a real publish through Press
  to site, and PRESS-0195's real Remove and Rename to a GitHub test
  repo.
  2026-10-15, the 0.9.0 draft on the Windows box, driven from Linux:
  - passed: the draft zip's --self-check in the desktop session: ok,
    folder Pressless-data, keyring WinVaultKeyring
  - passed: the console window from Start Pressless.bat shows the
    self-check and "Pressless is running"
  - passed: the real keyring read. A fresh copy given only a settings
    file opened with the GitHub sign-in held in the vault, and Settings'
    repository check passed with it
  - passed: a real publish. Settings' starter site, Sunrise look, pressed
    to milnet02/pressless-test-3 after "Replace the site on GitHub"
    (99774d7); the live page carried the new site name
  - passed: PRESS-0195's real add, Rename and Remove, one press each
    (8a91732, 8ea95d6, 4124fe5). Rename left a forwarding page at the old
    address and the menu followed; Remove took both files and the link
  - found: PRESS-0272, the replace refusal box reopens after the
    replace is confirmed
  Every row owed on the 0.9.0 draft has run. 0.9.0 is signed and
  published.
  2026-10-15, 0.9.1 draft, Windows box, all rows passed. Draft zip
  unpacked to a fresh folder with only settings.json; started from a
  desktop task. Settings reported the existing GitHub key from the
  Windows vault (no prompt needed); the console window read "store:
  keyring Windows WinVaultKeyring". Driven Edge: starter site ticked,
  Home pressed over milnet02/pressless-test-3, refused with the replace
  link; confirmed the replace; back on the page no box reopened and
  /press read empty (PRESS-0272). Pressed again: published, and the live
  site served the new homepage. /setup/google showed the sign-in button
  without the review notice (PRESS-0243). Chrome 155: home and an editor
  loaded with no page errors. Box folder, browsers and helpers removed.
  Owed before 0.10.0 ships (2026-10-16): by-hand Firefox and Edge
  checks of PRESS-0273, PRESS-0197 and PRESS-0278's screens, and of
  PRESS-0227's Settings rows once built (docs/working-here.md
  § Windows and browser checks). Chrome passed for each. At the 0.10.0
  release, message the ants-projects-hub-website session with the
  version number: it already holds the About page's independence
  wording (PRESS-0278).
  2026-10-16, later: the Edge and Firefox rows owed before 0.10.0 ran on
  the Windows box over VNC, by the user, against this session's source
  (portable Python, throwaway folder): PRESS-0227's Settings rows,
  PRESS-0273's style piece, PRESS-0197's upload and Files screen,
  PRESS-0278's About page. All passed in both. Found on the way and filed
  in 0.10.0: PRESS-0279 to PRESS-0288 (six defects, fixed next; two
  user-placed enhancements; the view switch and buttons the user asked for). Still owed at
  the 0.10.0 release: the hub message (PRESS-0278).
  2026-10-19: owed before the 0.10.0 release. (1) On the release
  commit, run scripts/windows-gate.sh wintest --browsers edge firefox;
  both browsers gave 120 of 120 at a1be862. (2) Edge by hand: the top
  bar's links shown as buttons (PRESS-0286); no browser row covers it.
  (3) Windows box: an old-layout Pressless-data moving into
  sites/site-1 on first start, the restart opening the other site in a
  new tab, and the daily backup landing beside it. (4) The hub message.
  2026-10-19, 0.10.0 cut (bdb0476, tag v0.10.0 pushed). Gate on the
  bumped tree: Linux 1338 passed, 4 skipped; Windows box 1248 passed.
  GitHub CI and Release green; the draft holds the Windows zip and the
  AppImage, notes match the changelog. Not signed yet.
  (1) passed: windows-gate.sh --browsers on bdb0476. Firefox 120/120;
  Edge 118/120, then 120/120 on a rerun (PRESS-0293, a timing flake).
  (2) and (3) staged for the user over VNC: the draft zip unpacked to
  the box's Desktop\Pressless-check beside an old-layout Pressless-data
  made by 0.9.1's own settings.save and starter.fill. Steps given: start
  it, look at the top bar in Edge, Sites, Start a new site, Open the
  other, see it reopen in a new tab. After, check over SSH that
  Pressless-data\sites\site-1 exists and Pressless-check\Pressless-backups
  holds a backup; then delete Pressless-check.
  Then python3 scripts/sign-release.py v0.10.0, then (4) the hub message.
  2026-10-22, the 0.10.0 draft zip on the Windows box, driven from
  Linux over Edge 155's debug port (not by hand):
  - passed (2): the top bar's nine links are buttons: 1px border,
    round ends, no underline. At 1280 wide the bar wraps to two rows.
  - passed (3): first start moved the old-layout Pressless-data into
    sites\site-1, and a backup zip landed in Pressless-backups beside it.
    Sites listed the moved site. Start a new site restarted into site-2's
    setup in a new tab; Open on the other did the same with site-1.
    The old port refused within 3 seconds of a restart.
  Box folder, Edge profile and task removed. Owed: sign-release.py
  v0.10.0, then (4) the hub message.
  2026-10-22, 0.10.1 (c1fe0b3): gate on the bumped tree green, Linux 1394
  passed, Windows box 1299. windows-gate.sh --browsers on c1fe0b3: Edge
  155 120/120, Firefox 146 120/120. Draft zip on the box, driven over
  Edge's debug port: console window shown; the vault key served setup;
  a real publish through the Publish button reached the live test site;
  the Import offer and /import's five steps ran on an empty copy in
  Edge, a non-WordPress file was refused, a small export came in; Chrome
  155 loaded home, an editor and /import with no page errors. Box
  cleaned; the github@ and google@Pressless vault entries were kept,
  as the next round needs them. Signed and published; hub told
  (message 819).
  2026-10-31: owed by hand before the next release: PRESS-0210 spec § 7
  and PRESS-0218 spec § 10.
  2026-11-01: PRESS-0333 spec § 7 also owed by hand before the next release:
  a scratch repository built by an Actions workflow with a custom domain.
  Nothing here has run against real GitHub, including GitHub's refusal of a
  workflow change, the 204 from PUT pages, the domain surviving the switch,
  and how long the old site stays up.
  PRESS-0222, owed by hand before the next release, on a scratch
  repository with a domain: set_domain's PUT pages with only cname on a
  branch build; whether GitHub also commits a CNAME beside ours; the old
  address forwarding; certificate state "approved" meaning ready;
  enforce_https answering 204; the records for a www name. Also
  2026-11-01: the takeover push's Windows-box run did not happen
  (wintest: no route to host); GitHub's Windows job passed instead. Run
  the box gate before the next release.
  2026-11-01: the Windows box answered again, and scripts/windows-gate.sh wintest
  passed on 60a1ea7: 1534 passed, 113 skipped. That settles the box gate owed by
  the takeover push. It is the suite only, so the browser rows and the hand
  checks above are still owed on the release commit.
  PRESS-0211 spec section 7 is also owed by hand before the release that carries it,
  once built: a real scratch Firebase project with no billing account, each setup step
  read against the console, a real publish and vote in three browsers from both
  systems, what GitHub and Google do about the published key, App Check over plain
  calls, and the rules on real Firestore.
  2026-11-01, the user: the custom-address rows (PRESS-0222, PRESS-0333) run from
  2026-11-02 at the earliest, on a throwaway sub-address under the hub's domain,
  removed after. Firebase: the user's Google account lists one Firebase project,
  another app's, and neither the writer's site nor its generator mentions Firebase,
  so no existing project serves PRESS-0211 section 7.
  PRESS-0081 spec section 7 is also owed by hand before the release that carries it: a
  real key on a scratch Google project and a real public channel, each setup step read against
  the console, the screen looked at in a browser, more than 50 videos, hidden counts, a wrong
  key, and a used-up quota. The user chose on 2026-11-01 to do PRESS-0211's Google screens
  themselves, on a throwaway project with no billing, not started when this was written.
  2026-11-03: PRESS-0211 spec section 7 PASSED on a throwaway Firebase project
  with no billing account, publishing to milnet02/pressless-test-3. Setup ran
  through firebase-tools and Google's APIs, because Google refuses sign-in in an
  automated browser; the user pressed Authentication's Get started, which step 4
  now names. Pressless's Check answered "ready". Vote, change, reload, take back,
  and a second browser's count all held in Firefox and Chrome on Linux and in
  Edge and Playwright Firefox on the Windows box. A signed-out write was refused.
  App Check: with enforcement on, Firestore's REST interface refused a vote
  without X-Firebase-AppCheck and accepted it with one, so App Check stays. A
  reCAPTCHA Enterprise key was made without billing, and the published page voted
  with it in all four browsers. GitHub raised a google_api_key alert within
  minutes and did not block the push; Google sent no exposed-key email during the
  test, only reCAPTCHA's welcome email. Not read against the console: steps 1, 2,
  3 and 5, set up by command line instead. Google refuses "ssl" in a project id,
  so an id containing "pressless" fails.
  2026-11-03, PRESS-0081 spec § 7, real key on a scratch Google project:
  - Setup steps against the console: FAILED as written. They assumed
    the console was familiar (no project picker, "restrict" unclear).
    Rewritten in Words to name each button; the user confirmed them.
  - Save on a real key and channel: PASSED (YouTube knew the channel).
  - 50 ids a call: PASSED; @NASA read 500 of 6,195 videos in batches.
  - Figures against YouTube's page: PASSED; a video's views identical,
    likes 468,980 against the page's 468K.
  - Comments off: YouTube omits commentCount, which shows "hidden";
    the page says comments are turned off. PASSED.
  - Hidden subscribers: NOT RUN. No such channel among about 550
    searched, and YouTube Studio's Advanced settings offer no switch.
    Locked by test_hidden_is_not_zero only.
  2026-11-03, real GitHub, from source on Linux (key in memory only):
  PRESS-0218 § 10 PASSED. A fresh install signed in, took in the
  test account's Pressless-made repository (1 entry, 3 pages, counts as
  found), and wrote nothing to GitHub; a publish after it landed one
  commit. Its words are plain and say what stays behind. The run FOUND
  that the list omitted the Like and Dislike buttons and the YouTube
  channel, so the publish dropped the buttons unwarned: fixed in 5b97e77.
  PRESS-0222 PASSED on a test sub-address: the records shown matched;
  GitHub took the name and a CNAME file; the certificate read "approved"
  while some GitHub servers still served the old one, and https opened;
  http redirected about twenty minutes later. A publish after kept the
  CNAME and wrote the new address into the sitemap. Still owed:
  PRESS-0210 § 7 and PRESS-0333 § 7.
  2026-11-03, later: PRESS-0333 § 7 PASSED on a scratch repository built by
  Jekyll through GitHub's Pages workflow, with a domain and https. Setup
  through Finish wrote nothing; the delete link worked signed in; the
  takeover kept the domain and https; old addresses forward; the About
  page is pixel-identical before and after; a publish after kept CNAME.
  It FOUND that GitHub never built the switched site, so the old one
  stayed up (fixed in c7e82d6, POST pages/builds), and three wording
  faults on the site step (fixed in 54edb55). PRESS-0210 § 7's repository
  route PASSED: a hand-made plain site (4 pages, a picture, a PDF) came
  in whole, one publish, every old address answers, the garden page
  matches by pixel. Still owed: PRESS-0210's ZIP route published and
  compared, and § 4.2's ZIP steps read on Windows and Linux.
  2026-11-04: PRESS-0210 § 7's ZIP route PASSED from source on Linux,
  real GitHub (key in memory only). A fresh setup made pl-zip-scratch,
  starter unticked; the ZIP came in through /import/folder (4 pages, a
  picture, a PDF), one publish, every old page address forwards. Pixel
  compare with the original folder: About and Contact identical; Home
  and Garden differ only inside the picture, by at most 1 of 255, from
  the builder's re-save of photographs. Old picture and stylesheet
  addresses 404: the spec forwards pages only.
  § 4.2's ZIP steps: Linux fits Dolphin's Compress submenu and GNOME's
  Compress…, and an Ark-made ZIP (top folder, .git inside) read whole.
  Windows: the box is Windows 10, whose Send to holds the entry. FOUND
  that Windows 11 hides Send to behind Show more options (Microsoft's
  own steps): fixed in 305efd3. Also fixed a flaky gate test in ce609cd.
  Cleanup done: the domain off pressless-test-3 (Pages and its CNAME
  file), the three scratch repositories deleted, local scratch removed.
  The DNS rows scratch-a and scratch-b are the user's to delete.
  0.14.0, 2026-11-10, all PASSED on the release commit a82400d:
  windows-gate.sh --browsers edge chrome, 164/164 in each. Draft round
  on the box: the draft's Windows zip, started by Start Pressless.bat
  from a desktop task; its console window shows the report with "store:
  keyring Windows WinVaultKeyring"; a real publish through Press to
  site and Publish now put draft-0-14-0-check live on
  milnet02/pressless-test-3. Signed and published after.
  1.0.2, 2026-11-17, on the release commit b81b420: windows-gate.sh
  --browsers edge chrome, 173/173 in each (Firefox 173/173 on the commit
  before). Draft round on the box: the draft's Windows zip started by Start
  Pressless.bat from a desktop task; its console shows "store: keyring
  Windows WinVaultKeyring" (/about reads 1.0.2); a real publish through
  Press to site and Publish now put draft-1-0-2-check live on
  milnet02/pressless-test-3. The vault's Pressless entries went 2 to 3: the
  new one is target "Pressless" holding account github. keyring's Windows
  backend files the newest secret under the bare service name and keeps
  the older ones as account@service, so a re-saved GitHub sign-in shows
  this; not a defect. Signed and published after. v1.0.1 has no release.
  1.1.0, 2026-11-21: every by-hand check passed. Linux, draft AppImage on
  Plasma: the user ran PRESS-0204 § 7's tray check (icon, Open after the
  browser closed, Restart, Stop). Windows box, draft zip from a desktop
  task, by a helper: starts, console report with WinVaultKeyring, a real
  publish to pressless-test-3 (page live), vault count 3 before and after,
  the tray check, and German on the bar. Then signed and published; the
  real 1.0.2 to 1.1.0 update on Linux passed (PRESS-0408 note).
  1.2.0, 2026-11-23: every by-hand check passed on the draft, by a
  helper on the Windows box. The zip starts from a desktop task; the
  console reports WinVaultKeyring; a real publish put draft-1-2-0-check
  live on pressless-test-3; Send my log names Google's error message and
  sent (its issue closed); Chrome renders; the tray's Restart keeps the
  tab working, and Settings' Restart moves it to Your site with no new
  tab; the vault held the same entries before and after. Then signed and
  published.
  1.2.2, 2026-11-24 (v1.2.1 is a tag with no release: its build failed
  on two test defects, fixed in 5302b3d and 7a8e6fd). Every by-hand check
  passed on the draft, by a helper on the Windows box: the zip starts from
  a desktop task; the console reports WinVaultKeyring; a real publish put
  draft-1-2-2-check live on pressless-test-3 (200); Send my log reached
  the redeployed relay and filed its issue (closed); Chrome renders; the
  tray's Restart keeps the tab where it was, and Settings' Restart moves
  it to Your site, with no new tab either way, as at 1.2.0; the vault
  held the same entries before and after.
  1.3.0, 2026-12-14. Every by-hand check passed on the draft, by a helper
  on the Windows box: the zip starts from a desktop task with its console
  window; --self-check reports WinVaultKeyring; a real publish put
  draft-1-3-0-check live on pressless-test-3 (200); Send my log filed its
  issue (closed); Edge and Chrome render; the tray's Restart keeps the
  tab, Settings' Restart moves it to Your site, no new tab either way;
  Arabic turns the screens right-to-left; the vault held the same entries
  before and after. Then signed and published with all six files.
  **Layman:** Some checks that only a person can do were never done; they are owed before the next release.
  Kind: test.
  Source: review residue 2026-09-21, from the three items' own shipped notes.

- ✅ [PRESS-0179] **A "Suggest or report a problem" button opens a ready-filled issue on GitHub.**
  Today the only route is the README's Getting help section, which a
  user of the downloaded app never sees.

  - A button on every screen opens the browser at the repository's
    new-issue page, with the title and a short form already filled in:
    the Pressless version and the operating system, then blanks for what
    they pressed, what they expected and what they saw.
  - Nothing else is sent. No site address, no entry text, no settings,
    no log. The user reads and edits it before submitting.
  - Say before it opens that the issue is public, and point a security
    problem at SECURITY.md's private route instead.
  - Every Pressless user already has a GitHub account, because publishing
    goes through one, so this needs nothing new from them.

  Ruled out, and why:
  - Filing the issue with the user's own publishing key: it is scoped to
    their site, and widening it to file issues asks for more power than
    publishing needs.
  - A form posting to a server of ours: a server to run, spam to
    handle, and no secret can ship inside a public app.
  - Email: it needs a public address, and gives no shared place for
    answers.

  GitHub Discussions is off on the repository. Turning it on would give
  questions and ideas their own place, and the button could offer both.
  Decision (user, 2026-09-29): issues only; GitHub Discussions stays
  off.
  Resolved (2026-10-02): no spec, by spec-format section 1 (one part, a
  new page and link). src/pressless/report.py adds /report; the Face's top
  bar links it on every screen, failure pages included. Tests in
  tests/test_report.py and tests/test_face.py; four mutations, all killed.
  Seen rendered at desktop and phone widths in headless Chrome.
  **Layman:** A button in the app lets people send a suggestion or report a problem, without leaving anything private behind.
  Kind: feature.
  Source: user-request-2026-09-28.
  Lanes: face.

- ✅ [PRESS-0203] **Restart Pressless from inside the app.**
  Asked for by the user 2026-10-02. Where the button lives is open
  (Settings was the user's suggestion). Today a restart means closing
  the console window and starting Pressless again. A restart drops the
  opening link's session (PRESS-0151), so the page has to reach the new
  server somehow: the new launch opens a fresh tab, and the old one
  should say so rather than going dead. Read with PRESS-0204, which
  would be the other way to restart.
  Recommendation for the user (2026-10-02), not yet asked: put Restart on
  the Settings page, which the top bar of every screen links. Why: the
  user suggested Settings, and it needs no new place in the screens.
  Settled 2026-10-03: the user said to go ahead with the
  recommendations. Restart goes on the Settings page.
  Shipped 2026-10-05. The user chose an in-place restart with a
  confirm step. Settings links to /restart (restarting.py), which asks
  first; its POST asks the launcher, after the reply is sent, to stop the
  Face once editor.LOCK is free and serve a fresh one behind the same
  folder lock, opening a new tab. PRESS-0013 § 4.5 step 6 records it.
  Four mutations, each killed. Linux gate 948 passed, 3 skipped; the
  Windows box was unreachable, so its run is owed before the push.
  **Layman:** A Restart button, for example in Settings, so you can restart Pressless without hunting for its window.
  Kind: feature.
  Source: user request 2026-10-02.
  Lanes: Face, Launcher.

- ✅ [PRESS-0220] **Wizards walk him through the rare tasks that take many steps, one step per screen.**
  The user asked for wizards on 2026-10-03 and left the choice of tasks
  to Claude.

  Which tasks get one: a task done rarely, so nobody remembers its steps;
  with several steps that depend on each other, often on another site
  (GitHub, Google, a domain seller); and where a wrong step is costly or
  hard to see. Everyday work (writing, publishing, undo, photographs,
  pages) stays one click and never becomes a wizard.

  The wizards, each built with the item that owns its task:
  - Setting up from nothing: GitHub account, repository, Pages, key,
    site details and identity, shortcuts. Built with PRESS-0212,
    PRESS-0213 and PRESS-0183's offer.
  - Counting visitors: Google Analytics and the Google sign-in, which
    PRESS-0199 and PRESS-0122 now explain on one page.
  - Bringing a site in: WordPress, a GitHub repository or a folder of
    pages. Built with PRESS-0125, PRESS-0218 and PRESS-0210, since
    Import runs once and cannot be repeated.
  - Moving to a new computer, or making a backup: PRESS-0221.
  - Using his own domain name: PRESS-0222.

  What every wizard shares: one step per screen, Back and Next, a line
  saying which step of how many, a check before Next where a step can be
  checked (GitHub answered, the key works), and leaving it halfway keeps
  what was done so it can be resumed. Each step links to its page in the
  manual (PRESS-0219).

  This item builds the shared pattern and the first wizard, setup.
  Spec 2026-10-03: the shared pattern and the setup wizard are specified
  together in docs/specs/PRESS-0212-setup-wizard.md (section 4.1 is the
  pattern). The manual link per step waits for PRESS-0219.
  Shared pattern built 2026-10-03: src/pressless/wizard.py, tests in
  tests/test_wizard.py. Ships with PRESS-0212 once its by-hand run passes.
  The other wizards stay with their own items.
  User 2026-10-05: first-run setup stays a full page; every other wizard
  opens as a modal dialog over the page it starts from, sleek and modern.
  The Settings help (PRESS-0228) is the dialog pattern to build on.
  Shipped 2026-10-05 with PRESS-0212, whose by-hand run passed on Linux
  and the Windows box: the shared pattern and the setup wizard are both
  in. The per-step manual link still waits for PRESS-0219 (1.0.0); the
  other wizards, as modal dialogs, are built with their own items.
  **Layman:** For the few jobs that take many steps and are done once in a while, Pressless guides you one screen at a time, so you never have to remember what comes next.
  Kind: feature.
  Source: user-request-2026-10-03.
  Lanes: face.

- ✅ [PRESS-0226] **Test files share one browser helper instead of four copies.**
  Found while building PRESS-0212: tests/test_setup.py, test_editor.py,
  test_dashboard.py and test_google_setup.py each define a class _Browser
  that logs in to a served Face and sends requests; other files import one
  of them. Move one into tests/_face_session.py beside session_cookie and
  point every file at it. The user's rule (2026-10-03) is to refactor
  duplication when found; filed rather than done inside PRESS-0212 to keep
  that commit to its feature.
  Resolved (2026-10-03): tests/_face_session.py holds one Browser with
  request(); six files (test_face's _Client and test_publishing's were
  two more than counted) keep only their own steps on top. Suite 911
  passed, 18 skipped, unchanged.
  **Layman:** The tests that click through Pressless's pages use one shared helper, so a fix to how they log in is made once.
  Kind: refactor.
  Source: in-session-2026-10-03.
  Lanes: tests.

- ✅ [PRESS-0228] **A "?" beside each Settings box explains where its answer comes from.**
  Asked for by the user 2026-10-05, from a screenshot of the old
  setup form. Settings only: the first-run wizard already explains each
  box on its own step, and the help shares the wizard's GitHub steps
  rather than copying them. A native dialog, opened by the Face's page
  script; Close or Escape shuts it.
  Shipped 2026-10-05. wizard.field takes fixed help HTML and adds a
  "?" button outside the label plus a dialog; the Face's page script
  opens it. The key and repository steps are now one copy each, shared
  with the wizard. Two mutations killed; headless Chrome opened the
  dialogs and shut them by Escape and by Close, with no script errors.
  Linux gate 949 passed, 3 skipped; the Windows box was unreachable.
  Not checked by hand: the Google Analytics menu names in the
  measurement id's help.
  **Layman:** A question-mark button next to each box in Settings opens a window saying where to find what goes in it, and how.
  Kind: feature.
  Source: user request 2026-10-05.
  Lanes: Face, Setup.

- ✅ [PRESS-0229] **The Pages step tells him to re-point a repository that already serves a site another way.**
  Found in the by-hand run: the user picked an existing public
  repository whose Pages is built by a GitHub Actions workflow
  (build_type "workflow") with a custom domain. The Pages step refused
  correctly and wrote nothing, but its hint says to choose Deploy from a
  branch, main and / (root). Following it would stop that site being
  built. Where Pages is on and its build_type is "workflow", or it
  already carries a custom domain, the hint should say the repository
  already publishes a site another way and send him back to choose a
  different repository, never to re-point it.
  Shipped 2026-10-05: _ELSEWHERE now says the repository already puts a site
  on the web another way and to choose a different, new repository, and
  never to change its Pages settings. PRESS-0212 § 4.4 amended to match;
  review not run, by the user's choice. INV-8's test asserts the new hint
  and the old advice's absence.
  **Layman:** If the repository you pick already publishes a website some other way, setup tells you to change its settings, which would take that website offline; it should tell you to pick another repository instead.
  Kind: fix.
  Source: by-hand run of PRESS-0212 § 7, 2026-10-05.
  Lanes: Setup.

- ✅ [PRESS-0230] **The key instructions omit Administration, so Pressless can never switch Pages on.**
  Found in the by-hand run: a key made exactly as the wizard says
  (Contents and Pages, Read and write) wrote .nojekyll, then POST
  /repos/{owner}/{repo}/pages answered as refused. GitHub's permission
  reference lists that endpoint under BOTH Administration (write) and
  Pages (write). The user chose 2026-10-05 to ask for Administration
  rather than have him switch Pages on by hand, accepting that the key
  can then delete or hide the repository. Fix the shared key steps
  (_NEW_KEY), the _NO_PAGES_WRITE hint, and the Settings help's "and
  nothing else", which stops being true.
  Shipped 2026-10-05: the shared key steps set Contents, Pages and
  Administration to Read and write; _NO_PAGES_WRITE and the Settings key
  help say so, and the help no longer claims "nothing else". PRESS-0212
  § 4.4 amended; review not run, by the user's choice. Proved by hand: the
  same key, given Administration, switched Pages on in the 2026-10-05 run.
  **Layman:** The steps for making the GitHub key leave out one permission, so setup always stops at "switch the site on" even when you followed them exactly.
  Kind: fix.
  Source: by-hand run of PRESS-0212 § 7, 2026-10-05.
  Lanes: Setup.

- ✅ [PRESS-0231] **Sign in with GitHub, so Pressless makes the repository and switches the site on itself.**
  Asked for by the user 2026-10-05 during the PRESS-0212 by-hand run,
  whose hardest step was making the fine-grained key by hand. Needs a
  spec: the choice between a GitHub OAuth app (device flow; the
  public_repo scope reaches every public repository) and a GitHub App
  (installed per repository, but it cannot create the repository it has
  not been installed on yet), what the token can reach, where it is kept,
  and GitHub's own registration, as the Google sign-in needed (PRESS-0122).
  Placed in 0.8.0 by the user 2026-10-05: the hand-made key is the
  biggest thing in a stranger's way.
  User decision 2026-10-05: a GitHub App, not an OAuth app. Research the
  same day: an OAuth token needs the full `repo` scope to switch Pages
  on (every repository, private ones too, never expiring). A GitHub App's
  user token carries only the permissions it asks for, expires in 8
  hours, renews without a client secret when made by the device flow,
  and the person can remove the app in one click. Its Administration
  permission can delete a repository, which today's hand-made key
  already can. This overturns PRESS-0212 § 3 decision 1, "Pressless
  does not create the repository" (2026-10-03).
  Spec accepted 2026-10-05: docs/specs/PRESS-0231-github-sign-in.md, one
  review round (two cold lanes, eight findings, all fixed; the fixes were
  read by no lane). Before building the install step's words, register
  the GitHub App and record what its install page offers an account with
  no repositories (spec § 7).
  Progress (2026-10-05): built from the spec and tested against
  doubles; CLIENT_ID and APP_SLUG are still empty, so no copy offers
  it yet. Still owed before this ships: the maintainer registers the
  GitHub App (docs/working-here.md has the steps) and fills both
  constants; spec section 7's look at the install page from an account
  with no repositories, then the install step's words checked against
  it; spec section 7's whole-wizard run on Linux and the Windows box;
  and the README's Getting started, which must wait until the
  constants ship or it would say something untrue.
  Decided with the user (2026-10-05): build before registering;
  the app is named Pressless and registered under the maintainer's
  own account; the install-page look uses the spare test account.
  Unconfirmed: GitHub's permission reference lists the PUT that adds
  a repository to an installation under a permission named for
  installation repository access, which the registration form may not
  offer. The by-hand run must confirm include() works with Contents,
  Pages, Administration and Repository creation alone.
  Progress (2026-10-05): registered as "Pressless App" (pressless-app) —
  GitHub reserves "Pressless" for another account. Constants filled and
  pushed in cb90841. The form offers no Repository creation; the first real
  run must prove a repository is created with Administration alone. Still
  owed: § 7's install-page look (milnet02's leftover pressless-test-2 to be
  deleted first), the whole-wizard run on both systems, README § Getting
  started.
  Progress (2026-10-05, later): § 7's install-page look and a full
  sign-in setup ran from source on Linux as milnet02 (no repositories):
  sign-in, install (All repositories), repository created with
  Administration alone, Pages, a starter-site publish live at
  milnet02.github.io, and the done page's narrowing steps all worked.
  Fixed from it: Pages GitHub switches on itself for <account>.github.io
  answered 409 (19b1d1d); install and done-page words now follow GitHub's
  pages, and the sign-in step asks for the account and refuses any other
  (169eb27, INV-14; the user said no review round for it). Still owed:
  include()'s PUT against real GitHub (needs a run choosing Only select
  repositories with an existing repository); § 7's whole-wizard run with the
  packaged build on Linux and the Windows box; README § Getting started.
  The test sign-in's refresh token sits in this Linux PC's keyring under
  Pressless/github; the user removes it (keyring steps are theirs).
  Progress (2026-10-05): README's Before you start now describes
  signing in, not making a key (31fef81). Still owed: include()'s PUT
  against real GitHub; § 7's whole-wizard run with the packaged build
  on Linux and the Windows box.
  Progress (2026-10-05): include()'s PUT ran against real GitHub
  (packaged build, milnet02, Only select repositories): refused. It needs
  GitHub App installation repository access, which the registration form
  does not offer, and GitHub had already added the new repository itself.
  Replaced by reaches() plus a hint naming the clicks, the user's choice
  (6f16962); the install step also covers an app already installed.
  Still owed: finishing that packaged run (pages, publish, View your
  site) and the Windows box run.
  Decided (user, 2026-10-08): the Windows box run happens once, on the
  0.8.0 release draft, together with PRESS-0133's rows.
  Resolved (2026-10-10, user decision): shipped so 0.8.0 can be
  tagged; the code is complete. Its last check, the whole-wizard run
  with the packaged build on the Windows box, is owed on the 0.8.0
  release draft and is tracked in PRESS-0133, which stays open.
  2026-10-23: second review round, one loop (the user's budget), gating
  PRESS-0218's edit to § 4.3 step 2 and INV-6. Eight findings verified,
  seven fixed (most recording the shipped code), one filed as
  PRESS-0334; no lane read the fixes.
  **Layman:** Instead of making a GitHub key by hand, you sign in with GitHub once, and Pressless creates your site's repository and puts it on the web for you.
  Kind: feature.
  Source: user request 2026-10-05.
  Lanes: Setup, Publisher, Credentials.

- ✅ [PRESS-0232] **A link to the live site, wherever Pressless shows the site's address or a publish.**
  Asked during PRESS-0231's by-hand run on a new account: after "Press to
  site" says "Published. Your site shows it within a few minutes.", nothing
  in Pressless opens the site. Nothing does anywhere: no link carries
  settings.site_address. Proposed: a "View your site" link in the top bar
  beside Settings once setup is done, and the published note linking to
  that page's own live address. The setup done page and the last step name
  the address as plain text; they link it too.
  Resolved (2026-10-05, 6c3e331): "View your site" in the top bar
  once settings hold an address; both editors' published note copies
  that link; setup's last step and done page link the address. The note
  links the site, not the page just published: an entry's address
  depends on its date and on the journal being on. Owed: a look at the
  published note's link in a browser, on PRESS-0231's packaged-build run.
  Checked (2026-10-05): the top bar's link opened the live site on
  the packaged Linux run. The published note's copy of it was replaced
  by PRESS-0234's View your site button (ea91c9c).
  **Layman:** One click from Pressless opens your site as visitors see it.
  Kind: ux.
  Source: user-request-2026-10-05.

- ✅ [PRESS-0233] **A refusal tells a signed-in person to sign in again, not to re-enter a publishing key.**
  Seen on PRESS-0231's packaged run: GitHub refused a request during
  sign-in setup, and the page said "GitHub would not accept your
  publishing key. Enter your publishing key again in Settings". The
  words come from face.py's message for publisher.Refused, which
  knows nothing of sign-in. With sign-in they should point at signing
  in again from Settings (/setup/github).
  Resolved (2026-10-08, 2a97a5c): publisher.SignInRefused, a Refused,
  is raised for a ghu_ pass and by every sign-in module refusal; its
  sentence links to /setup/github. No CHANGELOG line: sign-in is
  itself unreleased, so this fixes nothing a release carried.
  **Layman:** When GitHub turns Pressless away, the message tells you to sign in again rather than to type a key you never made.
  Kind: fix.
  Source: in-session-2026-10-05.
  Lanes: Face, Setup.

- ✅ [PRESS-0234] **View your site beside Press to site, and one fixed status line under the press row.**
  The user missed the top bar's link on PRESS-0231's packaged run
  (partially sighted). Asked: a button beside Press to site, greyed
  out until there is something to see (no address, or a starter site
  never published), turned on by a publish in the page. And no status
  between buttons: one status line of its own, a fixed size, saying
  where the page stands between presses (On your site / Changes not
  published yet / Not on your site yet), with Undo reporting there
  too. The published note's copy of the bar link (PRESS-0232) goes:
  the button beside it replaces it.
  Progress (2026-10-05): built in ea91c9c. Owed: a look in a real
  browser on the packaged build before it ships.
  Progress (2026-10-06): hand check on the packaged Linux build passed for the
  layout: three buttons in one row, "Published. Your site shows it within a
  few minutes." in the fixed line below, nothing moved. It found a refused
  press (paragraph count changed) leaving the line on "On your site";
  fixed in efacf5c, which now says "Not published, because...". Still owed
  before shipping: the user's look at that message on the rebuilt test copy
  (cc-job pressless-handrun). Then flip to shipped and write changelog
  lines for this, PRESS-0231's changes and the PRESS-0236 save-hint fix.
  Resolved (2026-10-07): the user looked at the rebuilt test copy and
  confirmed the refused press says "Not published, because..." and that
  nothing moves.
  **Layman:** Next to Press to site there is now a View your site button, and publishing news appears in one steady line below the buttons instead of pushing them around.
  Kind: ux.
  Source: user-request-2026-10-05.
  Lanes: Face, Editor.

- ✅ [PRESS-0235] **Publishing status survives leaving the page.**
  Seen on PRESS-0231's packaged run: Show me the code during a press
  loads a new page and the result is lost, though the publish finished.
  Pressless keeps the running press and its outcome itself; every
  editor and the list show it in the press row's status line and ask
  until it ends. Touches the Face, both editors, the list and
  publishing, with two pages and Undo mid-press to settle: the user
  chose a short spec and one review round before building (step 2 of
  PRESS-0234).
  Progress (2026-10-07): spec accepted after one review round
  (cd84e2d, 6 findings fixed); built in f5d3c8c. test_pressing.py's 8
  tests pass and 9 hand mutations, one per invariant, were each caught;
  local-ci 997 passed, 9 skipped; Windows tests not run (wintest off).
  Still owed before shipping: the by-hand browser check spec § 10 names
  (two tabs: Press to site in one, open an editor and the list in the
  other; buttons disable, the line asks then shows the outcome, the
  holding page reloads into the editor, a busy refusal keeps the typing,
  Undo the same), then the CHANGELOG Added entry.
  Progress (2026-10-08): the user ran the two-tab browser check on
  the test copy and it passed. Still owed: the CHANGELOG Added entry,
  then the flip to shipped.
  Resolved (2026-10-08): CHANGELOG Added entry written; shipped.
  **Layman:** If you click away while your site is publishing, the page you land on still says it is publishing, and then whether it worked.
  Kind: feature.
  Source: user-request-2026-10-05.
  Lanes: Face, Editor, Publisher.

- ✅ [PRESS-0236] **No status message moves a control anywhere in Pressless.**
  The user's standing rule (2026-10-05): every control keeps a fixed
  size and position for a given window size, and status text goes in
  a place that already reserves room for it. PRESS-0234 does the press
  row. Sweep the rest: the save note beside Your writing, the
  photograph note, the list's Undo note, setup's and Settings' hints,
  and any other text that appears or changes beside a control.
  Progress (2026-10-05): the page editor's save hint (the refusal
  when the box's paragraph count changes) now has three lines held
  open above the press row. The PRESS-0234 hand check caught it
  pushing everything down. Measured headless: the row holds at
  desktop and narrow widths, and moves only near phone width. The
  other spots listed above are still to do.
  Progress (2026-10-06): the user hand-checked the save hint on the packaged
  build (57dff50): it appeared without moving anything. Still open: at phone
  width it wraps to four lines and nudges the row; recommendation is a
  shorter message rather than more held space.
  Decided (user, 2026-10-08): a failure or notice card that appears while
  working opens in a box over the page with an OK button, as the "?" help
  boxes do. A refused Settings or setup field opens its hint in the same
  box, and the field gets an outline that does not change its size. Short
  status lines get reserved room, as the press row's does.
  Resolved (2026-10-08): face.message_box holds the editors' and the
  list's failure and notices, the address hint, and every setup, Settings,
  Google-property and replace-page hint; the Face's script opens one when
  its words change and returns to the refused field on closing. Room is
  kept for the save note, the photograph lines, the list's Undo line and
  the GitHub sign-in code; the editors' standing lines and the journal
  switch stack their states in one place. Missing-photograph words
  shortened. Tests: test_messages_open_over_the_page_and_status_lines_keep_room,
  and setup's _hint_for now requires the box and the outline (9 tests red
  on the old code). Measured headless at 1280 and 375 wide: nothing moved
  on a missing photograph and the save note, the journal switch, or a
  refused Settings address. Left as they were: notices rendered above a
  whole page when it loads, since nothing moves after it is shown. Not
  measured, owed in the release's hand run: the standing lines across a
  press, and the sign-in code's slot.
  **Layman:** Buttons and boxes stay exactly where they are while Pressless tells you what it is doing.
  Kind: ux.
  Source: user-request-2026-10-05.
  Lanes: Face.

- ✅ [PRESS-0237] **The list's Your pages names the starter's About page "about", beside Home, Header and Footer.**
  Seen on PRESS-0231's packaged run (milnet02, plain site ticked):
  Your pages listed "about", "Home", "Header", "Footer", "Navigation".
  The fixed pages are labelled; a page's own name shows as its file
  name. Show a label for it too (its title, or the name capitalised).
  Resolved (2026-10-08): a page's name is shown through builder.label,
  the categories' own rule: each hyphen a space, the first letter upper
  case. Test: test_your_pages_labels_each_page_like_the_fixed_ones.
  **Layman:** The list of your pages shows each name the same way, so About is not the odd one out in small letters.
  Kind: ux.
  Source: in-session-2026-10-05.
  Lanes: Editor.

- ✅ [PRESS-0239] **The starter site looks good enough to keep, not just plain.**
  The user, 2026-10-07: "I hope the initial sample pages will look
  better than they currently do." PRESS-0126 shipped a deliberately
  plain stylesheet. What "better" means is still to be settled with the
  user before building; it must stay easy to read with low vision.
  Decided (2026-10-07): the user chose a warm, modern look (large
  clear text, a coloured header band, roomy spacing, a tidy menu), and
  asked for a few starter sites offered with different themes and
  different layouts to pick from.
  Requirement (2026-10-07, the user): every starter works on a phone
  and on a PC, rearranging itself to the screen's width rather than
  guessing the device, so one site serves both layouts.
  Decided (user, 2026-10-08): three starters, each with its own colours
  and layout, no spec. The user sees a preview of all three and says yes
  before the choice is wired into setup.
  Resolved (2026-10-08): the user approved a preview of three looks
  (Sunrise, Meadow, Harbour), each a stylesheet over the same starter
  pages, every text colour at least 7:1, no sideways scroll at 375 and
  1280 wide. starter.LOOKS and fill's look; setup's box gains a look
  choice with a drawn miniature of each, on Settings and the wizard.
  PRESS-0126 § 4.1, § 4.3 and § 4.4 amended to match. Tests:
  test_each_look_writes_its_own_style, test_the_chosen_look_is_the_one_filled.
  Seen in headless Chrome on Settings at both widths; the wizard's site
  step is owed a look in the release's hand run.
  **Layman:** The sample pages a new site starts with should look finished and pleasant, so a newcomer is happy to publish them as they are.
  Kind: ux.
  Source: user-request-2026-10-07.
  Lanes: Starter.

- ✅ [PRESS-0240] **The app's own pages show the Pressless icon in the browser tab.**
  The user, 2026-10-07: "add the app icon to the website when running the
  app." Read as the Face's browser tab: every Face page is built by
  face._page, whose head has a title and no icon. The icon is drawn
  inline, as the bar's mark is (PRESS-0178), so no file needs serving or
  packaging. The published site is left alone: it is the writer's.
  Shipped (2026-10-07, f169e4f): face._page links the icon inline;
  test_every_page_shows_the_app_icon_in_its_tab holds it equal to the
  packaged SVG. Not yet looked at in a browser.
  Checked (2026-10-08): the user saw the icon in the browser tab on
  the test copy.
  **Layman:** While Pressless is open in your browser, its tab shows the Pressless icon, so it is easy to find among other tabs.
  Kind: ux.
  Source: user-request-2026-10-07.
  Lanes: Face.

- ✅ [PRESS-0250] **On Windows, Update now closes Pressless and nothing is installed or reopened.**
  Seen 2026-10-10 on the Windows box: the public 0.6.1, offered 0.7.1,
  closed on Update now and never came back. The new version was
  downloaded and the helper script written, but update.log was never
  created and no PowerShell start was logged. installer.apply_windows
  started the helper with DETACHED_PROCESS, and Windows PowerShell given
  no console exits before its first line. Isolated on the box with the
  gate Python, from the desktop session and over SSH: DETACHED_PROCESS
  never ran the script; CREATE_NO_WINDOW ran it and outlived its parent.
  Every release since PRESS-0023 carries it, so a Windows user on 0.8.1
  or earlier updates by downloading the zip.
  Fix: CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP. Tests:
  test_windows_helper_gets_a_hidden_console (any system) and
  test_the_windows_helper_runs (the Windows gate runs the real helper).
  Both red before the fix on the Windows gate, green after.
  Shipped 2026-10-10 (eeb2d55), for 0.8.2. A real update from a fixed
  version still needs a newer published release; that is PRESS-0133's
  two-cycle row.
  **Layman:** On Windows, choosing Update now closed Pressless and it never came back; now it installs the new version and reopens.
  Kind: fix.
  Source: in-session-2026-10-10 PRESS-0133 Windows round, PRESS-0023 two-cycle row.
  Lanes: updater.

- ✅ [PRESS-0254] **Turn off visitor numbers deletes the stored Google key and the visitor-numbers file.**
  Today google_setup._off revokes the refresh token at Google and
  clears the account and property from Settings, but leaves the
  revoked token in the credential store (keyring or the file store)
  and insights.json in Pressless-data. Google's OAuth review
  (2026-10-12) asked the privacy policy to state retention and
  deletion; the policy now tells the user to delete insights.json by
  hand. Delete both on Turn off, even when the revoke fails, then
  shorten the policy's deletion bullets (PRIVACY.md and the Hub page,
  via the website session) to say Turn off removes everything.
  Shipped 2026-10-12. credentials.delete() (PRESS-0002 INV-12, amended and
  gated one loop) and insights.forget(); Turn off calls both whatever the
  revoke did (PRESS-0122 INV-18, gated one loop). PRIVACY.md's Turn off
  bullet rewritten and cold-checked against the code. Two pre-existing
  findings from the gate filed as PRESS-0256. The Hub page's copy of the
  section goes to the website session.
  **Layman:** When you switch off visitor numbers, Pressless also wipes the Google key and the saved numbers from your computer, not just cancels the key.
  Kind: fix.
  Source: google-verification-review-2026-10-12.

- ✅ [PRESS-0255] **The privacy policy can be opened from inside Pressless.**
  At least on the Google step (next to the sign-in, where Google's
  review expects it) and in Settings. Link to
  https://antsprojectshub.co.za/p/pressless/privacy.html, the address
  registered with Google, so there is one copy to keep true.
  Shipped 2026-10-12. google_signin.PRIVACY_URL holds the registered
  address; google_setup.privacy() puts the link on the Google step (signed
  in or not) and setup._google_link puts it in Settings and on setup's done
  page. Test: test_the_privacy_policy_is_linked_where_google_is_offered.
  **Layman:** A Privacy link in the app opens Pressless's privacy policy, so nobody has to hunt for it on the web.
  Kind: feature.
  Source: user-request-2026-10-12.

- ✅ [PRESS-0256] **A keyring that cannot load no longer carries its own error text into the log.**
  credentials.choose() raises CredentialError `from exc` when
  keyring.get_keyring() fails (the load row). PRESS-0002 §4.2 says the
  load row drops the cause, and gives the reason: a chained cause reaches
  a formatted traceback and the rolling log, and a config-parse error can
  quote its file's path. Change it to `from None`, as the probe-write row
  already is, and lock it with a test that the raised error has no
  __cause__. Found by the PRESS-0254 amendment's cold review.
  Same review, lane B: the file store chains the OSError too.
  _write_file and _read_mapping raise CredentialError `from exc`, and a
  stock OSError quotes the path it failed on, so the chained cause
  carries the credentials file's path into a traceback and the log.
  PRESS-0002 §4.3 bans the path in the message and is silent on the
  cause; §4.2 bans the chained cause for choose(). Decide one rule for
  §4.3 (drop it, as §4.2 does), state it there, and have INV-6 assert no
  __cause__ on the file-store failures as well.
  Order agreed with the user 2026-10-12: this item next, then cut the
  next release (it carries PRESS-0254 and PRESS-0255). On the day it
  publishes, message the ants-projects-hub-website session so it swaps
  the privacy page's Turn off text; it holds that text until then.
  Resolved 2026-10-12: every raise in credentials.py that replaces a
  caught exception is `from None` (six were `from exc`). The rule is
  docs/specs/PRESS-0002-credentials.md §4.3, held by INV-13 and
  tests/test_credentials.py::test_no_failure_chains_what_it_caught.
  Gated one loop (loop 10), four findings fixed. Gate green: Linux 1030
  passed, Windows box 960 passed. The insights.py comment repeating the
  false rolling-log claim is filed as PRESS-0258.
  **Layman:** If the computer's password store fails to start, the error Pressless records no longer risks including a file path from your home folder.
  Kind: review-fix.
  Source: review-contract PRESS-0002 2026-10-12 lane A Q1.

- ✅ [PRESS-0257] **Starting on a Windows PC with no credential store prints a traceback instead of the store line.**
  __main__.main catches credentials.CredentialError around choose() and
  not credentials.NoStore, which choose() raises on Windows when the write
  raises NoKeyringError (PRESS-0002 §4.2). The NoStore escapes main, and
  Python's default hook prints a traceback to the console: every frame's
  full path, plus anything chained. design.md § Logging forbids full paths
  there, and main's own docstring says choose() raising is a non-zero
  report, not a crash. Read from source 2026-10-12, not run on the box.
  Fix: catch NoStore beside CredentialError and print the type, as the
  CredentialError branch does; test it with choose() patched to raise.
  Resolved 2026-10-12 (2c53194): main catches NoStore beside
  CredentialError and prints the type. Red run first; test
  tests/test_main.py::test_no_store_is_a_report_line_not_a_traceback;
  mutation probe killed 3 of 3. Gate green on Linux and the Windows
  box. Not yet seen on a real Windows PC with no store.
  **Layman:** On a Windows PC without a password store, Pressless crashes at start with a wall of technical text that includes folder paths, instead of a one-line message.
  Kind: fix.
  Source: in-session-2026-10-12 PRESS-0256 packet build.
  Lanes: main, credentials.

- ✅ [PRESS-0258] **insights.py and publisher.py comments say the rolling log prints a chained cause; it does not.**
  insights.py (near the `from None` raise that cites PRESS-0011) says
  __cause__ "is formatted by a traceback and by PRESS-0011's rolling
  log". log.note writes one string with exc_info=None, and
  face.details_for takes the type and message, so no Pressless surface
  prints a chain; only an uncaught traceback does. Same comment class
  corrected in credentials.py by PRESS-0256. Also check the sibling
  comment at publisher.py and insights.py about "a traceback prints every
  chained cause", which is true and stays. Comment-only.
  Resolved (2026-10-12): only the insights.py comment near the
  Unreachable raise was wrong; it now says a traceback prints __cause__.
  publisher.py and insights.py "a traceback prints every chained cause"
  are true and stay. No other "rolling log" claim in src/.
  **Layman:** Two code comments describe the app's log wrongly; fixing them changes nothing you see.
  Kind: doc-fix.
  Source: in-session-2026-10-12 PRESS-0256.
  Lanes: insights, publisher.

- ✅ [PRESS-0259] **Record trailer clips 6 to 11 for the Hub's remade Pressless trailer.**
  Asked by the ants-projects-hub-website session on the user's behalf.
  Clips of 4-8 s, same setup as the first trailer (memory
  pressless-video-kit; record-demo skill), saved as clip6... in
  /mnt/Games/Trailers/incoming/pressless/ with one line each in
  notes.md. Then message ants-projects-hub-website.
  6. Setup from no website: GitHub sign-in with the short code. Blur it,
     or use a throwaway account; no real codes or emails visible.
  7. Undo the last publish in one step.
  8. Adding a photograph to an entry, landing where you were typing.
  9. The "Who is reading" visitor card with made-up or demo numbers,
     never the user's real Google Analytics figures.
  10. Editing the site's header, footer or menu.
  11. If cheap: the game/film/TV looks and a high-contrast look.
  Only features in the RELEASED build (0.8.2), never PRESS-0254 or later
  work. Check each against the 0.8.2 tag first, and say which cannot be
  shown honestly yet rather than faking it.
  Resolved (2026-10-12): clips 6 to 11 delivered to the trailer inbox
  with notes.md lines, and the Hub session told. All from release 0.8.3,
  all demo data: a made-up GitHub code, a drawn demo picture, made-up
  visitor figures from a stand-in Google. Every requested feature was in
  the release, so none was skipped. Clip 8 skips the file dialog, which
  does not open on the recording display; notes.md says so.
  **Layman:** New short video clips showing what Pressless can do, for the trailer on the website.
  Kind: marketing.
  Source: ants-projects-hub-website request 2026-10-12.

## 0.9.0 — pages, menus and the homepage are theirs

S14 and S15. Every page, the homepage included, is built and changed in a
visual editor with a code editor beside it; pages are added, renamed and
removed, and the menu follows.

- ✅ [PRESS-0215] **Blocks: a page is held as ready-made sections, as WordPress's are, with code kept wherever no section fits.**
  S15. Decided by the user 2026-10-02: as WordPress does it, a visual
  editor and a code editor, but friendlier. Ready-made sections such
  as text, a heading, a picture, a row of pictures, a button, a video,
  a music player, a download and columns. Anything an imported page
  holds that no section fits stays editable as code, as WordPress's
  custom-HTML block does. Needs a spec: it replaces how a page is held
  and edited (PRESS-0014).
  2026-10-05: the user asked for syntax highlighting in the code box
  (HTML, and the stylesheet's CSS). It belongs to this item's code editor
  rather than to today's plain textarea, which this item replaces. The
  Face's policy allows only its own scripts, so a highlighter is bundled
  or written here, never loaded from elsewhere.
  2026-10-13: split by the user. This item is now Blocks: how a page is
  held as marked sections, the section table, reading a page into
  sections and writing them back, and the Builder. The visual editor is
  PRESS-0260; code-box highlighting is PRESS-0261.
  Decided by the user 2026-10-13: a page with no marks has its plain
  paragraphs, headings and pictures recognised as sections, everything
  else kept as code sections, and the file reshaped at its first save;
  the Builder strips the marks from what it publishes.
  2026-10-13: spec drafted, docs/specs/PRESS-0215-blocks.md, and its
  review-contract round (one round, the user's budget) not yet run. It
  was paused because the user put PRESS-0262 first; run it after
  PRESS-0262's review.
  Shipped 2026-10-13 (94bce96): built to docs/specs/PRESS-0215-blocks.md.
  src/pressless/blocks.py reads, writes, adopts and unmarks pages; the
  Builder publishes through unmarked; starter, added and Privacy pages
  are written in sections. ADR-0006 records the marks. Gate green on
  Linux and the Windows box; each INV seen red by a hand-made breach.
  Nothing on screen changes, so no browser check is owed. Adopting the
  live site's four pages gives one code section each: their main holds
  wrappers, and recognising more is the spec's deferred § 9 row.
  **Layman:** Every page, the homepage and imported ones included, is held as sections such as text, a picture or a button, so the visual editor can change them; anything else stays as code, untouched.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198.
  Lanes: Face, Store, Builder.

- ✅ [PRESS-0216] **The header, footer and menu are changed in the same visual editor.**
  S15. Today these are edited only as code. One edit reaches every
  page, so the preview and undo rules design.md gives the furniture
  still hold.
  Decided by the user 2026-10-14: a short spec first, one review round.
  2026-10-14: spec accepted, docs/specs/PRESS-0216-furniture-visual.md,
  after one review round (nine findings fixed).
  Shipped 2026-10-14: built to docs/specs/PRESS-0216-furniture-visual.md.
  Header and footer adopt into their own element and open in the visual
  view; words holding {{ are offered as code; the menu view edits a plain
  menu's links in place (menu.links, menu.arranged). INV-3 was narrowed
  while building: content/ keeps the Store's marks, as for a page. Each
  INV seen red against the code before it. Gate green on Linux; the
  Windows box was unreachable, so its suite is owed. Chrome rows in
  scripts/by-hand-browser-checks.py pass; Firefox and Edge owed by hand.
  **Layman:** They change the top and bottom of every page, and the menu, the same way they change a page, with no code.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198.
  Lanes: Face, Store.

- ✅ [PRESS-0217] **Ready-made interactive pieces for a page, and a place for their own script.**
  User, 2026-10-02: a few JavaScript templates for a bit of
  interactivity, and let users write their own. Candidates: a picture
  slideshow, questions that fold open, a picture that enlarges when
  clicked, back to top, a countdown. Each works with the page's look
  and needs no outside service.
  Decided by the user 2026-10-14: a short spec first, one review round.
  All five pieces: questions that fold open, a picture slideshow, a
  picture that enlarges, back to top, and a countdown.
  Shipped 2026-10-14: six Blocks kinds (slideshow, questions, enlarge,
  top, countdown, script), their panel settings, and pieces.js at
  look/pieces.js, linked only from a published page carrying a piece and
  never from a preview. What the build settled is the spec's § 14. Chrome
  checks in scripts/by-hand-browser-checks.py pass; Firefox and Edge are
  owed by hand. The older served-script gap the build found is PRESS-0268.
  **Layman:** A page can hold a picture slideshow, questions that fold open and similar pieces from a list, and anyone who writes their own script can add it.
  Kind: feature.
  Source: user-request-2026-10-02.
  Lanes: Face, Builder.

- ✅ [PRESS-0195] **He can add, remove and rename pages, and the menu follows.**
  Part of PRESS-0194 (user, 2026-10-01). Today only the existing
  fixed pages can be edited; PRESS-0014 section 9 left adding, removing
  and renaming unqueued. Touches the Store's page set, the menu, the
  builder and what a publish deletes, so it likely needs a spec
  (spec-format.md section 1: a contract other parts bind to).
  Decided (user, 2026-10-12): the first 0.9.0 feature, after the
  five backlog ux defects (0245, 0246, 0247, 0249, 0251).
  Decided (user, 2026-10-13): the menu stays his own HTML; Pressless
  adds, removes or renames the page's link inside it, and says so where
  a menu is too unusual to edit safely. Reordering and hiding wait for
  PRESS-0216. This reverses design.md's "the menu is a list the Store
  holds"; the spec's gate reviews it and design.md is written back.
  Decided (user, 2026-10-13): Remove and Rename confirm, then publish at
  once, as a press; a new page waits for its own Press to site.
  Settled by design.md and earlier specs, not asked: a removed page goes
  to the bin; a renamed one forwards its old address (as PRESS-0182);
  the homepage cannot be removed or renamed; the Privacy page cannot be
  removed while counting is on (PRESS-0199 section 9).
  Spec: docs/specs/PRESS-0195-add-remove-rename-pages.md
  Progress (2026-10-13): spec accepted after one review round (the
  user's budget); five verified findings fixed. design.md and the specs
  it amends were updated. Next: build it with write-code.
  Shipped (2026-10-13): built to the spec in 91516ce. Local gate green on
  Linux and the Windows box. Not yet seen in a real browser or pressed
  against GitHub; the spec's by-hand rows are owed before a release.
  Hand check (2026-10-13): spec § 10's on-screen row PASSED in driven
  headless Chrome on a throwaway site with the fake publisher: the New
  page box and its hints, Remove's confirm and Rename's prompt (real
  dialogs), each menu notice, and the Privacy refusal. It found two
  defects, fixed in 647e231: a menu notice said "Your site has not
  changed" after a press that changed it, and OK on a notice left the
  writer on a removed page's editor. Still owed: a real Remove and Rename
  pressed to a GitHub test repository.
  **Layman:** He can make a new page such as Gigs, delete one, or rename it, and the site menu keeps up.
  Kind: feature.
  Source: user-request-2026-10-01, PRESS-0194.

- ✅ [PRESS-0238] **The words box lets the writer add or remove a paragraph on a fixed page.**
  Today a fixed page's words box ties each paragraph to one spot in
  the page's code (PRESS-0014), so pressing Enter twice to start a new
  paragraph is refused: "did not save it ... press Show me the code".
  The user hit this on the first try during the PRESS-0234 hand check
  and chose to change it. A new paragraph should land after the one it
  follows, as the same kind of element; removing one should remove its
  element. Likely needs a short spec first: it amends PRESS-0014's rule
  that the count must match, and it decides what happens beside
  headings, lists and links.
  Decided by the user 2026-10-13: a short spec with one review round.
  A new paragraph matches what it follows (a paragraph after a
  paragraph, a list item after a list item, a plain paragraph after a
  heading). Deleting removes a whole block (paragraph, heading or list
  item) whose text is all that piece; a piece sharing its block with a
  link or other markup is refused.
  Shipped 2026-10-13 in 8769cd0, under docs/specs/PRESS-0238-add-remove-paragraphs.md
  (accepted after one review round, five findings fixed). Gate: Linux
  1079 passed, Windows box 1009 passed. The spec's by-hand row passed in
  driven headless Chrome (add a list item, delete a paragraph, a refused
  new first paragraph; box, hint and preview all right).
  **Layman:** You can start a new paragraph, or delete one, straight in the words box, without opening the code.
  Kind: feature.
  Source: user-request-2026-10-05.
  Lanes: Face.

- ✅ [PRESS-0252] **Choosing a site from a stale visitor-numbers list saves nothing and says nothing.**
  Found on the Windows box, 0.8.2, in Edge. The user chose a property,
  pressed Use this site (saved), went Back, and the browser showed the
  old list with the radio still ticked. A second choice there landed on
  `_choose` in `src/pressless/google_setup.py` with `state.pending`
  already None, so it returned `_show(state)`: the summary page naming
  the first property, with no word that the choice was dropped.
  Fix: say the list has expired and offer Choose a different site; and
  consider no-store on the list page so Back reloads it.
  Test first: POST /setup/google/choose with no pending list and a
  property id; today it saves nothing and the page carries no message.
  Resolved (2026-10-12, 4faa8eb): a choice with no pending list now
  opens the message box saying the list expired and nothing changed.
  no-store was already sent on every Face page, so Edge's Back restores
  the list from history regardless; the message is the fix. Test:
  tests/test_google_setup.py::test_a_choice_from_an_expired_list_says_so,
  red first; mutation_probe 3/3 killed. Not yet seen in a real browser.
  **Layman:** If you go back to the list of sites and pick a different one, Pressless quietly ignores the choice; it should tell you to choose again.
  Kind: fix.
  Source: hand-check-2026-10-12, 0.8.2 Windows round.

- ✅ [PRESS-0253] **Choosing a different Analytics site keeps the first site's counting code.**
  Found on the Windows box, 0.8.2. PRESS-0199 spec INV-6 keeps any id
  Settings already holds, to protect one typed by hand. It cannot tell a
  typed id from one Pressless found itself, so after a switch the pages
  still carry the first property's id while the visitor page reads the
  second: the numbers read nothing, and visits count elsewhere.
  Fix needs INV-6 amended (rule 14 gate): replace a held id that was one
  of the previous property's own web streams; keep any other.
  Workaround today: empty the measurement id box in Settings, then
  choose the site again.
  Resolved (2026-10-12): PRESS-0199 INV-6 amended
  (docs/specs/PRESS-0199-counting-code.md, review loop 2: three found,
  three fixed, one loop by the user's budget), then built. A switch reads
  the previous property's streams; its own id is replaced, or removed
  where none or several are found. Test:
  tests/test_google_setup.py::test_switching_property_replaces_its_counting_code,
  red first; mutation_probe 8/8 killed. Not yet seen against real Google.
  **Layman:** If you switch Pressless to a different Google Analytics site, your pages keep counting visitors into the old one.
  Kind: fix.
  Source: hand-check-2026-10-12, 0.8.2 Windows round.

- ✅ [PRESS-0260] **Edit a page by typing on it as it will look, adding ready-made sections.**
  S15. Split from PRESS-0215 by the user 2026-10-13, so each spec is
  reviewed at a size that converges. Needs a spec, built on
  PRESS-0215's Blocks; it replaces the words view of PRESS-0014 and
  PRESS-0238.
  Decided by the user 2026-10-13: editing happens on the page itself,
  in the preview frame, with a side panel for a picked section's
  settings, not as a list of section cards.
  Shipped 2026-10-13: built to its spec. Gate green on Linux (1121 passed,
  4 skipped) and the Windows box (1050 passed, 75 skipped);
  scripts/by-hand-browser-checks.py passes its PRESS-0260 rows in Chrome
  (INV-5's no-script half, INV-9, the § 4.3 and § 4.4 keys and buttons,
  columns, a held photograph in the preview). Still owed by hand before
  the next release: Firefox on this machine and Edge on the Windows box
  (spec § 7).
  **Layman:** They click a heading or paragraph on the real-looking page and type there, and add, move or remove sections such as a picture or a button; this replaces the words box.
  Kind: feature.
  Source: split-from-PRESS-0215 user-decision-2026-10-13.
  Lanes: Face.

- ✅ [PRESS-0261] **Colour highlighting for HTML and CSS in the code box.**
  Split from PRESS-0215 by the user 2026-10-13; needs no spec.
  The user asked for it 2026-10-05. Decided by the user 2026-10-13:
  a small highlighter written here, not a bundled editor, because the
  Face's policy allows only its own scripts and it adds no dependency.
  Shipped 2026-10-14: page_editor._CODE_SCRIPT paints a coloured copy
  behind both code boxes (the code view and the panel's code section),
  whose own letters are transparent. Colours are the theme's ink, soft
  and amber-ink, already tested readable in every theme. A site's own
  textarea rule cannot cover it: the box is reached as
  `.code-box > :last-child`. Tested in Node (every letter covered once;
  tags, attributes, notes and a style's CSS) and in Chrome by
  scripts/by-hand-browser-checks.py. Owed by hand before the release:
  Firefox here and Edge on the Windows box.
  **Layman:** The page's code shows tags, attributes and text in different colours, so it is easier to read and change.
  Kind: feature.
  Source: split-from-PRESS-0215 user-request-2026-10-05.
  Lanes: Face.

- ✅ [PRESS-0262] **Ask-first, anonymous usage reports, so we learn where people get stuck.**
  Decided by the user 2026-10-13. Off until the user says yes on one
  plain screen, and switchable off in Settings. Counts only: screens
  used, where setup stops, crashes, the Pressless version and system.
  Never writing, page names, site addresses or paths. Sent to a
  separate Google Analytics property kept for the app alone, not to
  the site's own.
  Needs a spec and a design.md change: today report.py promises
  nothing is sent but what the user reads and sends. The key is public
  in a public repository, so the figures are a guide, never exact.
  The user asked for it straight after PRESS-0215's spec.
  Give the user step-by-step help to make the property.
  2026-10-13, the user: now, before PRESS-0215's review, as more people
  download each release; it may be switched off later, and it is always
  opt-in, never on by default. Asked once in setup and once, on first
  opening an updated Pressless, for current users; closing the question
  counts as no. Contents: screens opened, setup steps reached or skipped,
  each press and whether it worked, and an error's kind and where in
  Pressless, with the version and system. Settings lists the last
  reports sent, word for word, kept on the computer only.
  Progress (2026-10-13): built to its spec in 7ae50ce and pushed; the
  gate passed on Linux and the Windows box. Not yet shipped: no report
  reaches Google until the user makes the Pressless property and sets the
  Actions secrets PRESSLESS_USAGE_MEASUREMENT_ID and
  PRESSLESS_USAGE_API_SECRET (docs/working-here.md § Registering the
  usage-report property). The next release fails at its usage-key step
  until both are set. Still owed: one real report seen arriving, the
  custom dimensions made, and a look at the setup step, the question
  above the list and the Usage reports screen in a browser.
  Progress (2026-10-13): the user made the "Pressless app" property,
  its web stream, the API secret, both Actions secrets and nine custom
  dimensions; Google refused session_id as one. The Analytics
  connector's service account was given Viewer on the property. A test
  screen and wizard_step event, sent through usage.py with the real key,
  passed Google's validation endpoint and showed in the property's
  realtime report. Still owed: a look at the setup step, the question
  above the list and the Usage reports screen in a browser.
  Resolved (2026-10-13): the user looked at the three screens in
  throwaway copies carrying the real key: setup's reports step (step 2),
  the question above the list, and the Usage reports screen while off. The
  screen's on state and its list were not opened by hand;
  tests/test_usage.py::test_the_screen_lists_what_was_sent covers them.
  The preview script is claude-scratch/press-0262-preview.py; it marks
  app_version "-preview".
  **Layman:** If the user agrees, Pressless tells us which screens are used, where setup stops and when it crashes, so it can be improved; it never sends their writing, names, addresses or file paths.
  Kind: feature.
  Source: user-decision-2026-10-13.
  Lanes: Face, Settings.

- ✅ [PRESS-0263] **Remember the user's choices on their own computer.**
  Decided by the user 2026-10-13, as the useful half of "can the
  app learn". Stored on this computer only and never sent anywhere.
  Needs no spec.
  Decided by the user 2026-10-14: remember four things. The last page
  edited, offered as a link on the list in a fixed spot; the page shown
  behind the header, footer and menu; the visual or code view; and the
  preview's true-colours switch.
  Shipped 2026-10-14: src/pressless/choices.py keeps choices.json in
  Pressless's own folder, beside theme.json. The page editor records the
  page opened, a view asked for and a page the furniture was shown on,
  and an address naming none takes the last one. The list's pages card
  offers the last page while it is held; the true-colours switch posts
  to /true-colours. tests/test_choices.py, each part seen red by a hand
  mutation; the switch's script checked in Chrome. Owed by hand before
  the release: Firefox here and Edge on the Windows box.
  **Layman:** Pressless remembers things like the page they last opened and the page they like to preview, kept only on their computer.
  Kind: enhancement.
  Source: user-decision-2026-10-13.
  Lanes: Face, Settings.

- ✅ [PRESS-0264] **The visual editor moves a section between columns, or out of them.**
  Left out of PRESS-0260 by the user 2026-10-13 to keep the first
  version small: there, Move up and Move down work within one list.
  See docs/specs/PRESS-0260-visual-editor.md § 9.
  Decided by the user 2026-10-14: a Move to list in the side panel,
  naming each column and Below the columns. Move up and Move down keep
  working within one list.
  Shipped 2026-10-14: the panel's Move to list and Move button
  (page_editor._VISUAL_SCRIPT, places and holder). A section in a column
  is offered the other columns of the same columns and Below the columns;
  a section on the page, the columns right above it, so the two undo each
  other. It lands at the end of a column, and moves in the frame at once.
  The save already kept a section by its path in another list; two tests
  now lock that. Checked in Chrome by scripts/by-hand-browser-checks.py.
  Owed by hand before the release: Firefox here and Edge on the Windows
  box.
  **Layman:** They can move a paragraph or picture from one column to another, or out of the columns altogether.
  Kind: feature.
  Source: user-decision-2026-10-13 PRESS-0260.
  Lanes: Face.

- ✅ [PRESS-0265] **Sections in the visual editor can be dragged into place.**
  PRESS-0260 moves sections with buttons only, which keyboard users
  and the partially sighted can use; dragging is an extra way, never
  the only one. See docs/specs/PRESS-0260-visual-editor.md § 9.
  Shipped 2026-10-14: a Drag handle over the frame at the picked
  section's top right, and a line showing where it will land
  (page_editor._drag, and landing and relocate in _VISUAL_SCRIPT). It
  lands before or after the section under the pointer, in that section's
  list where its kind fits, else beside the columns or row holding it; a
  row of pictures keeps its last picture. The handle takes no focus: the
  Move buttons are the keyboard's way. Not reached by dragging: an empty
  column, which Move to (PRESS-0264) fills. Checked in Chrome with a real
  mouse by scripts/by-hand-browser-checks.py. Owed by hand before the
  release: Firefox here and Edge on the Windows box, pointer capture over
  a frame included.
  **Layman:** They can drag a section up or down the page with the mouse, as well as using the Move buttons.
  Kind: feature.
  Source: in-session-2026-10-13 PRESS-0260.
  Lanes: Face.

- ✅ [PRESS-0266] **Harden the web-origin and secret surface against a user script reaching a key.**
  A three-lane cold security review (reports in
  /mnt/Games/Scripts/Linux/.pressless-secreview-20261014) confirmed no
  secret (GitHub token, Google client secret, usage key) crosses the HTTP
  boundary to a browser, and that the preview runs no user script. Six
  hardening fixes from it, each with a regression test:
  - page_editor: the inline sections/links <script> JSON escapes every
    `<` (not just `</`), so user content cannot open an HTML tag or
    comment in the trusted editor origin (CWE-116).
  - face: the /folder/open 500 page carries frame-src 'self' like every
    other wrapped page; a registered POST body over 64 MiB is refused 413
    before it is read into memory.
  - github_signin: a non-string `error` field maps to PublishError rather
    than crashing on the dict lookup.
  - google_signin: the reflected OAuth error is passed through _scrub.
  - usage: a test locks that a failed report never logs the api_secret URL.
  Forward note: when PRESS-0217 adds user JavaScript, the preview must stay
  sandboxed-without-scripts and user JS must never be served executable
  from the Face origin.
  Moved (2026-10-15): the review reports are now in the repository's
  local-archive/security-review-2026-10-14/, which git ignores.
  **Layman:** A check of whether anyone could write code on their page to steal Pressless's private keys: today they cannot, and these small fixes keep it that way.
  Kind: security.
  Source: code-quality-review-2026-10-14.

- ✅ [PRESS-0267] **The publish-outcome test no longer times out on a slow Windows runner.**
  GitHub's Windows job failed on f37c817 (seed 1458543439):
  test_the_outcome_shows_until_a_save timed out reading a page after a
  save. Its requests ran under the one-second bound that INV-2, INV-3
  and INV-5 of PRESS-0235 set for a press in flight, but INV-6 runs after
  the press has ended and sets no bound. Locally each request answers in
  about 3 ms; the Windows box passed the whole suite. Fixed by giving
  that test's requests the ordinary ten seconds. Red: a 1.5 s delay on
  GET /edit and /page fails the old test with the CI's TimeoutError and
  passes the new one.
  **Layman:** A test that checks the "Published" line could fail on a slow computer for no real reason; it now waits a normal amount of time.
  Kind: fix.
  Source: ci-windows-2026-10-14.
  Lanes: tests.

- ✅ [PRESS-0268] **A script file the Face serves never runs in the Face's origin, even on a page opened outside the preview frame.**
  Found building PRESS-0217. face.FILES_POLICY gives every served file
  `script-src 'self'`. Inside the preview frame nothing runs (sandbox
  without allow-scripts), but a /preview/ page opened as its own tab runs
  any same-origin script it links. /preview/assets/ serves preview-assets,
  the live site's assets/ copied by Import, and /preview/look/ the
  Store's look folder; a .js file in either, linked from a code section, would run in
  the Face's origin with the session cookie and pass the Origin check on
  a POST. PRESS-0217 itself adds no such path: pieces.js is never put in
  a preview, and a script piece is inline, which the policy blocks.
  Likely fix: `script-src 'none'` in FILES_POLICY, since nothing the Face
  serves as a file needs to run; that changes PRESS-0012 § 4.3 and its
  INV-8, so it is a contract change and owes that spec's gate.
  Spec: docs/specs/PRESS-0012-editor.md, amended 2026-10-14 (ced86f8)
  and gated for one round (loop-log row 6).
  Shipped 2026-10-14: FILES_POLICY's script-src is 'none'. Measured in
  Chrome before and after, on a /preview/ page opened in its own tab:
  before, its own .js and one under /preview/assets/ both ran; after,
  all three probes (those two and an inline script) are blocked.
  Edge on the box is owed by hand with the other release checks.
  **Layman:** A script that came with an imported site could run inside Pressless if someone opened a preview page on its own; this closes that door.
  Kind: security.
  Source: in-session-2026-10-14 PRESS-0217 build.
  Lanes: Face.

- ✅ [PRESS-0269] **In Firefox, a link added with no words picked does nothing.**
  Found by the 0.9.0 pre-release round. createLink with a collapsed
  selection inserts nothing in Firefox, so the writer typed an address
  and nothing appeared. With no words picked, the address is now
  inserted as the link's words. Proved red then green by
  scripts/by-hand-browser-checks.py --browser firefox (PRESS-0260
  INV-9 row), and in the installed Firefox 157.
  **Layman:** In Firefox, pressing Link or Ctrl+K with nothing selected now puts the address in as a link, as it already did in Chrome and Edge.
  Kind: fix.
  Source: hand-check-2026-10-14 Firefox.
  Lanes: page_editor.

- ✅ [PRESS-0270] **In Firefox, the code box's colours sit one pixel above their letters.**
  Found by the 0.9.0 pre-release round. Firefox gives a textarea a
  1px margin above and below; the coloured copy fills the code box, so
  it stood 1px above the textarea and could not scroll as far (2px
  short at the bottom). The textarea's margin is now 0. Proved red
  then green by the PRESS-0261 rows of
  scripts/by-hand-browser-checks.py --browser firefox.
  **Layman:** In Firefox, the coloured code under the code box now lines up exactly with the letters typed over it.
  Kind: fix.
  Source: hand-check-2026-10-14 Firefox.
  Lanes: face.

## 0.10.0 — their own look, and any file

S16 and S17. The site's colours, fonts and layout are picked from choices,
with the style code for anyone who wants more; music, downloads and
documents go on the site beside the photographs.

- ✅ [PRESS-0194] **Pressless manages the whole site, not only the writing.**
  User, 2026-10-01: "Pressless should be allowing full management of
  his site, not just the blogs / poems, etc." Today he can write and
  publish entries, edit the existing fixed pages (PRESS-0014), add
  photographs and use templates. PRESS-0014 section 9 left adding,
  removing and renaming pages unqueued, and nothing manages the site's
  look or files other than photographs. Which of these "full
  management" means is being asked; this item is split into real items
  once answered. A change to what Pressless is for, so discovery and
  design are updated with it.
  Answered (2026-10-01): all four. Adding, removing and renaming pages;
  the site's look; files other than photographs (each filed as its own
  item, same day); and site settings, which is PRESS-0193 widened: a
  Settings page he can find and change his setup answers on. Which
  milestone each joins is not decided yet.
  Widened by the user (2026-10-01): "he should be able to create an
  entirely new homepage with different pictures / links / footers /
  headers / navigation bars. This needs to be a full website
  administration tool for him to replace WordPress entirely." This
  changes what Pressless is for, so docs/discovery.md and
  docs/design.md must be revisited before PRESS-0195 to PRESS-0197 are
  designed; the homepage itself becomes something he builds, not only a
  fixed page he edits.
  The user adds (2026-10-01) that this was always the aim: a WordPress
  replacement for the first writer and for anyone else who needs one.
  Resolved (2026-10-02): the question is answered and split into
  items. docs/discovery.md now says Pressless is a full website creator
  and editor (S12 to S18), and the work to reach it is filed across
  0.8.0 to 1.0.0 (PRESS-0195 to PRESS-0200, PRESS-0209 to PRESS-0219).
  **Layman:** He should be able to manage his whole website in Pressless, not only write posts and poems.
  Kind: feature.
  Source: user-request-2026-10-01.

- ✅ [PRESS-0196] **He can change his site's look: colours, fonts and layout.**
  Part of PRESS-0194 (user, 2026-10-01). Today Pressless themes only
  its own screens; the live site's stylesheet is not editable in the
  app. What 'look' covers, and whether it is a set of choices or the
  stylesheet itself, is still to be decided with the user.
  Decided by the user 2026-10-15: a panel of choices (colours, fonts,
  text size, page width, header and menu layout) with a live preview,
  plus an optional box for their own CSS, as WordPress offers.
  User 2026-10-15: include CSS that helps with interactivity, beside
  PRESS-0217's script pieces. The panel gains effect choices done in
  CSS alone: pictures that lift on hover, sections that fade in as they
  scroll into view, smooth scrolling. Each honours the visitor's
  prefers-reduced-motion. A page's own CSS is PRESS-0273.
  Decided by the user 2026-10-15: the panel works on a site with style
  code; an imported site is PRESS-0276. A text colour under WCAG AA
  (4.5:1) is warned about beside the colour and still saved. Spec:
  docs/specs/PRESS-0196-site-look.md.
  Progress 2026-10-15, step 1 of 2 committed: look.py (choices, defaults,
  read, css, save, digest, warnings), store's look files and copy_to_bin,
  starter.fill saving defaults, content/ carrying the look, and undo's
  _restore_look. INV-1 proven by hand: Chrome's computed style for all
  three layouts, light and dark, 1200 and 600 px, matched the old
  stylesheet except Meadow's footer background (spec-allowed). Still
  owed: look_screen.py (GET /look, /look/preview, /look/save, the bar
  link, words), tests/test_look.py and tests/test_look_screen.py for
  INV-3 to INV-10, INV-11's builder and undo tests, INV-12, the spec's
  § 11 pointer edits, an amendment recording the store surface as built,
  and a CHANGELOG entry.
  Shipped 2026-10-16: look_screen.py (GET /look, /look/preview,
  /look/save), the bar's Look link, and tests for INV-2 to INV-12, each
  seen red under a hand mutation. Chrome: live preview, warnings in
  fixed slots, Save never moves; narrow, medium and wide keep header,
  column and footer aligned in Sunrise and Harbour.
  **Layman:** He can change how his website looks, its colours, fonts and layout, from inside Pressless.
  Kind: feature.
  Source: user-request-2026-10-01, PRESS-0194.

- ✅ [PRESS-0197] **He can upload files other than photographs: music, downloads, PDFs.**
  Part of PRESS-0194 (user, 2026-10-01). Today only photographs are
  handled (PRESS-0016). Which file kinds, size limits for the GitHub
  API, and how a page links to a file are still to be decided.
  Note (2026-10-13): PRESS-0260's video, music and download sections
  take a typed address until this ships; uploading their files here
  should let the visual editor's side panel choose one, as it chooses a
  photograph (docs/specs/PRESS-0260-visual-editor.md § 9).
  Shipped 2026-10-16 in 0f9c596, to docs/specs/PRESS-0197-upload-any-file.md.
  Gate green on Linux and the Windows box; browser rows pass in Chrome.
  Firefox and Edge checks of the upload not yet run.
  Playback, user 2026-10-16: the native players on the site and in the
  preview are enough. No Files-screen play button, no Range support.
  **Layman:** He can put music, downloads and documents on his site, not only photographs.
  Kind: feature.
  Source: user-request-2026-10-01, PRESS-0194.

- ✅ [PRESS-0180] **Settings can pin Pressless to light or dark, whatever the computer is set to.**
  Split from PRESS-0178, which shipped the look following the system
  setting only (user choice, 2026-09-28).

  A Light / Dark / Match computer choice. It needs a new saved setting,
  so it changes the settings file's format (PRESS-0001) and the Face
  must read it on every page. The stylesheet already keys every colour
  off custom properties, so the pin is a class on the page that selects
  one set.
  Delivered by PRESS-0190 (shipped 2026-10-01), checked 2026-10-15: its
  picker offers Light, Dark and Follow computer, kept in theme.json. In
  Chrome with the computer emulated dark, pinned Light gives --paper
  #f4efe6 and pinned Dark #1d1a16, and the reverse holds with the
  computer light. The pin sits in the top bar rather than Settings; no
  new code.
  **Layman:** You can choose light or dark for Pressless yourself, instead of it copying your computer.
  Kind: feature.
  Source: user-request-2026-09-28.
  Lanes: face, settings.

- ✅ [PRESS-0223] **Pressless holds several sites, and you create, open and switch between them.**
  The user asked on 2026-10-03 for saving and loading a Pressless project
  before 1.0.0, and chose both several sites and one-file save and open.
  Today one copy holds one site, in the Pressless-data folder beside the
  program, so a second site needs a second copy. Each site keeps saving
  itself as it is worked on; there is no unsaved project.
  This changes where Pressless keeps things (docs/design.md), so it needs
  a spec. Each site's publishing key is filed under its own name.
  Version 0.10.0 settled by the user 2026-10-03.
  2026-10-05, the user: Settings could list the sites in his GitHub
  account (its public repositories with Pages on) and let him switch
  between them, rather than typing each one in.
  User 2026-10-16: one spec covers PRESS-0224, 0223, 0225 and 0221,
  since they share one file; one review round.
  2026-10-16, corrected: spec-format.md section 2 allows no umbrella
  spec, so PRESS-0223 and PRESS-0224 each get a spec (one review round
  each), cross-referenced.
  Spec review 2026-10-16: one cold round (the user's budget), two lanes;
  5 verified, 5 fixed, none deferred. Spec accepted (a8fc42d); the fixes
  are read by no lane, so implementation is their reader.
  2026-10-16: built to docs/specs/PRESS-0223-several-sites.md.
  Pressless-data/sites/site-N per site, sites.json names the open one,
  the first start moves an older install's site into site-1, each site
  files its key under its own name, and a Sites screen opens another by
  restarting. The build also moved the usage-report answer to the
  machine folder through setup, and fixed the practice copy for the new
  layout. Listing a GitHub account's sites and removing a site stay
  unqueued (spec section 9).
  **Layman:** One copy of Pressless can look after more than one website, and you pick which one you are working on, like opening files in a word processor.
  Kind: feature.
  Source: user-request-2026-10-03.
  Lanes: face, store, settings.

- ✅ [PRESS-0224] **A whole site saves to one file, and such a file opens again as a site.**
  The user asked on 2026-10-03, with PRESS-0223. Shares its file with
  PRESS-0221's backup: one format, one reader, so a backup and a saved
  site are the same kind of file. The publishing key is never in the
  file, as PRESS-0221 decided; opening the file asks for it again.
  The file is a format, so it is frozen with the rest at 1.0.0.
  Version 0.10.0 settled by the user 2026-10-03.
  User 2026-10-16: one spec covers PRESS-0224, 0223, 0225 and 0221,
  since they share one file; one review round.
  2026-10-16, corrected: spec-format.md section 2 allows no umbrella
  spec, so PRESS-0224 and PRESS-0223 each get a spec (one review round
  each), cross-referenced. PRESS-0225 and PRESS-0221 need none: each
  reuses this file.
  Spec review 2026-10-16: one cold round (the user's budget), two lanes;
  6 verified, 6 fixed, none deferred. Spec accepted (744455f); the fixes
  are read by no lane, so implementation is their reader.
  2026-10-16: built to docs/specs/PRESS-0224-site-file.md. sitefile.save
  writes the open site as a plain .zip with a manifest, no key and no
  path; sitefile.open_into checks every member first and opens the file
  as a new site, or in place of an unused one. The Face gained
  add_upload, which streams a body to disk past the 64 MiB page ceiling,
  and Download. The Sites screen has Save this site to a file and Open a
  site file.
  **Layman:** You can save everything about one site, its writing, photographs and settings, as a single file, and open that file later or on another computer.
  Kind: feature.
  Source: user-request-2026-10-03.
  Lanes: face, store.

- ✅ [PRESS-0225] **Pressless makes a backup file by itself each day, and keeps the last few.**
  The user asked on 2026-10-03 for autosave. Writing already saves itself
  about a second after typing stops (src/pressless/editor.py), so what
  the user chose is automatic backups: the same file as PRESS-0224, made
  without being asked. How often, how many are kept and where they go
  are for the spec; the recommendation is daily, the last seven, on a
  folder the person picks, since a backup beside the original is lost
  with it.
  Version 0.10.0 settled by the user 2026-10-03.
  User 2026-10-16: one spec covers PRESS-0224, 0223, 0225 and 0221,
  since they share one file; one review round.
  2026-10-16, corrected: no spec. It makes PRESS-0224's file on a
  schedule; this bullet and its tests are the contract.
  Decided by Claude 2026-10-16, building it: at each start and hourly
  while open, every site holding anything gets a backup if none is dated
  today, made in the background with PRESS-0224's sitefile.save. Each
  site keeps its last seven; only Pressless's own backup files are ever
  removed. They go to a Pressless-backups folder beside Pressless-data
  until the person sets another folder on the Sites screen (a typed
  address: a browser cannot pick a folder for a local program). A failed
  backup is said on the Sites screen and in the log, never as an
  interruption.
  2026-10-16: backups.py makes each site holding anything a dated backup
  once a day, at start and hourly while open, keeping each site's last
  seven by its folder name, never touching other files, in
  Pressless-backups beside Pressless-data or a folder chosen on the
  Sites screen. A failure is said on the Sites screen and noted in the
  log. Locked by tests/test_backups.py, the PRESS-0225 test in
  tests/test_sites_screen.py and the launcher test in
  tests/test_main.py.
  **Layman:** Even if you forget, Pressless quietly keeps a recent copy of your sites, so losing the computer or the folder does not lose your writing.
  Kind: feature.
  Source: user-request-2026-10-03.
  Lanes: store, face.

- ✅ [PRESS-0221] **A wizard moves Pressless to a new computer, or makes a backup of everything it keeps.**
  Chosen under PRESS-0220. The Pressless-data folder is the only place his
  drafts and photograph originals are kept (README, Upgrading without
  losing anything), and moving it by hand is easy to get wrong.
  The wizard makes one backup file, says where it went, and on the new
  computer takes it back in. The publishing key is not in the backup: it
  is asked for again, so no secret travels in a file.
  Version 0.10.0, settled by the user 2026-10-03: before Import is open
  to everyone in 0.11.0 and more people hold a site only in Pressless.
  Its backup file is the same file PRESS-0224 saves and opens, and
  PRESS-0225 makes one each day.
  User 2026-10-05: this wizard opens as a modal dialog, not a page of its
  own (see PRESS-0220).
  User 2026-10-16: one spec covers PRESS-0224, 0223, 0225 and 0221,
  since they share one file; one review round.
  2026-10-16, corrected: no spec. A dialog over PRESS-0224's save and
  open; this bullet and its tests are the contract.
  2026-10-16: Move Pressless to a new computer, on the Sites screen, is
  a modal dialog of three steps (Next and Back): save each site to a
  file (GET /sites/save?site=site-N), carry the files across, open each
  there with Open a site file, then enter the key in Settings. Setup's
  welcome step on a new computer points to the Sites screen; opening
  there replaces the fresh install's unused site. Locked by the
  PRESS-0221 tests in tests/test_sites_screen.py and
  tests/test_setup.py, and the move_wizard browser row.
  **Layman:** A guided step-by-step makes a backup of your writing and settings, or moves Pressless to a new computer without losing anything.
  Kind: feature.
  Source: user-request-2026-10-03.
  Lanes: face, store.

- ✅ [PRESS-0227] **Site identity, second half: the icon in the browser tab and the picture shown when the site is shared.**
  Split from PRESS-0213 by the user's 2026-10-03 decision: both need
  file uploads, which PRESS-0197 brings in 0.10.0. PRESS-0213 shipped
  the name and description in identity/identity.json
  (docs/specs/PRESS-0213-site-identity.md); this item widens that file,
  its reader and undo's handling of it to carry the two pictures.
  2026-10-16: spec docs/specs/PRESS-0227-site-icon-and-picture.md
  gated by review-contract, one round (user budget 2026-09-29), two
  cold lanes: six verified findings fixed, one dismissed, Status
  accepted (2026-10-16). The six fixes were read by no lane;
  implementation is the next reader. Loop log:
  docs/reviews/PRESS-0227-site-icon-and-picture-loop-log.md.
  Shipped 2026-10-16 in 2fdac35, to the accepted spec, with three
  clauses the build settled folded back. Gate: Linux 1252 passed, Windows
  box 1164 passed. INV-9 in Chrome (script), Edge and Firefox (the user,
  on the Windows box).
  **Layman:** They pick the little picture in the browser tab and the picture people see when the site is shared.
  Kind: feature.
  Source: user-decision-2026-10-03 PRESS-0213.
  Lanes: Store, Builder, Face.

- ✅ [PRESS-0248] **The three starter looks get a dark version that follows the visitor's computer.**
  Seen in the 0.8.1 Windows hand round (PRESS-0133): every starter
  look in starter.py is light only. Nothing promised a dark one, so
  this is new work, not a defect, and 0.8.1 ships without it.
  Each look needs a prefers-color-scheme: dark block in its own
  style.css, checked for contrast. Check the editor preview too:
  it shows the site's look beside the editor (PRESS-0187).
  Shipped 2026-10-15: each look's colours are named once in
  starter._PALETTES, light and dark, and the style code declares both
  sets, the dark one under prefers-color-scheme: dark. Light output
  unchanged: Chrome's computed colours matched a pre-change capture for
  every look. tests/test_starter.py checks every text pair at 7:1 both
  ways and that no rule keeps a colour of its own; three hand breaks
  each turned it red. The preview frame follows the computer's setting,
  as a visitor's browser does. Sites filled before this keep their
  stylesheet; PRESS-0196's panel rewrites it.
  **Layman:** A site made from Meadow, Harbour or Sunrise turns dark for a visitor whose computer is set to dark, the way Pressless's own screens already do.
  Kind: enhancement.
  Source: user-request-2026-10-10.

- ✅ [PRESS-0273] **A page can hold its own CSS, the style twin of PRESS-0217's script piece.**
  User 2026-10-15: "I mentioned JS for interactivity but I forgot about
  what CSS does these days as well." A new Blocks kind, style, holding
  the user's CSS verbatim in a style element, beside script
  (PRESS-0217 § 4.4). Unlike script it takes effect in the preview too,
  since CSS is not blocked by the frame's sandbox; the spec amendment
  settles whether the Face's CSP allows its url() loads. Site-wide CSS
  and ready-made CSS effects are PRESS-0196.
  Decided by the user 2026-10-16: no spec, and the CSS styles the
  whole page it sits on (every page from the header or footer).
  Shipped 2026-10-16 in e6de15d: the style Blocks kind, its panel code
  box and a note that outside pictures and fonts show only on the
  published site, since the preview's policy stays as it is. What the
  build settled is PRESS-0217 § 14. Chrome check in
  scripts/by-hand-browser-checks.py passes; Firefox and Edge are owed
  by hand.
  **Layman:** Someone who knows CSS can add their own styling and effects, such as hover and scroll animations, to one page.
  Kind: feature.
  Source: user-request-2026-10-15.
  Lanes: Face, Builder.

- ✅ [PRESS-0274] **Photographs in AVIF are taken in and published, as WebP already is.**
  User 2026-10-15: support JPEG XL, WebP and AVIF. WebP already passes
  PRESS-0008 § 4.6. AVIF: Pillow 12 reads and writes it, so it joins
  _REENCODED, photographs.SUFFIXES and both upload boxes' accept lists.
  JPEG XL: Pillow cannot read it without a plugin, and most browsers
  cannot show it, so the original is kept and the web copy is published
  in a format every browser shows. Needs the plugin checked on the
  Windows box and under PyInstaller first. Amends PRESS-0008 § 4.6.
  Decided by the user 2026-10-15: AVIF now, JPEG XL later. Measured:
  pillow-jxl-plugin is GPL-3.0-or-later, which a bundled MIT app cannot
  ship; the BSD readers (imagecodecs, pylibjxl) need numpy, roughly
  doubling the 23.1 MB Windows zip. Only Safari shows JPEG XL by default
  (searched 2026-10-15). JPEG XL moves to PRESS-0275; this item is AVIF.
  Decided by the user 2026-10-15: AVIF is published as AVIF, and the
  review-contract gate on the two one-word amendments (PRESS-0008 § 4.6
  step 3, PRESS-0012's Content-Type table) is waived; tests stand in,
  each seen to fail.
  Shipped 2026-10-15 (fa9ebbf): AVIF is kept as .avif, offered by both
  upload boxes through photographs.ACCEPT, served by the Face as
  image/avif and re-encoded as AVIF by the Builder. Tests seen red
  first; the Windows box ran them too.
  **Layman:** You can add photographs saved in the newer AVIF and JPEG XL formats, not only JPEG, PNG, WebP and GIF.
  Kind: feature.
  Source: user-request-2026-10-15.
  Lanes: Builder, Face.

- ✅ [PRESS-0278] **An About page that shows the version, and says Pressless is independent of GitHub, Google and WordPress.**
  The version showed nowhere in the app but the report form. The
  house-style disclaimer, from the hub website session, goes on the
  About page and on setup's welcome step, before anything is
  published. Its last clause names GitHub Pages, the one host
  Pressless publishes to. The README carries it too.
  Shipped in 3126271.
  **Layman:** An About button shows which Pressless you have, and says who does and does not stand behind it.
  Kind: feature.
  Source: user-request-2026-10-16.
  Lanes: Face.

- ✅ [PRESS-0279] **The visual editor's "Changing: ..." line stays in sight while the panel scrolls.**
  Found in the Edge hand check of 2026-10-16: #picked is the panel's
  first line, and the panel scrolls inside itself, so after a pick the
  line was above the panel's visible top and the user could not see what
  was picked. Fix: keep it pinned at the panel's top.
  2026-10-16: #picked is sticky at the panel's top.
  by-hand-browser-checks.py's PRESS-0279 row holds it in Chrome.
  **Layman:** The line saying which part of the page you are changing no longer scrolls out of sight.
  Kind: fix.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0280] **A picked section in the visual editor can be unpicked.**
  Found in the Edge hand check of 2026-10-16: once a section is picked,
  the only way to leave it is to pick another. Fix: Escape, or a click
  outside every section, unpicks it and the panel says nothing is picked.
  2026-10-16: Escape in the page or the panel, or a click outside
  every section, unpicks. by-hand-browser-checks.py's PRESS-0280 row
  holds it in Chrome.
  **Layman:** Pressing Escape, or clicking an empty part of the page, lets go of the part you picked.
  Kind: fix.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0281] **Every screen's top bar leads back to Your writing.**
  Found in the Edge hand check of 2026-10-16: on /about the bar holds
  View your site, Settings, Look, Files, Report, Usage reports and About,
  but nothing back to the list at /; the Pressless name is not a link.
  The user had to ask how to get back.
  2026-10-16: a Your writing link leads the bar on every page (135945b).
  **Layman:** From Settings, About or any other screen, one click takes you back to your list.
  Kind: fix.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0282] **A music, video or download section can be added by uploading the file, with no address typed first.**
  Found in the Edge hand check of 2026-10-16: Add refuses a music
  section with "Type its address first", so a person wanting to upload
  a song must invent an address before Upload a file appears.
  User decision 2026-10-16: in 0.10.0, the any-file release.
  2026-10-16: Add with no address on a music, video or download section
  opens the file chooser, and the upload's answer becomes the new
  section's address, on the page or in a column. Locked by the
  added_by_upload row in scripts/by-hand-browser-checks.py.
  **Layman:** To add a song or video, you pick the file; you no longer make up an address first.
  Kind: enhancement.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0283] **Code boxes are coloured more strongly, with colours each theme keeps readable.**
  Asked by the user at the Edge hand check of 2026-10-16. PRESS-0261
  colours code with the theme's ink, soft and amber-ink only, which reads
  as faint. Each theme gains its own code colours, each tested readable
  in light and dark as the existing colours are.
  User decision 2026-10-16: in 0.10.0, the their-own-look release.
  2026-10-16: every theme carries code-tag, code-attr and code-value
  colours, each at least 4.5:1 on paper and sheet and at least 90 apart
  in RGB from the ink and each other
  (tests/test_themes.py::test_every_theme_colours_code_readably_and_apart).
  Values are coloured as their own kind in HTML and CSS; notes keep
  soft. A browser row checks the three show distinct colours.
  **Layman:** Code shown in Pressless is coloured more clearly, so tags, names and values stand apart.
  Kind: enhancement.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0284] **The page editor's own heading keeps Pressless's colour, never the site's.**
  Found in the Edge hand check of 2026-10-16: on the style-check page
  in the Forest hero theme the editor's h1 was near-invisible. The editor
  links the site's stylesheets into the Face (PRESS-0178), the site's look
  sets `h1 { color: var(--heading) }` (look.py), and `.face h1` sets no
  colour, so the site's heading colour reaches the Face.
  2026-10-16: the Face's h1 and h2 set their own colour, and its h1
  drops Harbour's ::after bar. test_face.py's
  test_a_site_look_cannot_restyle_the_faces_own_headings holds it for
  every starter look.
  **Layman:** The page name at the top of the editor is always easy to read, whatever your site's look.
  Kind: fix.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0285] **The editor switches between the page and its code without reloading, and the switch says what it does.**
  From the Edge hand check of 2026-10-16. The code view's switch back
  reads "Back to the page" (page_editor.show_visual), which the user read
  as leaving the editor, and found no way back. Each switch is a page
  load. The user asked for a seamless switch with no reload.
  Filed in 0.10.0, as the user placed the hand check's other requests.
  User decision 2026-10-16: the code view's switch reads "View editor",
  not "Back to the page" -- the code is the page too, in another form.
  Sentence case, as every other button's words are.
  2026-10-16: the wording half shipped: the code view's switch reads
  "View editor" (words.py page_editor.show_visual; PRESS-0260 section
  4.1 amended). The no-reload half is open: the two views are separate
  server pages and the visual script builds its model once at load, so a
  switch in place needs a design choice, put to the user.
  User 2026-10-16: the no-reload half gets a short spec with one review
  round, then is built in 0.10.0. The spec settles the hard cases first:
  code the visual view cannot read, unsaved typing at the switch, the
  menu and furniture views, and that the visual script builds its model
  once at load.
  2026-10-19: the no-reload spec,
  docs/specs/PRESS-0285-switch-without-reload.md, passed its one review
  round (the user's budget). Two lanes; 7 findings verified and fixed
  (439c857). It is accepted and ready to build. No findings deferred.
  2026-10-19: the no-reload half shipped, to
  docs/specs/PRESS-0285-switch-without-reload.md (accepted after one
  review round). The switch asks GET /page/view and changes view in
  place; the typing is saved first. Chrome rows pass (switch_in_place);
  Firefox and Edge are hand-check rows owed before release.
  **Layman:** Moving between editing the page and seeing its code is instant, and the button says which one you get.
  Kind: enhancement.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0286] **The top bar's links are shown as buttons.**
  Asked by the user at the Edge hand check of 2026-10-16: the bar's
  links work, but buttons would look more professional. Each theme must
  keep them readable, light and dark; the layout must not shift.
  Filed in 0.10.0, as the user placed the hand check's other requests.
  Widened by the user the same day: the editor's own navigation links
  (Your writing, Show me the code / Back to the page) are buttons too.
  Among the editor's many buttons the user missed the plain-link switch.
  2026-10-16: the top bar's links, and each screen's own Your writing
  line and the page editor's view switch (a p.nav line), take the button
  look: ink on sheet (paper on the bar), the buttons' border and round
  ends, no underline; hover changes colour and shadow only, so nothing
  moves. Links stay links. At 1280 pixels wide the bar now wraps to two
  rows. Locked by
  tests/test_face.py::test_the_bar_and_a_screens_own_links_look_like_buttons
  and ::test_the_editors_way_back_and_switch_are_buttons.
  **Layman:** Settings, Look, Files and the other places at the top look like buttons, which reads as more finished.
  Kind: ux.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0287] **A music or video section can be picked in the visual editor by clicking its player.**
  Found in the Edge hand check of 2026-10-16: once added and left, a
  music section cannot be picked again. A click on the player's native
  controls never reaches the frame document's capturing click handler
  (page_editor.py, doc.addEventListener("click", clicked, true)), so the
  section stays unreachable: no Upload a file, no Remove. Chrome's
  by-hand row never clicks a player, which is why it passed. Check the
  fix in Edge, Chrome and Firefox; the published site's players must
  stay playable.
  Lead, untested (2026-10-16): in the editor frame's injected STYLE
  (page_editor.py, the pair() function's style), `audio, video {
  pointer-events: none }` would hand the click to the section around the
  player. Prove the defect red in a browser row first; the published site
  never gets this style.
  2026-10-16: the lead alone fails: a player has no wrapper, so the
  click lands on the page. The frame's style now turns players' clicks
  off and a click on no section finds one by where it fell. Browser row
  red first; Chrome and Firefox 100/100. Edge not run; it is Chromium.
  **Layman:** Clicking a song or video player on the page picks it, so you can change or remove it.
  Kind: fix.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0288] **The visual editor's panel shows Bold, Italic and Link only for the sections they work on.**
  Seen in the Edge and Firefox hand checks of 2026-10-16: with a music
  or CSS section picked, the panel still shows Bold, Italic and Link, and
  earlier Add to column 1-3. The script sets `hidden` on each [data-for]
  part not meant for the kind, but face.py's `.face #panel .panel-row
  { display: flex }` overrides the hidden attribute, so every panel-row
  part shows for every kind.
  User suggestion 2026-10-16: put the Add list first in the panel, above
  Bold, Italic and Link, since it decides what can be done. Do it with
  this fix unless the fixed panel shows it unneeded; show the user both.
  2026-10-16: hidden rows fixed (1bca652). Open: show the user the
  fixed panel, with and without Add first, before shipping.
  2026-10-16: shown both layouts, the user chose Add first: a choice
  should change only what is below it, never above. The Add list now
  sits under the Changing line, its rule below it.
  **Layman:** The panel stops showing buttons that do nothing for the part you picked.
  Kind: fix.
  Source: user-hand-check-2026-10-16.

- ✅ [PRESS-0289] **An enlarge section takes the photograph chosen with Add photograph.**
  Found reading page_editor's panel script for PRESS-0282: the panel shows
  Add photograph for picture and enlarge sections, but the chooser's change
  handler returns unless the picked section is a picture, so an enlarge
  section's chosen photograph is uploaded nowhere and nothing is said.
  2026-10-16: the chooser's handler accepts picture and enlarge. Locked
  by the enlarge_photograph row in scripts/by-hand-browser-checks.py.
  **Layman:** Choosing a photograph for a picture that enlarges when clicked now puts it in, instead of doing nothing.
  Kind: fix.
  Source: found-while-working-PRESS-0282-2026-10-16.

- ✅ [PRESS-0292] **The browser checks run on the Windows box in Edge and Firefox, with no one at the screen.**
  The user asked for a way to run the Edge and Firefox hand checks
  without them. scripts/windows-gate.sh gains --browsers: it copies the
  tree as the gate does and runs scripts/by-hand-browser-checks.py on
  the box, in a Playwright environment of its own, beside the gate's
  portable Python. by-hand-browser-checks.py gains --browser edge, the
  installed Edge. Firefox is Playwright's build of it, not the installed
  Firefox. Probed 2026-10-19: both launch headless over SSH on the box.
  2026-10-19: shipped. On the box, Edge 155 ran 120 of 120 and
  Playwright's Firefox 146 ran 120 of 120. The first Edge run failed
  two PRESS-0285 checks: they read the frame before its new preview
  loaded, and now wait for it. The plain gate sends the box the same
  PowerShell as before, compared byte for byte.
  **Layman:** The checks that used to need someone clicking through Edge and Firefox on the Windows computer now run by themselves.
  Kind: test.
  Source: user-request-2026-10-19.

## 0.11.0 — anyone can bring their site in

S13. A site that already exists — on WordPress, as a folder of web pages, or
already in a GitHub repository — comes into Pressless whole, and every part of
it can then be changed.

- ✅ [PRESS-0218] **Setup takes in a site already in a GitHub repository.**
  S13. Decided by the user 2026-10-02: the first writer's site already
  sits in its own GitHub repository, so for him setup simply takes the
  site in from there. Where the repository carries Pressless's
  content/, that is the Store; otherwise its pages come in as
  PRESS-0210 brings in a folder of web pages.
  2026-10-05, from the PRESS-0212 by-hand run: cover a repository
  whose Pages is built by a GitHub Actions workflow, often with a custom
  domain. The wizard meets it today and, after PRESS-0229, sends him to
  another repository. Taking such a site in means Pressless replacing
  that build, so the switch, and keeping the custom domain, are this
  item's to design. The user asked 2026-10-05 that existing sites be
  onboardable as well as new ones.
  2026-10-23: spec docs/specs/PRESS-0218-take-in-github-site.md
  accepted after one review round (the user's budget). Ten findings
  fixed; one awaits the user: no Store call reverses a kept photograph,
  so § 4.3's reversal and INV-7 cannot be built as written.
  2026-10-23: second review round, one loop (the user's budget), on the
  amendment for the user's two answers. Ten findings verified and fixed,
  one dismissed; no lane read the fixes. The finding left for the user
  in round 1 is settled by § 3 decision 5. Spec accepted; rows in
  docs/reviews/PRESS-0218-take-in-github-site-loop-log.md.
  2026-10-29: built in 9f6458e from the spec; gate green on Linux
  and the Windows box. Owed by hand before the next release (spec
  § 10): read the take-in words on the pages and site steps, and take
  in a real scratch repository end to end.
  **Layman:** Someone whose site is already on GitHub, the first writer included, just points Pressless at it and carries on from there.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198.
  Lanes: setup, Publisher, Import.

- ✅ [PRESS-0125] **An Import anyone can run, to bring their own WordPress site in.**
  PRESS-0007's Import runs on the maintainer's machine only. It reads
  the photograph originals and the sibling generator's header and footer
  templates, which a general user does not have. design.md rule 9 records
  that it runs once, before anything else, and that nothing in the app
  runs it.

  An Import for any user needs at least its own templates, and a way to
  start it that rule 9 allows. Neither is designed. PRESS-0007 stays
  shipped as it is.

  Decided by the user 2026-09-17 (PRESS-0124 fork 3). Needs a spec
  before building: it touches Import, the Face and design rule 9.
  Decided by the user 2026-10-02: Import directs people, step by
  step, to export their media from WordPress, as was done for the
  first writer, and reads that download. A WordPress site is a whole
  site (pages, menus, media, and a journal where it has one), never
  only a blog. Starts after PRESS-0198's design and the 0.9.0 page
  editor, since what a page becomes is decided there.
  2026-10-03: the Import anyone runs is a wizard under PRESS-0220, with
  PRESS-0218 and PRESS-0210 as its other two starting points.
  Decided by the user 2026-10-22, replacing the media half of the
  2026-10-02 decision: Import fetches each photograph and file from the
  old site while it is still online, by the addresses the export
  carries. What it cannot fetch is listed, and a media download can fill
  the gaps. Self-hosted WordPress has no one-step media download.
  Also 2026-10-22: design.md rule 9 already lets the Face start Import
  (rewritten 2026-10-02), so this body's first paragraph is history.
  2026-10-22: spec drafted, docs/specs/PRESS-0125-wordpress-import.md,
  with PRESS-0007 and docs/design.md amended beside it. Review owed
  before building.
  2026-10-22: the spec took its one review round (user budget); every
  verified finding is fixed in 5e333d9 and the spec is accepted, not
  converged. Rows: docs/reviews/PRESS-0125-wordpress-import-loop-log.md.
  PRESS-0007's amendment gated 2026-10-22, one round by the user's budget:
  ten verified, ten fixed, one dismissed, not converged (commit 37cdd8e;
  loop log row 5).
  2026-10-22: docs/design.md's amendment gated for one round (loop 18 of
  its log): three Q2 findings fixed, not converged. Open for the build:
  § 4.6 builds entry links with builder._entry_path, the Builder's
  private name, which design rule 7 forbids from pressless_import. Give
  the Builder a public call for an entry's address, or have the Face
  hand it in.
  2026-10-22: built, af1c654 to b6a353c: the shared fixes, fetch.py, the
  public Builder, starter and sitefile calls, bring_in, the /import
  wizard, and the spec's as-built record (builder.entry_path replaced
  _entry_path). PRESS-0262 INV-9 amended. The gate passed on Linux and
  the Windows box. Still owed before release: spec § 7's hand runs (a
  fresh block-theme WordPress site and a classic-menu one, exported and
  brought in; the export steps' wording against WordPress's screen), a
  look at the wizard in a browser, and the Hub privacy policy check (§
  11: Import contacts the user's old site).
  2026-10-22 hand runs (podman WordPress 6.x, Twenty Twenty-Five and
  Twenty Twenty-One with a menu, exported through Tools > Export): the
  export steps match WordPress's screen word for word; both sites came
  across; the wizard reads cleanly in Chrome. Three defects found, and
  decided by the user 2026-10-22, each on my recommendation:
  1. A private, draft, pending or scheduled page became a live page.
     It now arrives as a draft entry, listed in the Report.
  2. A post's featured image was copied but unused and unreported. It
     now opens the post's body.
  3. A draft with no post_name took its post id as its slug ("9"). It
     now takes its title first, the id only where nothing survives.
  The spec amendment is owed a review-contract round before the build.
  Report wording for general users is filed as its own item.
  Hub privacy policy: it names only GitHub and Google as what Pressless
  contacts, so it owes an Import section at release.
  Gate on the hand runs' amendment (841a739), 2026-10-22: one round by
  the user's budget, not converged. Six verified findings fixed in 255a6a3,
  two dismissed; nothing deferred. Row 2 of
  docs/reviews/PRESS-0125-wordpress-import-loop-log.md. The build may
  proceed.
  2026-10-22: the three fixes built in 9e40bcc (INV-15 to INV-17, red
  first; gate green on Linux with the archive tests, and on the Windows
  box). Both hand runs repeated on fresh Pressless folders: the private
  and unpublished pages arrive as drafts and are listed, the draft takes
  its title's slug, the featured image opens its post. Spec § 7's hand
  runs, the export wording and the browser look are done. The Hub's
  privacy-policy text was sent to ants-projects-hub-website (message
  813), held until release; tell that session when the release is out.
  Kit to rerun: claude-scratch/press-0125-wp (up.sh, fill.sh, walk.py).
  2026-10-22: shipped. Everything the body listed as owed before
  release is done; it ships in 0.10.1.
  **Layman:** Someone with a WordPress blog can move it into Pressless themselves, without asking the maintainer.
  Kind: feature.
  Source: user-decision-2026-09-17 PRESS-0124 fork 3.
  Lanes: Import, Face.

- ✅ [PRESS-0156] **Import decides what counts as HTML by the first writer's archive, and a link or italic word erases every paragraph for other blogs.**
  _html.py treats any post holding p, em, a, img and similar tags as
  markup and collapses its newlines. That matches PRESS-0007 section
  4.3, whose premise is the sibling generator passing such bodies
  through. Other WordPress blogs ran wpautop() on classic-editor
  posts, so readers saw paragraphs. Owed to PRESS-0125's spec before
  that is built: decide markup the way WordPress did (block content
  is <!-- wp:, anything else runs through a wpautop-equivalent).
  Decided by the user 2026-09-26: decide markup the way WordPress
  did -- block content as-is, anything else through a
  wpautop-equivalent. Goes into PRESS-0125's spec.
  Waits on PRESS-0125's spec, as decided; the current Import runs only
  on the maintainer's machine, so nothing is built for it before then.
  Confirmed 2026-10-03: still waits on PRESS-0125's spec.
  2026-10-22: written into docs/specs/PRESS-0125-wordpress-import.md
  section 4.5 (INV-8) and PRESS-0007 section 4.3. Review owed.
  2026-10-22: built in af1c654. convert takes markup; a body
  wordpress_markup rejects goes through autop, written from PRESS-0125 §
  4.5's description. Test: test_a_classic_post_keeps_its_paragraphs.
  **Layman:** Opening Import to other WordPress blogs would flatten many of their posts into single paragraphs.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Import, #34.
  Lanes: import.

- ✅ [PRESS-0157] **Import skips pending and scheduled posts without a word.**
  pressless_import keeps only publish, draft and private posts;
  pending and future ones, and other post types, are skipped with
  nothing in the Report. docs/design.md says everything is carried,
  and decision 9 forbids silent loss. PRESS-0007 section 4.2 lists the
  kept statuses, so the fix is the spec's: carry them as drafts, or
  report each skipped item. Mostly bites under PRESS-0125.
  Decided by the user 2026-09-26: carry pending and future posts
  as drafts, and say in the Report how each arrived.
  Waits on PRESS-0125's spec, as decided; nothing is built before then.
  Confirmed 2026-10-03: still waits on PRESS-0125's spec.
  2026-10-22: written into docs/specs/PRESS-0125-wordpress-import.md
  section 4.5 (INV-9) and PRESS-0007 section 4.2. Review owed.
  2026-10-22: built in af1c654. Pending and scheduled posts arrive as
  drafts, each in Report.waiting. Test:
  test_waiting_posts_arrive_as_drafts.
  **Layman:** Posts waiting for review or scheduled for later would vanish on import with no mention.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Import, #39.
  Lanes: import.

- ✅ [PRESS-0158] **One dangling reply or one missing photograph original stops a whole import.**
  An approved reply to a trashed parent (the Store's DanglingReply) or
  an attachment whose original is missing stops the run, as PRESS-0007
  INV-8 requires. For a general user's old blog that cannot be edited,
  there is no way forward. Decide in PRESS-0125's spec whether to list
  the item and carry on.
  Decided by the user 2026-09-26: list the broken comment or
  missing original in the Report and carry on.
  Waits on PRESS-0125's spec, as decided; nothing is built before then.
  Confirmed 2026-10-03: still waits on PRESS-0125's spec.
  2026-10-22: written into docs/specs/PRESS-0125-wordpress-import.md
  sections 4.5 (INV-5, INV-10) and PRESS-0007 sections 4.6, 4.7 and 6.
  Review owed.
  2026-10-22: built in af1c654. A missing original is listed in
  Report.unfetched and its pictures stay links; a dangling reply goes to
  the top, listed; a comment the Store cannot hold is listed and
  skipped. Tests: test_a_dangling_reply_is_carried,
  test_an_absent_original_is_listed_and_its_picture_kept_as_a_link.
  **Layman:** A years-old blog with one broken comment or missing picture could not be imported at all.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Import, #40.
  Lanes: import.

- ✅ [PRESS-0161] **Import runs list items and table cells together, and shows script and style text as words.**
  _html.py splits lines only at br, img, div, p, blockquote, figure and
  headings, the list PRESS-0007 section 4.3 gives. So <li>one</li>
  <li>two</li> becomes "onetwo", table cells fuse, pre loses its line
  breaks, and the report says "its words kept". visible_lines fuses the
  same way, so INV-5's self-check is blind to it. <script> and <style>
  contents are handed on as text and become visible paragraphs.
  Both change PRESS-0007's conversion table and how an archive
  converts, so the spec comes first: split at li, tr, td/th, hr and
  pre (keeping pre's newlines) in both the converter and
  visible_lines, and drop script and style contents with a listing.
  Belongs with PRESS-0125, where other blogs' posts reach it.
  Decided by the user 2026-09-26: split at li, tr, td/th, hr and
  pre (keeping pre's newlines) in both the converter and
  visible_lines; drop script and style contents with a listing.
  Waits on PRESS-0125's spec, as decided; nothing is built before then.
  Confirmed 2026-10-03: still waits on PRESS-0125's spec.
  2026-10-22: written into docs/specs/PRESS-0125-wordpress-import.md
  section 4.5 (INV-11) and PRESS-0007 section 4.3. Review owed.
  2026-10-22: built in af1c654. li, tr, td, th, hr and pre keep their
  lines in the converter and visible_lines; script and style are
  dropped, listed. The archive's INV-5 self-check passed with the new
  splits. Test: test_script_and_style_are_dropped_and_listed.
  **Layman:** A bulleted list in an imported post comes out as one run-on line, and hidden page code can appear as visible text.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Import, #35 #36.
  Lanes: import.

- ✅ [PRESS-0210] **Import takes in an existing site that is a folder of web pages.**
  User, 2026-10-02: Pressless must fully edit an existing site, and
  that includes a plain folder of HTML pages, not only WordPress
  (docs/discovery.md S13). Design after PRESS-0198 settles how pages
  and the look are held.
  Spec reviewed 2026-10-31: one round, the user's budget. 21 findings
  fixed, none deferred (commit 8ab96ff). No lane read those fixes; the
  build is their reader.
  2026-10-31: spec docs/specs/PRESS-0210-folder-of-pages.md accepted after
  one review round (the user's budget): 21 verified and fixed; no lane read
  the fixes. Built so far: address forwards in the Store and Builder,
  roots_produced, § 4.13's publishing of what any address names, and the
  font and .ico kinds. Still to build: §§ 4.1 to 4.9 (pressless_import/_folder.py),
  § 4.2's wizard, §§ 4.11 and 4.12, then § 11's amendments to other specs and
  design.md, which owe no review under the 2026-10-31 rule. To check while
  building: an imported page's ../photographs/ address in the Face's preview,
  not yet read. Decided in this session: § 4.13 stands (every site), and the ZIP
  is the one hand-over, with PRESS-0335 for a folder chooser. Owed by hand before
  the next release: spec § 7.
  2026-10-31: shipped in 83617cf; GitHub CI green on Linux and Windows,
  and the gate on the Windows box. Built as the spec says, with the
  build's folds in its § 14. An imported page's ../photographs/ and
  ../files/ addresses are served in the preview
  (test_a_brought_in_script_is_not_run_by_the_face). Owed by hand before
  the next release: spec § 7, on a real site.
  **Layman:** Someone whose site is a folder of web pages, not WordPress, can bring it into Pressless and edit every part of it.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198.
  Lanes: Import, Face.

- ✅ [PRESS-0222] **A wizard puts the site on his own domain name.**
  Chosen under PRESS-0220. GitHub Pages serves a site at its own address
  until a domain is set up, which takes a CNAME file in the repository,
  records at the domain seller, and a wait for HTTPS. Pressless can
  write the CNAME file and check each step; the records at the seller
  are shown exactly, to copy.
  No version yet. Recommendation: soon after 0.8.0's setup wizard, since
  a stranger with a domain wants it soon after starting.
  2026-11-01: shipped with no spec: the Face and the Publisher, its
  order set by GitHub's docs, cheap to redo, so spec-format.md § 1's
  skip case. tests/test_domain.py's header is the contract; 12 hand
  mutations caught. Stopping use of a name is by GitHub's Pages
  settings, said on the done page; a button for it is not built. Not run
  against real GitHub, and the certificate state "approved" as ready is
  not defined by GitHub's docs: both on PRESS-0133's list.
  **Layman:** If you own a web address, a guided step-by-step shows exactly what to type at your domain seller so your site appears at that address.
  Kind: feature.
  Source: user-request-2026-10-03.
  Lanes: face, publisher.

- ✅ [PRESS-0296] **A broken test suite on Windows can pass the push gate as "box not reachable".**
  scripts/windows-gate.sh:66 and :124 with local-ci.sh:226 — pytest exits 2 when interrupted (e.g. collection errors), the same code unreachable() uses. Premise confirmed. Lead from docs/reviews/review-readability-2026-10-23/lane-09-tooling.md.
  Fixed 2026-10-23 (0c23bcd): the remote's exit 2 becomes 1, so only
  unreachable() exits 2. Proven with a fake ssh: 2 before, 1 after.
  **Layman:** If the tests break on Windows, the safety check before publishing the code may wrongly let it through.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- 🚫 [PRESS-0297] **Renaming a page leaves its menu link unmarked as the current page.**
  menu.py:99-114 — rename keeps the old data-nav; builder.py:431 marks by data-nav. Premise confirmed. Lead from lane-02-page-editor.md.
  Investigated 2026-10-23: not real. Rename writes the page byte for
  byte, so its header marker keeps page="<old name>", and rename keeps
  data-nav="<old name>" on purpose (PRESS-0195 § 4.2, INV-7). The two
  still match, so the renamed page's link is marked current.
  tests/test_pages.py::test_renaming_a_page_and_back asserts both. A new
  page cannot take the old name while the forward holds it
  (_name_refused returns "forwarded").
  **Layman:** After a page is renamed, the menu may stop highlighting it when a visitor is on it.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0298] **The Journal's menu link may never be marked as the current page.**
  builder.py:755 passes page="Journal"; no menu Pressless writes carries data-nav="Journal" (menu._nav). Premise confirmed. Lead from lane-05-build-publish.md.
  Investigated 2026-10-23: real. A journal link added in the menu editor
  (menu.arranged, menu.add) gets no data-nav, because menu._nav names only
  Home and fixed pages; the starter menu has no journal link. So on a
  menu Pressless wrote, journal pages mark no link current. Not fixed
  now: PRESS-0216 says a new link gets data-nav only for a fixed page,
  so the fix needs that spec amended. A comment at builder._Build.page
  now says where data-nav="Journal" comes from (762fb31).
  Shipped 2026-10-23 in 4c815f2. PRESS-0216 § 4.4 now gives a journal
  link data-nav="Journal"; menu._nav maps {{UP}}blog/index.html to it.
  PRESS-0008 § 4.4: on a journal page the Builder marks the first
  unmarked link to the journal where no link carries the marker, so a
  menu saved earlier works without being rewritten.
  **Layman:** On the journal, the menu may not highlight the Journal link.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0299] **Opening a saved site file can delete the open site if a rename fails.**
  sitefile.py:211 — rmtree(target) runs before opening.rename(target) when target == current; docstring promises sites/ is left as it was. Order confirmed. Lead from lane-07-app-sites-update.md.
  Real. Fixed in abc6be9: the target moves aside and comes back
  if the rename fails; the failure path is tested.
  **Layman:** In a rare failure, opening a saved site file could lose the site that was open.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0300] **local-ci.sh runs the full gate on an unknown argument instead of refusing.**
  scripts/local-ci.sh:27 — no *) branch, so --doc runs the full gate. Confirmed. Lead from lane-09-tooling.md.
  Real. Fixed in 14bf3c9: an unknown option now fails before anything
  runs. Test: tests/test_local_ci.py,
  test_an_unknown_option_is_refused_before_anything_runs.
  **Layman:** A typo when running the code checks silently runs a different check.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0301] **A setup step shows an internal ticket number on screen.**
  words.py:906, setup.new_key.5 — "…to switch your site on (PRESS-0230)." Confirmed. Lead from lane-01-face.md.
  Real. Fixed in c2911be: the id is gone, and
  test_no_entry_shows_a_ticket_id guards every words entry.
  **Layman:** One setup instruction shows the user a meaningless code (PRESS-0230).
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0302] **Four copies of the Windows check can drift, leaving a rename without its retry.**
  store.py:512 picks the move by store._is_windows(); patiently retries only on safe_write._is_windows(). Four definitions confirmed. Lead from lane-04-store.md.
  Real for tests, not for users: every copy read the same sys.platform.
  Fixed in 991c4f4: the move reads safe_write._is_windows, the check
  patiently already reads; the per-module seams the specs name now ask
  safe_write. Red test:
  test_one_windows_check_gives_a_move_its_rename_and_its_retry.
  **Layman:** On Windows, a small inconsistency could make saving files less reliable.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- 🚫 [PRESS-0303] **Sign-in not yet finished raises an error the callers do not catch.**
  github_setup.py:75-76 raises untyped RuntimeError; six callers (page_editor x2, setup x2, undo, publishing) — whether they catch it is unchecked. Lead from lane-06-setup-signin-insights.md.
  Not real (2026-10-23). __main__._serve_once registers github_setup
  before serving, so a page never reaches token() with _state unset; the
  RuntimeError fires only where a test or by-hand script serves pages
  without registering it, and those use hand-made keys, which return
  before the check. A comment in token() now says so (PRESS-0330).
  **Layman:** If GitHub setup is half-done, some screens may show a crash instead of a plain message.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0304] **A failed upload may never show its failure page.**
  face.py:1185 _take_upload does not drain the request body before the 500 page; _drain's docstring says that resets the connection. Unchecked. Lead from lane-01-face.md.
  Real: the client saw a broken pipe instead of the 500 page. Fixed in
  bbb8210: the rest of the body is drained.
  **Layman:** When saving an uploaded file fails, the user may see a dropped connection instead of an explanation.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0305] **A failure message with a slot named secret would crash the message itself.**
  face.py:299 — say(entry.what, secret=noun, **slots) raises TypeError if slots holds secret. Unchecked. Lead from lane-01-face.md.
  Real but latent: no failure carries a secret slot today. Fixed in
  3092738: the secret merges into the slots.
  **Layman:** One rare kind of error message could crash instead of showing.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0306] **The link checks in the page editor and the server disagree.**
  page_editor.py:1770 — browser allowed() accepts addresses address_allowed refuses (e.g. a scheme split by a tab). Unchecked. Lead from lane-02-page-editor.md.
  Investigated 2026-10-23: real. The visual view only trimmed an
  address, so "java<tab>script:" or a leading control passed in the
  browser and the save refused it. The browser now folds the address as
  blocks.address_allowed does; the server check is unchanged. A node
  test runs both on the same addresses (b323a09).
  **Layman:** A link the editor accepts may be refused only when saving.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- 🚫 [PRESS-0307] **A hand-made pages/_newest.html may clash with the editor's "newest" marker.**
  page_editor.py:60 NEWEST = "_newest" relies on name_address; whether store refuses pages/_newest.html is unchecked. Lead from lane-02-page-editor.md.
  Investigated 2026-10-23: not real. store._LEGAL_SLUG is [a-z0-9-]+, so
  html_path_for refuses "_newest" and list_html passes over a hand-made
  pages/_newest.html with a StoreNotice. Checked by running both on a
  scratch folder. No page can be named _newest.
  **Layman:** A specially named page made outside Pressless could confuse the page editor.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0308] **Making a new entry can fail with no failure page.**
  editor.py:492-496 — free_address and store.write sit outside the try; a StoreError escapes instead of the 409 page. Unchecked. Lead from lane-03-editor.md.
  Real: free_address and the write sat outside the catch, so a broken
  forwards file gave 500. Fixed in 083fbf1, with a red-then-green test.
  **Layman:** Creating a new entry may fail without telling the user why.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0309] **Changing an entry's address can race with an autosave.**
  editor.py:1062 — the address button does not set inFlight before posting /address. Unchecked. Lead from lane-03-editor.md.
  Real: a save posted during /address and the editor stopped. Fixed in
  aa81fee: settle() holds saves back, release() saves what was typed.
  Node test proves the edit is saved at the new address.
  **Layman:** Changing a web address while the entry autosaves might save the old address.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- 🚫 [PRESS-0310] **The address field is used without the null check made just above it.**
  editor.py:902 vs :890 — either the check is dead or this line can throw. Unchecked. Lead from lane-03-editor.md.
  Not real: _page always draws #address (hidden where it does not
  apply), so the null check was dead. Dropped it in 271ce5c.
  **Layman:** A small browser-side slip that could stop the editor screen working.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0311] **A new template named like a reserved Windows word fails instead of numbering.**
  templates.py:169 — template_path_for raising on a refused name fails the request instead of trying con-2. Unchecked. Lead from lane-03-editor.md.
  Real: New template answered 409 for "con". Fixed in 7a4a90e with first_free (now photographs.first_free, 298faf3), shared with free_address and photographs.keep.
  **Layman:** Some template names (like "con") may fail to save instead of getting a number added.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0312] **A failed copy into the bin leaves a partial copy that blocks a retry.**
  store.py:393 — copy_to_bin opens with xb then writes; a partial copy stays and a same-second retry hits FileExistsError. Unchecked. Lead from lane-04-store.md.
  Real. Fixed in 2ea6e71: copy_to_bin removes its own cut-short copy
  after the close, then raises. Red test:
  test_a_failed_copy_into_the_bin_leaves_no_part_copy.
  **Layman:** If keeping an old copy fails midway, trying again straight away may fail too.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0313] **An "outcome unknown" publish message can name the wrong request.**
  publisher.py:765 — OutcomeUnknown always says "the reference update", even for the start-file or .nojekyll PUT. Unchecked. Lead from lane-05-build-publish.md.
  Real. A 5xx on the start-file or .nojekyll write was described as an
  answer to the reference update. Fixed in 209c62a with a regression test.
  **Layman:** An error after publishing may describe the wrong step.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0314] **Rewording a Look note could make every saved look count as not made here.**
  look.py:216 / :284 — css() writes say('look.style_note') and two other notes into saved style code. Unchecked. Lead from lane-05-build-publish.md.
  Investigated 2026-10-23: real but latent. made_here compares saved
  style code with css() byte for byte, and css() writes three
  words-table notes. Nothing in css() or the notes changed since 0.10.1,
  so no saved look is affected yet. A test now pins css()'s 0.10.1
  output per layout and fails on any change (c15e3da). Not fixed now:
  letting made_here accept earlier output (for example, matching the
  note lines loosely) departs from PRESS-0196 § 4.4 state 2, which says
  "not look.css of the choices". That needs a spec decision first.
  Shipped 2026-10-23 in 83ca9a2. PRESS-0196 § 4.4 state 2: made_here
  does not compare the words inside css()'s notes. css() output is
  unchanged (0.10.1 hashes pass); a new test rewords all three notes
  and finds 0.10.1's saved code still made here.
  **Layman:** Changing one sentence in the app could make it throw away people's saved site looks.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- 🚫 [PRESS-0315] **A forwarding page after a rename may land under the wrong date folder.**
  builder.py:1067 — written under the new entry's date folder, assuming the old address shared it. Unchecked. Lead from lane-05-build-publish.md.
  Not real. An address change keeps the entry's date
  (editor._address writes dataclasses.replace(entry, slug=address)), so
  every old address in a chain shares the target's date. A publish
  re-dates only an unmarked new draft; a working copy takes the entry's
  date and an undo-demoted draft keeps its own (publishing._move).
  PRESS-0182 § 4.3 dates the forward by the target on purpose.
  **Layman:** After an entry's address changes, the old link might not forward correctly.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- 🚫 [PRESS-0316] **Choosing or switching off a Google property can raise an uncaught settings error.**
  google_setup.py:291-293 and :382-383 — settings.check / save not caught after the refresh token is written. Unchecked. Lead from lane-06-setup-signin-insights.md.
  Not a crash (2026-10-23). A SettingsError from _choose or _off reaches
  the Face's last-resort catch (Handler._answer), which shows
  SettingsError's own three-part sentence from the words table, with
  status 500. Nothing raw reaches the screen. In _choose the stored
  refresh token and the held list stay, so choosing again works. In _off
  the page then omits its what-may-remain lines; too rare to be worth a
  change.
  **Layman:** Choosing a visitor-count property could crash a screen if settings fail to save.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0317] **Writing the secrets file silently replaces a malformed field the reader refuses.**
  credentials.py:359-365 _write_file. Unchecked. Lead from lane-06-setup-signin-insights.md.
  Fixed in e8986eb: _write_file judges a carried file through _secrets,
  as read and delete do, so a file whose secrets is not an object is
  refused and left untouched. Red:
  test_writing_over_secrets_that_are_not_an_object_is_refused.
  **Layman:** A damaged secrets file is quietly overwritten on save but refused on read.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0318] **A failed first step of the update check is never logged.**
  updating.py:124 — looks the same as the switch being off, including _Urllib() ssl/certifi failures. Unchecked. Lead from lane-07-app-sites-update.md.
  Real for the opener only: read_state never raises. Fixed in
  1540444: the opener is built at step 2, which is logged.
  **Layman:** If checking for updates fails at once, nothing records why.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0319] **A dropped connection leaves the Sites and Import buttons stuck with no message.**
  sites_screen.py:218 and importing.py:291 — await fetch has no catch. Reported by two lanes (07, 08). Unchecked.
  Real. Fixed in 9a5c1a9: both screens share face.file_box, which
  restores the button and shows a message when the send fails.
  **Layman:** If the connection drops while opening or importing a site, the button stays stuck.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0320] **Two messages on the Sites and Backups screens skip the words table.**
  sites.py:122, backups.py:110 — hard-coded English rather than say(). Unchecked. Lead from lane-07-app-sites-update.md.
  Real. backups.py half fixed in 090f94a. The sites.py half waits on
  PRESS-0223: that spec says sites imports only safe_write and that
  move_in returns the sentence, so it cannot read the words table
  without a spec change. Needs a decision: let sites import words, or
  have move_in return the failure for __main__ to word.
  Sites half shipped 2026-10-23 in 2799542. Decision: move_in returns
  the OSError and __main__ words it via say("main.moving_in"), so sites
  still imports only safe_write. PRESS-0223 amended to match (review
  waived by the user); test_no_screen_writes_english reads sites.py.
  **Layman:** A few sentences are hard-coded, so they would not change with the rest of the app's wording.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- 🚫 [PRESS-0321] **Import progress counts are written without the lock.**
  importing.py:99-100 — progress writes state.done/total off-lock while show_media reads them. Lane thinks it harmless. Lead from lane-08-import.md.
  Not a bug. show_media reads only state.done; state.total is never
  read. Each write is one int attribute store, atomic in CPython. The
  worst case is a count one step behind, and the page reloads every two
  seconds.
  **Layman:** The import progress count may very rarely show a wrong number.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- 🚫 [PRESS-0322] **Import finds a refused file's reason by coincidence, not by key.**
  fetch.py:154 and _bring.py:474 — lookup by upload place, but refused attachments are keyed by full address. Lead from lane-08-import.md.
  Not a coincidence. _unfetched looks a reason up only for MISSING,
  which _photographs files by upload path, and fetch_all keys every
  fetched place by upload path. An address-keyed entry carries its own
  reason and never reaches the lookup. The comments say so since
  e4cd72a.
  **Layman:** The import report gets one reason right only by luck.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0323] **Import's safe fetch relies on a private Python field.**
  fetch.py:48 — _Checked.connect uses HTTPSConnection._context. Unchecked. Lead from lane-08-import.md.
  Real as a fragility, not a present failure. Fixed in 5e1b433: _Checked
  keeps the verifying context it made and wraps with it. New test failed
  red on its assertion first; every guard test stays green.
  **Layman:** A future Python update could break importing files.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0324] **A Google secret pasted with a trailing newline fails the release step.**
  scripts/write_google_secret.py:51 refuses it; write_usage_key.py accepts it. Workflow pre-strip unchecked. Lead from lane-09-tooling.md.
  Investigated 2026-10-23. release.yml passes the secret straight in;
  nothing strips it. Whether GitHub keeps a pasted line break is not
  checked here; write_usage_key.py's comment says it does.
  Not fixed: PRESS-0122 § 4.7 says the script refuses a value holding
  anything but letters, digits, '-' and '_', so stripping changes what
  that spec specifies. Needs a spec amendment (and its gate) first.
  The fix then: share write_usage_key.py's _value, which strips, from
  write_google_secret.py beside _asks. This item also carries lane-09's
  MEDIUM finding on the two diverged copies.
  Shipped 2026-10-23 in a59dff5. PRESS-0122 § 4.7 amended (review
  waived by the user): the script strips surrounding whitespace before
  its check. write_usage_key.py now imports write_google_secret.py's
  _value, closing lane-09's finding on the two copies. release.yml
  needs no change.
  **Layman:** A small copy-paste slip could break making a release.
  Kind: review-fix.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0325] **The Windows gate fails if a tracked file is deleted but not staged.**
  scripts/windows-gate.sh:91 — git ls-files -co lists it, zipfile.write raises. Unchecked; the global pre-push may use a clean worktree. Lead from lane-09-tooling.md.
  Real: reproduced, the zip step raised FileNotFoundError. Fixed in
  b13b905: a file missing from disk is left out of the zip, and the box
  keeps HEAD's copy. Test: tests/test_windows_gate.py.
  **Layman:** The Windows test run can fail for a reason unrelated to the code.
  Kind: investigate.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0326] **The usage report decides a press succeeded by comparing its displayed words.**
  pressing.run counts a press as done when the outcome's words equal
  script.press.published or script.press.undone. A new success wording,
  or a third press kind, would be counted as failed with no error. The
  fix is a success flag on pressing.Outcome that run reads. Not fixed
  now: PRESS-0262 § 4.4 defines `ended` by comparing those words, so the
  spec changes first. Lead from lane-05-build-publish.md.
  Shipped 2026-10-23 in 38fdce1. PRESS-0262 § 4.4 and PRESS-0235 § 4.1:
  Outcome.done is the success flag run reports; pressing.ended builds
  every outcome. The scripts already read the reply's own flags.
  **Layman:** Rewording what a successful publish says could make the app count it as a failure.
  Kind: review-fix.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0327] **Import's safe fetch checks certificates against the bundled set.**
  Found while closing PRESS-0323. fetch._Checked built its TLS context
  from the host's store, the gap PRESS-0142 closed for the Publisher,
  Insights and the Updater. The AppImage's OpenSSL finds no store on
  openSUSE, so every https fetch there would fail its certificate check.
  Fix: the context comes from certifi.where(); test_certificates covers it.
  Fixed in e38192c; the test failed red on its assertion first.
  **Layman:** Bringing a site in from a secure old site works in the Linux download, not only from source.
  Kind: fix.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0328] **Renaming a page misses a menu link whose words sit inside a tag.**
  menu.rename compares a link's raw inside, unescaped and trimmed, with
  old_words. The menu view reads words through menu._words, which also
  strips tags. So a link written <a ...><span>About</span></a> shows as
  About in the menu view, but Rename leaves its words alone.
  Not fixed now: PRESS-0195 § 4.2 pins rename's comparison, and reading
  through _words would also replace the span with plain words. Needs a
  decision and that spec amended. Lead from lane-02-page-editor.md; the
  writing half of the finding was fixed as one menu._written helper.
  Shipped 2026-10-23 in 95011a7. PRESS-0195 § 4.2 and INV-7: rename
  compares a link's visible words (menu._words); tags inside go with the
  old words, as in the menu view. One menu._reworded helper serves both.
  **Layman:** If a menu link's words are wrapped in extra code, renaming the page keeps the old words on the link.
  Kind: review-fix.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0329] **Typing while a page is removed or renamed can save it back.**
  page_editor._PAGE_SCRIPT's Remove/Rename handler awaits settle() but
  does not hold saves back while its own request runs, as the entry's
  address button did before PRESS-0309. A save scheduled meanwhile posts
  to the page being moved. Found while fixing PRESS-0309 (lane-03); not
  fixed there because it is the page editor's script. The fix is the
  publish handler's pattern: hold inFlight until the reply, then
  schedule what was typed. Test it under node as PRESS-0309's test does.
  Fixed in efa2e44: settle and release moved to editor.SAVING_SCRIPT,
  used by both editors; Remove and Rename hold saves back. Tested under
  node in test_page_editor.py.
  **Layman:** If you type on a page while Pressless removes or renames it, that typing could be saved to the old page.
  Kind: fix.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0330] **Setup, sign-in and Insights readability fixes from the 2026-10-23 review.**
  Shipped 2026-10-23 in 095a0f7, 71cbd63, 5102539, ee6abd3 and e852985.
  The shared HTTPS client is queued as PRESS-0331. Ledger:
  docs/reviews/review-readability-2026-10-23/close-findings.md, lane-06.
  **Layman:** The code behind setup, signing in and the visitor counts is made easier for the next person to read and change safely.
  Kind: refactor.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0331] **One shared HTTPS client for the Publisher, Insights and usage reports.**
  lane-06 MEDIUM, insights.py `_NoCrossOriginAuth` / `_Urllib` /
  `_no_answer`: publisher.py holds the same client, usage `_Opener`
  a thinner one, and updater.py a fourth `_Urllib`. Not fixed now:
  PRESS-0019 INV-1 and PRESS-0001-style import limits let insights
  import no Pressless module but safe_write, PRESS-0262 and PRESS-0023
  name `_Urllib`, and the network-confinement tests walk each module's
  imports. A shared module needs those specs amended and gated first.
  0b3ea13 made each copy name its twin meanwhile.
  Shipped 2026-10-23 in 0720fd1. src/pressless/https.py holds the
  redirect handler, the client and the no-answer mapping once;
  publisher._Urllib and insights._Urllib subclass it, and usage._Opener
  builds it on first use. The Updater keeps its own: it refuses any hop
  off https and streams a body (PRESS-0023 § 4.5). PRESS-0009 and
  PRESS-0019 INV-1, PRESS-0262 § 4.5 and INV-9, PRESS-0023 § 4.5 and
  INV-8, and PRESS-0122 amended (review waived by the user).
  **Layman:** The code that talks to GitHub and Google over the internet is written four times; a fix to one copy can miss the others.
  Kind: review-fix.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0332] **PRESS-0002's write table has no row for refusing a damaged secrets file.**
  PRESS-0317 (e8986eb) made credentials._write_file refuse a carried
  file whose `secrets` field is not an object, leaving it untouched.
  The spec's write table has no row for that refusal. Adding one
  changes what a conformer builds, so it takes rule 14's gate; not
  done in the review close-out for that reason.
  Shipped 2026-10-23 in b2f3f29. The write table has the row, § 10
  names the test, and the test now runs for a missing `secrets` too.
  **Layman:** The design notes for the secrets file do not yet say it now refuses to overwrite a damaged file.
  Kind: doc-fix.
  Source: review-readability-2026-10-23.

- ✅ [PRESS-0333] **Setup takes over a site that GitHub Actions builds, in the same repository.**
  Split out of PRESS-0218 by the user 2026-10-23, so that spec stays
  small. Such a site's pages are not files in the repository, so taking
  it in means downloading the live site and replacing its build.
  Decided by the user 2026-10-23: the same repository. Pressless asks
  first, switches GitHub Pages to its own publishing, and removes the
  build workflow file, which stays in the repository's history. The
  custom domain stays. Needs no extra GitHub permission. The pages
  themselves come in as PRESS-0210 brings in a folder of web pages.
  Until this ships, setup keeps the PRESS-0229 refusal.
  User, 2026-10-23: the takeover warns before it changes anything.
  The user is always told what is about to change: GitHub Pages
  switching to Pressless's publishing, the build workflow file being
  removed (and that it stays in the repository's history), and the
  custom domain staying. Nothing changes until they confirm, and they
  are told afterwards what was changed.
  User, 2026-11-01: the build workflow file is removed by one hand step, not by Pressless.
  GitHub's permission lists (rest/authentication, both tables) name a
  Workflows permission for changing a workflow file, which neither the
  app nor the key holds, so "Pressless removes it" and "no extra
  permission" could not both stand. Pressless links to GitHub's own
  delete page and checks the file has gone. No new permission.
  2026-11-01: built in 666dd97, local only. Spec: docs/specs/PRESS-0333-take-over-actions-site.md.
  Suite on Linux 1574 passed, and 18 hand mutations were caught.
  Left: § 11's amendments to other documents; a CHANGELOG entry; a browser
  look at the warning and the /publish/takeover page; the full gate on the
  Windows box; then flip to shipped and push.
  Kept as the review's fix decided: a CNAME with no domain behind it is
  removed at the first publish, and the person is told before and after.
  2026-11-01: shipped. § 11's amendments done, screens looked at in
  Firefox against the test double. Reading the diff found three crawl
  defects, fixed in 7476090. Not run against real GitHub: PRESS-0333 § 7
  is on PRESS-0133.
  **Layman:** Someone whose GitHub site is made by its own build script can switch it to Pressless and keep the same web address.
  Kind: feature.
  Source: user-decision-2026-10-23 PRESS-0218.
  Lanes: setup, Publisher, Import.

## 0.12.0 — more figures, and likes

No new sign. It widens S11 — provinces or states within each country, and
sources past Google where they publish figures at all — and adds likes and
dislikes on entries, as decided in docs/discovery.md.

- ✅ [PRESS-0079] **Design rule 8 lets Insights talk to Google alone, and four more sources are wanted.**
  docs/design.md § What may depend on what, rule 8: "Insights may read
  Settings, may talk to Google, and keeps one cache file in Pressless's
  own folder -- and nothing else." Taken literally that forbids every
  source the writer has now asked for, so the rule is widened before any
  of them is built rather than breached four times.

  What the amendment has to settle, not just permit: whether one cache
  file still serves N sources or each keeps its own, and whether the rule
  names services one by one or states a shape ("read-only, outward, and
  nothing about writing or publishing may depend on it"). The second
  reads better and stops the rule needing an edit per service.

  Rule 10 already carries the pattern for the secrets -- the Face fetches
  each one from Credentials and hands it over as an argument -- so it
  needs widening only in the same breath, not redesigning.

  Editing design.md re-arms global rule 14's cold-eyes gate, which is the
  real cost of this item and the reason it is filed rather than done in
  passing.

  Blocked-by: nothing.
  2026-11-01: docs/design.md rule 8 now states a shape, read-only from a
  service the user set up, with one cache file per service. One each, so
  a service's failure or format cannot touch another's. Rule 10 needed
  no change. The gate this item feared no longer applies (global rule
  14, 2026-10-31). The parts table's Insights row and Credentials' two
  secrets change as each source is built.
  **Layman:** The design says the stats part may only talk to Google. Adding YouTube, Spotify, Apple and Amazon means changing that rule first.
  Kind: doc.
  Source: user-request-2026-09-02.
  Lanes: Insights, design.

- ✅ [PRESS-0080] **Whether the three music services publish listening figures at all, and by what route.**
  The three music items behind this one all assume figures can be
  fetched. That assumption is doubtful and checking it is cheap, so it is
  checked once here rather than discovered three times during
  implementation.

  The position to disprove, held as of filing and NOT taken as settled --
  re-read each service's own current documentation, because this is
  recalled rather than verified and these surfaces change:

  - Spotify's Web API returns catalogue data, an artist's follower count
    and a 0-100 popularity score. Stream counts and listener numbers are
    Spotify for Artists', which has no public API.
  - Apple's Music API is catalogue too. Apple Music for Artists has no
    public API.
  - Amazon Music for Artists has no public API.

  If that holds, the honest answer for those three is not an app that
  fetches figures. The fallback worth pricing is the export each service
  offers a signed-in artist: a file he downloads and Pressless reads,
  which needs no API and no secret, and shows figures dated to the last
  download rather than live.

  Deliverable: for each of the three, one of -- a usable API, a
  downloadable export, or nothing -- with the documentation page that
  says so. YouTube is not in scope here; its two APIs are public and its
  item is startable.

  Blocked-by: nothing.
  2026-11-01, read from each service's own pages. None gives an app
  stream or listener figures; all three let a signed-in artist download
  a CSV. Spotify: support.spotify.com/us/artists/article/exporting-data
  ("Song stream counts" as .csv); its Web API has no such endpoint, and
  the February 2026 migration guide removes followers and popularity
  from Development Mode apps. Apple:
  artists.apple.com/support/1105-understand-your-analytics (CSV); no
  Apple page read says the Music API lacks analytics, so that half is
  unconfirmed. Amazon: artists.amazonmusic.com/faqs ("export in CSV
  format"); no API mentioned, so "none" is inferred from silence, and it
  says the data is not a finalized streaming report.
  **Layman:** Before building anything, find out whether Spotify, Apple and Amazon actually let an app fetch his listening figures -- they may not.
  Kind: investigate.
  Source: user-request-2026-09-02.
  Lanes: Insights.

- ✅ [PRESS-0081] **Insights asks YouTube how the channel and its videos are being watched.**
  Two levels, because the writer asked for both: the channel as a whole,
  and the individual videos and music on it.

  The startable one of the four. Google publishes two APIs and they
  answer different questions. The Data API v3 gives public counts --
  views, likes, comments per video, subscribers per channel -- and needs
  only an API key. The Analytics API gives the owner-only figures --
  watch time, how far through people get, where they came from -- and
  needs OAuth as the channel's owner. Decide which the dashboard is
  asking for before building; the public counts alone may be the whole
  of what was wanted, and they are far cheaper to reach.

  It sits behind the same wall PRESS-0019 put Google Analytics behind:
  read-only, outward, and nothing about writing or publishing may depend
  on it. If YouTube is unreachable, or he never sets it up, the rest of
  the app is unaffected. The secret comes from the Face as an argument,
  per design rule 10.

  No spec expected -- one subsystem, and the shape is PRESS-0019's,
  already built and tested. Confirm against spec-format.md § 1 rather
  than assuming.

  Blocked-by: PRESS-0079.
  Decided by the user 2026-11-01: public counts first, by an API key.
  The owner's watch time can follow if it is missed. A new key and channel
  setting reach Credentials, Settings, Insights and the Face, so this
  needs a spec.
  Built 2026-11-01 from docs/specs/PRESS-0081-youtube-public-counts.md. INV-1 to INV-12:
  tests/test_youtube.py, with 35 hand mutations all caught. Gate on the working tree: Linux 1803
  passed, 4 skipped; Windows box 1694 passed, 113 skipped. No independent code review and no
  contract review ran: the shape follows PRESS-0019 and PRESS-0211 and is cheap to redo. The
  screen has not been looked at in a browser, and nothing has run against real YouTube beyond
  a fake key's answer. Spec section 7's hand checks are owed under PRESS-0133. Tell the Hub at
  the release, since its privacy policy says what Pressless holds.
  **Layman:** The dashboard also shows how his YouTube channel is doing, and how each video and music track on it is doing.
  Kind: feature.
  Source: user-request-2026-09-02.
  Lanes: Insights.

- ✅ [PRESS-0209] **Insights shows provinces or states within each country.**
  User, 2026-10-02: the more detail the better, but cities are not
  wanted. docs/discovery.md S11 now names provinces or states. Google
  Analytics reports a region dimension; check what it returns for
  South Africa before designing the display.
  2026-11-01: fifth report, dimensions countryId and region, limit 10;
  PRESS-0019 amended, no new spec. 7 hand mutations caught. The
  roadmap's check for South Africa could not be made: the one property
  the connector can read answers only (not set). So Google's names there
  are unverified, and Google's limit of five reports in a batch is
  recalled: both on PRESS-0133's list.
  **Layman:** Visitor numbers show which province or state readers came from, not only the country.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198.
  Lanes: Insights, Face.

- ✅ [PRESS-0211] **Likes and dislikes on entries, counted in a free database.**
  Decided by the user 2026-10-02, after the whole-site work: both
  buttons, public counts in each site's own free Firebase database,
  anonymous sign-in so one vote per person per entry, billing kept
  switched off, a line on the privacy page, optional per site, and
  step-by-step help to set the database up. docs/discovery.md
  "Decided, not yet scheduled" holds the anti-spam design.
  Spec review 2026-11-01: one round, by the user's budget of 2026-09-29.
  Eleven findings verified and fixed, one dismissed, nothing deferred. The
  last seven fixes are read by no lane; the build is their reader. Record:
  docs/reviews/PRESS-0211-likes-and-dislikes-loop-log.md.
  Built 2026-11-01 from docs/specs/PRESS-0211-likes-and-dislikes.md. INV-1 to INV-5 and
  INV-9 to INV-12: tests/test_votes.py, with 35 mutations all caught. INV-6:
  scripts/by-hand-votes-rules.py passed on the emulators; 7 of 8 clause removals
  failed it, and the eighth changes no answer. INV-7 and INV-8: browser rows passed
  on Chrome and Firefox, with 9 mutations of the page script all caught. Edge runs in
  the box's browser gate. Spec section 7's hand checks on real Firebase are owed under
  PRESS-0133, and App Check support comes out if Firestore's REST interface does not
  honour its header. No independent code review ran on this build.
  Edge, on the Windows box at 5043c28: scripts/windows-gate.sh wintest --browsers edge
  passed 145 of 145, these rows included.
  **Layman:** Visitors can like or dislike an entry, and one person cannot vote many times.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198.
  Lanes: Builder, Face.

## 0.13.0 — anyone finds their way around

No new sign. It makes S8 and S12 hold for someone who is not technical,

or who sees poorly: plain words in setup, a short top bar and home screen,

bigger text on request, and a press that shows it is working. From the

user's question of 2026-11-03 and a study of leading site editors.

- ✅ [PRESS-0338] **A text-size setting for Pressless's own screens.**
  User asked 2026-11-03 how usable Pressless is for a general user; a
  study of six leading site editors followed. The Face already has
  high-contrast themes and focus outlines (themes.py, face.py); no
  setting sizes its own text. Check every screen at 200% zoom too.
  After 0.11.0, by the user's choice.
  Done 2026-11-06. A Text size select beside Theme: Normal, Large,
  Larger, Largest (100 to 200%), kept in theme.json beside the theme. It
  zooms the Face's body, since an editor page loads the site's
  stylesheet, which owns the root text size. Width rules became
  container queries, and window units are divided by the zoom.
  scripts/by-hand-browser-checks.py checks every top-bar screen and both
  editors at each size, passing in Chrome and Firefox.
  **Layman:** People who see poorly can make Pressless's own words and buttons bigger, without zooming the browser.
  Kind: accessibility.
  Source: user-request-2026-11-03.
  Lanes: face.

- ✅ [PRESS-0339] **Press to site says Publishing the instant it is clicked.**
  Seen 2026-11-03 on a real repository: the status line stayed on
  "Not on your site yet" for several seconds. The click awaits
  settle() for a save in flight before it writes "Publishing"
  (editor.py's press handler; page_editor.py has its twin).
  After 0.11.0, by the user's choice.
  2026-11-03: the takeover's "Publish and switch to Pressless" button
  (/publish/takeover) is a plain form post with the same silence: the
  page sat unchanged for about a minute while it published. Cover it too.
  Done 2026-11-06. Both editors show Publishing and disable Press to
  site before waiting out a save in flight, and a save's answer no
  longer puts the standing words back while a press runs. Rename and
  Remove on a page had the same silence and show it at once too. The
  takeover form shows it on submit and turns its button off. PRESS-0013
  § 4.4 amended.
  **Layman:** Pressing a page to the site shows at once that it is working, instead of sitting silent for a few seconds.
  Kind: ux.
  Source: user-request-2026-11-03.
  Lanes: editor, page editor.

- ✅ [PRESS-0340] **Setup's GitHub words go behind a What's happening link.**
  From the 2026-11-03 usability study: setup's steps 4 to 6 lead with
  repository, GitHub Pages and .nojekyll. Leading editors hide hosting.
  Pressless cannot, so the main text says what happens and the GitHub
  terms sit under an optional link. After 0.11.0, by the user's choice.
  Done 2026-11-06. The sign-in route's install, repository and pages
  steps lead with plain words; repository, Pressless App, GitHub Pages
  and .nojekyll sit in a What's happening box over the page
  (wizard.happening, sharing the help box's markup). GitHub's own button
  labels stay on the page, in bold. The older key route's steps, used
  only where no sign-in is set up, are unchanged.
  **Layman:** Setup speaks plainly about making a home for the site, and keeps the GitHub terms for anyone who wants them.
  Kind: ux.
  Source: user-request-2026-11-03.
  Lanes: setup.

- ✅ [PRESS-0341] **Header, Footer and Navigation are shown as parts of every page.**
  From the 2026-11-03 usability study: Your pages lists them beside
  About and Home, as if they were pages to visit. Leading editors
  group them as shared parts and say a change reaches every page.
  After 0.11.0, by the user's choice.
  Done 2026-11-06. The list at / shows Header, Footer and Navigation in
  their own card, Parts of every page, saying a change to one shows on
  every page; Your pages keeps the pages and the New page box. Each
  part's editor shows the same line under its name. PRESS-0014 § 4.4
  amended.
  **Layman:** The header, footer and menu are shown apart from the pages, as things that change every page at once.
  Kind: ux.
  Source: user-request-2026-11-03.
  Lanes: face, page editor.

- ✅ [PRESS-0342] **The domain wizard shows only the records that fit the name typed.**
  Seen 2026-11-03 in the PRESS-0222 hand check: steps 2 and 3 show
  both the A records for a whole domain and the CNAME for a part of
  one, and leave the choice to the person. A name with more labels
  than its registrable domain is the CNAME case; the public suffix
  list decides that, so a design question first.
  After 0.11.0, by the user's choice.
  Done 2026-11-06. Design question settled: the public suffix list's
  ICANN section ships as a generated module,
  src/pressless/_public_suffixes.py (version 2026-11-04, MPL-2.0, made
  by scripts/public-suffixes.py), so packaging carries no data file.
  domain.bought follows the list's rules, wildcards, exceptions and
  default. A whole name shows the address records, a part one CNAME
  under its full part, and www both. A bare ending such as co.za is
  refused. Refresh the list as a dependency.
  **Layman:** The own-domain wizard shows only the records that match the address typed, so nobody has to work out which set applies.
  Kind: ux.
  Source: user-request-2026-11-03.
  Lanes: face, publisher.

- ✅ [PRESS-0343] **The top bar shrinks to about five items, with the rest under More.**
  From the 2026-11-03 usability study: the bar holds nine links and a
  theme menu, and wraps onto two lines. Leading editors keep a short
  main menu. After 0.11.0, by the user's choice.
  Done 2026-11-06. The bar keeps Your writing, Sites, View your site
  (once set up), Settings, Look and Files; Report a problem, Usage
  reports, About, Theme and Text size sit under More, a details menu
  opening over the page and shutting on a click elsewhere or Escape. One
  line at 1280 px wide in Chrome and Firefox (by-hand browser row).
  **Layman:** The bar along the top of every screen fits on one line, with the less-used screens tucked under one menu.
  Kind: ux.
  Source: user-request-2026-11-03.
  Lanes: face.

- ✅ [PRESS-0344] **The home screen becomes a short dashboard with a finish-setting-up list.**
  From the 2026-11-03 usability study: Your writing is one long list
  of forms, switches and sections. Leading editors open on a short
  dashboard with a setup checklist, so the wizard itself stays short.
  After 0.11.0, by the user's choice.
  User decision 2026-11-06 (my recommendation): the dashboard sits on
  top of Your writing: a finish-setting-up checklist and a few big
  buttons. The lists stay on the same screen below, folded shut until
  opened.
  Done 2026-11-06. checklist.py adds Finish setting up above the list
  through face.add_to_list: describe the site, choose its icon, make
  Home your own, set up the menu, put the site on the web, each read
  from the Store (Home and menu compared with the starter's), gone once
  all are done. The four lists fold shut under their counts; Your pages
  opens when a refused name's hint is shown; Carry on with leads the
  screen.
  **Layman:** The first screen shows what to do next, with a checklist that ticks off as the site gets its logo, first page and menu.
  Kind: ux.
  Source: user-request-2026-11-03.
  Lanes: face.

- ✅ [PRESS-0345] **Publish lists what will change before it goes live.**
  From the 2026-11-03 usability study: leading editors list the
  changes before publishing. After 0.11.0, by the user's choice.
  User decision 2026-11-06 (my recommendation): Press to site opens a
  box over the page listing what will change, with Publish now and Not
  yet.
  Done 2026-11-06. Spec: docs/specs/PRESS-0345-publish-lists-changes.md
  (owed on the three-subsystems trigger only, so no review).
  publisher.plan, builder.build(photographs=False), publishing.preview
  and POST /publish/plan; the box lives in pressing.SCRIPT and both
  editors ask before pressing. By-hand browser checks 152/152 in Chrome
  and Firefox. Deferred, not queued: the box for Rename, Remove, Undo
  and the takeover; naming each photograph and file.
  **Layman:** Before a press goes live, Pressless says which pages and parts will change.
  Kind: ux.
  Source: user-request-2026-11-03.
  Lanes: publisher, face.

- ✅ [PRESS-0346] **Entries are edited as they look, like pages.**
  From the 2026-11-03 usability study: entries are typed with marks
  and a cheat sheet beside a preview, while pages already have a
  visual editor (PRESS-0260). Large. After 0.11.0, by the user's
  choice.
  User decision 2026-11-06 (my recommendation): spec first, then build,
  after PRESS-0344, 0345 and 0347. Entries keep their file format.
  Shipped 2026-11-06 to docs/specs/PRESS-0346-entries-visual-editor.md
  (not gated: no contract or hard-to-reverse trigger, rule 14). Gate
  green: 1865 passed on Linux, 1754 on the Windows box;
  scripts/by-hand-browser-checks.py 163 passed in Chrome and in
  Playwright's Firefox, PRESS-0346 rows included. Still owed by hand
  before the release: Edge on the Windows box
  (scripts/windows-gate.sh wintest --browsers edge firefox).
  **Layman:** Journal entries are written in an editor that shows them as they will look, with no markup to learn.
  Kind: ux.
  Source: user-request-2026-11-03.
  Lanes: editor.

- 🚫 [PRESS-0247] **A changed look can show the old one for ten minutes.**
  The stylesheet is always published as look/style.css, and GitHub
  Pages serves it with max-age=600, as it does the pages. Seen on the
  0.8.0 run: after replacing a Harbour site with Sunrise, a browser
  that had visited showed the new pages with the old colours. A name
  or query that changes with the stylesheet's content would end it for
  the stylesheet; the pages themselves keep GitHub's ten minutes.
  Decided (user, 2026-10-12): left for now. It clears itself in ten
  minutes, and a whole fix must rewrite the stylesheet link inside his
  fixed pages on the way out, which PRESS-0126 section 4.6 rules out
  ("A fixed page is unchanged ... byte for byte"), so it costs that
  spec an amendment and a gate. A link tag on built pages alone would
  leave the homepage stale, where it was seen.
  Dropped (user, 2026-11-20): it clears itself in ten minutes, and a
  whole fix costs PRESS-0126 § 4.6 an amendment.
  **Layman:** After you change your site's look, you and recent visitors may see the old look for up to ten minutes.
  Kind: ux.
  Source: in-session-2026-10-10 PRESS-0133 0.8.0 hand check.

- ✅ [PRESS-0347] **A second site uses the GitHub sign-in the first one has.**
  Seen 2026-11-03: each site started from the Sites screen ran the whole
  device-code sign-in again, for the same GitHub account. One code
  expired while the person switched to the browser. A sign-in is held
  per site today (Settings.credentials), so this is a design question.
  User decision 2026-11-06 (my recommendation): the sign-in step offers
  Continue as <GitHub name>, one click, beside a way to sign in as
  someone else.
  2026-11-06: the sign-in step offers Continue as <owner>, ticked, for
  each sign-in another site keeps in the keyring; the new site's
  settings name that entry, since GitHub retires a copied refresh
  token at its next renewal. Sign in as someone else shows the usual
  code. A sign-in kept in a site's own file is not offered.
  PRESS-0231 § 4.3, INV-15 and INV-16.
  **Layman:** Adding another site doesn't make you sign in to GitHub all over again.
  Kind: ux.
  Source: in-session-2026-11-03 PRESS-0133 hand check.
  Lanes: setup, sites.

## 0.14.0 — more ways to bring a site in

No new sign. It widens S13: more kinds of existing site come in, from

more places, and an imported site can take a Pressless look.

- ✅ [PRESS-0275] **Photographs in JPEG XL are taken in, through a plugin downloaded separately.**
  Split from PRESS-0274 by the user's 2026-10-15 choice. Waits on
  Pillow reading JPEG XL natively: the one Pillow plugin is GPL-3.0,
  and the BSD readers need numpy. Most browsers do not show JPEG XL,
  so the original is kept and the web copy is published as WebP or
  AVIF. Re-check Pillow's release notes at each dependency sweep.
  Decided by the user 2026-10-22: JPEG XL support is a plugin the user
  downloads separately from Pressless, so it no longer waits on Pillow.
  Kept apart, the GPL-3.0 reader or a numpy-backed BSD one never ships
  inside Pressless or grows its download. The design has no plugin
  mechanism yet, so this item designs the first one: how the packaged
  app finds and loads it, matching the bundled Python on each system,
  and checking that the download is the genuine one before it runs.
  Needs a spec before building.
  2026-11-10: review-contract gate run, one round (the user's budget for
  a new spec). 13 verified, 13 fixed (dd03869); spec accepted (ec4f4f1).
  Loop log: docs/reviews/PRESS-0275-jpeg-xl-extra-loop-log.md. Decoder
  runtime behaviour was out of the review's reach; INV-9's hand run on
  Linux and the Windows box covers it.
  Built 2026-11-10 (0d3740f, docs ab2bcb3); suite green on Linux. Owed
  before shipping: the allow rules for djxl and cjxl, the INV-9 fixtures
  made with cjxl, INV-9 run on Linux and the Windows box,
  scripts/publish-jpeg-xl.py publishing the pre-release, and the
  packaged-build hand check of spec § 7.
  2026-11-10: fixtures made; INV-9 passes on Linux (4 passed). The
  jpeg-xl-0.12.0 pre-release is published, its assets read back matching
  the pins, and releases/latest is still v0.13.0. Still owed, both
  needing the Windows box: INV-9 there with djxl.exe, and § 7's
  packaged-build click on each system.
  2026-11-10: INV-9 passes on the Windows box: 4 passed in
  tests/test_jpegxl_real.py, with the box's djxl.exe hash equal to the
  windows pin. Still owed: spec § 7's packaged-build click on each
  system, then the scratch-site publish.
  2026-11-10: spec § 7's hand check passed on both systems. A frozen
  build of HEAD (release-requirements, PyInstaller 6.22.3) on Linux and
  on the Windows box: Add JPEG XL support downloaded the decoder with
  the pin's size and hash and showed "ready"; the three tests/jxl
  fixtures previewed; publish to milnet02/pressless-test-3 put
  entries jpeg-xl-check and jpeg-xl-check-windows live, each serving
  still 64x48 red|blue, oriented 48x64 upright, animation's first frame.
  Windows' WebP copies are byte-identical to Linux's.
  **Layman:** You will be able to add JPEG XL photographs by downloading a small extra for Pressless.
  Kind: feature.
  Source: user-decision-2026-10-15 PRESS-0274.
  Lanes: Builder, Face.

- ✅ [PRESS-0276] **An imported site can take a Pressless look, or extra CSS on top of its own stylesheets.**
  Split from PRESS-0196 by the user's 2026-10-15 choice. An imported site
  has no style code: its pages link assets/site.css and assets/blog.css,
  which live only in the published repository, and each imported fixed
  page carries those links in its own HTML. Either route rewrites every
  imported page's links, so it is its own item.
  Spec 2026-11-08: docs/specs/PRESS-0276-imported-site-look.md, no
  review gate (nothing outside Pressless binds to it, no new kind of
  file, the screen reverses a switch). Found while writing it: the
  WordPress and folder imports already give a site a look the panel
  edits, so the sites left are the maintainer's import and take-ins of
  sites published before PRESS-0196. Chosen: the Builder rewrites a
  fixed page's stylesheet links as it builds, never the Store's pages;
  the CSS on top publishes as look/extra.css; going back bins
  style.css and keeps choices.json. Amends PRESS-0196 § 4.5 and INV-9,
  PRESS-0126 § 4.6, PRESS-0008 INV-8.
  Shipped 2026-11-08 in 7bbd2b8: the route choice, look/extra.css, the
  build-time link rewrite and the preview's sheet swap. INV-1 to INV-8
  tested, each seen red and killed by a hand mutation. Headless Chrome
  drove both routes and both ways back on a scratch site. Not yet seen
  on the writer's own site.
  **Layman:** A site that brought its own stylesheets can use the Look panel too, either by adding its own styling on top or by switching to a Pressless design, and switching back.
  Kind: feature.
  Source: user-decision-2026-10-15 PRESS-0196.
  Lanes: Builder, Face, Store.

- ✅ [PRESS-0290] **Setup lists the sites in a GitHub account, and adds one from there.**
  The user's idea of 2026-10-05, recorded on PRESS-0223 and left out of it
  (docs/specs/PRESS-0223-several-sites.md section 9): list the account's
  public repositories with Pages switched on, and start a site from one
  rather than typing its repository in setup.
  Shipped in eb37169. The list sits on setup's repository step, not on the
  Sites screen: setup is where the name was typed, it serves a first
  install too, and the Sites screen's new-site button opens it. The
  hand-key flow (a copy with no registered app) still types the name.
  Its browser and real-GitHub checks ride on PRESS-0350.
  **Layman:** Instead of typing in each website, Pressless can show the websites already in your GitHub account and let you add one.
  Kind: feature.
  Source: PRESS-0223-spec-section-9-2026-10-16.

- ✅ [PRESS-0335] **Import takes a folder from the browser's folder chooser, not only a ZIP.**
  PRESS-0210 § 3 decision 6 hands a folder over as a ZIP, because
  Face.add_upload takes one file per request. A folder chooser needs a
  new upload shape, and lays the same import/folder/ out.
  Shipped in 924f551 without a new upload shape: the browser packs the
  chosen folder as a stored ZIP and posts it to /import/folder/zip, so
  PRESS-0210 section 4.1's checks are unchanged. Tests:
  tests/test_face.py::test_a_folder_box_sends_a_zip_the_importer_unpacks,
  ::test_a_folder_too_large_for_a_plain_zip_is_not_sent, and the
  PRESS-0335 row in scripts/by-hand-browser-checks.py.
  **Layman:** Someone bringing in a folder of web pages picks the folder itself, without first making a ZIP of it.
  Kind: enhancement.
  Source: spec-PRESS-0210-2026-10-31.
  Lanes: Import, Face.

- ✅ [PRESS-0336] **Setup takes over a site a workflow pushes to a branch.**
  PRESS-0333 § 3 decision 8 leaves it refused: build_type is legacy there,
  so its test for an Actions build does not match, and setup answers
  setup.hint.elsewhere.
  Shipped in 9eec7e5 as an amendment to PRESS-0333 (section 3 decision 8,
  INV-16). A build file is a workflow naming the served branch as a word
  of its own, or peaceiris/actions-gh-pages or
  JamesIves/github-pages-deploy-action where the branch is gh-pages. The
  site is downloaded from its address, as an Actions-built one is. Tests:
  tests/test_takeover.py::test_a_site_a_workflow_pushes_to_a_branch_is_taken_over
  and ::test_build_files_for_a_branch_name_that_branch. The GitHub hand
  check is PRESS-0350.
  **Layman:** Someone whose build script publishes their site to a separate branch can switch it to Pressless too.
  Kind: feature.
  Source: spec-PRESS-0333-2026-11-01.
  Lanes: setup, Publisher.

- ✅ [PRESS-0349] **Send the website session fresh screenshots of the 0.13.0 screens.**
  Promised in reply 1597 to the ants-projects-hub-website session: its
  gallery still shows the editor before 0.13.0. Shots wanted: the entry
  editor as it looks (PRESS-0346), the publish preview (PRESS-0345) and
  the finish-setting-up list (PRESS-0344). Method: the memory note on hub
  screenshots. Send with session_message to ants-projects-hub-website.
  Sent 2026-11-08 as message 1611: entry editor, publish preview and
  finish-setting-up shots, from a throwaway made-up site. Making them
  found the publish box listing the content/ source copy as pages
  (About and Home twice, parts by path); fixed in 3c4c15b.
  **Layman:** The Pressless page on the projects website gets pictures of the new editor.
  Kind: marketing.
  Source: hub-message-1596-2026-11-06.

- ✅ [PRESS-0350] **Check by hand, on real GitHub, the takeover of a site a workflow pushes to gh-pages.**
  PRESS-0333 section 7's hand check, for PRESS-0336's route. On a scratch
  repository of the test account, a workflow builds a small static site
  and pushes it to gh-pages, with a custom domain. Check: setup through
  Finish leaves the site unchanged; the delete link works signed in; the
  takeover keeps the domain and HTTPS; Pages moves to the default branch's
  root and builds; a publish after it keeps the domain. PRESS-0290 too: the repository
  step lists the scratch site (GitHub's real answer carries has_pages),
  and in Chrome and Firefox the name box hides while a listed site is
  ticked. Owed before 0.14.0
  ships. Method: the memory note on hand checks.
  2026-11-10, all PASSED on real GitHub. Scratch repository: a Hugo
  0.139.0 site pushed to gh-pages by peaceiris/actions-gh-pages, with a
  custom domain; Pressless from HEAD via the in-memory-keyring runner.
  - Setup through Finish: Pages settings, last commit and every live
    file byte-identical to before.
  - The delete link removed the workflow file, signed in (user's Chrome).
  - Takeover: Pages moved to main /, built; domain, CNAME and HTTPS
    (enforced, certificate approved) kept; gh-pages left as it was.
  - Around the switch: a 3-second probe saw no failed answer.
  - Old and new pages compared in Chrome: 0 differing pixels for home
    and both notes; the old note addresses forward.
  - A later publish kept the domain and went live over HTTPS.
  - PRESS-0290: the repository step listed the scratch site; the name
    box hides while a listed site is ticked, in Chrome and in
    Playwright's Firefox 146. A second site's list leaves out a
    repository the first holds, by design.
  Repository deleted after; custom domain removed first.
  **Layman:** Before the next release, a person tries switching a real branch-published site to Pressless, to see it keep working.
  Kind: test.
  Source: PRESS-0336-ship-2026-11-08.
  Lanes: setup, Publisher.

## 0.15.0 — an AI helper can drive Pressless

No new sign. It opens a second way to reach every sign: an AI assistant

works Pressless on the writer's behalf, and the writer approves each

publish and anything that deletes.

- ✅ [PRESS-0337] **An AI assistant can drive Pressless on the writer's behalf.**
  Open, for the design step: the shape. A command line, an MCP server
  (the protocol AI assistants use to call tools), or both over one
  set of actions. The user was unsure which on 2026-11-03.
  Constraints any shape keeps: no key reachable by the assistant
  (PRESS-0266, PRESS-0217's invariant), and the writer approves a
  publish or anything that deletes.
  Shape decided by the user, 2026-11-10: an MCP server. Build its
  actions as one set a command line could reuse later; no command line
  now.
  User decisions 2026-11-11 (each was my recommendation unless
  marked):
  - The writer approves a publish, an undo or a delete in Pressless's
    own window, never in the AI app.
  - Pressless must be open; with it closed the assistant is told to
    open it first.
  - First version covers entries, pages, photographs and files, and the
    look plus Insights (the last two beyond my recommendation).
  - Desktop AI apps only (a local helper the app starts); browser-only
    chats are out, since they would need a server of Pressless's own.
  Spec owed: security boundary plus a tool contract AI apps bind to;
  review-contract gates it before building.
  Spec accepted 2026-11-11: docs/specs/PRESS-0337-ai-assistant.md.
  One review-contract loop (two lanes): 12 verified, all fixed; the
  last, what the box shows for undo, page and bin asks, was settled by
  me in § 4.6 after the loop, so no lane read it. Open before building:
  confirm 2025-06-18 as a legacy MCP version (spec § 13).
  Built 2026-11-11 (commits 403932d, cce9175, 3a32428): door, bridge,
  tool list, box, Windows helper step, documents. Gate green: 1968
  passed here, 1849 on the Windows box. INV-1 to INV-13 each seen red
  by mutating its guard. 2025-06-18 confirmed as a legacy MCP version.
  Still owed before this ships:
  - README section and a Hub page on what the AI helper is and how to
    connect it (spec § 11); CHANGELOG at release.
  - § 7 by hand on Linux and the Windows box: Claude Desktop, Claude
    Code, ChatGPT desktop (list tools, save an entry, ask to publish,
    yes in the browser, site changes); a Windows update with an AI app
    connected. The ChatGPT steps in words.py are unchecked.
  README section written and pushed 2026-11-11 (54a4cf5).
  Hub session told what the helper is; it waits for the release
  before publishing a page. Still owed: § 7 by hand (the user),
  the Hub page after release, CHANGELOG at release.
  § 7 run 2026-11-11, packaged builds of 900e88f:
  - Linux, Claude Code (real AppImage): connect, list tools, save an
    entry, ask to publish, Yes in the browser, live site changed. PASS.
  - Windows box, MCP Python SDK client standing in for an app: the same
    steps PASS, and an update with a bridge running completed (update.log
    waiting, swapped, started; bridge ended; a new bridge worked).
  Found and fixed in c6f2325: Windows screen named the program folder,
  not Pressless.exe; door file left on SIGHUP/SIGTERM; Claude Code line
  now --scope user with its own Copy; replace refusal said "below";
  waiting status now tells the app to ask again later.
  ChatGPT dropped from the named apps (user has no account; its steps
  cannot be checked). Still owed: Claude Desktop on the Windows box,
  which needs the user's sign-in.
  § 7 with Claude Desktop, 2026-11-13, Windows box, packaged build of
  36fa8cf, Claude Desktop 5.11492.2, the user signed in and typing:
  it started the bridge from its config file, listed the tools, saved
  an entry, asked to publish it, the user pressed Yes, do it in
  Pressless, and the entry's live page answered 200 with its text. PASS.
  Found: the screen's Claude Desktop steps name Settings, Developer,
  Edit Config; this version has Settings, Desktop app, Extensions,
  Edit config. Claude Desktop started two bridges at once; both ran.
  CHANGELOG entry written 2026-11-13. Every § 7 row has passed. What the
  check found is PRESS-0356 and PRESS-0357. The Hub page waits for the
  release.
  **Layman:** You could ask an AI helper to write, edit or publish on your site, instead of clicking through Pressless yourself.
  Kind: feature.
  Source: user-request-2026-11-03.

- ✅ [PRESS-0351] **On the Windows box, setup's take-in test once saw the repository created twice.**
  tests/test_takein.py::test_a_take_in_writes_nothing_to_github failed in
  the Windows half of local-ci.sh on 2026-11-11 (pytest-randomly seed
  693768463): github.writes() held POST /user/repos twice, where the test
  expects it once. The same suite passed on the box an hour earlier with
  another seed. Linux passed the whole suite, and test_takein.py with
  test_setup.py under that seed.

  The test's Browser opens a fresh connection per request and never
  retries (tests/_face_session.py), so the second call comes from setup's
  repository check (setup.py, check_new_repository) running twice, or
  from the GitHub double.

  Located 2026-11-12: Wizard._read took any OSError reading the progress
  file as no progress and started over at the first step. A Windows
  scanner holding the file just written refuses a read for a moment, as
  it refuses the replace (PRESS-0135). The walk then passed every step a
  second time, which matches the failed run: the steps seen ended
  "repository, pages, site" and only the write count was wrong. The read
  now goes through safe_write.patiently. The cause is inferred, not caught
  on the box: test_a_moment_locked_progress_file_is_read_again reproduces
  it on any platform.
  **Layman:** One automatic check failed once on Windows: during setup, Pressless asked GitHub to make the new site twice instead of once.
  Kind: fix.
  Source: gate-run-2026-11-11.
  Lanes: setup, tests.

- ✅ [PRESS-0355] **A new site with no published entry is refused at Home with no next step.**
  Seen 2026-11-13 on the Windows box, packaged build of 36fa8cf: site
  seeded with the starter, journal turned on, no entry published.
  Pressing Home refused with "Publishing now would leave your site with
  no entries" and "Send the details below to whoever helps you", while
  the home screen said to open Home and press it. Publishing a first
  entry cleared it. The refusal's box showed again on the next visit to
  the home screen until OK was pressed. Not yet reproduced on Linux or
  from a setup run by hand; the seeded route may be the cause.
  Cause, 2026-11-13: not the seeding. Setup's starter writes pages and
  no entries with the journal off; Turn the journal on only flips the
  switch; publishing.publish's guard then raises NothingToPublish on
  any page press. Reproduced with the suite's fake GitHub.
  Fixed in words alone: the refusal's next step now says to publish an
  entry first or turn the journal off. The guard is unchanged; four
  specs fix it. What is left is PRESS-0358.
  **Layman:** On a brand-new site, pressing Home can refuse with a message that tells you nothing you can do about it.
  Kind: fix.
  Source: by-hand-check-2026-11-13 PRESS-0337.

- ✅ [PRESS-0356] **The home screen's lists stay as they were after an AI helper's publish.**
  Seen 2026-11-13 on the Windows box in Edge: Yes, do it on the box
  published the entry (the live page answered 200), and the home screen
  still read Drafts (1), On your site (1). A reload read Drafts (0),
  On your site (2).
  Cause, read 2026-11-13: assistant.py's _BOX_SCRIPT posts the answer
  and does nothing more, so the page shows neither the press running
  nor its outcome, and its lists are not redrawn. Spec PRESS-0337 § 4.6
  says nothing of what the page shows after Yes.
  A fix to weigh: after a Yes the door accepts, call
  presslessPress.ask() where the page has a press row, and reload the
  home screen once GET /press says no press runs. Other screens may
  hold typing, so they are not reloaded.
  No browser row covers the box: scripts/by-hand-browser-checks.py has
  none for the AI helper. The fix owes one.
  Fixed 2026-11-13. The answer comes back only when the press has
  ended, so the box's script now starts the press row's asker on Yes
  and reloads the home screen when the door says it ran the ask.
  Spec PRESS-0337 § 4.6 says so. Seen failing, then passing, in
  scripts/by-hand-browser-checks.py's PRESS-0356 row on Linux Chrome.
  Not yet run on the Windows box: the release's --browsers run covers it.
  No changelog entry: the fault never reached a release.
  Release note (1.0.0): no CHANGELOG entry, as the fault never reached a
  release.
  **Layman:** After you say yes to an AI helper's publish, the home screen still lists the entry as a draft until you reload it.
  Kind: fix.
  Source: by-hand-check-2026-11-13 PRESS-0337.

- ✅ [PRESS-0357] **Pressless connects Claude Desktop itself, instead of asking for a hand edit.**
  Seen 2026-11-13 on the Windows box: Claude Desktop's settings file is
  not empty on a fresh install. It already holds a preferences block,
  so the text the AI helper screen offers cannot be pasted in whole;
  it has to be merged into the file's JSON by hand. A general user
  cannot be expected to do that.
  Idea: a Connect Claude Desktop button that adds Pressless's entry to
  that file, keeping everything else in it, and says to restart the
  app. Open: the user decides whether 0.15.0 waits for it; whether
  Pressless should write another program's file at all; where the file
  is on each system.
  Decided by the user 2026-11-13, on the recommendation put to them:
  0.15.0 waits for this button, and Pressless may write its own entry
  into Claude Desktop's settings file when the button is pressed.
  Built 2026-11-13: the AI helper screen's Connect Claude Desktop
  button, spec PRESS-0337 § 4.2 and INV-14. It sets
  mcpServers.pressless, keeps every other key, and copies the file as
  it was beside it first. Seen in Linux Chrome against a stand-in
  file. Owed before it ships: the button pressed on the Windows box,
  and Claude Desktop there listing Pressless after a restart.
  By-hand check PASSED 2026-11-13 on the Windows box, run by a helper
  agent on a build of 5d95942 frozen there, against the real Claude
  Desktop. The button kept both keys the file held, added
  mcpServers.pressless naming the running Pressless.exe, and left a
  byte-identical copy of the file as it was. A second press changed
  neither file. After a full quit and restart, Claude Desktop started
  Pressless.exe --assistant itself. Its logs folder was empty, so the
  evidence is the process list. Closing Claude Desktop's window (asked
  by program, not clicked) left it running, so the screen's sentence
  now says to quit it fully. The box's file was put back and compared.
  **Layman:** One button would connect Claude Desktop to Pressless, instead of you editing a settings file by hand.
  Kind: ux.
  Source: by-hand-check-2026-11-13 PRESS-0337.

- ✅ [PRESS-0360] **The README's status and import sections say what Pressless does today.**
  README § Where it stands listed the dashboard, a WordPress import and
  running the whole site as still to come, and § Moving an existing
  blog in said no import could be run. All shipped by 0.14.0. Rewritten
  2026-11-13 from the changelog's entries and the roadmap's open items.
  Release note (1.0.0): no CHANGELOG entry, as it changes the README
  only.
  **Layman:** The README no longer lists as still to come things Pressless already does, such as bringing a WordPress site in.
  Kind: doc-fix.
  Source: handover-2026-11-13.

## 1.0.0 — every sign holds, and the format is frozen

No new sign. What makes this 1.0 is the promise attached to it: every file
Pressless writes for a site at 1.0 stays readable by every later version.
Before 1.0 the on-disk format may still change; after it, S3 becomes a
compatibility guarantee. The exit condition and the breaking surfaces are
owned by docs/standards/versioning-overrides.md.

- ✅ [PRESS-0138] **Freeze the breaking surfaces, and put a check on each one.**
  `docs/standards/versioning-overrides.md` names the breaking surfaces --
  the writer's own files, Setup state, and the live site -- and its own
  `What checks this` table answers "Nothing" for most of them. So the
  1.0.0 heading claims a frozen format that nothing holds in place.

  What this item owes: a check per surface that fails when the shape
  changes, and the declaration that the surfaces are stable from 1.0.0.
  `tests/test_settings.py::test_field_names_are_the_documented_set` is the
  one that already exists and the pattern for the rest.

  Filed because a version heading carrying no item reads as a nearly
  finished release while the thing it names has not been started.

  Blocked-by: nothing, though PRESS-0088 alters INV-4 and must land first
  if it lands at all.
  PRESS-0014 (2026-09-25) adds two folders to the writer's own files:
  pages-waiting/ and furniture-waiting/, each holding a copy under the
  live file's name. They are a surface this item's check must cover.
  2026-10-01: 1.0.0 now follows 0.10.0 (whole-site management, user
  decision). The freeze must cover every surface that milestone adds:
  new pages, the site's look, and uploaded files.
  Widened 2026-10-02 (PRESS-0198): the frozen surfaces now include
  whatever 0.8.0 to 0.11.0 add to the on-disk format, such as how a
  page, the menu and the site's look are held. List them from the
  design once it is rewritten.
  Shipped 2026-11-11. versioning-overrides.md lists every surface,
  declares them frozen from 1.0.0, and its § Which test holds each
  surface names a pinning test per surface. tests/test_frozen.py adds
  the ones that had none. Nothing checks the list is complete.
  **Layman:** Before version 1.0, the shapes of his files, his setup and his site are promised not to change without warning — and a test proves each promise, so nothing can break it quietly.
  Kind: implement.
  Source: in-session-2026-09-21, filed because 1.0.0 carried no item while the heading claimed a frozen format.
  Lanes: Store, Settings, Builder.

- ✅ [PRESS-0219] **A searchable manual inside the app that shows, with pictures and short videos, how to do every task.**
  Discovery's Help row: whatever Pressless cannot do for them comes
  with step-by-step instructions. Written once every feature before
  1.0.0 has shipped, so it describes what exists.

  Widened 2026-10-03 at the user's request: the manual opens from
  inside the app, shows rather than tells, and can be searched.
  - Inside the app: a Help link on every page opens the manual in the
    same browser tab Pressless already uses, with no internet needed.
  - Showing: each task carries screenshots, and a short video where a
    picture cannot show the steps. A headless browser makes both, from
    a seeded throwaway copy, so no real desktop, site or person
    appears in them (spec § 4.6).
  - Searchable: a search box finds every task whose words match, as he
    types. It searches the manual's own text, so it works offline.

  Decided by the user 2026-11-11:
  - The pictures and videos ship inside the app, not online, so the
    manual matches the version they have and works offline. Each video
    is short and silent, with captions, to keep the download small.
  - Written for low vision too: large text, captions on every video,
    and alt text on every picture.
  - English now, kept translatable: the words sit apart from the
    pictures, so PRESS-0241 can add a translation without a rewrite.
  - It stays at 1.0.0, and is the last item there: the tray icon and
    the languages moved to 1.2.0, so its pictures are made once.
  Needs a spec: it touches docs, Face and packaging.
  Step 1 done 2026-11-11: manual.py, the text format, /manual
  with its search box, the Help link after Files, the .vtt type,
  and en.txt with one task. Its picture and video are stand-ins
  (a plain colour and a test pattern) until step 3 records real
  ones. The bar measured one line at 1280 px in Chrome and
  Firefox with Help added, so PRESS-0343's test now allows seven
  links. Search checked once in Chrome; INV-8's browser case is
  still owed.
  Step 3 written 2026-11-12: en.txt holds every task, with real
  pictures and four captioned videos from a seeded throwaway site.
  Every button name in it was checked against words.ENGLISH. Still
  owed: the by-hand check in spec § 7 (Linux build offline, then the
  Windows box), README's pointer to Help, and the CHANGELOG entry.
  The recording kit is in the scratch folder manual-0219, not in the
  repository.
  § 7 by hand, 2026-11-12, Linux: a PyInstaller freeze of 38ed4a7 with
  the release's pinned packages, run with the network cut off. Help
  opened the manual from three screens, every picture loaded, search
  matched, all four videos played with captions showing, the largest
  text size held, and no request left the app. It was the frozen
  folder, not the AppImage wrap. README now points at Help.
  INV-8's browser case passed on the Windows box in Chrome, Edge and
  Firefox. Still owed: the same by-hand run of a built Windows
  artefact, which only a release build makes, and the CHANGELOG entry.
  § 7 by hand, 2026-11-13, Windows box: a PyInstaller freeze of 36fa8cf
  made on the box from the release's pinned packages, in Edge. Help
  opened the manual from three screens, every picture decoded, search
  matched as typed, all four videos played with captions showing, the
  largest text size held, and no page request left 127.0.0.1. Not
  re-read there for a real name; the files are the ones read on Linux.
  CHANGELOG entry written 2026-11-13. Nothing owed. PRESS-0353's
  redesign re-makes the pictures.
  **Layman:** A manual opens from inside Pressless, with pictures, short videos and a search box, showing a newcomer how to do everything it offers.
  Kind: feature.
  Source: user-decision-2026-10-02 PRESS-0198; user-request-2026-10-03.
  Lanes: docs, face, packaging.

- ✅ [PRESS-0088] **A publish reads the whole site into memory and then copies each uploaded file about three more times.**
  _local_files reads EVERY file of the site into one dict before
  anything is compared, and the upload path adds roughly three further
  copies of each file: b64encode, json.dumps, then .encode.

  ADR-0002 puts the first publish at around 862 files. On a text-only
  site that is nothing; on a photograph-carrying one it is a large
  resident set on the modest Windows box PRESS-0022 targets.

  Not fixed with the rest of PRESS-0069 because it is a design change
  rather than a defect: the comparison wants a hash per file rather than
  its bytes, and the upload wants streaming. Both alter the shape of the
  publish loop, and INV-4 pins how files are compared.
  Decided by the user (2026-09-08): DEFER until packaging can measure
  it. PRESS-0022 puts a built artefact on the Windows test box; measure
  the real resident set there, with real photographs, and decide from
  the number. The reasoning recorded because it is this project's own
  habit: measurement has been right every time here and reasoning has
  been wrong more than once, and this change alters INV-4, a settled
  contract, which should not be spent on a guess. Effectively blocked-by
  PRESS-0022 and PRESS-0016 -- not by anything either of them must
  build, but by the measurement only they make possible.
  No version (2026-09-21): one item spanning two. The measurement becomes
  possible once photographs and packaging are on the Windows box, and the
  fix that follows alters INV-4, a settled contract. Which version carries
  the fix depends on a number nobody has taken, so it takes neither until
  then. It must land before 1.0.0 freezes the format.
  Placed in 1.0.0 on 2026-10-02 with PRESS-0168, which asks the same
  question: PRESS-0168's 2026-09-27 measurement found peak memory equal
  to the site's size, not several copies. Re-measure once 0.10.0's
  music and downloads make sites larger, and decide from that number
  before the format freezes.
  Done 2026-11-06. Measured first, on a 500 MiB synthetic site whose
  largest file is 50 MiB: peak 717 MiB, so near Pages' 1 GB cap a
  publish would hold well over a gigabyte. Now each file is hashed when
  the folder is read and read again only to be sent, and a file whose
  second read differs refuses the publish (PRESS-0009 §4.2, INV-13).
  Peak on the same site: 267 MiB, set by the largest file rather than
  the site. The per-file encoding copies remain; they are bounded by the
  50 MiB file cap.
  **Layman:** Publishing a site with many photographs could use a lot of memory on a modest computer.
  Kind: perf.
  Source: review-code 2026-08-31 lane publisher, split from PRESS-0069 item 3 on 2026-09-02.

- ✅ [PRESS-0141] **The safe-write steps are written out in each module that saves a file.**
  PRESS-0039 said the helper question was filed separately and that it
  did not close it. Nothing carried it. Write a temporary file, flush,
  fsync, then replace: credentials.py, insights.py, settings.py and
  store.py each spell those steps out.

  Decided by the user 2026-09-25: file it, do not do it now. Each copy
  works and is tested, and a shared helper rewrites INV-1 in PRESS-0001
  and PRESS-0002, which costs a review gate on each. Do it when a fifth
  copy would otherwise appear.
  Placed in 1.0.0 on 2026-10-02. The 2026-09-25 condition stands: do
  it when a fifth copy would appear, which the work before 1.0.0 may
  bring; otherwise it is done before the format freezes.
  Found (2026-10-03): the fifth-copy condition passed unnoticed.
  updater.py (PRESS-0023) and themes.py (PRESS-0190) each spell the
  same steps out, so the copies now sit in credentials, insights,
  settings, store, themes and updater. Doing it still rewrites INV-1 in
  PRESS-0001 and PRESS-0002, which ban any sibling import. Asked the
  user whether to do it now or keep it for 1.0.0.
  Decided by the user 2026-10-03: keep it for 1.0.0. The fifth-copy
  trigger is dropped; it is done before the format freezes.
  Reversed by the user 2026-10-03, the same day: "If code is being
  duplicated, we should refactor that code." Done now rather than at 1.0.0.
  src/pressless/safe_write.py holds write_whole and patiently; settings,
  credentials, insights, store, themes and updater call it, each keeping its
  own error type. PRESS-0001 §4.4 owns the surface; PRESS-0001, PRESS-0002
  and PRESS-0019 widened INV-1, each gated one round (four findings fixed on
  PRESS-0001, none on the other two). Proven red against a stub; five
  mutations of safe_write each killed, plus the settings no-copy check and
  the rewritten insights failure-arm test. Gate green on Linux; the Windows
  box was unreachable, so GitHub's Windows job is the first Windows run.
  Not merged, being different operations: photographs' binary staging, the
  installer's swap, the publisher's restore and paths' probe.
  **Layman:** The code that saves a file safely is copied in four places; it works, and sharing it waits until a fifth copy would appear.
  Kind: refactor.
  Source: review residue 2026-09-25, from PRESS-0039's own note.
  Lanes: Settings, Credentials, Insights, Store.

- ✅ [PRESS-0168] **A publish holds every site file's bytes in memory at once.**
  publisher._local_files keeps path -> bytes for the whole folder, and
  base64 plus json.dumps add copies of each blob as it is sent, so peak
  memory scales with the site (Pages allows up to 1 GB). Keeping only
  path -> hash and re-reading at upload needs a check that the file did
  not change between hashing and sending, which is a PRESS-0009 4.2/4.3
  design question. Queued; measure the real site folder first.
  Decided 2026-09-27: measure the real site folder's peak memory first;
  amend PRESS-0009 only if the number shows it matters.
  Measured 2026-09-27 under tracemalloc on the live site folder (1266
  files): _local_files holds 36.7 MB, peaks at 39.9 MB, and encoding the
  largest file for sending adds nothing measurable. `uploaded` holds
  references and each blob is encoded one at a time, so peak memory is
  the site's size, not several copies of it. Not worth a PRESS-0009
  change; revisit if a site nears Pages' 1 GB cap.
  Placed in 1.0.0 on 2026-10-02 beside PRESS-0088. Files other than
  photographs (0.10.0) make sites larger, so the measurement is taken
  again then.
  Done 2026-11-06 by PRESS-0088: a publish keeps a hash per file, not
  its bytes.
  **Layman:** Publishing a very large site could use a lot of the computer's memory.
  Kind: perf.
  Source: review-code 2026-09-26 PRESS-0135 lane Publisher, Low (PRESS-0162 L2.5).
  Lanes: publisher.

- ✅ [PRESS-0242] **Every screen's words come from one place, ready to be translated.**
  The prep half of PRESS-0241, which the user wants before 1.0.0
  while the translations themselves come after it (2026-10-07). The app
  still speaks English only when this ships. Every screen's words,
  including the page scripts', go through one lookup with English as its
  only table, and a test fails on a new English string written straight
  into a screen. Needs a spec: it touches every screen.
  Progress (2026-10-08): spec accepted after one review round
  (37ba6f8, 8 findings fixed), docs/specs/PRESS-0242-screen-words.md.
  Build starts: words.py first, then one screen per commit.
  Progress (2026-10-08): step 1 built, 1947010 (src/pressless/words.py,
  tests/test_words.py, 6 tests; suite 997 passed). Build order, one
  commit each, gate green after every one:
  2. face.py: failure sentences (face.SENTENCES plus the additions in
     editor, page_editor, publishing, undo, updating) hold KEYS named
     failure.<module>.<Class>.what / .next / .link; _AGAIN becomes
     failure.again; sentence_for looks them up (secret= filled by
     format_map, replacing the .replace) and returns words. Site enum
     values become keys site.unchanged/unknown/updated, read through a
     new Site.words property; tests reading .value as words
     (test_face UNCHANGED_WORDS, test_undo) switch to .words. Also
     render_failure, NOTICE_NEXT, _UNFORESEEN_*, _UNNAMED_NOUN, LABEL,
     and face._page's frame words plus the words block and JS say() in
     <head>. page_editor.py reads said.what/said.next directly: check it.
     Do the move with an ast script (string args of _say/Sentence ->
     keys), never by hand.
  3. Notices: StoreNotice/SettingsNotice/editor.LeftOut take key+slots,
     str() is English; face.capture shows say().
  4. pressing, editor, page_editor, undo: press and standing words under
     script.*, written once; scripts read the words block.
  5. setup, wizard, github_setup, google_setup (secret nouns KEY,
     SIGN_IN become say() at call time).
  6. dashboard (country family), insights display.
  7. updating, restarting, report, cheatsheet (mark family), templates,
     themes, shortcuts.
  8. starter sample pages (keep {{...}} placeholders and data-nav).
  9. __main__ console lines (not the self-check line).
  10. INV-2, INV-3, INV-4 tests in tests/test_words.py.
  11. Docs per spec section 11.
  Progress (2026-10-08): step 2 built, b37e309. Failure sentences,
  Site words, Show details, notice next step, running page and frame
  links come from the table; the words block and say() sit in every
  page's head. 233 renders byte-identical before and after; gate green
  (1012 Linux, 942 Windows box). Step 11 owes PRESS-0011/PRESS-0012
  their LABEL and NOTICE_NEXT mentions (both constants are gone).
  Next: step 3, notices.
  Progress (2026-10-08): step 3 built, 09de446. Notices take a key and
  slots; str() is English; capture shows say(). publishing's kept-copy
  and starter notices and page_editor's kept-copy notices moved too.
  test_settings' import rule allows pressless.words and checks it
  through. Step 4 also takes publishing.py's replace page and
  replace_link, which no step named.
  Progress (2026-10-08): step 4 built in four commits: 84194c4 (press
  words, script.press.*), a3f594a (editor.py), 2c78b10 (page_editor.py),
  d3f08a2 (undo summary, publishing's replace page). Each gate green
  (1012 Linux, 942 Windows box); renders identical before and after
  except line breaks inside two labels, now spaces; node compared every
  old script expression with say(). Headless-Chrome run of the real
  editor, fixed-page editor and undo: all checks pass, no script errors.
  Method that worked: a replacement table (exact old source -> new, each
  matching once) applied by a script, then a before/after render diff.
  For PRESS-0241: the list's dates use strftime %b (English months).
  Next: step 5, setup, wizard, github_setup, google_setup.
  Progress (2026-10-08): step 5 built in four commits: 0a434f9
  (wizard frame), 667c181 (github_setup), c560b56 (google_setup and
  dashboard's noun), 96c514f (setup and Settings). KEY and both SIGN_IN
  constants are gone: a credential failure's noun is a key,
  failure.secret.*, looked up when shown. A wizard step's title is a
  key. Each gate green (1012 Linux, 942 Windows box). Check: a pytest
  plugin recorded every page body and every string the four modules
  return, before and after; identical, and the branches no test renders
  were compared old against new directly. Step 11 also owes PRESS-0013
  and PRESS-0015 their setup.KEY mentions and PRESS-0122 its SIGN_IN
  ones. Next: step 6, dashboard (country family) and insights display.
  Progress (2026-10-08): step 6 built, 135a789. The dashboard and
  its card take their words from dashboard.*; country names from the
  country.* family. Recorded pages identical (1202 strings, 137
  tests); 243 helper cases old against new identical; gate green
  (1012 Linux, 942 Windows box). Month and day names still come from
  strftime %b/%a, as in the editor: PRESS-0241's. Next: step 7,
  updating, restarting, report, cheatsheet, templates, themes,
  shortcuts.
  Progress (2026-10-08): step 7 built in seven commits: cb5a0ed
  (updating, its console line included), 00dec08 (restarting; LINK is
  now link()), 4162d48 (report page; the GitHub issue form stays
  English, decision 4), 9bf4dce (cheat sheet, mark.* family), 0441ffe
  (theme picker; a Theme's name and group hold keys), f7f1057
  (templates; STARTERS is now starters(), names stay as file names),
  539305d (shortcut tooltip; file names stay). Each gate green (1012
  Linux, 942 Windows box); recorded pages identical; entries no test
  renders compared old against new directly. Two tests followed a
  move: test_cheatsheet's new-mark test adds the mark's entries
  (still red against a frozen copy), test_templates reads starters().
  Next: step 8, starter sample pages.
  Shipped (2026-10-08): steps 8 to 11 built. c7c5719 (starter site;
  its Privacy page's paragraphs now one line each, shown the same),
  d872dc3 (console lines; the self-check report stays English),
  995721d (three face.py phrases the new INV-3 scan found: the
  true-colours box and the 403 and 404 replies), 69df2cf (INV-2, INV-3,
  INV-4 tested: 28 renders under a marked table, every screen module's
  literals scanned, every key and entry matched; each test proved red
  by a hand mutation per Breaks-when route), 4aba470 (documents, spec
  § 11). Gate green throughout, finally 1016 passed Linux, 946 Windows
  box. What this left for PRESS-0241 is in that item's body. No
  CHANGELOG entry: nothing a user sees changed (spec § 11).
  **Layman:** Behind the scenes, Pressless gathers all its on-screen words in one place, so adding another language later is a matter of translating them.
  Kind: refactor.
  Source: user-request-2026-10-07.
  Lanes: Face, Editor, Setup.

- ✅ [PRESS-0243] **Drop the Google review notice once Google approves Pressless.**
  The verification request went in on 2026-10-10 (PRESS-0200). When
  Google's approval email arrives, set google_signin.APPROVED to True;
  test_the_page_says_while_google_has_not_approved_pressless then needs
  its expectation turned round. Blocked on Google's reply, not on code.
  2026-10-15: Google's approval arrived. Its email approves the OAuth
  verification for project 407838712240, the number google_signin's
  CLIENT_ID starts with, for the analytics.readonly scope. Nothing is
  owed in Google's console. No longer blocked: do it with PRESS-0272 and
  ship both as 0.9.1, a PATCH, since 0.10.0's section is still open.
  Resolved (2026-10-15): google_signin.APPROVED is True. The page
  test was already parametrised over both values, so no expectation
  needed turning round. Ships in 0.9.1.
  **Layman:** When Google says yes, the app stops warning that Google is still checking it.
  Kind: chore.
  Source: PRESS-0200 resolution 2026-10-10.
  Lanes: Insights.

- ✅ [PRESS-0352] **Choosing another layout on the Look screen keeps the saved colours, so the preview hardly changes.**
  Seen 2026-11-12 in a seeded site saved with the Harbour layout:
  choosing Meadow ("calm greens") left the preview navy, because the
  saved colours stay. Only a site whose choices were never saved starts
  again from a layout's own (look_screen.py, the data-restart branch).
  The menu "in a panel beside the page" did not show either, in the
  narrow preview. Decide: is keeping the colours intended? If so, say so
  beside the layouts, or offer "use this layout's own colours".
  A change here may stale the manual's look.png (PRESS-0219).
  Decided by the user 2026-11-13, on the recommendation put to them:
  saved colours stay by default, and a button beside the layouts
  switches the preview to the chosen layout's own colours.
  Shipped 2026-11-15 (bdffa40): the screen says a layout keeps the
  colours, and "Use this layout's own colours" fills the boxes with the
  chosen layout's; Save keeps them. Meadow's side-panel menu shows only
  at 56rem and wider, so the narrower preview shows the top menu by
  design, not a defect.
  **Layman:** On the Look screen, picking a different layout barely changes the preview once a look has been saved, though each layout promises its own colours.
  Kind: ux.
  Source: found-recording-PRESS-0219-2026-11-12.
  Lanes: face.

- ✅ [PRESS-0353] **Redesign Pressless's screens around a full website editor, so they are easier to use.**
  The user, 2026-11-13: the project began on a misunderstanding. Claude
  took the ask to be a blog editor; it was always a fully featured
  website editor, to replace WordPress for the writer and for anyone
  else who needs one. The screens still carry the blog shape: the home
  screen is Your writing, and pages, the look and files hang off it.
  Before 1.0.0, because the manual's pictures (PRESS-0219) and the
  frozen surfaces follow the screens.
  Open, for the design step: what the first screen is, how the parts of
  a site are grouped, and which screens change. Needs a design the user
  agrees before any screen is rebuilt. The manual's pictures and videos
  are re-made after it, with the manual media kit.
  Decided by the user 2026-11-13, each on the recommendation put to them:
  - The first screen is Your site: a tile for each part (Pages, Journal,
    Look, Menu header and footer, Files, Visitors), the publish state and
    Publish at the top, and Finish setting up below.
  - The top bar is by part of the site: the site's name (opens the sites),
    Your site, Pages, Journal, Look, Files, Visitors, Settings, Help, More.
  - The journal has its own screen: its switch, drafts, published entries
    and New entry. Off, it says what a journal is and offers to turn it on.
  - Settings opens on a short list of sections, each its own short screen.
  Next: the spec, through write-spec.
  Spec: docs/specs/PRESS-0353-screens-redesign.md, accepted 2026-11-13.
  Three stages, each releasable: the bar with Your site, Pages and Journal;
  Settings in sections; the manual's words and pictures. The drawing's
  count of unpublished changes is left out (spec decision 5): it needs
  GitHub on every visit.
  Shipped 2026-11-15 in three commits: the bar, Your site, Pages,
  Journal and places (87e6a77); Settings in sections (850b548); the
  manual's pictures and videos (bd7e9d0). The count of unpublished
  changes the spec left out is PRESS-0364.
  **Layman:** Pressless's screens are laid out afresh as a website editor, so a newcomer finds each thing without hunting.
  Kind: ux.
  Source: user-request-2026-11-13.

- ✅ [PRESS-0358] **A site that never had an entry is still refused a publish with the journal on.**
  Left from PRESS-0355. docs/design.md says the no-entries refusal
  guards a Store emptied by accident; on a site that never published an
  entry nothing was emptied. Three things to settle:
  - whether the guard should pass such a site, and what tells it one
    (specs PRESS-0013, PRESS-0214, PRESS-0126 and PRESS-0015 all state
    the guard, so a change amends each);
  - the box listing what a press would change offers pages and the
    press then refuses: publishing's preview has no such check;
  - the refusal's box showed again on the next visit to the home
    screen. face.py's forget request has no keepalive, so leaving the
    page fast may drop it. Read only; not established.
  Shipped 2026-11-13. Decided by the user 2026-11-13, on the
  recommendation put to them: let such a site through. The guard passes a
  starter's first publish, and a site whose last build wrote no entry page;
  a site folder never built into is still refused. Amended: docs/design.md,
  docs/specs/PRESS-0013-publish.md, PRESS-0345-publish-lists-changes.md and
  PRESS-0235-press-status.md. PRESS-0214, PRESS-0126 and PRESS-0015 state
  the old guard only as background, and were left.
  The preview runs the same guard. The box that showed again was Escape:
  only OK forgot the outcome. Leaving at once after OK did not bring it
  back in Chrome, so no keepalive was added.
  **Layman:** A new site with the journal on cannot publish a page until it has published an entry, though nothing would be lost.
  Kind: fix.
  Source: by-hand-check-2026-11-13 PRESS-0355.

- ✅ [PRESS-0359] **Many more layouts and styles to choose from on the Look screen.**
  User, 2026-11-13: "We will probably have to add a lot of themes and
  styles that users can choose from."
  Open: how many, which kinds of site they serve, and how a long list
  is browsed. PRESS-0352's button for a layout's own colours and
  PRESS-0353's redesign both touch the same screen.
  Placed in 1.0.0 beside those two by the session; the user may move it.
  Decided by the user, 2026-11-15, as recommended: split it in two. Layouts are
  the shape of a page, such as a band across the top or a menu panel
  beside it. Colour styles are sets of colours any layout can wear.
  Add five layouts, one for each common kind of site: portfolio, small
  business, musician or band, club or community, plain document. Add
  eight colour styles. Show both as a grid of small drawings, as the
  three layouts are shown now, with the kind of site under each
  drawing. Then 8 layouts and 11 colour sets give many looks without a
  long list. It needs a spec before building, since it changes the
  Look screen, the starter and the saved look.
  Spec reviewed 2026-11-16 (review-contract, one round, the user's
  budget for a new spec): four findings verified and fixed in 7e24ae0,
  two dismissed, none deferred. Status: accepted. Ready to build.
  Loop log: docs/reviews/PRESS-0359-layouts-and-colour-styles-loop-log.md.
  Spec: docs/specs/PRESS-0359-layouts-and-colour-styles.md. It
  amends docs/specs/PRESS-0196-site-look.md § 4.1's layout row and § 9.
  Shipped 2026-11-16 in a92f4ea and cc20acf. Every invariant's test
  was seen failing first, or seen failing with its rule broken by hand
  (INV-5, INV-6, INV-7). INV-4: the 0.10.1 hashes still pass. Gate green
  on Linux and the Windows box. Hand check in Chrome on Linux: each new
  layout in its own style and two others, wide and narrow, light and
  dark, on a page of every block; nothing wrong found. INV-9 and the
  style script's re-marking are now rows in by-hand-browser-checks.py:
  they passed in Chrome on Linux, and in Chrome and Edge on the Windows
  box. look.png and changing-the-look.webm retaken; setup-welcome.png
  came out pixel-identical, so it is unchanged. The same box run found
  two PRESS-0285 rows failing in Edge, before this item too: PRESS-0365.
  **Layman:** The Look screen offers many more ready-made themes and styles, so a site need not look like every other Pressless site.
  Kind: feature.
  Source: user-request-2026-11-13.

- ✅ [PRESS-0361] **The kit that makes the manual's pictures and videos lives in the repository.**
  The kit that made PRESS-0219's pictures and videos sits in a scratch
  folder on one machine, outside git. A screen change stales a picture
  (PRESS-0352 and PRESS-0357 each may), and remaking it needs the kit.
  Move it under scripts/, with a line in docs/working-here.md on running
  it. Recommended by the session 2026-11-13; placed in 1.0.0 with the
  screen redesign, which will stale most pictures.
  Shipped 2026-11-13: scripts/manual-media/, with its how-to in
  docs/working-here.md. Run from there, every picture matched the shipped
  one but who-is-reading.png, whose figures follow the date.
  Release note (1.0.0): no CHANGELOG entry, as it moves a maintainer's
  kit only.
  **Layman:** The tools that make the manual's pictures and videos are kept with the project, so the manual can be redone whenever a screen changes.
  Kind: chore.
  Source: handover-2026-11-13.

- ✅ [PRESS-0362] **A push that changes the manual's text or the release pins runs the whole local gate.**
  Seen 2026-11-13: pushing 219d5f2, which changed
  src/pressless/manual_files/en.txt, was classed documentation-only and
  ran the leak sweep alone. The machine-local ants.gate.docsGlob held
  `*.txt`, and the hook's pattern crosses folders. tests/test_manual.py
  reads that file, and packaging/release-requirements.txt is matched the
  same way. GitHub's CI still ran the whole gate.
  Fix: drop `*.txt` from the key and from CLAUDE.md's line for it.
  Done 2026-11-13: the key on this machine and CLAUDE.md's line both
  drop `*.txt`. Checked with the hook's own comparison: the manual's
  en.txt and the release pins no longer match, CLAUDE.md and
  docs/design.md still do. Another clone keeps its old key until it is set again.
  Release note (1.0.0): no CHANGELOG entry, as it changes the local gate
  only.
  **Layman:** Changing the manual's words now runs every check before it is published, as changing any other part of the program does.
  Kind: fix.
  Source: found-push-2026-11-13 PRESS-0357.

- ✅ [PRESS-0363] **The update offer shows what changed in every version between the one running and the one offered.**
  User, 2026-11-13: someone on 0.5.0 updating to the latest should see
  the full changelog between the two versions.
  Today the offer shows no changelog at all: updating.py's _offer_html
  prints "Pressless {version} is ready to install" and three buttons.
  Open, for the design: where the text comes from before the download
  (the signed list, or GitHub's release pages, which nothing signs), and
  how a long list is shown. Amends spec PRESS-0023.
  Built 2026-11-13. Contract: docs/specs/PRESS-0023-self-update.md
  § 4.12, INV-22 to INV-25. Each release now carries a signed
  changes file, CHANGELOG.md from its own heading down; the offer shows
  every release after the running one, folded under the buttons. A bad
  or missing file never stops an offer.
  Not yet seen on a real release: sign-release.py's upload of the two
  new files runs first at the next release, and the offer shows changes
  only when updating to a release that carries them. Check both then
  (PRESS-0133).
  **Layman:** Before you press Update now, Pressless lists what is new in every version you skipped, not only the latest.
  Kind: feature.
  Source: user-request-2026-11-13.

- ✅ [PRESS-0364] **Say on Your site how many changes are not on the site yet.**
  The drawing the user chose for PRESS-0353 showed this count. The
  spec left it out (decision 5): an exact count needs GitHub's listing,
  and the first screen must not wait on the network (ADR-0005).
  A count from this computer alone is possible: pages and parts with a
  waiting copy, published entries with changes not on the site, and
  drafts. Pressless already marks each of these "changes not on your
  site yet" on Pages and Journal. It would miss a change GitHub holds
  that this computer does not, which only another computer makes.
  Decided by the user, 2026-11-15: yes, counted on this computer with
  no network, worded "N changes not on your site yet" beside Publish.
  Shipped 2026-11-15 in f5d6647. The line stands apart from Publish, by
  the user's choice, since Publish sends none of these changes. The
  manual's claim that it did was corrected in the same commit.
  **Layman:** Your site's first screen says how many of your changes are still waiting to be published.
  Kind: ux.
  Source: PRESS-0353-decision-5-2026-11-15.

- ✅ [PRESS-0365] **In Edge on Windows, code typed in the page editor does not reach the page view.**
  Found 2026-11-16 while checking PRESS-0359 on the Windows box:
  `scripts/windows-gate.sh wintest --browsers edge` fails two rows of
  scripts/by-hand-browser-checks.py, twice in a row: "PRESS-0285 INV-2:
  code typed in the box shows in the frame at once" and "PRESS-0285
  INV-3: a section added in the code is picked and saved". The second
  follows from the first. Both fail the same way at 22926a3, before
  PRESS-0359, so that item did not cause it. Both pass in Chrome on the
  box and on Linux. The row fills the code box, then switches to the
  page view at once and waits 15 seconds for the new words. Not yet
  known: whether the edit is lost, saved late, or the row's timing is
  wrong for Edge. Start with locate-defect, on the box, in Edge.
  Shipped 2026-11-16 in 2b60803. Not Edge, and not the row's timing:
  the edit was saved, but the preview build stopped with "the preview
  folder could not be replaced: Access is denied". Windows refused a
  folder rename for a moment, so the frame was left blank. The swap's
  renames now go through safe_write.patiently, as the Store's move does.
  Publishing used the same swap. Edge on the box failed 3 of 7 runs
  before and 0 of 6 after.
  **Layman:** On Windows in Edge, a change typed in a page's code view may not show when you switch back to the page.
  Kind: fix.
  Source: hand-check-2026-11-16.

## 1.1.0 — a tray icon, and Pressless in your language

No new sign. Pressless speaks the writer's own language, and a tray
icon reaches it once the browser is closed.

- ✅ [PRESS-0366] **Your site counts changes that its Publish button does not send, and does not say where they go out.**
  Seen 2026-11-16 on the Windows box, on the 1.0.0 draft's zip in Edge.
  After an edit to a published entry, Your site read "1 change is not
  on your site yet: 1 journal entry". Publish then said "Nothing on your
  site would change", and the line stayed. The entry editor's Press to
  site sent it. With only a draft, Publish refused with "Publishing now
  would leave your site with no entries" (PRESS-0358's guard, right for
  that test site), and named no way forward.
  Both behave as designed: PRESS-0364 keeps the line apart from Publish
  because Publish sends none of these changes. The words do not say so.
  To weigh: the count line, or Publish's "nothing would change" answer,
  says entries and pages go out from their own Press to site.
  Also seen: Finish setting up ticked "Put your site on the web" before
  anything was published, on a repository that already held a site.
  User decision 2026-11-16: both say where the change goes. The count
  line adds that each change goes out from its own Press to site, and
  Publish's "nothing would change" answer says the same and links the
  waiting changes. Fixed with PRESS-0383 (subject 13).
  Shipped 2026-11-17 in 8adc88b (PRESS-0383): the count line ends "Each
  goes out from its own Press to site." Where changes wait, Publish's
  nothing-would-change answer names them as links. The also-seen
  checklist tick moved to PRESS-0393. A browser check of the plan box is
  owed before the release.
  2026-11-17: the owed browser check of the plan box passed in headless
  Chrome (scratch script, PRESS-0373's caption rows beside it). It showed
  the box saying "Each goes out" of one waiting change; the answer now
  takes the count line's one-or-many words (overview.publish.nothing.one
  and .many). test_screens' test_publish_says_where_waiting_changes_go
  red, then green.
  **Layman:** Your site says a change is waiting, but pressing Publish there says nothing would change; the change goes out from the entry's own button.
  Kind: ux.
  Source: by-hand-check-2026-11-16 1.0.0 draft round.

- ✅ [PRESS-0367] **Navigation, Header and Footer open an error on a site whose parts are not written yet.**
  verify-delivery 2026-11-16, PRESS-0341 and PRESS-0353 partial.
  On a fresh, empty install (scripts/manual-media/instance.py fresh), the
  Your site tile "Menu, header and footer" (overview.py `_parts`) and the
  Pages list's parts (editor.py `_pages`) always link the three parts.
  page_editor.py `_read` raises store.EntryNotFound when neither the
  waiting copy nor the live file exists, so the user sees words.py's
  "Pressless could not find that entry ... Go back to Journal" message.
  Fix: open an empty part to write, or do not draw a link to a part that
  cannot open. The Journal wording is wrong for a part either way.
  Shipped 2026-11-17 in dc4881d: Your site and Pages link only the parts
  the site holds; the tile says "Not set up yet." while it holds none.
  tests/test_screens.py test_every_part_linked_opens.
  **Layman:** On a brand-new install, clicking Navigation, Header or Footer says Pressless could not find that entry, instead of opening an empty part to fill in.
  Kind: fix.
  Source: verify-delivery-2026-11-16.
  Lanes: Editor.

- ✅ [PRESS-0368] **Before any site exists, the Look screen offers to keep stylesheets there are none of.**
  verify-delivery 2026-11-16, seen on a fresh, empty install.
  look_screen.py `_offers_routes` offers both routes whenever the site has
  no style code (PRESS-0276 § 4.3), which also holds before setup or
  before the starter site writes one. Investigate which states reach it,
  and offer the own-stylesheets route only where the pages link
  stylesheets of their own.
  Shipped 2026-11-17 in 1354d48: the route choice needs a part of every
  page or the site's own sheets; PRESS-0276 § 4.3 amended.
  tests/test_look_screen.py test_a_site_before_setup_offers_no_route.
  **Layman:** A new user's Look screen shows a choice meant for sites brought in from elsewhere, "Keep its own stylesheets", when there is nothing to keep.
  Kind: ux.
  Source: verify-delivery-2026-11-16.
  Lanes: Look.

- ✅ [PRESS-0369] **The README still lists the new looks and the redesigned screens as still to come.**
  verify-delivery 2026-11-16. README.md "Still to come" names "many more
  ready-made looks" and "screens redesigned"; both shipped in 1.0.0
  (PRESS-0359, PRESS-0353).
  Shipped 2026-11-16: the bullet is gone from README's Still to come.
  **Layman:** The front page of the project says two things are coming that already shipped in 1.0.0.
  Kind: doc-fix.
  Source: verify-delivery-2026-11-16.
  Lanes: Docs.

- 🚫 [PRESS-0370] **No test checks that a finished publish offers View your site.**
  verify-delivery 2026-11-16, PRESS-0232 partial. CHANGELOG 0.8.0
  promised "View your site" after a publish. Since PRESS-0353 it is a
  button on Your site and in each editor (face.py `view_site`), and
  no test was found that a publish's result carries it. Confirm what a
  user sees after a publish, then lock it with a test or record that
  the button beside Publish serves the promise.
  Dropped 2026-11-16: already tested. tests/test_editor.py
  test_view_your_site_sits_by_press_to_site_in_both_editors breaks "when ...
  a publish in the page leaves the button greyed out", and
  test_publishing.py's PRESS-0126 tests check a publish clears the starter
  marker that greys it (setup.py add_unseen). Since PRESS-0353 the button
  beside Publish and Press to site serves 0.8.0's promise.
  **Layman:** Nothing automatically checks that the link to your live site appears after you publish, as 0.8.0 promised.
  Kind: test.
  Source: verify-delivery-2026-11-16.
  Lanes: Publishing.

- ✅ [PRESS-0371] **Review fixes: the Face core (server, log, themes, choices, report).**
  Subject 01 of the 2026-11-16 full review, closed with close-findings.
  review-code: 3 medium, 7 low. review-readability: 1 high, 5 medium,
  9 low, plus leads. Among them: themes.py writes with no lock on the
  threaded server; log.py and face.py files at the umask's mode against
  SECURITY.md; face.py's comment claims a 60 KB client cap that nothing
  enforces; a file handle left open when fstat fails.
  Ledger: the scratchpad's close-findings-2026-11-17/lane-01-face-core.json,
  kept outside this public repository.
  Queued here from PRESS-0384 (review-code lane-14:52, upload half): an
  upload route copies a body to disk before checking its size, so the
  limit should move into Face.add_upload. The harm is a temporary file,
  bounded by free disk space and deleted afterwards.
  Shipped 2026-11-17, fb19bf5..1d0b533. 29 findings: 26 fixed, 2 queued
  (PRESS-0397, PRESS-0398), 1 dismissed (downgrade only). The log and
  uploads are owner-only on Linux; theme.json writes are locked; an
  upload over its route's limit is refused before it is written
  (PRESS-0384's upload half), and a full drive says so; a stalled
  connection lets go after a minute; served files stream. The 60 KB
  claim is gone from face.py. PRESS-0224 § 4.5 amended. Full suite
  2220 passed, 26 skipped.
  Ledger: close-findings-2026-11-17/lane-01-face-core.json.
  **Layman:** Tidy-ups and small bug fixes in the part of Pressless that serves its screens to your browser.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Face.

- ✅ [PRESS-0372] **Review fixes: the entry editor and files.**
  Subject 02 of the 2026-11-16 full review, closed with close-findings.
  review-code: 2 medium, 2 low. review-readability: 2 high, 4 medium,
  9 low, plus leads. Among them: an empty body doubles on each save
  (put_blocks); notices rendered empty when a route fails inside
  face.capture; the visual editor's key handling hand-copied from the
  page editor's and drifted (PRESS-0346 § 4.4 names one shared script).
  Ledger: close-findings-2026-11-17/lane-02-entry-editor.json.
  Shipped 2026-11-17, 1aef492..a15f929. 29 findings: 22 fixed, 7
  duplicates, 0 queued, 0 dismissed. An empty body no longer doubles on
  each save; editor pages fetch nothing from the web (Face policy gains
  style-src, font-src and img-src); JPEG XL view copies are made one at
  a time; every upload goes through one editor.UPLOAD_SCRIPT; failing
  routes show their notices (editor.captured); form failures answer a
  whole page (editor.failed_page); both editors save through one
  presslessSend. The key-handling HIGH was fixed by 7737c6e (PRESS-0373).
  Specs amended: PRESS-0346, 0012, 0011, 0353. Filed: PRESS-0414,
  PRESS-0415. Full suite 2404 passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-02-entry-editor.json.
  **Layman:** Fixes in the screen where you write journal entries, and in uploads.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Editor.

- ✅ [PRESS-0373] **Review fixes: the page editor and menu.**
  Subject 03 of the 2026-11-16 full review, closed with close-findings.
  review-code: 2 medium, 4 low. review-readability: 1 high, 4 medium,
  8 low, plus leads. Among them: failures during a publish reported as
  "site unchanged" (publishing=False at page_editor.py 943 and 1228);
  the empty-menu save; key handling drifted from the entry editor's.
  Ledger: close-findings-2026-11-17/lane-03-page-editor.json.
  From PRESS-0377 (2026-11-17): page_editor.py keeps its own copies of
  the press failure rendering and the key fetch (lane 03's
  page_editor.py:943-945 row). Replace them with
  publishing.press_failure and publishing.settings_and_key, now on main.
  Shipped 2026-11-17, 1fd1d72..7737c6e. 22 findings: 21 fixed, 0
  queued, 1 dismissed as a false positive (publishing=False on press
  failures is set by PRESS-0013/0015/0172; logged to
  .ants_review_falsepos.jsonl). A menu save with no links is refused; a
  kept logo or tel: link no longer blocks its menu; both editors type
  and publish through one shared script (editor.TYPING_SCRIPT and
  PUBLISH_SCRIPT, PRESS-0346 § 4.4), which subject 02 builds on; press
  failures use publishing.press_failure. reshape keeps its own key fetch
  so PRESS-0195 § 4.4's refusals come first. The caption fix uses
  DOMParser and is owed a browser check before release. Specs amended:
  PRESS-0216, 0235. Full suite 2333 passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-03-page-editor.json.
  2026-11-17: the owed browser check of the caption field passed in
  headless Chrome (scratch script): &amp;, &lt; and &gt; show as
  characters, typing saves them escaped once, a caption with a link or any
  tag is read-only with its note, and no page errors. Only those three
  references reach the field: blocks.read keeps any other (&#8217;,
  &rsquo;, &quot;) as a code section; filed as PRESS-0426.
  **Layman:** Fixes in the screen where you edit pages, the header, the footer and the menu.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Editor.

- ✅ [PRESS-0374] **Review fixes: blocks, the look and templates.**
  Subject 04 of the 2026-11-16 full review, closed with close-findings.
  review-code: 2 medium, 5 low. review-readability: 2 medium, 10 low.
  Among them: a raw OSError escaping look.py's typed failures.
  Ledger: close-findings-2026-11-17/lane-04-blocks-look.json.
  Shipped 2026-11-17, 4ec1894..5272140. 22 findings: 21 fixed, 0
  queued, 1 dismissed (templates' face.note writes only to the log;
  test_words exempts .note calls). Footer links show a focus ring on
  every layout, and looks saved by 0.10.1 and 1.0.0 still count as made
  by Pressless; a countdown ends at the writer's local time wherever it
  is watched; picking a layout keeps typed CSS; a contrast ratio is cut,
  not rounded; look.digest's read failure is a StoreError. Specs
  amended: PRESS-0196, 0359, 0217. Merge fixes: the countdown and
  caption field lines combined in page_editor's panel script; the
  Store's surface test admits read_look_bytes. Full suite 2363 passed,
  27 skipped.
  Ledger: close-findings-2026-11-17/lane-04-blocks-look.json.
  **Layman:** Fixes in how page sections, colours and fonts are saved.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Look.

- ✅ [PRESS-0375] **Review fixes: marks and the site builder.**
  Subject 05 of the 2026-11-16 full review, closed with close-findings.
  review-code: 2 medium, 5 low. review-readability: 8 medium, 6 low.
  Ledger: close-findings-2026-11-17/lane-05-marks-builder.json.
  Shipped 2026-11-17, dd2847c..8fa8a74. 26 findings: 23 fixed, 0
  queued, 3 dismissed (preview_html's marks= parameter is named by
  three specs; previews already hold editor.LOCK; the look draft is
  never written, so one path is right). A photo name ending in a dot
  and a space is refused; an old address under the build's own folders
  gets no forward; the site icon carries no colour profile; a Pillow
  encoder failure stops the build naming the photograph; "All 1 entry".
  Three redirect copies are one helper. Specs amended: PRESS-0210,
  0008, 0227. Filed: PRESS-0412. Full suite 2338 passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-05-marks-builder.json.
  **Layman:** Fixes in the part that turns your writing into the finished website.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Builder.

- ✅ [PRESS-0376] **Review fixes: the Store, undo and safe writes.**
  Subject 06 of the 2026-11-16 full review, closed with close-findings.
  review-code: 2 medium, 8 low. review-readability: 3 medium, 5 low.
  Among them: safe_write's folder is not fsynced; leftover .tmp files
  counted by holds_a_site.
  User decision 2026-11-16: installing an older Pressless over newer
  files is not supported; docs/design.md says so, and the downgrade
  findings across the review are dismissed with that reason.
  Ledger: close-findings-2026-11-17/lane-06-store-undo.json.
  Shipped 2026-11-17, 4c730a4..7387a21. 22 findings: 17 fixed, 3 queued
  (PRESS-0399, PRESS-0400, PRESS-0401), 2 dismissed (one downgrade-only;
  one needs the same path binned twice in one wall-clock second, and is
  refused visibly with nothing lost). Saves sync their folder on POSIX;
  a move killed half way finishes on the next; holds_a_site ignores
  leftover .tmp files; a fetch area that cannot be emptied gets its own
  message. docs/design.md § Persistence rules out downgrades. Specs
  amended: PRESS-0001, 0005, 0012, 0015, 0126, 0196. Merge fix:
  test_settings' path test admits the folder's own sync. Full suite
  2235 passed, 26 skipped.
  Ledger: close-findings-2026-11-17/lane-06-store-undo.json.
  **Layman:** Fixes in how Pressless keeps your files safe and undoes a publish.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Store.

- ✅ [PRESS-0377] **Review fixes: publishing.**
  Subject 07 of the 2026-11-16 full review, closed with close-findings.
  review-code: 3 medium, 9 low. review-readability: 6 medium, 5 low.
  Among them: _plan runs without editor.LOCK; takeover failures say the
  wrong site state; a 409/422 on Pages reported as "the branch moved".
  Ledger: close-findings-2026-11-17/lane-07-publish.json.
  Shipped 2026-11-17, 6d1fa3a..9fa979c. 28 findings: 26 fixed, 0
  queued, 2 dismissed (both decided by a spec: PRESS-0126 § 6 keeps the
  starter mark after an unknown outcome; PRESS-0127 § 6 records the
  "unchanged" sentence as knowingly imprecise). The plan route runs
  under editor.LOCK; a refused Pages change and an empty repository are
  no longer called "the branch moved"; a rate-limit 403 with no wait
  header is waited out; Windows retries a move a virus scanner holds;
  a page whose status checks go unanswered stops and says so. Specs
  amended: PRESS-0009 (loop log moved to docs/reviews/), 0013, 0015,
  0235. Full suite 2267 passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-07-publish.json.
  **Layman:** Fixes in how your site is sent to GitHub.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Publishing.

- ✅ [PRESS-0378] **Review fixes: setup, settings and credentials.**
  Subject 08 of the 2026-11-16 full review, closed with close-findings.
  review-code: 4 medium, 1 low. review-readability: 5 medium, 12 low.
  Among them: the file credential store's unlocked read-modify-write;
  a retried Finish re-runs the bring-in.
  Ledger: close-findings-2026-11-17/lane-08-setup-settings-credentials.json.
  Shipped 2026-11-17, e012568..3806e95. 27 findings: 24 fixed, 1 queued
  (onto PRESS-0401), 2 dismissed (one downgrade-only; a retried Finish
  does not re-run the bring-in, PRESS-0210 INV-17 covers it). The file
  credential store's writes hold one lock; a failed save over a carried
  settings file no longer ends setup as done; a key typed in Settings is
  filed under this site's own name, so a shared GitHub sign-in survives;
  settings errors no longer print the file path. Specs amended:
  PRESS-0001, 0002, 0021. Routed: github_setup's same defect to
  PRESS-0379. Filed: PRESS-0405, PRESS-0406. Full suite 2252 passed,
  27 skipped.
  Ledger: close-findings-2026-11-17/lane-08-setup-settings-credentials.json.
  **Layman:** Fixes in first-time setup, Settings, and where your keys are kept.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Setup.

- ✅ [PRESS-0379] **Review fixes: sign-in, take-in and the web address wizard.**
  Subject 09 of the 2026-11-16 full review, closed with close-findings.
  review-code: 2 medium, 10 low. review-readability: 4 medium, 7 low.
  Among them: re-sign-in outside state.lock; domain.py's IDNA 2003
  folding turns ß into ss (probed); private names reached across parts.
  Ledger: close-findings-2026-11-17/lane-09-signin-takein.json.
  Routed from PRESS-0378 (2026-11-17): github_setup.py's /setup/github
  sign-in-again writes under saved.credentials.github_account, so a site
  sharing another's sign-in (PRESS-0347) replaces the shared entry. Same
  class as review-code lane-08 :33; reuse subject 08's fix.
  From PRESS-0377 (2026-11-17): domain.py:122-129 holds the same two
  copies; use publishing.press_failure and publishing.settings_and_key.
  github_signin.py reaches publisher._Urllib, _retry_hint, _failure and
  _parse (synthesis theme 7).
  Shipped 2026-11-17, 5852bb8..43a7633. 34 findings: 30 fixed, 1
  queued (onto PRESS-0395), 3 dismissed (github_signin sharing the
  Publisher's own helpers is within one part; a hint on the person's
  own screen is not a log line; escaping a words.py sentence whole is
  right). Signing in again keeps shared sign-ins and holds state.lock
  (the routed PRESS-0378 defect; one own_name helper serves both);
  domain.py uses publishing's shared helpers; the domain wizard refuses
  names IDNA 2003 would change (faß.de); GitHub sign-in reads every
  page; Google's Turn off removes both key names and a late choice
  renews the token; a fetch area held open on Windows no longer
  replaces a take-in's result (undo.empty_fetch_quietly). Specs
  amended: PRESS-0231, 0122, 0199, 0333; design.md § State. Filed:
  PRESS-0411. Full suite 2303 passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-09-signin-takein.json.
  **Layman:** Fixes in GitHub and Google sign-in, copying in an existing site, and your own web address.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Setup.

- ✅ [PRESS-0380] **Review fixes: Insights and usage reports, and the privacy policy.**
  Subject 10 of the 2026-11-16 full review, closed with close-findings.
  review-code: 2 medium, 8 low. review-readability: 4 medium, 6 low.
  Among them: usage.py reads the yes/no answer outside its lock, so a
  report can go after No; the Insights cache is unlocked. PRIVACY.md
  says nobody who makes Pressless receives any data, while opt-in usage
  reports go to the makers' property: the policy is amended (calibrated
  HIGH), and the Hub's policy text follows.
  Ledger: close-findings-2026-11-17/lane-10-insights-usage.json.
  Shipped 2026-11-17, 4371b0c..585f35e. 23 findings: 22 fixed, 1 queued
  (PRESS-0395), 0 dismissed. A No during a usage report stops it.
  PRIVACY.md describes the opt-in reports from the code: the opening
  paragraph, the visitor-figures bullet and "Who it is shared with"
  changed, and a new Usage reports section was added. Insights' cache
  write is locked; YouTube figures are typed, and the published date is
  local. PRESS-0019 and PRESS-0081 amended. Hub alignment: PRESS-0394.
  Ledger: close-findings-2026-11-17/lane-10-insights-usage.json.
  **Layman:** Fixes in visitor figures and usage reports, and the privacy policy now describes the opt-in reports truthfully.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Insights.

- ✅ [PRESS-0381] **Review fixes: updates, start-up and shortcuts.**
  Subject 11 of the 2026-11-16 full review, closed with close-findings.
  review-code: 4 medium, 7 low. review-readability: 2 medium, 10 low.
  Among them: two Update now presses race; leftover update files are
  never swept; a raw OSError escapes updater's typed failures.
  Ledger: close-findings-2026-11-17/lane-11-update-entry.json.
  From PRESS-0383's sweep (2026-11-17): updater._allowed has the same
  start-only drive check sitefile.stays_inside had, so `Pressless/D:/x`
  passes. The update archive is signature-checked, so the risk is lower.
  Check every part, as sitefile.stays_inside now does, and reuse it
  rather than copying.
  Shipped 2026-11-17, 2bac308..a4681ce. 27 findings: 23 fixed, 2
  queued (PRESS-0407, PRESS-0408), 2 dismissed (one empty finding; one
  downgrade-only). updater._allowed now calls sitefile.stays_inside on
  every part of a member's path (the PRESS-0383 extra: D:, a:b, "..",
  trailing dot and backslash refused). One Update now runs at a time; a
  start sweeps leftover update files; the Windows helper logs best
  effort and truthfully (its PowerShell is checked by the Windows gate,
  not run here). PRESS-0023 §§ 4.6, 4.7, 4.9 and PRESS-0223 § 4.4
  amended. Filed: PRESS-0409, PRESS-0410. Full suite 2277 passed, 27
  skipped.
  Ledger: close-findings-2026-11-17/lane-11-update-entry.json.
  **Layman:** Fixes in how Pressless checks for, proves and installs a new version.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Updates.

- ✅ [PRESS-0382] **Review fixes: the AI helper and its bridge.**
  Subject 12 of the 2026-11-16 full review, closed with close-findings.
  review-code: 4 medium, 5 low. review-readability: 6 medium, 7 low.
  Among them: an answer not marked taken; _said always says not
  publishing; the door token file's Windows ACL; a KeyError escaping
  _Door.call.
  Ledger: close-findings-2026-11-17/lane-12-assistant.json.
  Shipped 2026-11-17, e9c57ec..0a2b426. 26 findings: 24 fixed, 2
  duplicates, 0 queued, 0 dismissed. Each request is answered once and
  says what ran; the bridge survives a bad request and a slow door; a
  timeout has its own sentence. The door file is owner-only on Windows
  (protected owner-only access list, set before the token is written),
  proven on the Windows box: wintest 2080 passed. Not tried: a second
  Windows account being refused. Claude Desktop's settings copy is
  byte-exact and made once. Private names reached from other parts made
  public. Specs amended: PRESS-0337, 0211, 0216, 0235, 0260, 0285.
  Merge fix: face.py's renamed is_secret applied to subject 01's new
  cookie and link code. Full suite 2247 passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-12-assistant.json.
  **Layman:** Fixes in how an AI app works on your site through Pressless.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: AI helper.

- ✅ [PRESS-0383] **Review fixes: sites, site files, backups and Your site.**
  Subject 13 of the 2026-11-16 full review, closed with close-findings.
  review-code: 1 critical (calibrated high), 7 medium, 12 low.
  review-readability: 1 high, 5 medium, 8 low.
  The critical: sitefile.stays_inside tests a drive letter only at the
  start of a member name, so on Windows a crafted site file can write
  outside the folder (zip slip, CWE-22). Also: an unbounded manifest
  read; backups' unlocked state; SITE_NAMES' comment hides that it
  decides what every saved file and backup holds.
  PRESS-0366's wording rides here (user decision 2026-11-16).
  Ledger: close-findings-2026-11-17/lane-13-sites.json.
  Shipped 2026-11-17, a0e8f5e..bf1a2f7. 38 findings: 35 fixed, 0 queued,
  3 dismissed (Windows-invalid names are refused by the Store
  everywhere, PRESS-0164; a downgrade-only case, not supported per the
  user 2026-11-16; open_site's rename gains nothing and touches
  PRESS-0223 INV-1). stays_inside checks every part, so the zip slip is
  closed. Site-file manifests and member counts are bounded. Specs
  PRESS-0224, 0125, 0223, 0126, 0353 and 0285 amended. The PRESS-0366
  script half was checked in source only: a browser row is owed before
  the release. Ledger: close-findings-2026-11-17/lane-13-sites.json.
  **Layman:** Fixes in keeping several sites, saving a site to one file, and daily backups, including a security hole on Windows.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Sites.

- ✅ [PRESS-0384] **Review fixes: the WordPress import.**
  Subject 14 of the 2026-11-16 full review, closed with close-findings.
  review-code: 1 high, 8 medium, 7 low. review-readability: 4 medium,
  4 low. The high: _bring.py keys a place-less attachment by its raw
  URL, and media / place with an absolute place discards media, so a
  crafted export and media ZIP can write anywhere the user can.
  Ledger: close-findings-2026-11-17/lane-14-import-wordpress.json.
  Shipped 2026-11-17, cd9c3a6..58504f0. 31 findings: 26 fixed, 2 queued
  (the upload limit on PRESS-0371; the post date as PRESS-0392), 3
  dismissed (renamed_photographs is a saved record's key named by
  PRESS-0007; every attachment is copied by PRESS-0007 § 4.5's rule;
  Wizard.page holds its lock, so two presses cannot race). The media
  download writes only inside import/media/. PRESS-0125 amended in §§
  4.3, 4.4, 4.5, 4.7 and INV-6. Ledger:
  close-findings-2026-11-17/lane-14-import-wordpress.json.
  **Layman:** Fixes in bringing a WordPress site in, including a hole where a crafted export could write files anywhere.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Import.

- ✅ [PRESS-0385] **Review fixes: the folder import and fetch.**
  Subject 15 of the 2026-11-16 full review, closed with close-findings.
  review-code: 6 medium, 9 low. review-readability: 3 medium, 6 low.
  Among them: NAT64 addresses count as global (probed; calibrated low);
  iso-8859-1 decoded as Latin-1, not windows-1252 (probed); names a
  system cannot hold pass _why_not_kept.
  Ledger: close-findings-2026-11-17/lane-15-import-folder-fetch.json.
  Shipped 2026-11-17, a52a29a..b9d2960. 30 rows: all fixed, 0 queued, 0
  dismissed. Among them: a fetch names its true failure; a name no
  system can hold is left out, not the whole ZIP; pages and addresses
  decode as a browser does (windows-1252, WHATWG); bring_in_folder
  stages through _bring.recover and staged; each fetch stops after 30
  minutes; @import chains stop at 32 deep. PRESS-0125, 0210 and 0333
  amended. Open design question: PRESS-0396. The full suite on the
  merged tree: 2205 passed, 26 skipped. Ledger:
  close-findings-2026-11-17/lane-15-import-folder-fetch.json.
  2026-11-17, at the release: the v1.0.1 release build failed on GitHub's
  Windows runner, whose long paths are on, so the tests' 5,000-character
  path was made there. eee8fd0 shares a path past every limit
  (_mode_support.TOO_DEEP); the box gate then showed Python raising
  ValueError past Windows's 32,767 characters, which the folder import, the
  site fetch and the media fetch did not catch, so one such file stopped the
  whole import. 5a24b8d leaves it with import.folder.why.too_long. CI green
  on windows-latest and ubuntu-latest. v1.0.1 stays a tag with no release;
  the release is 1.0.2.
  **Layman:** Fixes in bringing in a folder of web pages and downloading a site.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Import.

- ✅ [PRESS-0386] **Review fixes: votes and JPEG XL.**
  Subject 16 of the 2026-11-16 full review, closed with close-findings.
  review-code: 3 medium, 3 low. review-readability: 3 medium, 4 low.
  Among them: a double-click installs JPEG XL twice; every non-Windows
  system gets the x86_64 Linux decoder.
  Ledger: close-findings-2026-11-17/lane-16-votes-jxl.json.
  Shipped 2026-11-17, a59defc..d7ce608. 16 findings: 16 fixed (one
  lead a duplicate), 0 queued, 0 dismissed. The JPEG XL decoder is
  offered only on Windows and x86_64 Linux, the two systems release.yml
  builds for; elsewhere Settings says it cannot read them, and nothing
  is downloaded. A picture's size is checked from its header before
  djxl runs; djxl gets plain names, so Windows non-ASCII paths work;
  Add downloads once. Votes keep one browser note per project, reading
  the old shared one until replaced; Check names a bad key and cleans
  up its test vote. Specs amended: PRESS-0275, 0211, 0213. Full suite
  2327 passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-16-votes-jxl.json.
  2026-11-17, pre-release browser run: the votes rows still read the old
  shared note name and crashed; fa4626f reads the project's own and adds
  a row for § 4.3 step 3's fallback to the older shared note. The page
  script itself behaved as specified. by-hand-browser-checks.py: 173
  passed, 0 failed in headless Chrome.
  **Layman:** Fixes in the Like buttons' setup and the JPEG XL picture support.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Votes.

- ✅ [PRESS-0387] **Review fixes: words and the manual.**
  Subject 17 of the 2026-11-16 full review, closed with close-findings.
  review-code: 1 low. review-readability: 5 low.
  Ledger: close-findings-2026-11-17/lane-17-words-manual.json.
  Shipped 2026-11-17, bc00a38..c78dc22. 12 findings: 9 fixed, 0
  queued, 3 dismissed (search matching part of a word is PRESS-0219
  § 4.3's design and finds a half-typed word; no stylesheet overrides
  [hidden] on a manual section; Face.fail logs type and words, never a
  cause or path, by design). Script words escape every <; the manual
  reads en.txt with a byte-order mark; one gap, one filled file and one
  uploaded file read singular. Filed: PRESS-0413. Full suite 2367
  passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-17-words-manual.json.
  **Layman:** Small fixes in the text table and the built-in manual.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Words.

- ✅ [PRESS-0388] **Review fixes: the gate, hooks, workflows and builds.**
  Subject 18 of the 2026-11-16 full review, closed with close-findings.
  review-code: 1 high, 1 medium, 11 low. review-readability: 2 medium,
  8 low. The high: local-ci.sh's sweep drops git grep's "Binary file
  X matches" lines, so a binary file naming the writer passes both the
  tree and the history sweep (probed). Also release.yml hides a
  build's failure inside echo.
  Ledger: close-findings-2026-11-17/lane-18-pipeline-shell-yaml.json.
  Shipped 2026-11-17, 270395e..466f36e. 28 findings: 27 fixed, 1 queued
  (PRESS-0391), 0 dismissed. A binary match now fails the leak sweep,
  which also reads authors, committers, paths and taggers, and prints
  locations only. A failed Linux release build fails its step. A fresh
  clone runs scripts/setup-hooks.sh, and docsGlob is committed in
  .ants/gate.conf. Ledger:
  close-findings-2026-11-17/lane-18-pipeline-shell-yaml.json.
  **Layman:** Fixes in the checks that run before each push, including one that could let a private name slip into the public repository.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Pipeline.

- ✅ [PRESS-0389] **Review fixes: the maintainer's scripts and the practice copy.**
  Subject 19 of the 2026-11-16 full review, closed with close-findings.
  review-code: 2 medium, 3 low. review-readability: 1 high, 1 medium,
  5 low. Among them: practice.py's disarm misses four network routes
  (YouTube, usage, votes setup, Import's fetch) while its docstring says
  none is reached.
  User decision 2026-11-16: make-signing-key.py and sign-release.py are
  Linux-only; they say so, and their Windows findings are dismissed.
  Ledger: close-findings-2026-11-17/lane-19-scripts-python.json.
  Shipped 2026-11-17, 91bbda6..c19f30d. 27 findings: 26 fixed, 0
  queued, 1 dismissed (the signing key's Windows ACL: the signing tools
  are Linux-only, user 2026-11-16; make-signing-key.py now refuses
  Windows). practice.disarm refuses every network route (https.Client,
  the updater, Import's fetch), and a test walks the source for
  socket-opening modules so a new one cannot go undisarmed. The signer
  reads UTF-8, refuses a stray draft and reruns; the decoder release is
  a draft until its assets check. Incident: one red test run reached
  the real gh once (gh release create jpeg-xl-0.12.0) and failed; the
  release was read back unchanged on 2026-11-17, and every step now
  takes run. Specs amended: PRESS-0023 § 4.8, PRESS-0275 § 4.8. Full
  suite 2397 passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-19-scripts-python.json.
  **Layman:** Fixes in the tools used to sign releases and to make the manual's pictures.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Pipeline.

- ✅ [PRESS-0390] **Review fixes: the by-hand browser checks.**
  Subject 20 of the 2026-11-16 readability review, closed with
  close-findings. review-readability: 7 medium, 9 low, plus leads.
  Among them: rows run whether or not the press they guard happened; a
  dialog never answered; an assert that vanishes under -O.
  Ledger: close-findings-2026-11-17/lane-20-by-hand-checks.json.
  Shipped 2026-11-17, 95a25a3..e431291. 21 findings: 21 fixed (two
  leads duplicates), 0 queued, 0 dismissed, including the four ruff
  errors in scripts/by-hand-votes-rules.py routed from every subject:
  it now calls only 127.0.0.1 emulator addresses, and a failed sign-up
  stops it with SystemExit. Rows that need the entry pressed run only
  when it was (pressed_entry); editor-races accepts the leave-page
  dialog. ruff src/ tests/ scripts/ is clean. Not yet run in a browser:
  by-hand-browser-checks.py and by-hand-editor-races.py (owed before
  release). Full suite 2370 passed, 27 skipped.
  Ledger: close-findings-2026-11-17/lane-20-by-hand-checks.json.
  2026-11-17, pre-release browser run: by-hand-editor-races.py had
  fallen behind the visual views and PRESS-0345's plan box and timed out;
  fixed in a follow-up commit (the races script opens the marks and code
  views and answers Publish now). 3 passed, 0 failed.
  **Layman:** Fixes in the scripts that check Pressless in a real browser before each release.
  Kind: review-fix.
  Source: review-code-2026-11-16 + review-readability-2026-11-16.
  Lanes: Tests.

- ✅ [PRESS-0391] **Decide whether the pre-commit survivor check covers a wholly deleted document.**
  Queued from PRESS-0388 (2026-11-17). The hook now handles renames and
  names with spaces. Covering deletions would block every deletion of a
  document whose rules live elsewhere too, including merging two into
  one home. The skeleton's pre-commit hook in ~/.claude is the owner of
  the design, so the claude-config session decides first; this hook then
  follows it.
  Decided by the user 2026-11-18, through the claude-config session:
  a wholly deleted document is not checked. The hook now takes the
  skeleton's copy, which also reads staged content and resolves links
  as GitHub does (3889a14).
  **Layman:** A check that runs before each commit looks at renamed documents but not deleted ones; whether it should is a design choice.
  Kind: investigate.
  Source: review-readability-2026-11-16 lead .githooks/pre-commit:41,46.
  Lanes: Pipeline.

- ✅ [PRESS-0392] **A WordPress post whose date will not parse stops the whole import.**
  Queued from PRESS-0384 (2026-11-17). Today a post whose post_date will
  not parse refuses the whole export. PRESS-0125 § 4.5 and § 6 must say
  which date it takes instead. Recommended: post_date_gmt, then pubDate,
  then post_modified, and the Report lists the post with the date used.
  Shipped 2026-11-17 in 3f0bd0b: a post whose post_date will not read
  takes post_date_gmt, then pubDate (to UTC), then post_modified, and
  the Report lists the date taken. With none of them it still stops,
  naming the post. The maintainer's run stays strict. PRESS-0125 § 4.5
  and § 6 amended.
  **Layman:** One badly dated post in a WordPress export stops everything coming in, instead of coming in with the best date the export holds.
  Kind: review-fix.
  Source: review-code-2026-11-16 lane-14 open question.
  Lanes: Import.

- ✅ [PRESS-0393] **Finish setting up ticks Put your site on the web before Pressless has published anything.**
  Split from PRESS-0366 on 2026-11-17, whose wording part shipped with
  PRESS-0383. Seen on the Windows box: the repository already held a
  site, so the tick may be right (a site is on the web), or wrong (none
  of Pressless's own pages are). Decide which the checklist means, then
  fix the words or the check. checklist.py reads starter.unpublished.
  Shipped 2026-11-17. Decision: the tick means a Pressless publish has
  landed. A takeover site stays to do while takeover.owed, its link
  opening /publish/takeover; the replace page records the say-so in the
  starter marker, and only a landed publish removes it. PRESS-0126
  §§ 4.1, 4.5 and INV-12 amended. Filed: PRESS-0419 (a blank site's
  checklist).
  **Layman:** On a site set up over a GitHub repository that already held a website, the checklist says the site is on the web before Pressless has sent anything.
  Kind: investigate.
  Source: by-hand-check-2026-11-16 1.0.0 draft round (PRESS-0366, also seen).
  Lanes: Sites.

- ✅ [PRESS-0394] **PRIVACY.md and the Hub's policy disagree on what usage reports keep.**
  From PRESS-0380 (2026-11-17), which rewrote PRIVACY.md from usage.py.
  The Hub's src/policies/pressless.md also says reports are kept two
  months, carry country only, are never used for advertising, list the
  last 50, and name the system as "Windows 11". Those rest on the usage
  property's settings, which the user set on 2026-10-15 (retention two
  months, granular location off, ads personalisation off). The connector
  cannot read retention, so ask the user for a screenshot of Admin, Data
  retention, then add the confirmed sentences to PRIVACY.md. Send the Hub
  drop-in text for every sentence PRIVACY.md changed, as listed in
  PRESS-0380's note. Also check on the Windows box whether usage.system()
  reports Windows 11 as "10".
  2026-11-17: the user's screenshots of the usage property confirm the
  2026-10-15 settings: event and user retention 2 months, Google signals
  off, user-provided data off, granular location and device data off,
  ads personalisation allowed in 0 of 307 regions. Correction: Google's
  page says region and country metadata is kept for all traffic even with
  granular location off, so the policy must say "country and region,
  never the city", not "country only". The Hub's sentence needs the same
  correction.
  2026-11-17: Windows check done. The box is Windows 10 (build 19045)
  and usage.system() returns "Windows 10" there; Python 3.13, which CI
  and releases use, maps build 22000 and later to "11", and a faked
  build 22631 returned "Windows 11". No fix. PRIVACY.md is done
  (4344d51); the Hub drop-in text remains, sent with the release.
  Shipped 2026-11-17 with the 1.0.2 release: the Hub was sent the opening
  sentence, the visitor-figures and Google-data changes, and the Usage
  reports section verbatim (session message 2200), with the "country
  only" correction named.
  **Layman:** The privacy policy in the app's files and the one on the website should say exactly the same, true things about usage reports.
  Kind: doc-fix.
  Source: review-readability-2026-11-16 (PRESS-0380 sweep).
  Lanes: Insights.

- ✅ [PRESS-0395] **Names used across modules in Insights and the dashboard become public.**
  Queued from PRESS-0380 (review-readability lane-10:26). insights._own_client,
  _within, _detail and dashboard._set_up, _people, _sentence, _STYLE,
  _when, _panel are used from other modules, against design.md rule 7.
  The _cached part is fixed (insights.kept). Rename the rest in one pass
  once subjects 09, 13 and 19 have merged, and update PRESS-0019, 0081
  and 0337 where they name them.
  From PRESS-0379 (2026-11-17, review-code lane-09:72): google_setup.py
  uses insights._own_client for its clock; make it public in this
  item's one pass. Its domain.py half is done (fetch.addresses).
  From PRESS-0389 (2026-11-17): youtube.py binds insights._own_client by
  name too. practice.disarm no longer depends on it.
  Shipped 2026-11-17. insights.own_client, within, detail;
  dashboard.set_up, people, sentence, STYLE, when, panel made public,
  every caller updated in one pass; youtube.py calls through the module,
  so a stand-in client reaches YouTube too. PRESS-0081 §§ 2 and 4.2
  amended. Full suite 2426 passed, 27 skipped.
  **Layman:** A tidy-up so one part of the program stops reaching into another's private names.
  Kind: review-fix.
  Source: review-readability-2026-11-16 (PRESS-0380 sweep).
  Lanes: Insights.

- ✅ [PRESS-0396] **Decide which wins when a folder import's SVG or script is both carried and linked.**
  Surfaced by PRESS-0385 (2026-11-17). An SVG or JS file used both ways,
  carried inside a page and also linked by an a href or a module script,
  is carried, so the other link is never warned about. PRESS-0210 § 4.6
  does not say which should win. Recommended: carry it, and list the
  link in the Report as pointing at a carried file.
  Shipped 2026-11-17, as recommended: carry, and list the link. The
  Report says the file came across only inside the pages that use it
  (import.folder.carried_link), and Found.left_links names the link on
  the site step. PRESS-0210 §§ 4.6 and 4.11 amended. Full suite 2422
  passed, 27 skipped.
  **Layman:** When a page both shows a picture inside itself and links to it, the folder import keeps one use and never warns about the other; which should win is a design choice.
  Kind: investigate.
  Source: review-code-2026-11-16 (PRESS-0385 sweep).
  Lanes: Import.

- ✅ [PRESS-0397] **Read the site name and address inside capture without stalling pages.**
  Queued from PRESS-0371 (review-code lane-01-face-core, ledger cite
  :47). The review's fix takes the process-wide capture lock on every
  page render; a publish holds that lock through its whole build, so
  every page would wait behind a build. Needs a decision: amend PRESS-0011
  § 4.4 to exempt reads that raise no notice, or change capture so it
  does not serialise. Checked 2026-11-17: neither read raises a notice
  today, so nothing leaks now.
  Shipped 2026-11-17, 1c09229, as decided: no capture lock on every
  page. PRESS-0011 § 4.4 exempts the two reads (site_name's
  store.read_identity, live_address's settings.load) by name, and
  test_the_top_bar_reads_raise_no_notice fails if either ever raises a
  notice, in six states.
  **Layman:** A behind-the-scenes safety rule for how screens read your site's name, without making screens wait while you publish.
  Kind: review-fix.
  Source: review-code-2026-11-16 (PRESS-0371 close-findings).
  Lanes: Face.

- ✅ [PRESS-0398] **One shared helper for the versioned-JSON readers and writers.**
  Queued from PRESS-0371 (review-readability lane-01-face-core :44).
  Themes, choices, backups, sites and the updater each read and write a
  versioned JSON file by hand. Subject 01's part is fixed (theme lock,
  version written last). Do it after PRESS-0381 merges, since it edits
  updater.py. Keep the name
  choices.remember, which PRESS-0285 uses.
  Shipped 2026-11-17: json_record.read and write serve themes,
  choices (choices.remember kept), backups, sites, the updater's state,
  and a sixth copy in starter. One format for all six: indented, final
  newline, version written last. PRESS-0023 § 4.9, PRESS-0223 § 4.1,
  PRESS-0001 § 11 amended. Full suite 2452 passed, 27 skipped.
  **Layman:** Five copies of the same file-saving code become one, so a fix to one is a fix to all.
  Kind: refactor.
  Source: review-code-2026-11-16 (PRESS-0371 close-findings).
  Lanes: Face, Sites, Updates, Store.

- ✅ [PRESS-0399] **Undo: should a page the fetched state lacks come off the site?**
  Queued from PRESS-0376 (review-code lane-06-store-undo :69). Undo
  keeps a page that the fetched site state does not have. docs/design.md
  says such a page is demoted; PRESS-0015 INV-7 and the code keep it.
  A product decision for the user, then one document or the code
  follows.
  User decision 2026-11-17: Undo takes a fixed page the fetched state
  lacks off the site and keeps it as a draft, as it does an entry;
  design.md is right, and PRESS-0015 § 4.4 and INV-7 change for pages.
  Templates and furniture files have no drafts and stay as INV-7 says.
  Shipped 2026-11-17, 8506e5f, as the user decided. Undo takes a fixed
  page the fetched state lacks off the site and keeps it waiting; a page
  that already has a waiting copy keeps it and only its published
  version is binned. New INV-16: a second undo bins a waiting copy that
  matches the fetched page and is not published, so two undos leave no
  identical copy (a page carries no Undone mark). Templates and
  furniture stay untouched. Specs amended: PRESS-0015 (INV-7, INV-16),
  PRESS-0195 § 4.6, PRESS-0014 § 11; design.md § What undo actually
  does. Full suite 2405 passed, 27 skipped. Filed: PRESS-0416.
  **Layman:** When you undo a publish, decide whether a page that wasn't on the site before should come off it.
  Kind: review-fix.
  Source: review-code-2026-11-16 (PRESS-0376 close-findings).
  Lanes: Store.

- ✅ [PRESS-0400] **Measure whether NTFS folds dotless i and long s onto ASCII.**
  Queued from PRESS-0376 (review-code lane-06-store-undo :71, and its
  INFO line). If Windows' file system treats ı (U+0131) or ſ (U+017F)
  as i or s, two different slugs could land on one file. Only a run on
  the Windows box settles it: create both names in one folder and see
  whether the second overwrites the first.
  Checked 2026-11-17 on the Windows box (C: NTFS): CreateFile and
  MoveFileExW both keep ſeaside/seaside and ıeaside/ieaside as two
  files; Seaside/seaside fold, as expected. store.exists's A-Z fold is
  right; no code change.
  **Layman:** Check on Windows that two page addresses differing only in a rare letter can't overwrite each other.
  Kind: investigate.
  Source: review-code-2026-11-16 (PRESS-0376 close-findings).
  Lanes: Store.

- ✅ [PRESS-0401] **Merge the five _why copies into one shared helper.**
  Queued from PRESS-0376 (review-readability lane-06-store-undo :35;
  the comment now names every copy). Needs a shared leaf module and
  import-rule amendments in PRESS-0001, PRESS-0002, PRESS-0008 and
  PRESS-0009. Hazard: conflicts with subjects 05, 07 and 08, so do it
  after PRESS-0375, PRESS-0377 and PRESS-0378 merge.
  Also queued from PRESS-0378 (review-readability lane-08 :53): one
  shared helper for an OS error's reason without the path. The copies in
  settings and credentials must stay (PRESS-0001/0002 INV-1); the others
  are in publisher, store, builder, installer, shortcuts, paths, face,
  __main__ and pressless_import. Check whether these are the _why
  copies or a second family before merging.
  Shipped 2026-11-17, 4d14db7 (rebased). New os_reason.of, importing
  nothing, replaces the _why copies (settings, credentials, publisher,
  builder), installer's _reason and the inline second family (shortcuts,
  paths, face, __main__, backups, pressless_import). Store keeps a
  one-line wrapper. Also fixed: starter's failure said "None" with no
  reason. INV-1 amended in PRESS-0001, 0002, 0009, 0022; PRESS-0008
  INV-11. updater.py's copy goes with PRESS-0409.
  **Layman:** Five copies of the code that explains a failure become one.
  Kind: refactor.
  Source: review-code-2026-11-16 (PRESS-0376 close-findings).
  Lanes: Store, Builder, Publishing, Setup.

- ✅ [PRESS-0402] **Failures passed to an AI app point at "the details below", which a chat lacks.**
  Surfaced by PRESS-0382's sweep. When a failure is handed to the AI
  app, most failure types still tell the writer to look at "the details
  below". DanglingReply, BuildStopped, InsightsError, SettingsError,
  TooLarge, ImportStopped and unforeseen failures do; only
  WouldReplaceASite has chat wording.
  Shipped 2026-11-17, 5c7b413. Every failure the AI door can meet
  that said "below" has chat words (assistant._CHAT_NEXT), pointing to
  the place in Pressless or naming the log. test_no_failure_points_an_
  ai_app_below checks every registered sentence. PRESS-0337 § 4.3.
  **Layman:** When something goes wrong while an AI app is working on your site, the message makes sense in a chat.
  Kind: fix.
  Source: PRESS-0382 close-findings sweep 2026-11-17.
  Lanes: AI helper.

- ✅ [PRESS-0403] **The Yes box shows nothing when remove or discard fails after Yes.**
  Surfaced by PRESS-0382's sweep. The box script ignores the failure in
  its answer, so a remove_entry, discard_changes or remove_file that
  fails after Yes shows the writer nothing. Publish and undo already
  show theirs on the press row; do the same for these.
  Shipped 2026-11-17, e18d480. A remove_entry, discard_changes or
  remove_file that fails after Yes puts its failure in the answer, and
  the box opens it over any page (pressing.SCRIPT presslessFailed);
  publish and undo keep their press row. PRESS-0337 § 4.6. Filed:
  PRESS-0417.
  **Layman:** If you say Yes to an AI app's request and it fails, Pressless tells you.
  Kind: fix.
  Source: PRESS-0382 close-findings sweep 2026-11-17.
  Lanes: AI helper.

- ✅ [PRESS-0404] **A source run of the AI bridge cannot find the door without PRESSLESS_FOLDER.**
  Surfaced by PRESS-0382 (out of scope there). python -m pressless
  --assistant finds the door only when PRESSLESS_FOLDER is set, and AI
  apps do not set it. Developers only; the packaged app is unaffected.
  Shipped 2026-11-17, bbe72fc. A source run offers the AI app
  python -m pressless --assistant <the Face's folder>; a packaged
  program refuses a folder argument and keeps finding its own.
  PRESS-0337 § 4.4. Filed: PRESS-0418.
  **Layman:** A developer-only fix for running the AI bridge from source.
  Kind: fix.
  Source: PRESS-0382 close-findings sweep 2026-11-17.
  Lanes: AI helper.

- ✅ [PRESS-0405] **YouTube's sign-out deletes under the site's derived name, not the saved account.**
  Surfaced by PRESS-0378's sweep (review-code open question 5, not in
  lane 10's ledger). youtube_screen.py deletes the YouTube credential
  under sites.account("youtube", folder) rather than
  saved.credentials.youtube_account, so a site using a shared or
  carried account removes the wrong entry, or none.
  Shipped 2026-11-17. YouTube's Turn off deletes the key under the name
  Settings gives and this site's own name, through a new shared
  credentials.delete_each that Google's Turn off now uses too. Also
  fixed beside it: saving YouTube settings with an empty key box no
  longer points Settings at a name with no key. PRESS-0002 and PRESS-0081
  amended.
  **Layman:** Signing out of YouTube removes the right sign-in.
  Kind: fix.
  Source: PRESS-0378 close-findings sweep 2026-11-17.
  Lanes: Insights.

- ✅ [PRESS-0406] **PRESS-0001 and PRESS-0002 still speak of "both secrets".**
  Surfaced by PRESS-0378's sweep. Prose in both specs counts the
  credentials as two secrets in places; there are more kinds now.
  Name them, or say "each secret".
  Shipped 2026-11-17: PRESS-0001 and PRESS-0002 say "each secret" or
  "every secret". PRESS-0003 filed as PRESS-0421.
  **Layman:** Two design documents describe the saved sign-ins correctly.
  Kind: doc-fix.
  Source: PRESS-0378 close-findings sweep 2026-11-17.
  Lanes: Setup.

- ✅ [PRESS-0407] **Closing the Windows console skips Pressless's stop steps.**
  Queued from PRESS-0381 (review-code lane-11-update-entry :43).
  Windows-only, so it outranks other work. To settle: on the Windows
  box, close the console window and check whether the AI door file is
  removed. Likely fix: a SetConsoleCtrlHandler that blocks while the
  stop runs.
  Shipped 2026-11-17, afd5664. Measured first on the Windows box
  (Windows 10, build 19045): closing the console killed Pressless with
  0xC000013A and left assistant-door.json. A console handler now
  interrupts the main thread on close, logoff or shutdown and returns
  only after the stop steps; _wait waits in short slices. Proven on the
  box: the stop ran and the door file was gone. Test:
  test_a_closed_windows_console_waits_for_the_stop.
  **Layman:** Closing Pressless's window on Windows tidies up properly.
  Kind: review-fix.
  Source: review-code-2026-11-16 (PRESS-0381 close-findings).
  Lanes: Updates.

- ✅ [PRESS-0408] **After a Linux update, Pressless reopens with no terminal window.**
  Queued from PRESS-0381 (review-code lane-11-update-entry :34).
  Which terminal to reopen in is a design choice; needs a PRESS-0023
  § 4.7 amendment and a check in a real desktop session.
  2026-11-17: what is lost, measured by the round-2 helper: Pressless
  reopens with no terminal, output to /dev/null, in its own session; the
  tab works, but a closed tab cannot get back in (one-use link, unknown
  port), and a new launch says "already running ... close its window".
  User decision 2026-11-17: reopen in the same window by replacing the
  old process after the stop (os.execve), reversing PRESS-0023 § 8's
  rejected alternative; prove it with § 7.1's real-AppImage check, and
  fall back to not reopening (the "start it again" words) if it fails.
  Shipped 2026-11-17, ba1c4c4 (rebased as 4f03ccd), as the user
  decided. A Linux update swaps the file, runs the stop steps, then
  replaces the process with the new AppImage (installer.reopen_linux,
  os.execve): same terminal, Ctrl+C and Restart keep working; a failed
  exec shows the "start it again" words. Every descriptor above 2 is
  close-on-exec so the old FUSE mount goes; SIGPIPE and SIGXFSZ reset.
  finbreak's earlier failure was a one-file bundle re-run without
  PYINSTALLER_RESET_ENVIRONMENT. Real check by hand: three local
  AppImages, two updates in one terminal, same PID, one mount at a time,
  Ctrl+C and terminal close exit 0. PRESS-0023 §§ 4.7, 4.9, 6, 7, 7.1, 8,
  10 amended. § 7.1 steps 1 and 3 (a signed, published scratch release)
  remain for the next release.
  User decision 2026-11-17, at the 1.0.1 release: no scratch repository
  for § 7.1 steps 1 and 3. The real update from 1.0.2 (1.0.1 was never
  released) to the next release on Linux, started in a terminal, is the
  check, owed at that next release.
  Owed check done 2026-11-21: 1.0.2's AppImage, started in Konsole,
  updated to the published 1.1.0. update.log read swapped, started; it
  came back in the same terminal as the same process, with one mount
  left; the restarted copy's check stopped at step 3 (no newer release);
  Ctrl+C exited 0 and left no mount. Pressless-data changed only in
  pressless.log and the new update.log. The new tab it opened is
  PRESS-0428.
  **Layman:** After updating on Linux, Pressless comes back the way you started it.
  Kind: review-fix.
  Source: review-code-2026-11-16 (PRESS-0381 close-findings).
  Lanes: Updates.

- ✅ [PRESS-0409] **Move sitefile.stays_inside to a module that imports no other Pressless part.**
  Surfaced by PRESS-0381. updater.py now imports sitefile, which
  imports settings, credentials and store. PRESS-0023 § 4.1 forbids
  opening those, not importing them, but a 2026-10-23 readability lane
  read it as an import ban. A leaf module settles both readings.
  Shipped 2026-11-17: stays_inside moved to zip_member, which imports
  nothing; sitefile, updater and the importer call it there.
  updater.py now loads no Store, settings or credentials
  (test_the_updater_reaches_no_store_settings_or_credentials), and its
  failed() uses os_reason.of, PRESS-0401's last copy. PRESS-0023 §§ 4.1,
  4.6, INV-9; PRESS-0224, 0125, 0210 amended.
  **Layman:** A behind-the-scenes tidy so the updater depends on as little as possible.
  Kind: refactor.
  Source: review-code-2026-11-16 (PRESS-0381 close-findings).
  Lanes: Updates.

- ✅ [PRESS-0410] **Does a plain stop cut a publish off part way?**
  Surfaced by PRESS-0381. A plain stop does not wait for editor.LOCK,
  and the Face's threads are daemon threads, so a stop during a publish
  may end it mid-way. Establish whether that is safe (PRESS-0009's
  outcome-unknown path) or the stop should wait.
  Closed 2026-11-17, 19fbffa: safe, no code change. A plain stop can
  cut a publish part way, but the branch moves only at the last request
  (PRESS-0009 INV-3), so the site is never half-sent; a later publish
  sends what was missed. Test:
  test_a_publish_a_stop_cuts_short_leaves_the_site_whole. PRESS-0013
  § 4.5 step 6 and § 6 amended.
  **Layman:** Check that closing Pressless during a publish can't leave your site half-sent.
  Kind: investigate.
  Source: review-code-2026-11-16 (PRESS-0381 close-findings).
  Lanes: Updates, Publishing.

- ✅ [PRESS-0411] **Google's held token is timed by the wall clock, which can go backwards.**
  Surfaced by PRESS-0379 (out of scope there). Insights times the
  held Google token with transport.now(), the wall clock. A clock set
  back keeps a token past its end; review-code lane-09:36 fixed the
  same defect in GitHub sign-in with time.monotonic.
  Shipped 2026-11-17. Google's held token and its expiry checks use
  time.monotonic (google_setup.register and google_signin.access_token
  take a clock); calendar uses stay on the wall clock. The sign-in
  attempt's ten-minute window stays on the wall clock: set back, it ends
  rather than extends. PRESS-0122 §§ 4.1, 4.2 and INV-14 amended.
  **Layman:** Changing your computer's clock can't leave Pressless using an expired Google sign-in.
  Kind: fix.
  Source: PRESS-0379 close-findings sweep 2026-11-17.
  Lanes: Insights.

- ✅ [PRESS-0412] **design.md says the Builder writes the preview stylesheet from the look's draft.**
  Surfaced by PRESS-0375 (out of scope there). docs/design.md's storage
  row says so; PRESS-0196 keeps the look draft only in the browser
  (a style element with id pressless-look-draft) and never writes it,
  and the Builder reads one path. Correct design.md.
  Shipped 2026-11-17: design.md's storage row says the preview is
  styled by the look the Store keeps; an unsaved look lives only in the
  browser.
  **Layman:** A design document describes how the look preview really works.
  Kind: doc-fix.
  Source: PRESS-0375 close-findings sweep 2026-11-17.
  Lanes: Builder.

- ✅ [PRESS-0413] **One shared one-or-many chooser in words.py.**
  Surfaced by PRESS-0387 (out of scope there). The choice between a
  words key's .one and .many forms is written out by hand in
  overview.py, undo.py, dashboard.py, import_report.counted and
  publishing.py. One helper in words.py needs PRESS-0242 § 4.1's list
  of what words.py offers amended.
  Shipped 2026-11-17, words.say_count replaces the hand-written choice
  in overview, dashboard, import_report, publishing and undo. PRESS-0242
  § 4.1 amended. Full suite 2431 passed, 27 skipped.
  **Layman:** One piece of code decides "1 entry" versus "2 entries", instead of five copies.
  Kind: refactor.
  Source: PRESS-0387 close-findings sweep 2026-11-17.
  Lanes: Words.

- ✅ [PRESS-0414] **The page editor's and templates' form routes lose notices and answer forms with fragments.**
  Surfaced by PRESS-0372 (out of scope there). page_editor._new
  (/page/new) answers inside the capture, so it loses notices, and sends
  a bare fragment to a form; page_editor._discard (/page/discard)
  answers a form with the 409 fragment; templates._save answers inside
  the capture. Use editor.captured and editor.failed_page, which
  PRESS-0372 added for the entry editor's routes.
  Shipped 2026-11-17, dec39d0 (rebased). page_editor._new, _discard
  and all four template routes (_open, _save, _new, _bin) answer
  failures as whole pages with their notices, through editor.captured
  and editor.failed_page. PRESS-0014 § 4.8, PRESS-0017 § 6, PRESS-0195
  § 4.3 amended.
  **Layman:** When adding or throwing away a page fails, Pressless shows a proper page explaining why.
  Kind: fix.
  Source: PRESS-0372 close-findings sweep 2026-11-17.
  Lanes: Editor.

- ✅ [PRESS-0415] **A fixed page named header, footer, navigation or look shows as that part on the Files screen.**
  Surfaced by PRESS-0372. The Files screen now names the menu and the
  look in words instead of raw file names; a fixed page whose name is
  header, footer, navigation or look would show under that part's words.
  Shipped 2026-11-17. builder.files_named returns FileUser(kind,
  name); the Files screen and a removal refusal name parts and the look
  by kind and a fixed page by its own name. PRESS-0197 § 4.6 amended.
  Filed: PRESS-0420 (the AI app's list_files).
  **Layman:** A page you named "footer" is not mistaken for the site's footer on the Files screen.
  Kind: fix.
  Source: PRESS-0372 close-findings sweep 2026-11-17.
  Lanes: Editor.

- ✅ [PRESS-0416] **Undo's reply says nothing of a page it took off the site.**
  Surfaced by PRESS-0399. Undo's summary counts entries only
  (Undone.demoted, restored), so a page undo now takes off the site and
  keeps waiting goes unmentioned. Also: store._folded's comment should
  cite PRESS-0400's measurement (NTFS keeps U+0131 and U+017F apart)
  beside the Kelvin one.
  Shipped 2026-11-17: Undone gains waiting; undo's reply says "N
  page(s) taken off your site and kept waiting" (through words.say_count
  after the merge with PRESS-0413). store._A_TO_Z's comment cites
  PRESS-0400's NTFS measurement. PRESS-0015 §§ 4.1, 4.2 amended.
  **Layman:** After Undo, Pressless tells you if a page went back to waiting.
  Kind: fix.
  Source: PRESS-0399 follow-up 2026-11-17.
  Lanes: Store.

- ✅ [PRESS-0417] **A publish an AI app asked for shows no Replace or Switch link when it fails.**
  Surfaced by PRESS-0403. When an AI-asked publish fails with
  WouldReplaceASite or TakeoverOwed, the press row lacks the "Replace
  the site" or "Switch your site" link: _Door._yes calls face.fail,
  not publishing.press_failure, which adds replace_link.
  Shipped 2026-11-17: the AI door builds its failure with
  publishing.press_failure, which gains a publishing keyword, so a
  refused AI-asked publish offers Replace or Switch. Filed: PRESS-0424
  (the door and the screens word an unforeseen failure differently).
  **Layman:** If a publish an AI app asked for is refused, the page offers the same way forward as your own publish.
  Kind: fix.
  Source: PRESS-0402/0403 follow-up 2026-11-17.
  Lanes: AI helper.

- ✅ [PRESS-0418] **A frozen Linux build with no APPIMAGE offers an AI app a program line that cannot work.**
  Surfaced by PRESS-0404 (older than it). assistant._program() in a
  frozen Linux build where $APPIMAGE is unset offers
  sys.executable -m pressless, which a frozen program cannot run. Offer
  sys.executable alone, or refuse with a sentence.
  Shipped 2026-11-17: a frozen run that cannot find its own file
  re-raises NotPackaged; the setup screen says so (assistant.no_program)
  and Connect writes nothing. PRESS-0337 § 4.4 amended.
  **Layman:** Connecting an AI app works however Pressless was started on Linux.
  Kind: fix.
  Source: PRESS-0402/0403 follow-up 2026-11-17.
  Lanes: AI helper.

- ✅ [PRESS-0419] **A blank site's checklist ticks steps nobody has done.**
  Surfaced by PRESS-0393. When setup's starter is not chosen (a blank
  site), the checklist ticks "Make Home your own", "Set up the menu" and
  "Put your site on the web" on an empty site: checklist._own counts
  "nothing left to do" as done, and no starter marker exists. Decide
  what a blank site's checklist shows; a fresh install must not show
  work done that was not.
  Shipped 2026-11-17. Decision: a blank site shows only steps that can
  be done there, none ticked before they happen. Home and the menu are
  left off (no screen can create them; filed PRESS-0423); the web step
  needs something published. PRESS-0126 § 4.4 amended. Filed: PRESS-0422
  (an imported site).
  **Layman:** On a brand-new blank site, the getting-started list doesn't claim steps are done.
  Kind: fix.
  Source: PRESS-0393/0415 follow-up 2026-11-17.
  Lanes: Setup.

- ✅ [PRESS-0420] **The AI app's list_files cannot tell a page named footer from the footer.**
  Surfaced by PRESS-0415. builder.files_named now returns
  FileUser(kind, name), and the Files screen uses the kind;
  assistant.list_files' used_by still answers bare names. Answer the
  kind too.
  Shipped 2026-11-17: list_files' used_by answers {kind, name}, kind
  page, part or look. PRESS-0337 § 4.5 amended. Full suite 2437 passed,
  27 skipped.
  **Layman:** An AI app working on your site knows a page called "footer" from the site's footer.
  Kind: fix.
  Source: PRESS-0393/0415 follow-up 2026-11-17.
  Lanes: AI helper.

- ✅ [PRESS-0421] **PRESS-0003 still says "either secret".**
  Surfaced by PRESS-0406, which fixed PRESS-0001 and PRESS-0002 the
  same way. docs/specs/PRESS-0003-log.md counts the secrets as two.
  Shipped 2026-11-17: PRESS-0003 § 2 and design.md § Logging say "any
  secret".
  **Layman:** A design document describes the saved sign-ins correctly.
  Kind: doc-fix.
  Source: PRESS-0406/0417/0419 follow-up 2026-11-17.
  Lanes: Setup.

- ✅ [PRESS-0422] **An imported site Pressless never published ticks Put your site on the web.**
  Surfaced by PRESS-0419. A site brought in from WordPress or a folder
  has live content and no starter marker, so the checklist ticks the
  web step before any Pressless publish. Same rule as PRESS-0393: the
  tick means a Pressless publish has landed.
  Shipped 2026-11-17: both import wizards write import/unpublished
  (publishing.mark_imported) before bringing a site in; the checklist
  leaves the web step to do while it exists, and a landed publish
  removes it. A take-in from GitHub is not marked. PRESS-0126 § 4.4
  amended. Filed: PRESS-0425.
  **Layman:** After bringing in a site, the getting-started list waits for your first publish before ticking the web step.
  Kind: fix.
  Source: PRESS-0406/0417/0419 follow-up 2026-11-17.
  Lanes: Setup.

- ✅ [PRESS-0423] **A blank site has no way to add a Home page or a menu.**
  Surfaced by PRESS-0419. New page refuses the name index, and no
  screen creates a part, so a site set up without the starter cannot
  gain a Home page or a menu through Pressless. PRESS-0419 now leaves
  both off a blank site's checklist rather than show steps that cannot
  be done.
  User decision 2026-11-17: 1.1.0, not a blocker for 1.0.1.
  Shipped 2026-11-18. Found on the way: a blank site could not
  preview or publish anything, since the Builder required all three
  parts; a missing part now fills as nothing, and a missing header
  holds the menu alone. Add a Home page and Add a menu are on the
  Pages screen; Home's first press puts it first in the menu; the
  checklist shows Home and the menu to do on a blank site.
  PRESS-0008, PRESS-0012, PRESS-0126 and PRESS-0195 amended.
  **Layman:** On a site started blank, you can add a home page and a menu.
  Kind: feature.
  Source: PRESS-0406/0417/0419 follow-up 2026-11-17.
  Lanes: Editor.

- ✅ [PRESS-0424] **An AI-asked publish and the writer's own screen word an unforeseen failure differently.**
  Surfaced by PRESS-0417. Every screen passes publishing=False to
  publishing.press_failure ("site unchanged"), as PRESS-0013, 0015 and
  0172 set, since the Publisher raises OutcomeUnknown itself where an
  upload may be unknown. The AI door passes True ("site unknown"), and
  test_a_failed_publish_is_unknown_to_the_ai_app_too pins it.
  Recommendation: the door follows the specs, like the screens.
  Shipped 2026-11-17, as recommended: the AI door calls
  publishing.press_failure as the screens do, so an unforeseen failure
  says "site unchanged" and OutcomeUnknown still says "unknown"
  (test_a_failed_publish_reads_as_on_the_writers_screen, which replaces
  the old test). The unused publishing keyword is gone. PRESS-0337
  §§ 4.6 and 10 amended. Full suite 2455 passed, 27 skipped.
  **Layman:** An AI app tells you the same thing about a failed publish as Pressless's own screen does.
  Kind: fix.
  Source: PRESS-0406/0417/0419 follow-up 2026-11-17.
  Lanes: AI helper, Publishing.

- ✅ [PRESS-0425] **A saved site file drops the imported-site marker.**
  Surfaced by PRESS-0422. Its marker lives at import/unpublished, and a
  saved site file leaves import/ out, so an imported site saved to a
  file before its first publish and opened elsewhere ticks the web step.
  Carry the marker in the site file, or keep it where the file reaches.
  Shipped 2026-11-17, 44f4bc4..8400145. The marker moved out of import/
  to import-unpublished, a top-level name in sites.SITE_NAMES, so a saved
  site file keeps it. No release ever wrote the old place (PRESS-0422 is
  unreleased), so nothing migrates. test_sitefile's
  test_an_imported_site_stays_unpublished_in_its_file red, then green.
  PRESS-0126 § 4.4 and PRESS-0224's KEPT list amended. Full suite 2456
  passed, 27 skipped; ruff clean.
  **Layman:** A site you bring in and move to another computer before publishing still waits for its first publish.
  Kind: fix.
  Source: PRESS-0422 follow-up 2026-11-17.
  Lanes: Setup.

- ✅ [PRESS-0426] **A picture whose caption holds a character reference other than &amp;, &lt; or &gt; opens as code.**
  Found by the owed browser check of PRESS-0373's caption field.
  blocks.read keeps a picture section only where its figcaption's
  character references are &amp;, &lt; or &gt;; "Jerry&#8217;s",
  "&rsquo;", "&quot;" and "caf&eacute;" each make it a code section.
  WordPress's published pages write curly apostrophes as &#8217;;
  whether an import (WordPress export, folder or fetch) brings such a
  caption in is unverified, and is the first thing to check. The caption field already reads every
  reference (DOMParser). Weigh: accept any reference in the reader, or
  have the import write the characters themselves.
  Fixed 2026-11-18 (5ac53c9). Wider than captions: text, headings,
  picture descriptions and buttons too. No import produces one; typing
  one in the code view does. The reader now accepts it and keeps its
  bytes (PRESS-0215 § 4.3 step 2, INV-2 amended).
  **Layman:** A picture whose caption has a curly apostrophe or quote written as a code may open as code in the page editor instead of as a picture.
  Kind: fix.
  Source: PRESS-0373 browser check 2026-11-17.
  Lanes: Editor.

- ✅ [PRESS-0427] **A stop while a restart waits for a save skips the old Face's stop steps.**
  Found by PRESS-0204's review round. _serve_once's restart path
  waits for editor.LOCK, then calls served.stop() inside the lock. An
  interrupt there (Ctrl+C, a closed console, the tray's Stop) leaves
  before served.stop() runs, so the old Face's at_stop steps never run:
  the AI helper's door file stays behind, for one. Measured with the
  .venv Python: _thread.interrupt_main() does not break a blocked
  Lock.acquire; the KeyboardInterrupt lands once the lock is free,
  inside the with block, before served.stop(). A real SIGINT breaks the
  acquire itself and skips the stop the same way. Predates the tray.
  Shipped 2026-11-18, fdf280a. A stop arriving during the restart's
  wait is a plain stop: _serve_once stops the Face at once, then lets
  the interrupt go on. Test:
  test_a_stop_while_a_restart_waits_still_stops_the_face, red before
  the fix. PRESS-0013 § 4.5 step 6 already says a plain stop does not
  wait, so no spec changed.
  **Layman:** Stopping Pressless just as it restarts still tidies up properly.
  Kind: review-fix.
  Source: review-contract-2026-11-18 (PRESS-0204's round).
  Lanes: Launcher.

- ✅ [PRESS-0204] **A tray icon to control Pressless when the browser is closed.**
  Asked for by the user 2026-10-02 ("perhaps"). Today, once the
  browser is closed the only way back is the console window, and the
  opening link is spent, so reopening means a restart. A tray icon would
  offer open, restart and quit. Must work on Windows and Linux (Windows
  parity is the priority), and adds a dependency and packaging work.
  Restart shares its mechanism with PRESS-0203. Hidden under PRESS-0205.
  Recommendation for the user (2026-10-02), not yet asked: leave the tray
  icon until after 1.0. Why: it adds a dependency and packaging work on
  both systems, the user called it a "perhaps", and PRESS-0203's Restart
  covers the most common need.
  Settled 2026-10-03: the user said to go ahead with the
  recommendations. The tray icon waits until after 1.0; moved to 1.2.0
  on 2026-11-11.
  Started 2026-11-18, every 1.1.0 item left being parked. Spec:
  docs/specs/PRESS-0204-tray-icon.md. Own code on both systems, no new
  library: ctypes on Windows, a StatusNotifierItem over jeepney (already
  shipped via keyring) on Linux. Open re-arms the one-use link
  (PRESS-0011 § 4.5), so the spec is gated by review-contract.
  2026-11-18: review-contract, one cold round (two lanes), 540527e.
  Six verified findings fixed, one dismissed; spec now accepted.
  Log: docs/reviews/PRESS-0204-tray-icon-loop-log.md. Unrunnable
  here: the Windows half (§ 4.5, INV-5) and a real tray click; the
  build and § 7's hand check are their reader. Open, pre-existing:
  an interrupt during a restart's wait for editor.LOCK skips the old
  Face's stop(). Measured: interrupt_main lands only once the lock is
  free. By reading: Ctrl+C has the same gap today.
  2026-11-18: built in faf98fa. INV-1 to INV-6 tested, each seen
  to fail by mutation first; INV-5 on the box. CI green on both
  runners: ubuntu-latest has dbus-daemon and ran INV-4's tests.
  Real Plasma 6 listed the item and dropped it on close.
  Owed at the next release: § 7's by-hand check from the built
  bundles on Linux and the box (icon shows; Open after the browser
  closed; Restart; Stop), and INV-7's clean-room --self-check.
  § 7 passed 2026-11-21 on the 1.1.0 draft: by the user on Plasma, and
  on the Windows box by a helper driving the icon from desktop tasks. On
  the box Restart kept the same process and opened a fresh tab on a new
  port; the tray menu closes within a couple of seconds under automation.
  **Layman:** A small Pressless icon by the clock: open the page again, restart, or quit, even after you have closed the browser.
  Kind: feature.
  Source: user request 2026-10-02.
  Lanes: Launcher, Package.

- ✅ [PRESS-0205] **No tray icon when the local web-server manager runs Pressless.**
  Asked for by the user 2026-10-02. LWSM (the user's local web-server
  manager) manages every app that runs a web server: start, stop,
  restart, and open the page in the browser of choice. Where LWSM runs
  Pressless, PRESS-0204's tray icon must not show. How Pressless tells is
  open: LWSM sets PORT in the environment it starts Pressless with
  (PRESS-0202 records its contract), which is one candidate signal.
  Depends on PRESS-0204.
  Scope (user, 2026-10-03): LWSM looks set to be a Linux-only app, so
  this item applies on Linux only. On Windows the tray icon always shows
  as PRESS-0204 has it, and the check need not run there.
  2026-11-18: built in 8cddc78, no spec (one subsystem, cheap to
  redo). The signal is LWSM's own: LWSM_MANAGED=1, set by its
  supervisor for every app it starts (its ADR-0006), not PORT, which
  other tools set too. Only exactly "1" counts, on Linux only; the hint
  gates the icon and nothing else. tests/test_tray.py covers set, unset,
  "0", "true" and Windows; three hand mutations each killed. Seen on
  Plasma 6 with run.sh: with the hint, no tray item and the log line
  "the tray icon is left to the local web-server manager"; without it,
  the item appears and goes on stop.
  **Layman:** When your web-server manager is looking after Pressless, Pressless hides its own tray icon, because the manager already starts, stops and opens it.
  Kind: feature.
  Source: user request 2026-10-02.
  Lanes: Launcher.

- ✅ [PRESS-0241] **Pressless speaks more languages than English.**
  The user, 2026-10-07, asked whether the app has multilanguage
  support. It has none: every screen's words are English strings in the
  Python modules and the page scripts, with no translation layer. Still
  to settle with the user: which languages first, whether the published
  site's own words (the starter pages, dates) are in scope or only the
  app's screens, and how a language is chosen. Touches every screen, so
  it needs a spec before building.
  Timing (2026-10-07, the user): the languages come after 1.0.0;
  the prep comes before it, as PRESS-0242 in 1.0.0.
  User 2026-10-08: when translating, use Chrome and Gemini to help
  settle the right wording.
  Decided by the user 2026-10-08: Pressless picks the computer's
  language at startup and switches to it; where it has no translation
  for that language it uses English; where the language cannot be told
  it offers a list of languages to choose from. The sample pages are
  translated too. PRESS-0242's words.use() is the hook
  (docs/specs/PRESS-0242-screen-words.md).
  Left for this item by PRESS-0242 (2026-10-08): month and day names
  on the list and the dashboard still come from strftime's %b and %a,
  so they stay English; the app's pages and the starter pages say
  lang="en"; template file names (poem, lyric, photograph, journal)
  and the shortcut's file names stay English, being file names.
  tests/test_words.py's INV-2 test lets the month and day names
  through until then.
  Decided by the user 2026-11-18: the first languages are Spanish,
  Afrikaans, French and German. Each website has its own language
  setting for its published words (dates, lang=""); it starts as the
  computer's language and the writer can change it in Settings. The
  app's screens still follow the computer's language.
  Spec accepted 2026-11-18 after its one review round (review-contract,
  two lanes): 11 verified findings fixed in a7d6a4e, 1 dismissed; no
  deferred tail. The fixes were read by no lane; the build is the next
  reader. Log: docs/reviews/PRESS-0241-more-languages-loop-log.md.
  2026-11-20: § 4.6's machinery built in 7a70674, with no language
  file yet; gate green on Linux (archive tests included) and the Windows
  box. tests/test_words.py's INV-2 test no longer lets month and day
  names through. Next: one commit per language (table, manual, captions),
  each made with scripts/translations.py and checked with Gemini.
  2026-11-20: Spanish (223e927), Afrikaans (0784490), French (160dfe0)
  and German (9be942f) committed: table, manual and captions each, read
  by hand before committing. Left before shipping: Gemini's second
  opinion on all four (FreeLLMAPI's Gemini routes were out of credits;
  brief in the session scratchpad, translate/BRIEF.md), and a by-hand
  look in the browser that each fits its screens.
  2026-11-20: fit check, scripted in the session scratchpad
  (translate/fit-check.py): every screen a link reaches (34), in all
  five languages, at 1280x800 and 760x900, in Chrome. No sideways
  scroll, no text cut off by its box, no control wrapping where the
  English one does not. The probe was proven on a planted case of
  each. Not covered: boxes a button opens. Gemini still out of
  credits (about 15 hours to reset).
  2026-11-20: box check (translate/dialog-check.py in the session
  scratchpad): every box a reached screen holds, opened, plus the
  script-built publish-plan and failure boxes, in all five languages at
  both sizes, in Chrome. None wider than the window, none cut off, no
  button or heading wrapping where the English one does not. The probe
  was proven on a planted case of each. Not covered: boxes on a
  wizard's later steps. Gemini still out of credits (about 14 hours).
  2026-11-20: Gemini (web, in Chrome) second opinion done for es, af
  and fr — table, manual and captions — and committed per language.
  German: done 2026-11-21 (table, manual and captions; last commit
  a8a7267). Gemini's renames of manual button names were declined: the
  manual names buttons as the app labels them. Fit and box checks
  re-run on 2026-11-21 after Gemini's wording: 34 screens, 46 boxes,
  all five languages, both sizes, nothing to look at. (Run them with
  the system python3: the repository's .venv has no Playwright.) Real
  defects it surfaced: de "Startseite" for starter site; de and fr
  doubled or wrong article before the dashboard window phrase; es and
  fr undo counts in the wrong gender; af "pers" for pressing ordinary
  buttons.
  Shipped 2026-11-21: es, af, fr and de done, with Gemini's second
  opinion; translations.py --report says every language is up to date,
  and the fit and box checks pass. Releases in 1.1.0, which swapped places
  with the music figures (user, 2026-11-21).
  **Layman:** You can use Pressless in your own language, not only English.
  Kind: feature.
  Source: user-request-2026-10-07.
  Lanes: Face, Editor, Setup.

## 1.2.0 — it carries on where you were

No new sign. Pressless comes back in the same tab after an update or a
restart, shows that it is working and how far a long job has got, and
starts the way the local web-server manager asks.

- ✅ [PRESS-0428] **After an update or a restart, Pressless comes back in the tab it was in.**
  The user, 2026-11-21, during the real 1.0.2 to 1.1.0 update on
  Linux: the update opened a new tab, and the user would like it to stay
  in the same one. Today every start opens a fresh tab on a new port with
  a one-use link (PRESS-0203, PRESS-0013 § 4.5 step 6), so the old tab is
  left behind; the tray's Restart does the same. Open for the design: how
  the old tab learns the new address and gets a session without weakening
  the one-use link, and what happens when that tab is already closed.
  Touches the Face, the launcher and the updater, and the link's security,
  so check spec-format.md § 1 before building.
  2026-11-22: spec docs/specs/PRESS-0428-same-tab-after-restart.md
  accepted after its one review loop; both verified findings fixed, and
  those fixes were read by no lane. Opening another site now hands
  nothing over (§ 3 decision 5). Two Windows questions this machine
  could not run, for the build to settle on the Windows box: whether a
  bind with SO_REUSEADDR succeeds on a port another program holds (§ 4.1's
  "held" rows), and whether the batch file started with UseShellExecute
  inherits the helper's PRESSLESS_RESUME (§ 4.3).
  2026-11-22: built from the spec. INV-1 to INV-7 and INV-9 written first,
  seen red, then green; each "Breaks when" mutation turns its test red.
  INV-8's row in scripts/by-hand-browser-checks.py passes in headless
  Chrome. Owed before shipping: the two Windows questions above, on the
  box, which was off. The probe is in the session scratchpad (box-0428).
  Windows checked on the box 2026-11-23 with the gate's portable
  Python: a held port is refused (winerror 10013) whether this program
  or another holds it; a closed Face's port rebinds at once; the
  helper's batch file sees PRESSLESS_RESUME. windows-gate.sh passed.
  **Layman:** After Pressless updates or restarts, it carries on in the same browser tab instead of opening a new one.
  Kind: ux.
  Source: user-request-2026-11-21.
  Lanes: Face, Launcher, Updates.

- ✅ [PRESS-0429] **Setup cannot be left half-done from the top bar.**
  A first-time user clicked the top bar while setup was working and
  found no way back. While the open site has no settings, the bar's
  links are locked; Sites stays where another site exists; Help and
  More's pages open in a new tab. Step 5's words now say a site
  already on the web stays as it is.
  **Layman:** While a site is being set up, the top buttons are greyed out, and Help opens in a new tab, so nobody gets lost mid-setup.
  Kind: ux.
  Source: user-2026-11-21.
  Lanes: face.

- ✅ [PRESS-0430] **The practice copy says it never publishes, not "check your internet".**
  The practice copy refuses every connection on purpose, but the
  screen shows the Publisher's Unreachable words, which send the
  reader to check their connection.
  Shipped 2026-11-22: scripts/practice.py's reword() points every
  service's Unreachable sentence (GitHub, Google, YouTube) at the
  practice copy's own English words. The shipped program is unchanged.
  Release note (1.2.0): no CHANGELOG entry -- only the practice copy
  changed.
  **Layman:** Pressing Publish in the practice copy says it is a practice copy, instead of blaming your internet.
  Kind: ux.
  Source: user-2026-11-21.
  Lanes: face.

- ✅ [PRESS-0431] **A launch from the local web-server manager uses the port it sets.**
  The released program picks its own port, so the manager shows the
  wrong one. Honour PORT where it is set; a port in use is told
  plainly. The user wants the manager to run the released AppImage,
  to see what a new user sees; run.sh then points at it.
  Shipped 2026-11-22: the launcher serves the port PRESSLESS_PORT
  names, restarts included, and says so plainly where it is held. A bare
  PORT is never read (PRESS-0011 § 8). run.sh runs the program the
  machine-local ants.pressless.runProgram key names, passing the
  manager's PORT as PRESSLESS_PORT; unset, it runs the practice copy.
  Setting the key is the user's step (docs/working-here.md).
  **Layman:** When the web-server manager starts Pressless, Pressless uses the address the manager expects.
  Kind: feature.
  Source: user-2026-11-21.
  Lanes: core.

- ✅ [PRESS-0432] **Pressless opens in the browser the web-server manager names.**
  Pressless must open its own one-use link, so it cannot leave the
  opening to the manager. Asked the manager's session to pass the
  chosen browser as BROWSER, which webbrowser.open honours. Check a
  packaged build honours it too: the manager's notes say one
  project's frozen build ignored BROWSER.
  2026-11-21, from the web-server manager's session: LWSM-1586 sets
  BROWSER to the chosen browser's command with %s for the address,
  and leaves it unset where none is chosen or it is not installed.
  Untested against Pressless's frozen build; needs an LWSM release.
  Shipped 2026-11-22, no code needed: the launcher opens its link
  with webbrowser.open, which reads BROWSER. Measured against the
  released 1.1.1 AppImage: with BROWSER="<recorder> %s", the recorder
  received the /setup one-use link. The hand check in Brave belongs to
  LWSM-1586 and waits on an LWSM release.
  Release note (1.2.0): no CHANGELOG entry -- no code changed.
  **Layman:** Pressless opens in the browser you picked in the web-server manager, not always the system default.
  Kind: feature.
  Source: user-2026-11-21.
  Lanes: core.

- ✅ [PRESS-0433] **Setup's step 5 shows progress while it reads an existing site.**
  A first-time user with an existing GitHub Pages site saw step 5
  sit on "Waiting for 127.0.0.1" and gave up. check_pages reads a
  root that holds a site through takein.look or look_folder, which
  fetch the whole repository one blob request at a time inside the
  POST, with nothing on screen. Confirm the cause from the user's
  pressless.log first; then show the step working, with a count.
  Done through PRESS-0435: step 5's reads report a count. The
  user's pressless.log was not read; the cause is from the code.
  **Layman:** When setup reads a site you already have on GitHub, it shows how far it has got instead of looking frozen.
  Kind: fix.
  Source: user-2026-11-21.
  Lanes: setup, face.

- ✅ [PRESS-0434] **Every button that sends something shows it is working, at once.**
  User, 2026-11-21: people think nothing is happening unless told,
  and this holds site-wide. The page frame marks a pressed submit
  button as working and unpressable, and says at the top that
  Pressless is working and it can take a while.
  Checked in headless Chrome and Firefox against a slow page: note at
  once, button off, form still sends, slow link says Opening, downloads
  quiet, Back clears it. Screens whose own scripts send without leaving
  the page keep their own lines; PRESS-0435 goes through them.
  PRESS-0435 covers the screens whose scripts send without leaving
  the page.
  **Layman:** Press any button that does something and Pressless says straight away that it is working on it.
  Kind: ux.
  Source: user-2026-11-21.
  Lanes: face.

- ✅ [PRESS-0435] **Long jobs show how far they have got.**
  A count or step name for each job that can run minutes: reading an
  existing site in setup (PRESS-0433), publishing, importing, undo and
  restore, saving and opening a site file. Spans several parts, so it
  gets a spec first.
  User, 2026-11-21: show a progress bar for how far a download has got,
  or at least that it is downloading and how much has come so far.
  Anything that tells the user what is happening.
  User, 2026-11-21: no release until this is in. The friend testing a
  first setup tests rarely (hours between offer and test), so the next
  release must carry the progress bar, starting with setup step 5.
  Built from docs/specs/PRESS-0435-long-job-progress.md. Every POST
  holds a record; the fetch, publish, crawl and site-file loops report
  into it, and the note asks GET /progress each second. Checked in
  headless Chrome and Firefox (scripts/by-hand-browser-checks.py): the
  count fills while a form waits, the note keeps its box, a quick
  script POST never shows it.
  **Layman:** Long jobs such as publishing or reading your site show a running count, so you can see them moving.
  Kind: ux.
  Source: user-2026-11-21.
  Lanes: face, setup, publishing, import.

- ✅ [PRESS-0436] **One button sends the log to the developer, privately.**
  User, 2026-11-21: never ask people for log files; most are not good
  with computers. One button, on failure pages and Report a problem,
  shows in plain words what goes and where, then sends pressless.log
  and pressless.log.1, and shows a short reference to quote.
  Destination, user's choice: an issue in a private GitHub repository.
  A key in the app would let anyone read every log, so a small relay
  holds it; the user sets the relay up once (automate it or give
  steps). Owes the privacy policy text on the Hub, and a spec: new
  outside service, and it sends personal data.
  Spec gated 2026-11-21: review-contract, one round (the user's
  budget for a new spec), two lanes. Nine verified findings fixed in
  a5f4be1, none deferred. Status accepted; ready to build.
  Shipped 2026-11-21 (b6a51ef, 3c59109). Relay live at
  pressless-logs.pressless-logs.workers.dev; App "Pressless log relay"
  installed on pressless-logs alone. Live checks: G97EB6 (setup) and
  BRN8FC (sendlog.send) both arrived intact.
  **Layman:** When something goes wrong, press one button and Pressless sends its log privately, so nobody has to hunt for files.
  Kind: feature.
  Source: user-2026-11-21.
  Lanes: face, report.

- ✅ [PRESS-0437] **The publisher's memory test cannot fail from another test's thread.**
  tests/test_publisher.py::test_a_publish_holds_one_file_at_a_time
  failed once in a full gate run on 2026-11-21 (peak 9.0 MiB against
  its 8 MiB bound), under --randomly-seed=3274378973. The same seed
  then passed in full, and the test passed alone three times.
  tracemalloc counts every thread, so a background thread left by an
  earlier test can lift the peak. Measure the publish's own
  allocations, or wait for other threads, so only a real regression
  fails it.
  Shipped 2026-11-22: the publish is measured in a fresh process. Under the
  failing seed no other thread was alive at the test's start, and the
  publish alone peaks at 5.36 MiB every time, so the 9.0 MiB came from
  something else running during it. A thread allocating 4 MiB fails the
  old test and not the new one; a publisher keeping every file's bytes
  still fails it (24.4 MiB).
  Release note (1.2.0): no CHANGELOG entry -- a test only.
  **Layman:** A test that measures memory sometimes fails by chance; make it measure only what it means to.
  Kind: test.
  Source: gate-run-2026-11-21.

- ✅ [PRESS-0438] **Send my log's box says a log can hold Google's error message.**
  sendlog.holds lists what a log holds but not Google's own error
  text, which face.fail records through insights.detail (up to
  DETAIL_LIMIT characters) when Analytics, YouTube or the Google
  sign-in refuses a request; it can name the Analytics property or
  channel. The Hub's privacy policy was told this on 2026-11-21. Add
  it to sendlog.holds in all five languages, so the consent box and
  the policy agree.
  Shipped 2026-11-22: English and all four translations, and the
  PRESS-0436 spec's list.
  **Layman:** The Send my log box will mention that a log can hold Google's short error message, as the privacy policy now does.
  Kind: fix.
  Source: hub-question-2026-11-21.

- ✅ [PRESS-0439] **The leak sweep matches a line's text, never its location.**
  Found by PRESS-0428's review, 2026-11-22: --sweep and the commit
  and ref surfaces tag each line with its location, then match the
  pattern against the whole line, so a location ending in digits could
  complete a pattern with the text after it. A false alarm on a clean
  review packet. The tree and history surfaces match text only.
  Shipped 2026-11-22: matching() searches the text column alone and
  returns the whole tagged lines, so a location can never complete a
  match. tests/test_local_ci.py::test_a_location_never_completes_a_match
  was red before, green after; every surface swept clean.
  Release note (1.2.0): no CHANGELOG entry -- the gate only.
  **Layman:** The check that keeps the writer's name out of this public project no longer raises false alarms because of a line number.
  Kind: review-fix.
  Source: review-contract-2026-11-22.
  Lanes: gate.

## 1.2.1 — the 2026-11-23 review's fixes

Every valid finding of the review of the code changed since 1.0.0-4: review-code, review-code --performance, review-tests, review-readability and verify-delivery. Filed by subject, and fixed before 1.3.0's work starts. The review records stay outside this public repository, in the gitignored local-archive/reviews/.

- ✅ [PRESS-0440] **Second-round review fixes: the Face core (server, log, themes, progress).**
  Subject 01. Review types: Codebase, Test.
  Findings: review-code lane-01, review-readability lane-01, and the
  performance and test reviews' findings on these files and their tests.
  Worst: a page written over itself with document.write declares the
  page script's top-level const and let twice, so its controls may
  stop (review-code HIGH, read not run: prove it in a browser first).
  Untested: Face.setting_up's site_folder branch, after_restart.
  Shipped 2026-11-23, f724b6f..834ce98 (merged 3b8e00b). 32 findings: 23
  fixed, 3 queued (PRESS-0468, PRESS-0469, PRESS-0470), 6 dismissed. The
  document.write HIGH reproduced in headless Chrome ("Identifier
  'sendFetch' has already been declared") and is fixed: a page written
  over a Face page keeps its buttons, with a node test running the script
  twice. A choice saved over an unreadable file keeps the others; every
  answer shares one set of headers; the last-resort answer cannot fail
  silently. PRESS-0003, PRESS-0011, PRESS-0435 and design.md § Logging
  amended. Full suite 2567 passed, 28 skipped.
  Ledger: local-archive/reviews/2026-11-23/close-findings/01.json.
  **Layman:** Bug fixes and tidy-ups in the part of Pressless that serves its screens to your browser.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Face.

- ✅ [PRESS-0441] **Second-round review fixes: the entry editor and the Files screen.**
  Subject 02. Review types: Codebase, Test.
  Findings: review-code lane-02, review-readability lane-02, and the
  performance and test reviews' findings on these files and their tests.
  Worst: tests/test_editor.py's press test asserts a bare string in its
  go case, so that case checks nothing (review-tests HIGH).
  Shipped 2026-11-23, ec75e5c..c539ae7 (merged a2bd19b). 31 findings: 25
  fixed, 3 queued (PRESS-0476 to PRESS-0478), 3 dismissed. The press
  test's go case now checks what it posts (the review-tests HIGH), red
  with the path changed. The visual view keeps saving after a removal, an
  Add on a failed preview, or a marks box saved as several blocks. Files
  sizes read 1.0 MB at 999,500 bytes, with the language's decimal mark;
  a half-written photograph is not listed; uploads say what they add.
  PRESS-0346 § 4.5 amended. Full suite 2630 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/02.json.
  **Layman:** Bug fixes and tidy-ups in the screen where you write an entry, and in the Files screen.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Editor.

- ✅ [PRESS-0442] **Second-round review fixes: the page editor and the menu.**
  Subject 03. Review types: Codebase, Test.
  Findings: review-code lane-03, review-readability lane-03, and the
  performance and test reviews' findings on these files and their tests.
  Shipped 2026-11-23, 32a7d83..9ba38bd (merged 4123778). 30 findings: 27
  fixed, 1 queued (PRESS-0479), 2 dismissed (duplicates closed by
  PRESS-0441). No move or Remove leaves a row, question or menu the save
  refuses, which used to stop all saving silently. An unknown Remove or
  Rename stops saving to the gone page and says so. A build note moves no
  control; the panel's fixed controls sit above the changing fields. A
  menu link's href is read as its own attribute. The code view repaints
  faster and finds a script's end correctly. PRESS-0260, 0216, 0195 and
  0197 amended. Full suite 2666 passed; ruff clean. Sweep found
  PRESS-0480. Ledger: local-archive/reviews/2026-11-23/close-findings/03.json.
  **Layman:** Bug fixes and tidy-ups in the editor for pages, the header, the footer and the menu.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Editor.

- ✅ [PRESS-0443] **Second-round review fixes: blocks, the look and templates.**
  Subject 04. Review types: Codebase, Test.
  Findings: review-code lane-04, review-readability lane-04, and the
  performance and test reviews' findings on these files and their tests.
  Shipped 2026-11-23, 3b31ce4..6755eb1 (merged 20fdd04). 18 findings: 15
  fixed, 2 queued (PRESS-0481, PRESS-0482), 1 dismissed (#look-status
  keeps its height). Columns sit side by side on a wide screen and a
  button looks like one, on every layout, once a look is saved again. A
  countdown in a far or mistyped year saves as typed. Contrast ratios use
  the language's decimal mark, from one words.decimal. One line-end rule,
  marks.unix_line_ends, replaces eight copies. PRESS-0215, 0217, 0196,
  0017 and design.md amended. Full suite 2652 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/04.json.
  **Layman:** Bug fixes and tidy-ups in ready-made sections, the site's look and the entry templates.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Builder.

- ✅ [PRESS-0444] **Second-round review fixes: marks and the builder.**
  Subject 05. Review types: Codebase, Test.
  Findings: review-code lane-05, review-readability lane-05, and the
  performance and test reviews' findings on these files and their tests.
  Among them: GIF frames held in memory without a bound.
  Shipped 2026-11-23, 31e573a..ea82350 (merged 0c4c181). 34 findings: 24
  fixed, 0 queued, 10 dismissed (each with its reason in the ledger). Marks
  reads a reference alike in alt, href and words, so archived captions and
  &amp; links work; a site's own counting code, sharing picture and icon
  are found as real tags; long GIFs shrink frame by frame; placeholders
  fill in one pass; a long run of spaces no longer stalls the caption
  pattern (measured 1.6 s before). Every language's cheat sheet is tested.
  PRESS-0004, 0008, 0199, 0213 and 0227 amended. Full suite 2675 passed;
  ruff clean. Ledger: local-archive/reviews/2026-11-23/close-findings/05.json.
  **Layman:** Bug fixes and tidy-ups in how your writing becomes the finished website.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Builder.

- ✅ [PRESS-0445] **Second-round review fixes: the Store and Undo.**
  Subject 06. Review types: Codebase, Test.
  Findings: review-code lane-06, review-readability lane-06, and the
  performance and test reviews' findings on these files and their tests.
  Among them: copy_to_bin never syncs the bin folder (a gap in
  PRESS-0376's fix).
  Shipped 2026-11-23, ca00bf0..fd1152e (merged 0db32e7). 26 findings: 19
  fixed, 0 queued, 7 dismissed (duplicates, a lock PRESS-0023 § 4.11
  already holds, PRESS-0196 § 4.7's binning, two measured-small scans,
  one kept test). The bin syncs the folders it creates; a write finishes a
  cut-short move; Undo marks a demotion first, so a second Undo settles an
  interrupted one; a kept version drops Replaces; an empty description is
  allowed. PRESS-0005 and PRESS-0015 amended. Full suite 2638 passed, no
  warning; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/06.json.
  **Layman:** Bug fixes and tidy-ups in how Pressless keeps your site's files and steps back a publish.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Store.

- ✅ [PRESS-0446] **Second-round review fixes: publishing.**
  Subject 07. Review types: Codebase, Test.
  Findings: review-code lane-07, review-readability lane-07, and the
  performance and test reviews' findings on these files and their tests.
  Among them: tests that make symlinks without _require_symlinks.
  Also from verify-delivery's headless drive (2026-11-23): a site started
  blank cannot publish its first page, against 1.1.0's "A site started
  blank can publish its pages" (PRESS-0423). publishing._guard refuses
  with NothingToPublish: the journal stays on after a blank setup, no
  entry exists, and the site folder was never built into. The suite
  misses it because test_pages' blank-site test seeds a published entry.
  Shipped 2026-11-23, 8dca784..4f77eec (merged 6197766). 33 findings: 25
  fixed, 2 queued (PRESS-0471, PRESS-0472), 6 dismissed; review-code
  lane-07's open questions are PRESS-0474. A site started blank publishes
  its first page: _guard reads the repository when the site folder was
  never built into, and still refuses where an entry page is there. A lost
  takeover build is asked for again; a stuck marker is a notice; redirected
  writes are reported as a moved repository. design.md, PRESS-0009, 0013,
  0235, 0333, 0337, 0345 and 0001 amended. Full suite 2604 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/07.json.
  **Layman:** Bug fixes and tidy-ups in sending your site to GitHub.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Publisher.

- ✅ [PRESS-0447] **Second-round review fixes: setup, settings and the key store.**
  Subject 08. Review types: Codebase, Test.
  Findings: review-code lane-08, review-readability lane-08, and the
  performance and test reviews' findings on these files and their tests.
  Worst: the versioned-JSON reader exists twice, in settings and in
  credentials, and past fixes had to land in each (readability HIGH).
  Shipped 2026-11-23, bcf04f6..de8bbd6 (merged b06c1f1), plus a0b53e5.
  23 findings: 22 fixed, 0 queued, 1 dismissed (continue_as's keyring
  round trip is its designed check). Settings and Credentials read through
  one shared reader in safe_write, keeping every earlier refusal; a test
  checks each at all five reads and writes. A Settings save keeps what
  other screens saved meanwhile; a foreign settings file opens setup from
  any section; a file that is not an ordinary file is refused. PRESS-0001,
  PRESS-0002 and PRESS-0021 amended. Full suite 2594 passed, 28 skipped.
  Ledger: local-archive/reviews/2026-11-23/close-findings/08.json.
  **Layman:** Bug fixes and tidy-ups in first-run setup, Settings and where the publishing key is kept.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Setup.

- ✅ [PRESS-0448] **Second-round review fixes: sign-in, take-in and your own address.**
  Subject 09. Review types: Codebase, Test.
  Findings: review-code lane-09, review-readability lane-09, and the
  performance and test reviews' findings on these files and their tests.
  Shipped 2026-11-23, 3c973c2..6572d24 (merged 7a3aa77). 34 findings: 27
  fixed, 0 queued, 7 dismissed (each reasoned in the ledger). Google: a
  non-ASCII return address gets 403; a failed Settings save puts the old
  sign-in back. GitHub: installations are paged past 100; a failed save is
  shown as Settings'. Take-in checks the Store is still empty before it
  writes, and a close mid-download downloads again. The domain wizard
  takes other alphabets' full stops and hints at the xn-- form.
  PRESS-0122, 0231, 0218 and 0333 amended. Full suite 2693 passed; ruff
  clean. Ledger: local-archive/reviews/2026-11-23/close-findings/09.json.
  **Layman:** Bug fixes and tidy-ups in signing in to GitHub and Google, bringing a GitHub site in, and custom addresses.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Setup.

- ✅ [PRESS-0449] **Second-round review fixes: Insights, Your site and usage reports.**
  Subject 10. Review types: Codebase, Test.
  Findings: review-code lane-10, review-readability lane-10, and the
  performance and test reviews' findings on these files and their tests.
  Shipped 2026-11-23, 902c3e6..1955fdc (merged 7046587). 27 findings: 25
  fixed, 0 queued, 2 dismissed (a measured 1.2 ms cache parse; logging a
  cache write would break design.md § Logging). Visitors asks Google for
  no token while its numbers are under an hour old, waits an hour after
  "too many requests", shows the sign-in-again link under kept numbers,
  ignores a damaged cache, and escapes the strip's end labels. The tile
  says when its figure was fetched. PRIVACY.md names the fixed value each
  report always carried. PRESS-0019 and PRESS-0353 amended. Full suite
  2699 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/10.json.
  **Layman:** Bug fixes and tidy-ups in visitor figures, the Your site screen and usage reports.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Insights.

- ✅ [PRESS-0450] **Second-round review fixes: updating and starting Pressless.**
  Subject 11. Review types: Codebase, Test.
  Findings: review-code lane-11, review-readability lane-11, and the
  performance and test reviews' findings on these files and their tests.
  Shipped 2026-11-23, 024aca8..2a8ce21 (merged 7de8a6e). 29 findings: 24
  fixed, 0 queued, 5 dismissed (two measured small, two closed by
  PRESS-0459's open_link, one reasoned in the ledger). A Restart or a site
  switch waits for an Update now under way; a Ctrl+C during the swap
  stops Pressless; a folder Pressless may not change gets its own
  NotWritable message; Windows unpacks through long paths and its batch
  file ends itself on one line (three new Windows tests passed on the
  box). Every PRESS-0023 signature, size and fingerprint check is
  untouched. PRESS-0023 amended. Full suite 2728 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/11.json.
  **Layman:** Bug fixes and tidy-ups in how Pressless starts, restarts and updates itself.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Updater.

- ✅ [PRESS-0451] **Second-round review fixes: the AI helper.**
  Subject 12. Review types: Codebase, Test.
  Findings: review-code lane-12, review-readability lane-12, and the
  performance and test reviews' findings on these files and their tests.
  Shipped 2026-11-23, b20af86..2458934 (merged e3d4341). 28 findings: 24
  fixed, 0 queued, 4 dismissed (two duplicates, the settings file's 0600
  is harmless, the 2 s poll is the spec's rate). The bridge sends nothing
  until the door proves its token, so a program left on the old port gets
  neither key nor content. One 300 s deadline and a 64 MiB reply cap per
  call; pings answered during a long plan; Pressless starts when the door
  file cannot be written; a request always ends; names in the box are
  quoted; a malformed call is refused in the writer's language. The proof
  relies on the Face running admits and call on one thread, which its
  tests lock. PRESS-0337 amended, new INV-15. Full suite 2762 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/12.json.
  **Layman:** Bug fixes and tidy-ups in the connection that lets an AI app work on your site.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Assistant.

- ✅ [PRESS-0452] **Second-round review fixes: several sites, site files and backups.**
  Subject 13. Review types: Codebase, Test.
  Findings: review-code lane-13, review-readability lane-13, and the
  performance and test reviews' findings on these files and their tests.
  Among them: a site file is zipped while a process-wide lock is held.
  Shipped 2026-11-23, 82a08ec (merged f873278). 30 findings: 30 fixed, 0
  queued, 0 dismissed. A site save or backup packs photographs and files
  outside the lock, through hard links where the drive allows, so saving
  and publishing no longer wait. Backups carry an install mark, so two
  installs sharing a folder keep each other's; older backups are left
  alone. A save leaving under 1 GiB free stops and writes nothing; a
  damaged settings.json is left out; a foreign site file cannot carry a
  takeover agreement; a stopped open is cleared at the next start; a
  removed site's number is never reused. PRESS-0224, 0223, 0212 and 0428
  amended. Full suite 2717 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/13.json.
  **Layman:** Bug fixes and tidy-ups in keeping several sites, saving a site as one file, and backups.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Sites.

- ✅ [PRESS-0453] **Second-round review fixes: the WordPress import.**
  Subject 14. Review types: Codebase, Test.
  Findings: review-code lane-14, review-readability lane-14, and the
  performance and test reviews' findings on these files and their tests.
  Shipped 2026-11-23, e872c79..8be45a8 (merged ac20bc1). 26 findings: 24
  fixed, 1 queued (PRESS-0483), 1 dismissed (the self-check's diff
  measured at 0.19-0.67 s on a 5,000-line body). The export reader bounds
  what an export can make it hold, attributes included; an unreadable
  encoding gets the usual message; a page's code is listed in the Report;
  a brace in a post's words never forms a mark; each moved file's line
  reaches the drive before the file moves; a failed media write is told.
  PRESS-0125 and PRESS-0007 amended. Full suite 2746 passed; ruff clean.
  Sweep found PRESS-0484.
  Ledger: local-archive/reviews/2026-11-23/close-findings/14.json.
  **Layman:** Bug fixes and tidy-ups in bringing a WordPress site in.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Import.

- ✅ [PRESS-0454] **Second-round review fixes: the folder import and downloads.**
  Subject 15. Review types: Codebase, Test.
  Findings: review-code lane-15, review-readability lane-15, and the
  performance and test reviews' findings on these files and their tests.
  Among them: a slow-dripping download is not bounded in time.
  Shipped 2026-11-23, 98df4c1 (merged cb4a8a4). 33 findings: 32 fixed, 1
  queued (into PRESS-0462: a folder bring scans each page about ten
  times). A slow-dripping download is cut at 30 minutes, handshake and
  headers included; a body cut short is not kept as whole; why a file was
  not fetched is in the screen's language; pages decode as a browser
  decodes them; a live site's <base href> is followed; a deep name is
  shortened; stylesheet media lists join correctly. Every own-network
  refusal still holds. PRESS-0210 and PRESS-0333 amended. Full suite 2798
  passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/15.json.
  **Layman:** Bug fixes and tidy-ups in bringing a folder of pages in, and copying an old site from the web.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Import.

- ✅ [PRESS-0455] **Second-round review fixes: likes and JPEG XL.**
  Subject 16. Review types: Codebase, Test.
  Findings: review-code lane-16, review-readability lane-16, and the
  performance and test reviews' findings on these files and their tests.
  Shipped 2026-11-23, 153f9b2..da9d717 (merged d4a93f0). 13 findings: 9
  fixed, 1 queued (PRESS-0485), 3 dismissed (reasoned in the ledger). A
  header split over jxlp boxes is joined before its size is read; the
  decoder's memory is capped (a data limit on Linux, a job object on
  Windows), so a many-frame animation is refused. Both refusals are
  proven. A refused folder is told; the size uses the language's decimal
  mark; the votes Check tells Google's limit apart and removes its test
  vote. PRESS-0275 (new INV-10) and PRESS-0211 amended. Real-decoder tests
  passed on Linux and the Windows box. Full suite 2798 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/16.json.
  **Layman:** Bug fixes and tidy-ups in Like buttons and JPEG XL photographs.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Builder.

- ✅ [PRESS-0456] **Second-round review fixes: screen words, the manual and languages.**
  Subject 17. Review types: Codebase, Test.
  Findings: review-code lane-17, review-readability lane-17, and the
  performance and test reviews' findings on these files and their tests.
  Worst: French shows "1 brouillon" for no drafts, because the English
  one-forms hard-code 1 and French uses the one form for 0 (review-code
  and readability HIGH, confirmed by running say_count).
  Shipped 2026-11-23, 3ec60a6..986b660 (merged bb732a2). 18 findings: 15
  fixed, 1 queued (PRESS-0467), 2 dismissed (a measured 0.08 ms call; use()
  switching no language is by design). Every counted one form carries its
  count, so French says "0 brouillon"; a test refuses a one form without
  {count}. Captions fall back with their own language's label; LANGUAGE's
  whole list is walked; the code and its table change in one step.
  PRESS-0241 §§ 4.2 and 4.3 amended. Full suite 2559 passed, 28 skipped.
  Ledger: local-archive/reviews/2026-11-23/close-findings/17.json.
  **Layman:** Bug fixes and tidy-ups in the screens' words, the manual and the other languages.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Words.

- ✅ [PRESS-0457] **Second-round review fixes: the gate, CI and packaging scripts.**
  Subject 18. Review types: Codebase, Test, Document.
  Findings: review-code lane-18, review-readability lane-18, and the test
  review's findings on test_local_ci, test_pre_commit and test_windows_gate.
  Worst: local-ci.sh and CLAUDE.md say no test reads a document, but
  test_sign_release reads CHANGELOG.md, so a CHANGELOG-only push skips
  the test that reads it (readability HIGH).
  Shipped 2026-11-23, 4cd728f..2cba94c (merged f1c079a). 24 findings: 21
  fixed, 1 queued (PRESS-0475), 2 dismissed as duplicates. docsGlob no
  longer matches CHANGELOG.md, so a push changing it runs the whole gate
  and the test that reads it; local-ci.sh's comments and CLAUDE.md say so.
  The leak sweep reads merge-only paths; the build stops on a cut-short
  flag list; hooks check renamed documents and blank-led messages; the
  Windows gate fails a box that never greets; ruff targets the required
  Python. PRESS-0022 amended. Full suite 2616 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/18.json.
  **Layman:** Fixes to the checks that run before every push and the scripts that build the downloads.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Pipeline.

- ✅ [PRESS-0458] **Second-round review fixes: the maintainer's scripts and by-hand checks.**
  Subject 19. Review types: Codebase, Test.
  Findings: review-code lane-19, review-readability lanes 19 and 19b, and
  the test review's findings on these scripts' tests.
  Shipped 2026-11-23, d2246fe..b3d1a57 (merged 644d9ff). 49 findings: 43
  fixed, 1 queued (PRESS-0486), 5 dismissed (two answered questions, three
  duplicates). The release scripts refuse in words through one shared
  helper; relay setup never replaces a kept App key and refuses a half-run
  setup; generators and the key maker write safely; a translation saves
  whole or not at all; the media kit removes only its own folder; the
  browser checks name their rows, wait honestly, and now really check
  /usage and /about. PRESS-0436 and PRESS-0241 amended. Full suite 2830
  passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/19.json.
  **Layman:** Fixes to the tools the maintainer runs by hand, such as release signing and the browser checks.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Pipeline.

- ✅ [PRESS-0459] **Second-round review fixes: the tray icon, Send my log and the relay.**
  Subject 20. Review types: Codebase, Test, Document.
  Findings: review-code lanes 20 and 21, review-readability lane-20, and
  the test review's findings on these files' tests and relay/test.
  Worst: a sendlog test stays green when the note carries raw log text
  (review-tests, HIGH by mutation). PRIVACY.md still says Pressless sends
  its makers nothing unless you say yes to usage reports; Send my log
  sends both logs when you press Send (verify-delivery, not true).
  Shipped 2026-11-23, 28a8d58..4c696ad (merged 7eeed9a, 3d38a78).
  37 findings: 32 fixed, 1 queued (relay CPU near the size cap needs a
  send to the deployed Worker), 4 dismissed. INV-5's test now fails when
  the note logs the log's text. Send my log removes key and token shapes
  before sending. PRIVACY.md describes Send my log. The relay refuses
  non-JSON first, limits IPv6 per /64 and withdraws written files on a
  failure. The trays survive odd messages and outside close requests.
  PRESS-0436 and PRESS-0204 amended. Full suite 2594 passed; relay 23
  passed. The Windows tray tests first run at the box gate; the relay
  changes are live only once it is redeployed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/20.json.
  **Layman:** Fixes to the tray icon and Send my log, and the privacy policy now mentions Send my log.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Tray.

- ✅ [PRESS-0460] **Photographs build faster: decode at the size needed, on several cores.**
  Review type: Codebase. From review-code --performance, two HIGHs.
  builder.py decodes every JPEG at full size before shrinking it (no
  draft()), and re-encodes photographs one at a time on one core.
  Measure a press of a photograph-heavy site before and after.
  Shipped 2026-11-23, 50f1d51 (merged 4546d80). JPEGs are decoded at the
  size needed (draft), and photographs are encoded by up to
  PHOTOGRAPH_WORKERS = min(4, cores) at once. Measured 2026-11-23 on 24
  camera JPEGs and 4 large PNGs: press 16.3 s to about 4.1 s; peak memory
  253 MB to about 690 MB. Web copies keep their sizes and quality (lowest
  PSNR 49.8 dB against the old ones); builds still match. PRESS-0008
  amended. Full suite 2855 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0460.json.
  User decision 2026-11-23: the photograph workers fit free memory: up to 4,
  fewer when the computer has little memory free. Filed as PRESS-0491.
  **Layman:** Publishing a site with many photographs takes less time.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Builder.

- ✅ [PRESS-0461] **Network work runs in parallel over reused connections.**
  Review type: Codebase. From review-code --performance, theme 5.
  One GitHub blob per request in series (publisher.py, setup step 5,
  where PRESS-0435 records a user giving up); import attachments fetched
  one by one on new connections (fetch.py); take-in downloads the same
  commit three times (takein.py); https.py and youtube.py the same shape.
  Measure each before and after.
  Shipped 2026-11-23, 419e19c..15b47e0 (merged c494060, 0e80261). Reads go
  over kept connections (https.KeptOpen; writes and proxies never reuse);
  setup's blob reads run four readers within GitHub's documented limits;
  import attachments and a site crawl fetch four at a time, each checking
  every address is global on every hop; take-in answers a repeat look from
  memory. Measured 2026-11-23 against a stand-in: setup reads 26.9 s to 4.2
  s, take-in 80.5 s to 12.7 s, attachments 26.2 s to 6.6 s. Uploads, the
  pause and the one-commit guarantee are unchanged; each blob counts as its
  read lands. PRESS-0009, 0125, 0218, 0333 and 0435 amended. Full suite
  2890 passed. PRESS-0489 queued.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0461.json.
  **Layman:** Publishing, taking a site in and importing take less waiting.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Publisher.

- ✅ [PRESS-0462] **The same data is read once per request or job.**
  Review type: Codebase. From review-code --performance, themes 2 and 3.
  The header, footer and menu preview reads every published entry to
  find the newest; an autosave parses the body about six times; a build
  parses each entry three or more times; Your site, the importer and the
  AI helper read the same files twice or more.
  Also, queued by PRESS-0454 (review-code --performance PF-1,
  _folder.py): a folder bring scans each page about ten times; measured
  2026-11-23 on a 300-page bring, 21,901 page scans, 53% of profiled time.
  Passing scans through costs memory in proportion to the folder.
  Shipped 2026-11-23, f0def73 and 5763b86 (merged 30c9ad5). A build parses
  each entry twice, not eight times (measured 12.5 s to 3.3 s on 300
  entries); the folder import reads the whole folder only at the found step
  and the bring, with glance_folder elsewhere (18 ms against 1,077 ms);
  the bring scans each page fewer times, holding one page's scan at a
  time. Six instances measured small and closed with their numbers.
  PRESS-0210 amended. Full suite 2890 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0462.json.
  **Layman:** Screens and saves answer a little faster.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Editor.

- ✅ [PRESS-0463] **Slow work stops holding locks, and usage reports wait until after the page.**
  Review type: Codebase. From review-code --performance, themes 1 and 4.
  With usage reports on, every screen load writes and fsyncs a file
  before the page is sent (face.py, usage.py). Process-wide locks are
  held across long work in face.py, assistant.py and backups.py
  (sitefile's case is subject 13's).
  Shipped 2026-11-23, 8570af5 and 66dd6a7. With usage reports on, a screen's
  report runs after the page is sent (58.6 ms median before), on its own
  path, still read under usage._LOCK so nothing goes after a No. Notices
  are captured per thread with no lock, so screens no longer wait behind a
  publish build; the AI helper's insights read holds no editor.LOCK;
  --assistant starts in 0.07 s against 0.21 s. backups.py closed by
  measure (0.035 s). PRESS-0011, 0262, 0013, 0015 amended. Full suite 2916.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0463.json.
  **Layman:** One slow job no longer holds up the rest of Pressless.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Face.

- ✅ [PRESS-0464] **Every long job shows a count.**
  Review type: Codebase. From review-code --performance, theme 6, under
  the 2026-11-21 ruling that every action shows progress.
  publisher.py, importing.py, updating.py and builder.py report no count;
  GET /sites/save's counts go nowhere.
  Shipped 2026-11-23, 30151c0 and 66dd6a7. Publishing counts files checked,
  pages built and photographs readied; a bring-in counts files written; an
  update counts bytes downloaded; a download link (Save site) shows working
  at once with its packing count, as GET now holds a record. A record ends
  as its answer's headers go out (tested). PRESS-0435 amended. A by-hand
  browser check of the download note is still owed. Full suite 2916 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0464.json.
  2026-11-24: the by-hand browser check is done, 6aac79f. In headless
  Chrome, Save's note is up at once and goes once the download ends;
  by-hand-browser-checks.py 192 passed.
  **Layman:** Long jobs such as publishing and importing show how far they have got.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Face.

- ✅ [PRESS-0465] **The test suite runs faster and lighter.**
  Review type: Test. From review-tests dimension 12.
  Four test_main tests wait out RETURN_SECONDS: about 24 s of an 80 s
  suite, measured at 1.26 s with it patched. Nine fixed negative waits
  cost about 5 s; test_words re-parses the source tree; test_log writes
  about 8.8 MB; test_dashboard starts a server it never uses;
  test_publish_jpeg_xl makes a folder above the repository.
  Shipped 2026-11-23, 8220c11 (merged 23bc16c). 14 instances fixed. The
  suite ran 66 s against 111 s before (2026-11-23, /usr/bin/time, with
  other projects' work on the machine), peak memory unchanged. test_main
  patches RETURN_SECONDS; test_words parses each source once; test_log
  patches MAX_BYTES; test_dashboard starts no Face; test_credentials waits
  on a signalled lock. Each changed test went red against a mutation.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0465.json.
  **Layman:** The checks that run before every push finish sooner.
  Kind: optimize.
  Source: review-2026-11-23.
  Lanes: Tests.

- ✅ [PRESS-0466] **Tests for the shipped promises that have none.**
  Review type: Test. From verify-delivery and review-tests U3.
  No test found for: PRESS-0372's empty-body save, PRESS-0373's three
  sentences, PRESS-0381's stricter unpacking, PRESS-0382's answer,
  PRESS-0414's failure pages, PRESS-0415's footer name and PRESS-0429's
  setup top bar. Also the untested branches review-tests lists by lane,
  where the owning subject item does not take them.
  Shipped 2026-11-23, d3ce452 (merged 23bc16c). 13 rows: 5 fixed, 8
  dismissed as already covered, each proven by a mutation going red.
  Before this, dropping TYPING_SCRIPT from either editor left the whole
  suite green; now both load it once and take keys from it. A caption
  holding a link is read-only (node test plus a by-hand row); the setup top
  bar's Usage link opens a new tab; _said_bytes's decimal mark and
  log.owner_only on a mode-refusing drive are tested. Full suite 2839
  passed. Ledger: local-archive/reviews/2026-11-23/close-findings/0466.json.
  **Layman:** Promises made in the release notes get a check that runs every time.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Tests.

- ✅ [PRESS-0467] **The word table moves out of words.py into its own module.**
  Review type: Codebase. Queued by PRESS-0456 from review-readability
  (words.py's table). Done after the subjects merge, because every
  subject edits words.py. PRESS-0242 names words.py as the table's home,
  so the spec is amended in the same change.
  Shipped 2026-11-24, 5d7e259 and a follow-up test fix. The English table
  is in english_words.py; words.py keeps the lookup and re-exports
  ENGLISH. No word or key changed (translations.py --report identical).
  PRESS-0242 amended. Full suite 2955 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0467.json.
  **Layman:** The list of every word the screens show gets its own file, so the code around it is easier to follow.
  Kind: refactor.
  Source: review-2026-11-23.
  Lanes: Words.

- ✅ [PRESS-0468] **The Face's stylesheet and page scripts move out of face.py.**
  Review type: Codebase. Queued by PRESS-0440 from review-readability
  (face.py's stylesheet and scripts change for different reasons than its
  request handling). Done after the subjects merge. PRESS-0428 names
  face._SCRIPT, so the spec is amended in the same change.
  Shipped 2026-11-24, 40b13e9. The stylesheet is in face_style.py and the
  page scripts in face_scripts.py; everything served is byte-identical
  (cmp of before and after dumps). test_words scans both new modules.
  PRESS-0428 § 4.4 amended. Full suite 2955 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0468.json.
  **Layman:** The look and the browser scripts of Pressless's screens get their own files.
  Kind: refactor.
  Source: review-2026-11-23.
  Lanes: Face.

- ✅ [PRESS-0469] **The screens' language is read once per request.**
  Review type: Codebase. Queued by PRESS-0440 from review-code
  (face.py: words.choose switches the process-wide language while other
  threads render). The fix is in words.py, and PRESS-0241 says choose
  covers every thread, so the spec is amended first.
  Shipped 2026-11-24, 10ee8a1. Each request holds the language it started
  in (words.held); work a request hands to another thread carries it
  (words.carried). Background work reads the chosen language as before.
  PRESS-0241 § 4.2 and PRESS-0242 § 4.1 amended. Full suite 2955 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0469.json.
  **Layman:** Two people's screens can no longer briefly swap languages.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Words.

- ✅ [PRESS-0470] **A large page-editor save is measured, then its files go through uploads.**
  Review type: Codebase. Queued by PRESS-0440 from review-code
  --performance (face.py holds a large form body as bytes, text and parsed
  copies at once). Measure peak memory first; change only if it shows.
  Closed 2026-11-23 by measure, nothing changed: files never travel as a
  form (they go as raw bytes to /file and /photograph; a 49 MB upload peaks
  at one copy). A 4 MB page's save peaks at +182 MB against +164 MB for
  opening it, so the form's copies are a small share.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0470.json.
  **Layman:** Saving a page holding big files uses less memory.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Face.

- ✅ [PRESS-0471] **A publish too large for GitHub's hourly allowance is handled before it fails.**
  Review type: Codebase. Queued by PRESS-0446 from review-code lane-07
  (publisher.py: past the hourly request allowance a publish fails late and
  resends everything). Needs the user's choice: wait out the reset with
  progress, refuse before the first upload, or split into several commits
  and lose the one-commit guarantee. Measure a large publish on a scratch
  repository first.
  User decision 2026-11-23: wait and carry on. Past the hourly allowance,
  Pressless pauses until GitHub's reset, showing a countdown, then
  finishes; the publish stays one commit.
  Shipped 2026-11-23, 7f1de14 (merged ab270a3), as the user decided. Past
  the hourly allowance a publish waits for the reset GitHub names, counting
  down in the progress note, then finishes as one commit. A reset over
  MAX_RESET_WAIT_SECONDS away, a second reset, a long Retry-After or a
  request outside a publish still end in RateLimited. PRESS-0009 and
  PRESS-0435 amended. Full suite 2835 passed; ruff clean. Fetches (take-in,
  undo, takeover reads) still fail at once past the allowance.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0471.json.
  User decision 2026-11-23: fetches (take-in, undo, the takeover read) wait
  out the hourly reset too, with the same countdown and bound. Filed as
  PRESS-0490.
  **Layman:** A very large publish no longer fails late and starts again from nothing.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Publisher.

- ✅ [PRESS-0472] **Blob spacing is measured on a real publish before the pause is shortened.**
  Review type: Codebase. Queued by PRESS-0446 from review-code
  --performance lane-05 (publisher.py's pause between uploads). Needs real
  GitHub, and a clock on the Transport seam PRESS-0009 § 4.1 pins.
  Measured 2026-11-23 with a stand-in ($R/close-findings/0472-measure.py):
  Pressless's own work is about 0.21 ms a file; the gap between uploads is
  the 0.5 s pause plus GitHub's reply time. Shortening the pause saves up
  to GitHub's reply time per file, unknown until a real publish is timed
  on a scratch repository, which the user approves. Ledger: 0472.json.
  User decision 2026-11-23: yes, measure with a real publish to a scratch
  repository, then delete the test files.
  Shipped 2026-11-24, 6cf25bd. Blob starts are spaced 0.75 s, reply time
  included; measured on a test repository: gap 1.068 s down to 0.752 s.
  Full suite 2927 passed, 34 skipped.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0472.json.
  **Layman:** Publishing many files may get faster once a real publish is timed.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Publisher.

- ✅ [PRESS-0473] **Relay CPU near the size cap is measured on the deployed Worker.**
  Review type: Codebase. Queued by PRESS-0459 from review-code lane-21
  (relay/src/index.js: a body near the 2.2 MiB cap took 92 ms of CPU
  locally). Settle with one near-limit test send to the deployed relay;
  then a cheaper base64 pass or the paid plan's allowance, the user's call.
  User decision 2026-11-23: redeploy the relay at push time, then one
  near-limit test send to measure its CPU. Over the free limit, the choice
  goes back to the user.
  Measured 2026-11-24 after redeploying the relay (version f4fa95f5): one
  send of 2,113,071 bytes, 98% of sendlog.LARGEST, answered 200 with a
  reference in 7.4 s; wrangler tail gave cpuTime 105 ms, outcome ok. That
  is over the free plan's per-request CPU allowance, so the choice (a
  cheaper base64 pass, or the paid plan) goes to the user: PRESS-0493.
  The test issue was closed.
  **Layman:** A big log sent with Send my log is checked to fit the relay's free limits.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Tray.

- ✅ [PRESS-0474] **Review-code lane-07's four open questions are answered.**
  Review type: Codebase. From review-code lane-07's open questions, left
  open by PRESS-0446: the takeover fetch-area race; a file becoming a
  folder within one tree write; English commit messages; repository names
  unquoted in URLs. Each ends fixed, filed or dismissed with evidence.
  Shipped 2026-11-23, e424c3c (merged ab270a3). The takeover read emptied
  the fetch area under an undo (shown by a test): undo, take-in and the
  takeover read now share undo.fetch_area, holding it for the whole
  sequence. A file becoming a folder is PRESS-0487. English commit
  messages are PRESS-0241 decision 9; repository names are confined by
  settings.check, so the URL cannot change host. PRESS-0015 amended.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0474.json.
  **Layman:** Four possible publishing problems the review could not settle are checked.
  Kind: investigate.
  Source: review-2026-11-23.
  Lanes: Publisher.

- ✅ [PRESS-0475] **The Windows gate clears run folders an interrupted run left on the box.**
  Review type: Codebase. Queued by PRESS-0457 from review-code lane-18
  (windows-gate.sh). The clean-up is PowerShell that runs only on the box,
  and a mistake there fails every gated push, so it is tried on the box.
  Shipped 2026-11-23, 400480d (merged 3a84675). Each Windows gate run first
  sweeps run folders and files at least a day old, in its own try/catch,
  so a failed sweep never fails the gate. Tried on the box against a
  planted sandbox: old leftovers went, fresh and near-miss names stayed,
  an open file was left and the run carried on. Two real leftovers on the
  box go at the next gated push.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0475.json.
  **Layman:** The Windows check before a push tidies up after a run that was cut short.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Pipeline.

- ✅ [PRESS-0476] **The editors' shared scripts move out of editor.py into their own module.**
  Review type: Codebase. Queued by PRESS-0441 from review-readability
  (editor.py holds scripts shared with the page editor). Done after the
  subjects merge: it renames symbols PRESS-0346, 0353, 0195 and 0242 name,
  so those specs are amended in the same change.
  Shipped 2026-11-24, 7f89a06. The scripts both editors use (undo,
  leaving, saving, upload, publish, typing) are in editor_scripts.py;
  each editor keeps its own. Served pages byte-identical (cmp, 13 dumps).
  PRESS-0346 § 4.4 and PRESS-0235 amended. Full suite 2955 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0476.json.
  **Layman:** The browser scripts both editors share get their own file.
  Kind: refactor.
  Source: review-2026-11-23.
  Lanes: Editor.

- ✅ [PRESS-0477] **Opening an editor shows the page before its preview is built.**
  Review type: Codebase. Queued by PRESS-0441 from review-code
  --performance (editor.py builds the preview before sending the page).
  Changes PRESS-0012 § 4.7 for both editors; measure in a browser first.
  Closed 2026-11-23 by measure, nothing changed: building the preview takes
  2-25 ms of a 65-643 ms first byte, so sending the page first saves under
  25 ms at the price of PRESS-0012 § 4.7 for both editors. The rest of a
  large page's opening cost is PRESS-0492.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0477.json.
  **Layman:** The editor opens at once instead of waiting for the preview.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Editor.

- ✅ [PRESS-0478] **A save's preview reload reuses the originals it already fetched.**
  Review type: Codebase. Queued by PRESS-0441 from review-code
  --performance (every answer, /originals/ included, is sent no-store).
  Measure in a browser first; a re-used name must never show the old
  picture.
  Shipped 2026-11-23, 29090d4. Both photograph routes let the browser keep a
  picture and ask by its SHA-256 whether it changed. Measured 2026-11-23,
  headless Chrome, ten 9 MB photographs: a save moved 90.98 MB and reloaded
  in 137-188 ms; now nothing is re-sent and it reloads in 27-29 ms. A
  re-used name with the same size and time shows the new picture (tested).
  PRESS-0012 § 4.3 amended. Full suite 2916 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0478.json.
  **Layman:** Saving in the visual editor stops re-downloading every full-size photograph.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Editor.

- ✅ [PRESS-0479] **The code view recolours only what changed while typing.**
  Review type: Codebase. Queued by PRESS-0442 from review-code
  --performance lane-02 (page_editor.py's code view recolours the whole
  page on each repaint). The colouring step measured 8.6 ms per repaint on
  a 200 KB page after 842bc89; rebuilding the coloured text needs a
  browser profiler to measure first.
  Shipped 2026-11-23, 5e9f72a. The code view's coloured copy holds one block
  per line and a keystroke rebuilds only the lines it changed. Measured
  2026-11-23: keystroke to screen 256 to 111 ms on 200 KB, 1336 to 536 ms on
  1 MB; most of the rest is the browser's own text box. Full suite 2916
  passed. Ledger: local-archive/reviews/2026-11-23/close-findings/0479.json.
  **Layman:** Typing in the code view of a very big page stays smooth.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Editor.

- ✅ [PRESS-0480] **A refused Remove or Rename keeps its failure box, and a kept copy keeps its reason.**
  Review type: Codebase. Surfaced by PRESS-0442's sweep, in subjects
  already shipped: editor.py's SAVING_SCRIPT clears #failure on every
  successful save, so a refused Remove or Rename's failure box closes as
  soon as the held save answers; publishing.py's bin_the_copy drops the
  reason the copy stayed, the defect fixed at page_editor.py:893.
  Also, surfaced by PRESS-0448's sweep: the Settings failure sentence says
  "could not read its settings" even when a save failed (settings.py's
  words, subject 08, shipped).
  Also, passed on by PRESS-0449: publisher.py's docstring says "Tests are its
  only other caller", which is false because github_signin.py uses it.
  Also, surfaced by PRESS-0465: scripts/by-hand-browser-checks.py cannot
  run as documented here: system python3 has Playwright but no pytest, so
  its import of test_publisher fails, and .venv has no Playwright. Make the
  documented way run, and say it in docs/working-here.md.
  Shipped 2026-11-23, 6726c05..65a21d8 (merged 3a84675). All five fixed: a
  clean save leaves a press's failure on screen; the log says why a
  published entry's copy stayed; the Settings failure says read or save;
  the Transport docstring names its real callers; the by-hand browser
  checks run as documented from a gitignored .venv-browsers (190 passed
  headless). Full suite 2865 passed; ruff clean. Sweep found PRESS-0488.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0480.json.
  **Layman:** Two messages that vanished too soon now stay until they are read.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Editor.

- ✅ [PRESS-0481] **A YouTube video's frame title is in the site's language.**
  Review type: Codebase. Queued by PRESS-0443 from review-code lane-04
  (blocks.py: the video frame's title is fixed English). Needs a new
  frozen video form (PRESS-0215 § 4.5) with a title field the page editor
  fills in; done once PRESS-0442 has merged.
  Shipped 2026-11-23, 3311355 (merged 65b57a0). A YouTube video's frame
  title, and a new back-to-top label, are written in the site's language
  through a new frozen video form with a title the page editor fills in;
  existing pages keep their bytes. PRESS-0215 amended. Full suite 2874
  passed. Ledger: local-archive/reviews/2026-11-23/close-findings/0481.json.
  **Layman:** A screen reader announces an embedded video in the site's own language.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Builder.

- ✅ [PRESS-0482] **The site's look either keeps a draft until published, or design.md stops saying so.**
  Review type: Codebase, Document. Queued by PRESS-0443 from review-code
  lane-04's open question. design.md § Pages says the look has drafts
  (user, 2026-10-02), but look.save writes the live look files
  (PRESS-0196), so the next publish of anything ships a saved look. Needs
  the user's choice: build look drafts, or amend design.md.
  User decision 2026-11-23: the look waits for Publish. Build look drafts,
  so a saved look stays a draft until the look itself is published and an
  entry's publish never ships it. design.md § Pages stands.
  Shipped 2026-11-23, e3172e6 and 03e44c4 (merged 65b57a0), as the user
  decided. A saved look waits in look-waiting/ until the Look screen's
  Press to site, which shows the change box first; an entry or page press
  never ships it. Bin this look throws a saved look away; a line says
  whether the look shown is waiting or live; the overview counts a waiting
  look. An existing site's live look is its published look. A double-bin
  of hand-made style code on the own route is fixed. PRESS-0196 amended
  (new INV-13, INV-14), with PRESS-0345 and the English manual. Full suite
  2874 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0482.json.
  **Layman:** Saving a new look either waits for Publish, or the design notes stop promising that it does.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Builder.

- ✅ [PRESS-0484] **A media ZIP that turns out corrupt partway keeps the places it already filled.**
  Review type: Codebase. Surfaced by PRESS-0453's sweep: unpack_media
  keeps its filled places after a failed write on this computer, but
  still loses them when the ZIP proves corrupt partway through.
  Shipped 2026-11-23, 4298211 (merged 8c280ea). A media ZIP cut short or
  damaged partway raises MediaDamaged carrying the places it filled; the
  gaps step keeps them, says the ZIP is damaged, and rewrites
  unfetched.json. Before, the places were forgotten, or an uncaught zlib
  error broke the page. The ZIP read errors are one list, in _bring.py.
  PRESS-0125 amended. Full suite 2858 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0484.json.
  **Layman:** A damaged media ZIP no longer makes Pressless forget the files it already saved.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Import.

- ✅ [PRESS-0485] **JPEG XL decodes to PAM rather than PNG, keeping colour profile and alpha.**
  Review type: Codebase. Queued by PRESS-0455 from review-code
  --performance lane-03 (jpegxl.py decodes to PNG). Measured 2026-11-23 on
  30 MP: PNG 2.87 s, PAM 0.64 s. Changes PRESS-0275's fixed decoder command
  (INV-3); the colour profile (--icc_out) and alpha must be kept another way.
  Shipped 2026-11-23, c2ed9bf (merged 4546d80). djxl writes PAM, read at
  any bit depth; the colour profile and alpha are kept, and the decoder
  runs one at a time. Measured 2026-11-23 on a 30 MP picture: decode 7.7 s
  to about 1.8 s; a press of five JPEG XL photographs 20 s to about 4.4 s.
  Web copies are byte-identical for the probes; 16-bit grey pictures now
  keep their tones. PRESS-0275 amended (INV-3). Real-decoder tests passed
  on Linux and the Windows box.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0485.json.
  **Layman:** Publishing JPEG XL photographs takes less time.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Builder.

- ✅ [PRESS-0486] **Signing checks each release file came from the release run.**
  Review type: Codebase. Queued by PRESS-0458 from review-code lane-19
  (scripts/sign-release.py; release-integrity class). Chosen 2026-11-23,
  on the fix helper's recommendation: release.yml records each file's
  fingerprint and the signer compares them, the only route that ties the
  bytes to the run. Changes PRESS-0023 § 4.8 step 2 and release.yml; tried
  for real at the next release. Also: by-hand-browser-checks.py keeps its
  work folders in /tmp on Linux, against the project's scratch rule.
  Shipped 2026-11-23, 29d0223 and 09a3d05 (merged 90bfaaa). release.yml
  records each file's SHA-256 as the run's fingerprints artifact, kept with
  the run rather than on the draft, so swapping a draft's files cannot
  rewrite it. sign-release.py fetches that run's record and refuses, in
  words, a mismatch, an unrecorded file, or a missing or unreadable
  record. PRESS-0023 § 4.8 (step 3) and INV-19, PRESS-0022 and
  working-here.md § Releasing amended. The artifact round trip is proven
  only at the next real release. The by-hand checks keep Linux work off
  /tmp. Full suite 2865 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0486.json.
  **Layman:** A release is signed only when every file in it is the one the release build made.
  Kind: security.
  Source: review-2026-11-23.
  Lanes: Pipeline.

- ✅ [PRESS-0487] **A publish where a file becomes a folder of the same name is tried on a scratch repository.**
  Review type: Codebase. From PRESS-0474 (review-code lane-07's open
  question). GitHub does not document how it orders a removal and an
  addition of the same name in one tree write, so only a real repository
  settles it. A refused write cannot harm the site: nothing moves until
  the final branch update. Needs a publish to a scratch repository, which
  the user approves.
  User decision 2026-11-23: yes, try it on a scratch repository.
  Closed 2026-11-24 by measurement: no defect found. The probe and its
  log are in local-archive/reviews/2026-11-23/close-findings/ (0487-probe).
  Ledger: 0487.json, dismissed with the probe.
  **Layman:** An unusual publish is checked against real GitHub so it cannot fail unexpectedly.
  Kind: investigate.
  Source: review-2026-11-23.
  Lanes: Publisher.

- ✅ [PRESS-0488] **The AI helper says when a publish left a copy behind.**
  Review type: Codebase. Surfaced by PRESS-0480's sweep: assistant._press
  discards Published.copy_kept, so a publish the AI helper runs never says
  a copy stayed. Needs new screen words and a place in the helper's answer
  or the waiting-request box (PRESS-0337 § 4.6).
  Shipped 2026-11-23, 98376a5..de25574 (merged 1dec258). After an AI app
  publishes a site, an entry or a page, its answer says when a working copy
  was kept, or may have been kept after an unknown outcome, in the Publish
  button's own words (no new screen words). Each path's wiring and both of
  _yes's appends were removed once, and a test went red each time.
  PRESS-0337 § 4.6 amended. Full suite 2896 passed; ruff clean.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0488.json.
  **Layman:** After an AI app publishes, you are told when an entry's working copy was kept, as the Publish button already tells you.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Assistant.

- ✅ [PRESS-0490] **Fetches wait out GitHub's hourly reset as a publish does.**
  Review type: Codebase. User decision 2026-11-23, following PRESS-0471:
  take-in, undo's fetch and the takeover read wait for the reset GitHub
  names, with the same countdown and MAX_RESET_WAIT_SECONDS bound, instead
  of failing at once. Amend PRESS-0009 § 4.3.
  Shipped 2026-11-24, f1711a9 and 8584aaf. Undo, both take-in fetches,
  the look-folder read and the takeover read wait out the hourly reset
  with a countdown, as a publish does; a page load waits only within
  PAGE_RESET_WAIT_SECONDS. Full suite 2924 passed, 34 skipped.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0490.json.
  **Layman:** Taking a site in, Undo and the takeover page wait for GitHub's limit to reset instead of failing.
  Kind: review-fix.
  Source: user-2026-11-23.
  Lanes: Publisher.

- ✅ [PRESS-0491] **The photograph workers fit the memory the computer has free.**
  Review type: Codebase. User decision 2026-11-23, following PRESS-0460:
  up to 4 workers, fewer when free memory is low, so peak memory stays
  within what the computer has. Measure the bound on Linux and Windows;
  amend PRESS-0008 § 13.
  Shipped 2026-11-24, ecc9ef0. Photograph workers are what free memory
  holds at 716 MB each, from 1 to 4; measured on Linux and the Windows
  box. Full suite 2948 passed, 34 skipped.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0491.json.
  **Layman:** Fast photograph publishing on a big computer, and safe on a small laptop.
  Kind: perf.
  Source: user-2026-11-23.
  Lanes: Builder.

- ✅ [PRESS-0492] **Opening a large page in the visual view is measured and made quicker.**
  Review type: Codebase. Surfaced by PRESS-0477's measures (2026-11-23,
  headless Chrome): a 200 KB page takes 486-643 ms to first byte in the
  visual view, of which the preview is only 25 ms. The cost is elsewhere in
  page_editor._opening; profile it first.
  Shipped 2026-11-24, b211a49. A big page opens in the editor twice as
  fast or more: one scan per opening, and choices.json is not rewritten
  when unchanged. Full suite 2948 passed.
  Ledger: local-archive/reviews/2026-11-23/close-findings/0492.json.
  **Layman:** A big page opens faster in the editor.
  Kind: perf.
  Source: user-2026-11-23.
  Lanes: Editor.

- ✅ [PRESS-0493] **A near-limit log costs the relay less than half the CPU it did.**
  From PRESS-0473: a 2,113,071-byte send took 105 ms of relay CPU on
  2026-11-24 and succeeded, over the free plan's per-request allowance.
  The user chooses: a cheaper encoding pass in relay/src/index.js, a
  lower app cap (sendlog.LARGEST), or Cloudflare's paid plan.
  User decision 2026-11-24: a cheaper encoding first, then a lower
  sendlog.LARGEST if still over; moved into 1.2.1 with the review's
  other fixes. c2f59aa: 130.6 ms -> 9.1 ms of CPU locally (best of
  seven, GitHub stubbed). The deployed figure is still owed.
  2026-11-24: deployed (version 84d05977); a 2,289,551-byte send took
  44 ms of CPU (wrangler tail) and was filed, down from 105 ms. Still
  over the free plan's 10 ms; the user accepted it for now. Further
  work is the follow-up item in 1.3.0.
  **Layman:** A very big log sent with Send my log should stay within what the relay's free plan allows.
  Kind: perf.
  Source: PRESS-0473-measure-2026-11-24.
  Lanes: Tray.

- ✅ [PRESS-0489] **Take-in's Finish keeps the state its pages step read, not a third download.**
  Review type: Codebase. Queued by PRESS-0461 from review-code
  --performance lane-05 (takein.py). Keeping the files on disk until
  Finish changes PRESS-0218 § 4.3 and the basis of INV-6 and INV-10 (a held
  copy, its cleanup, Windows holding files open), so the spec changes
  first. The re-fetch now costs one parallel fetch: measured 4.23 s per 40
  files against a stand-in, 2026-11-23.
  2026-11-24: moved into 1.2.1 by the user's call that the review's
  fixes finish before 1.2.1 is released.
  2026-11-24: `look` keeps a Pressless site's copy in import/looked/
  with a record of repository, commit and paths; `take_in` writes from
  it and forgets it once landed. PRESS-0218 § 4.2, § 4.3 and INV-6
  amended. Tests: test_finish_takes_in_the_state_the_pages_step_read
  (red first: Finish fetched every blob again) and
  test_a_kept_look_that_cannot_be_emptied_is_never_taken_in.
  **Layman:** Finishing taking a site in no longer downloads it once more.
  Kind: perf.
  Source: review-2026-11-23.
  Lanes: Setup.

## 1.3.0 — a home other than GitHub

A site can be published to a free host other than GitHub Pages.

- ✅ [PRESS-0354] **A site can be published to another free host, such as Netlify.**
  The user, 2026-11-13: later, add other free website hosts, Netlify
  named as the example. After 1.0.0.
  Open, for the design step: which hosts, how sign-in and the
  publishing key work on each, and what undo and a custom address mean
  there. Needs a spec: it touches setup, publishing and the keyring.
  User decisions 2026-12-01: Netlify only in 1.3.0, built so
  another host can be added later. Sign-in through the browser, as
  GitHub's is; the user registers Pressless with Netlify once. A site
  already on GitHub can move to Netlify from Settings; Pressless never
  deletes the old copy. 1.3.0 also waits for every language's second
  opinion.
  Spec docs/specs/PRESS-0354-netlify-publishing.md accepted 2026-12-01
  after one review-contract round (2 lanes; 14 verified findings, all
  fixed in ca5965f; none deferred). Before building, settle the spec's §
  15 questions 1 (does Netlify accept the 127.0.0.1 return address) and
  4 (does a restore set published_at).
  Built 2026-12-01 from the spec: INV-1 to INV-19 each have their test, each
  seen failing first (against stubs, or by a mutation). Owed before it
  ships: § 7's by-hand run against a real Netlify account (sign in,
  publish, publish unchanged, Undo twice, move a GitHub test site, add a
  custom address on a test subdomain). The words in every language, the
  manual's pages and the CHANGELOG entry landed 2026-12-01.
  Hand run (spec § 7), 2026-12-14, on a real Netlify account with
  throwaway sites: sign-in; publish; publish with nothing changed makes
  no deploy; Undo twice toggles back and forth; a GitHub site moved to
  Netlify leaves its GitHub copy untouched; a custom address took about
  7 minutes to get its certificate, then answered 200. Netlify's team
  login made new sites private, which the run found and PRESS-0503
  fixed; a third site made on the fixed code was public with no help.
  **Layman:** You could put your site on a free host other than GitHub, such as Netlify.
  Kind: feature.
  Source: user-request-2026-11-13.

- ✅ [PRESS-0175] **A blog whose slugs are in Cyrillic, Greek or CJK gets every published address changed on import.**
  pressless_import.resolve_slug folds a slug to ASCII and falls back to
  the post id where nothing survives, as PRESS-0005 3 decision 4 and
  PRESS-0007 4.4 require. For a non-Latin blog every address therefore
  changes, which breaks every inbound link. It matches the spec and the
  first writer's archive is Latin, so this matters only for general users
  (PRESS-0125's importer). A fix is a spec decision: transliterate, or keep
  percent-encoded addresses. Filed as considered, for PRESS-0125.
  Placed in 0.11.0 on 2026-10-02: a decision PRESS-0125's spec makes
  for general users.
  Decided by the user 2026-11-30: keep a non-Latin address as it is
  (no transliteration, no post-id fallback), so no inbound link breaks;
  new entries get addresses in their own alphabet too. A spec decision:
  PRESS-0005 decision 4 and PRESS-0007 § 4.4 fold to ASCII, and the
  archive test holds the writer's live rule (the sibling workspace's
  safe_slug), which must still match for a Latin site. The path-safety
  checks must hold for any Unicode slug. Wanted with PRESS-0498-0500's
  languages.
  2026-11-30: shipped in 371bc52. store.fold_name keeps another
  alphabet's letters, so a non-Latin address is kept as it is and new
  entries get addresses in their own alphabet; Latin still folds as the
  live rule does (archive tests pass). Specs amended: PRESS-0005
  decision 4, §4.2, INV-15, INV-17; PRESS-0007 §4.4; PRESS-0012 §4.1.
  Reviewed 2026-12-01, one round by user request (PRESS-0005 loop-log row 15).
  Fixed in a9bce7d: 22 Greek letters (the ΰ in Ταΰγετος) got an address
  the Store refused, and U+2183 counted as another alphabet's letter.
  Fixed in 94f7916: four spec passages the amendment left behind.
  No cold read has seen these fixes; implementation is their reader.
  **Layman:** For a blog written in a non-Latin alphabet, importing would change every post's web address.
  Kind: enhancement.
  Source: review-code 2026-09-26 PRESS-0135 lane Import, Low (PRESS-0162 L10.8).
  Lanes: import.

- ✅ [PRESS-0483] **Imported entries link a held non-picture file to its kept copy, not the old site.**
  Review type: Codebase. Queued by PRESS-0453 from a review-readability
  lead (_html.py: a link to a held non-picture file is misreported and
  points at the old site). PRESS-0125 § 4.5 says the lookups answer
  nothing for a file kept in files/, and marks has no way to address
  files/ relative to an entry, so the spec changes first.
  User decision 2026-11-23: the misleading import-report wording is fixed
  now; entries linking a kept file is a new feature, moved to 1.3.0 with its
  own spec and review (a contract and security boundary: PRESS-0004 INV-11).
  2026-11-24: the import report's wording is fixed in de7e998 (a kept
  picture is no longer called a file that is not a picture). The entry
  links to files/ stay open, moved to 1.3.0 by the user's decision.
  2026-12-01: spec docs/specs/PRESS-0483-entries-link-kept-files.md
  drafted (ecb05a4) and reviewed one round (4383e18): 4 findings
  fixed, 1 dismissed; ready to build.
  2026-12-01: built (8e2f963, 706ca03) from the spec; gate green on
  Linux and the Windows box. Adding the file mark is breaking under
  versioning-overrides.md; the user allowed it in a milestone release
  the same day, and that standard now says so.
  **Layman:** A brought-in post's links to its own files point at the copies Pressless kept.
  Kind: review-fix.
  Source: review-2026-11-23.
  Lanes: Import.

- ✅ [PRESS-0494] **A near-limit log is filed on the relay's free plan.**
  From PRESS-0493: after c2f59aa a 2,289,551-byte send took 44 ms of
  deployed CPU (wrangler tail, 2026-11-24), against the free plan's
  10 ms. Accepted for now by the user, who asked for improvements.
  Leads: the app compresses each log before sending and the relay files
  the compressed files, so the relay parses and encodes a fraction of
  the bytes; or the app posts the logs as raw bytes, not JSON, so the
  relay skips parsing them. Either changes PRESS-0436's wire format and
  the files a developer reads, so the spec changes first. Measure the
  deployed CPU again on a warm Worker; the 44 ms send was the first
  after a deploy.
  2026-11-26: built in 018809b (spec PRESS-0436 amended: logs gzipped
  by the app, filed by the relay as sent, as .gz; the user chose
  compression that day; JSON kept for 1.2). Locally a realistic
  near-limit log took 9-14 ms cold, about 5 warm, against 24-33 as JSON;
  one that barely compresses, 17-19 cold, mostly the base64 check. Owed:
  deploy the relay before 1.3.0 ships, and measure it with wrangler tail.
  2026-11-26: deployed (version 9367203d). wrangler tail cpuTime:
  realistic near-limit compressed send 25 ms cold, 23 warm; one that
  barely compresses 30; the same log as JSON 56; a tiny send 4 and 8.
  Still over 10 ms, and the size-bound part is far dearer deployed than
  locally. Next: profile the deployed relay (Cloudflare's CPU profiler)
  before trading away the base64 check. Six test issues closed.
  2026-11-26: profiled 9367203d (Cloudflare's CPU profiler, 1 ms
  samples). On a realistic near-limit send about half the billed CPU
  was in the relay's code: the base64 check was the largest share
  (about 5 ms), then the App's RSA token (about 2 ms). The rest is
  outside JS, moving the body in and out, so dropping the check could
  not reach 10 ms. In ac43ebe the check reads bytes through a table, as
  strict as before (INV-6 unchanged); deployed as f0948fcc. wrangler
  tail: realistic 12 ms (was 15-21), barely compressing 25 and 33 (was
  33 and 81). Every send was filed, the 81 ms one too. Still over 10
  ms; what remains is the user's call. Thirteen test issues closed.
  2026-11-26: the user accepted 12 ms as it is: sends are rare, every
  test send was filed, and a refused one shows "not sent". Headline
  reworded from "within the relay's free CPU allowance" to match.
  **Layman:** A very big log sent with Send my log costs the relay little enough to stay within its free plan.
  Kind: perf.
  Source: PRESS-0493-measure-2026-11-24.
  Lanes: Tray.

- ✅ [PRESS-0495] **The gate runs the suite under the release lock's versions before a tag.**
  v1.2.1's release build failed on two defects the gate passed: the
  gate's .venv resolves the newest versions (pytest 9.2.0, no
  PyInstaller), while the release jobs install
  packaging/release-requirements.txt (pytest 9.1.1, PyInstaller). Fixed
  in 5302b3d and 7a8e6fd; v1.2.1 is a tag with no release. A scratch
  venv from the lock ran the whole suite green on 2026-11-24 in about a
  minute. Decide where it runs: a pre-tag step in .claude/bump.json, or
  a local-ci.sh mode the release path calls.
  2026-11-26: placed as a local-ci.sh mode the release recipe calls.
  ./scripts/local-ci.sh --release makes .venv-release afresh from the
  lock alone and runs the whole gate from it; .claude/bump.json runs it
  after the lock refresh, before the tag. First real run, 2026-11-26:
  ruff 0.16.9 and pytest 9.1.1 from the lock, all checks passed, Linux
  and the Windows box.
  **Layman:** A release build can no longer fail on a test that passed every check before it.
  Kind: test.
  Source: v1.2.1-release-failure-2026-11-24.

- ✅ [PRESS-0496] **A start by the local web-server manager opens no tab, and its Open button gets in.**
  The user, through LWSM's session, 2026-11-28: a start from LWSM
  opened Pressless's page, though LWSM has its own Open button.
  LWSM's Open button opens http://localhost:<port>/, which the Face
  refuses (PRESS-0011: wrong Host, no link, no cookie), and the tray
  icon is hidden there (PRESS-0205), so the launch's tab was the only
  way in. Decided by the user 2026-11-30: make LWSM's Open button
  work, through a fresh one-use link Pressless hands it; nothing is
  admitted without a link.
  Part one: under LWSM_MANAGED=1 on Linux, the launch opens no tab
  and prints its link instead. Part two, still to agree with LWSM:
  how its Open button reads a fresh link (a printed line, or a file
  only the user can read), and a fresh link once one is spent.
  Part one shipped in 345c93c. Part two agreed with LWSM 2026-11-30
  (its ADR-0006, LWSM-1587, in LWSM 0.7.0): with LWSM_MANAGED=1, LWSM
  sets LWSM_OPEN_URL_FILE to an absolute path in a 0700 folder of its
  own. Pressless writes the link there, one line, 0600, by temp file and
  rename. It rewrites the file in the request that spends a link,
  removes it on a clean stop, and writes nothing where the folder is not
  this user's 0700 folder. LWSM's Open reads the file at click time.
  Part two shipped 2026-11-30: manager_link.py keeps the link in
  LWSM_OPEN_URL_FILE and a fresh one after each is spent, through the
  Face's new after_link_spent; PRESS-0011 § 4.5 and § 8 amended.
  tests/test_manager_link.py and test_main.py's manager tests cover it.
  Not yet tried against LWSM 0.7.0 itself.
  **Layman:** When your web-server manager starts Pressless, no page pops up; you open it with the manager's own Open button.
  Kind: fix.
  Source: localwebservermanager message 2026-11-28.
  Lanes: Launcher.

- ✅ [PRESS-0497] **Portuguese, Italian and Dutch.**
  Asked for by the user 2026-11-30. Each as PRESS-0241's four were:
  the table, the manual and the captions, made with
  scripts/translations.py, read by hand, Gemini's second opinion, then
  the fit and box checks. Latin script and two plural forms, so
  PRESS-0241's machinery takes them as it stands; its § 9 left
  languages beyond the four out of scope, which this item amends.
  Decided by the user 2026-11-30: Portuguese is Brazilian Portuguese,
  under the code pt, for Brazil and Portugal alike.
  2026-11-30: pt, it and nl written (table, manual, captions) by three
  helpers, each made as PRESS-0241 § 4.5 says,
  each spot-read; translations.py --report says up to date; gate green
  (Linux and the Windows box). Fit check: 34 screens, both sizes, all
  eight languages, nothing to look at. Still owed before shipping:
  Gemini's second opinion (FreeLLMAPI's Gemini routes out of credits
  until about 2026-12-01; the web in Chrome is the other road).
  2026-12-03: pt's second opinion done (2966f48): 29 fixes, about 60
  suggestions rejected. it and nl still running.
  2026-12-05: nl's second opinion done (47c2e1d): 13 fixes. it still
  running.
  2026-12-05: it's second opinion done (2346d89): 28 fixes. All three
  languages have had their second opinion.
  **Layman:** Pressless can be used in Portuguese, Italian and Dutch.
  Kind: feature.
  Source: user-request-2026-11-30.
  Lanes: Face, Editor, Setup.

- ✅ [PRESS-0498] **Counting words take more than two forms, then Russian, Polish and Ukrainian.**
  Asked for by the user 2026-11-30. say_count knows two forms (one,
  other); these languages need three or more (Russian: 1 file, 2-4
  files, 5 files each differ). PRESS-0241 § 9 deferred plural rules
  with more than two forms. Needs a spec decision first: CLDR's
  categories (one, few, many, other) and how a language file carries
  them. Then each language as PRESS-0241's four were.
  2026-11-30: the machinery is built in cf3a08a, from PRESS-0241 § 4.7
  (amended in d168a0a): words.PLURALS, forms objects on a counted many
  key, and sayCount in the page scripts. Left: Russian, Polish and
  Ukrainian themselves.
  2026-11-30: ru, pl and uk written and registered (3d041f2), with
  date.of month forms (a7b03cb) and forms stamping (ca9eeb1). Layout
  check clean; box check only the 18 known send-log boxes; gate green.
  Owed before shipping: the Gemini second opinion, which also settles
  the Google service labels (uk mixes English and guessed Ukrainian).
  2026-12-05: uk's second opinion done (f101fa0): 7 fixes. ru and pl
  still running.
  2026-12-05: ru's second opinion done (d65b092): 14 fixes. pl still
  running.
  2026-12-05: pl's second opinion done (2c9be22): 14 fixes. All three
  languages have had their second opinion.
  **Layman:** Pressless can be used in Russian, Polish and Ukrainian, and counts things correctly in them.
  Kind: feature.
  Source: user-request-2026-11-30.
  Lanes: Face, Editor, Setup.

- ✅ [PRESS-0499] **Chinese, Japanese and Korean.**
  Asked for by the user 2026-11-30. Two forms or one, so the counting
  machinery may take them. To check: the screens' fonts show the
  characters on Linux and Windows, line breaking without spaces, and
  the fit and box checks. Which Chinese (Simplified, Traditional or
  both) is still to ask the user.
  Decided by the user 2026-11-30: both Simplified and Traditional
  Chinese. languages._code reads the language alone (zh_TW is zh), so
  Pressless must learn to tell them apart: zh_TW, zh_HK and zh_MO, or a
  Hant script tag, read as Traditional; any other zh as Simplified.
  2026-11-30: § 4.8's machinery is built in cf3a08a: computer() tells
  zh-hant from zh-hans on Linux and Windows, and the identity keeps the
  script in its own field. Left: the four languages themselves, and
  checking the characters show and fit.
  2026-11-30: zh-hans, zh-hant, ja and ko written and registered
  (a1194b3): one counting form each, dates as 2026年3月5日. Fonts: Noto
  CJK on Linux, Windows' own. Layout check clean (ko's two findings are
  a folded table's headings); box check flags the same 18 send-log boxes
  as English; gate green. zh-hans names TW, HK and MO plainly (user,
  2026-11-30). Owed before shipping: Gemini's second opinion.
  2026-12-03: Korean's second opinion is complete (Gemini and DeepSeek
  in the browser): about 35 fixes in 8fb6e66. Left: Simplified and
  Traditional Chinese and Japanese.
  2026-12-03: zh-hans's second opinion done (90d4570): 27 fixes; Journal
  stays 日记 (日志 already means log files). zh-hant and ja still running.
  2026-12-04: zh-hant's second opinion done (edcae69): 33 fixes; 存放庫
  stays (consistent). ja still running.
  2026-12-05: ja's second opinion done (dd9692f): 11 fixes. All four
  languages have had their second opinion.
  **Layman:** Pressless can be used in Chinese, Japanese and Korean.
  Kind: feature.
  Source: user-request-2026-11-30.
  Lanes: Face, Editor, Setup.

- ✅ [PRESS-0500] **Right-to-left screens, then Arabic and Hebrew.**
  Asked for by the user 2026-11-30. The app's pages and the published
  pages say dir="rtl" for these languages, and every screen's layout
  mirrors; Arabic also has six plural forms, so this follows the
  counting item. Touches every screen and the published site's look,
  so it needs a spec first.
  2026-11-30: the machinery is built in 3518bde, from PRESS-0241 § 4.9
  (docs/specs/PRESS-0241-more-languages.md, amended in the same commit):
  words.html_lang puts dir="rtl" on Arabic and Hebrew pages, the Face's
  styles name no side, and Meadow and the voting block mirror on a
  right-to-left site. Left: Arabic and Hebrew themselves.
  2026-11-30: ar and he written and registered (e00fb91): Arabic's six
  counting forms, Hebrew's three, arrows turned. Layout check clean; box
  check only the 18 known send-log boxes; screenshots mirrored; gate
  green. Owed before shipping: Gemini's second opinion.
  2026-12-02: Arabic's second opinion is complete (GPT-OSS 120B, Gemini's
  credit still spent): 13 fixes in b0ea18b, 3 manual fixes in fe75956.
  Left: Hebrew's second opinion.
  2026-12-03: Hebrew's second opinion is complete (Gemini, and DeepSeek
  for the manual part Gemini refused): 9 fixes in 2917b4f, 2 manual fixes
  in cdc1158. Nothing left.
  **Layman:** Pressless can be used in Arabic and Hebrew, with its screens laid out right to left.
  Kind: feature.
  Source: user-request-2026-11-30.
  Lanes: Face, Editor, Setup.

- ✅ [PRESS-0501] **Stop works when Pressless starts with Ctrl+C ignored.**
  Found 2026-11-30: the gate, run in the background, hung in
  test_a_closed_windows_console_waits_for_the_stop. A process started
  with SIGINT ignored (a script's `&`) or at SIG_DFL has no Python
  SIGINT handler, so _thread.interrupt_main does nothing: the tray's
  Stop and a closed Windows console's handler left Pressless running.
  _stop_on_close now installs signal.default_int_handler for the run and
  puts the old handler back. Test:
  test_stop_works_when_started_with_ctrl_c_unhandled (red without it).
  2026-11-30: gate green run in the background with SIGINT ignored
  (3025 passed), where it hung before.
  **Layman:** The tray icon's Stop now stops Pressless even when it was started by a script in the background.
  Kind: fix.
  Source: gate-hang-2026-11-30.
  Lanes: Main.

- ✅ [PRESS-0502] **The editor flags a linked file Pressless does not hold, as it flags a missing photograph.**
  Follows PRESS-0483 (its spec § 15's open question). User decision
  2026-12-01: yes, as its own item in the same version. Publishing
  already stops on a missing named file; this moves the warning to
  the editor, the way a missing photograph is shown. Build after
  PRESS-0483.
  Built 2026-12-01 (962f3ce): the missing-photograph line also names
  linked files Pressless lacks, in its own sentence (files.missing).
  New English words await translation with the release report.
  **Layman:** While you write, Pressless warns you when a post links to a file it does not have, before you publish.
  Kind: feature.
  Source: user-request-2026-12-01.
  Lanes: Editor.

- ✅ [PRESS-0503] **A Netlify site Pressless makes is public, and a private one is named as private.**
  Found 2026-12-14 in PRESS-0354's by-hand run. A Netlify account can keep every site behind Netlify's team login (account-wide "sso_login"). Then a site Pressless made answers visitors 401 "Login Redirect", while publish and the move report it live; and Undo, which reads the earlier deploy's files from that deploy's own address, gets a 401 and tells the person to sign in again.
  Fix: a site Pressless creates has team login switched off (it exists to be public); the publish preview warns where the site is still private (team login or a visitor password); a 401 from a deploy address is its own failure, saying the site is private, never "sign in again". Netlify has no API that serves an older deploy's files, so Undo cannot read past the protection.
  Same run, wording that names GitHub on the Netlify path: the welcome step's "You need a GitHub account"; the last step's "check everything with GitHub"; "Your GitHub sign-in is kept in"; the progress gauge's "Sending your site to GitHub" (reported by the user); GitHub-named waiting words.
  Proven 2026-12-14 by hand: a site made on the fixed code came out
  with team login off and answered 200 to anyone; the publish gauge
  named Netlify. Commits 7ad83a9, a786b29, a9fd4e6.
  **Layman:** Your Netlify site can be seen by everyone, and Pressless tells you if Netlify is hiding it.
  Kind: fix.
  Source: hand-run-2026-12-14.

## 1.4.0 — Pressless from Linux package managers

- 📋 [PRESS-0504] **Pressless installs from openSUSE's Build Service, built from source.**
  The user asked for Pressless on OBS, built from source with openSUSE's
  own libraries (decided 2026-12-14). Today paths.artefact_path refuses
  any run that is not the AppImage or the Windows build, so an RPM
  install cannot start. Needed: an "installed by a package" mode (data
  in the home folder, the self-updater and shortcut offer off,
  --self-check passing), and Google sign-in plus usage reports saying
  they are not in this build, since their keys are never in the source.
  Then packaging/obs/ after Groundwork's layout (obs_scm from the tag,
  noarch, osc vc), project home:milnet:pressless. Tumbleweed carries
  every dependency at or above the floors; Leap 16.0 unchecked.
  design.md's "never the home folder" rule changes for this mode.
  **Layman:** openSUSE users can install Pressless with their normal package manager.
  Kind: package.
  Source: user-request-2026-12-14.

- 📋 [PRESS-0505] **Fedora, Debian and Ubuntu packages come from the same OBS project.**
  The user asked (2026-12-14) to publish on as many Linux distributions
  as possible, built from source like PRESS-0504, whose package-install
  mode it needs.
  OBS builds .rpm for Fedora and .deb for Debian and Ubuntu beside
  openSUSE: one spec plus a debian/ folder; check each release's Python
  and library versions against the floors.
  **Layman:** Fedora, Debian and Ubuntu users can install Pressless from a package.
  Kind: package.
  Source: user-request-2026-12-14.

- 📋 [PRESS-0506] **Arch users install Pressless from the AUR.**
  The user asked (2026-12-14) to publish on as many Linux distributions
  as possible, built from source like PRESS-0504, whose package-install
  mode it needs.
  A PKGBUILD built from the tag, after perch's and demoreel's
  packaging/aur; publishing needs an AUR account's SSH key.
  **Layman:** Arch Linux users can install Pressless the usual Arch way.
  Kind: package.
  Source: user-request-2026-12-14.

- 🚫 [PRESS-0507] **Pressless is on Flathub.**
  The user asked (2026-12-14) to publish on as many Linux distributions
  as possible, built from source like PRESS-0504, whose package-install
  mode it needs.
  A Flatpak manifest built from source with its Python modules vendored,
  after perch's; Flathub reviews a new app by a pull request, which
  takes days to weeks. The keyring reaches the host through the
  Secret portal.
  Dropped 2026-12-14 (user): Flathub does not accept apps made with AI.
  **Layman:** Most Linux users can install Pressless from Flathub.
  Kind: package.
  Source: user-request-2026-12-14.

- 📋 [PRESS-0508] **Pressless is in the Snap Store.**
  The user asked (2026-12-14) to publish on as many Linux distributions
  as possible, built from source like PRESS-0504, whose package-install
  mode it needs.
  Needs the user to make a Snapcraft account and register the name.
  **Layman:** Ubuntu users who use snaps can install Pressless.
  Kind: package.
  Source: user-request-2026-12-14.

## 1.5.0 — music figures

No new sign. It widens S11 to the music services, where they publish

figures at all (PRESS-0080). Its items are parked by the user and are

not built until the user says so; they sit last so that no other

version waits on them.

- 📋 [PRESS-0082] **Insights shows how the music is doing on Spotify.**
  What this fetches, and whether it can fetch anything, is PRESS-0080's
  to answer first. The doubt is specific: Spotify's public API is a
  catalogue API, and the stream and listener figures an artist actually
  wants live in Spotify for Artists behind a sign-in.

  So there are two shapes this could take and PRESS-0080 picks one. If
  an API reaches the figures, this is PRESS-0019's shape again. If it
  does not, the honest version reads an export he downloads himself,
  shows the figures dated, and says on the dashboard when they were last
  refreshed -- which is worth building and is not what was asked for, so
  it goes back to him before it is built.

  What is reachable without a sign-in either way, and may be enough:
  follower count and Spotify's own popularity score for each release.

  Blocked-by: PRESS-0079, PRESS-0080.
  No version (2026-09-21): whether this is buildable as asked is
  PRESS-0080's to answer, and this item's own doubt is that the figures
  live behind a sign-in with no public API. Placing it under a version
  would assert it gets built. It joins 0.9.0 if PRESS-0080 finds a route,
  and goes back to the user if the honest version reads an export
  instead.
  Placed in 0.12.0 on 2026-10-02. Still waits on PRESS-0080: where no
  route exists, it leaves the milestone rather than holding it up.
  Parked by the user 2026-11-01: the writer is focusing on YouTube for
  now. It waits on nobody; look again when the user raises it. The route
  to offer then is a CSV the artist downloads, one reader, built on a
  real sample, as the columns are not documented.
  Moved to 1.4.0 by the user 2026-11-23, still parked, so 1.2.0 could
  release. The user has asked the writer whether a CSV he downloads and
  Pressless imports is the route he wants.
  **Layman:** The dashboard also shows how his music is doing on Spotify.
  Kind: feature.
  Source: user-request-2026-09-02.
  Lanes: Insights.

- 📋 [PRESS-0083] **Insights shows how the music is doing on Apple Music.**
  Same shape as the Spotify item and the same doubt, one step worse:
  Apple's Music API is a catalogue API, and Apple Music for Artists --
  where the play figures are -- is believed to publish no API at all.
  PRESS-0080 confirms or refutes that.

  If it publishes none, the export route is the only one, and this item
  becomes reading a file he downloads rather than talking to Apple.
  That is a different feature from the one asked for, so it goes back to
  him rather than being substituted quietly.

  Apple's catalogue API also needs a developer token signed with a
  private key from a paid developer account, which is a cost the other
  three do not carry. Price that before committing to it.

  Blocked-by: PRESS-0079, PRESS-0080.
  No version (2026-09-21): same reason as PRESS-0082. Whether Apple Music
  for Artists publishes anything is PRESS-0080's to answer, and the paid
  developer account is a cost to price before committing. It joins 0.9.0
  only if a route exists.
  Placed in 0.12.0 on 2026-10-02. Still waits on PRESS-0080: where no
  route exists, it leaves the milestone rather than holding it up.
  Parked with PRESS-0082 by the user 2026-11-01.
  Moved to 1.4.0 with PRESS-0082 by the user 2026-11-23, still parked.
  **Layman:** The dashboard also shows how his music is doing on Apple Music.
  Kind: feature.
  Source: user-request-2026-09-02.
  Lanes: Insights.

- 📋 [PRESS-0084] **Insights shows how the music is doing on Amazon Music.**
  The least likely of the four to be buildable as asked. Amazon Music
  for Artists is believed to publish no public API whatever, so unlike
  Spotify and Apple there may be no catalogue surface to fall back on
  either. PRESS-0080 settles it.

  If that holds, the only routes are an export he downloads, or nothing
  -- and "nothing" is a real outcome to report rather than a failure to
  work around. Do not reach for scraping the artist dashboard: it needs
  his sign-in, it breaks whenever the page changes, and it is the kind
  of thing that gets an account suspended.

  Blocked-by: PRESS-0079, PRESS-0080.
  No version (2026-09-21): same reason as PRESS-0082, and this is the
  least likely of the four. If PRESS-0080 finds no route, "nothing" is a
  real outcome to report rather than work to schedule.
  Placed in 0.12.0 on 2026-10-02. Still waits on PRESS-0080: where no
  route exists, it leaves the milestone rather than holding it up.
  Parked with PRESS-0082 by the user 2026-11-01.
  Moved to 1.4.0 with PRESS-0082 by the user 2026-11-23, still parked.
  **Layman:** The dashboard also shows how his music is doing on Amazon Music.
  Kind: feature.
  Source: user-request-2026-09-02.
  Lanes: Insights.

## Done outside a version

Finished and dropped work filed before 2026-11-03, when this was the
backlog. Nothing new is filed here. The user ruled that day that every
open item sits in a version, so each version says what it brings; a
review fix or a defect goes into the lowest version still open.

- ✅ [PRESS-0024] **The pre-push hook reads as a safety net and gates nothing.**
  Measured 2026-08-25 while checking this project is still a correct
  instance of the skeleton. `core.hooksPath` is `.githooks`, all three
  hooks are executable, and `commit-msg` genuinely refuses a bad subject
  (probed: exit 1). But `pre-push` prints "no local gate found, and no
  pipeline to gate -- nothing to run" and exits 0 on every push, because
  this repo has no CI workflow and no gate script.

  Why it matters more than it looks: the suite here is fast and the
  archive run -- the proof of S2 -- is skipped unless PRESSLESS_ARCHIVE is
  set, so a green CI run would be silent about the most important
  invariant even if CI existed. The one machine that can run it is the
  maintainer's, which is exactly where pre-push fires. A hook that ran
  `python3 -m pytest` with the archive path when that file is present
  would turn the strongest available check into an automatic one.

  Not urgent, and deliberately not done in the session that found it:
  nothing has been published that the missing gate would have caught. The
  risk is the opposite one -- the hook LOOKS like protection, so a future
  session may trust it.
  Blocked-by: nothing.
  Resolved (2026-08-26): scripts/local-ci.sh holds the checks and
  .github/workflows/ci.yml calls that same file, so the local run and
  GitHub cannot drift. The gate sweeps the three surfaces a push
  publishes -- tree, every commit's files, commit messages -- then lints
  and runs the suite; --docs runs the sweep alone, since no test here
  reads a document. Proven by planting a name in a staged file: exit 1,
  naming the surface. The archive run this bullet asked for is wired
  through a machine-local config key, so the export path stays out of the
  public repository and the suite reports nothing skipped here. First
  GitHub run green.
  **Layman:** The check that runs before publishing now really runs the tests, instead of quietly doing nothing.
  Kind: chore.
  Source: in-session-2026-08-25.

- ✅ [PRESS-0025] **CLAUDE.md records a roadmap limitation that has since been fixed.**
  § "A corrected `Layman:` cannot be put back the way it was" is stale.
  Measured 2026-08-26: `roadmap_log op:amend_field` shipped that day
  (ANTS-4667) and sets the layman column directly; on the four bullets
  that declare `Layman:` in their own body it refuses with
  `field_shadowed_by_body` and NAMES the route, `op:amend_body`, which
  edits the declaration in place. Both were exercised, one for real
  (PRESS-0024) and one as a dry run (PRESS-0001).

  What is still true is the one-way half: a body declaration cannot be
  converted back to a column, so the two styles still coexist and
  reconciling them is still not worth attempting. The section should be
  narrowed to that, not deleted.

  Not done in the session that found it because it changes an
  instruction -- CLAUDE.md rule 14 -- so it re-arms that file's own
  cold-eyes gate and deserves the gate rather than a quiet edit.

  Two machine-local git config keys are also undocumented and are lost
  on a fresh clone: `ants.gate.docsGlob` (unset, the pre-push hook then
  falls back to a list commits.md § 4.2 forbids) and
  `ants.pressless.archive` (documented in § Build and test, so only the
  first is missing). Fold the first into the same edit.
  Blocked-by: nothing.
  Started 2026-08-27. One correction to this bullet before the work: ants.gate.docsGlob is no longer unset -- it now reads docs/*|*.md|LICENSE|*.txt|*.rst, which is the hook's own fallback value. commits.md § 4.2 objects to a hook GUESSING by extension when nobody has told it, so the key being set satisfies the letter, and the value is right here for the reason CLAUDE.md now records rather than this bullet. What is still owed is the documenting: the key is machine-local and lost on a fresh clone.
  Resolved (2026-08-27). The Layman: section is narrowed to the half that is still true, with both branches measured rather than asserted -- amend_field writes the column, refuses field_shadowed_by_body on a body-declared bullet and names amend_body; deleting the declaration is refused with render_gate_unmet. ants.gate.docsGlob is documented, together with core.hooksPath, which was the undocumented key that actually decides whether any hook fires.

  The gate ran three loops to the standard cap and found fifteen defects, five of them in the edit this item made. The most consequential was not in that edit: the documented history sweep used git grep -l, which prints no matched line, so the rule that tells a reader which hits are expected could not be applied to it -- a real historical leak in CLAUDE.md or the gate script would have read as the self-reference. Fixed to the script's form; all three documented sweeps re-run clean as written.

  PRESS-0032 filed rather than fixed: the gate script's own history pass runs a narrower pattern than its other two.
  **Layman:** A note in our own instructions says something cannot be done, which can now be done.
  Kind: doc-fix.
  Source: in-session-2026-08-26.

- ✅ [PRESS-0026] **Design rule 5 should name the Publisher's one write.**
  Rule 5 reads that the Publisher may read Settings and a folder of
  finished files, and nothing else -- it names no write. Rule 8 shows the
  form the design already uses when a part writes, naming Insights' one
  cache file explicitly.

  fetch_previous writes a fetched state into a folder it is handed, so
  rule 5 as written does not cover it. That section is what the
  pick-an-item gate reads, so the gap is load-bearing rather than
  cosmetic.

  Surfaced by the PRESS-0009 spec gate rather than fixed there: it is
  another document's rule, and changing direction in a contract document
  owes its own review-contract gate. Filed here so it did not leave the
  roadmap when PRESS-0009 closed.

  Blocked-by: nothing. The code it describes is already shipped, so this
  is the document catching up.
  Started 2026-08-27. Scope confirmed with the user: this item alone. PRESS-0022's packaging amendment edits a different section of the same document and also needs ADR-0004, so it keeps its own gate rather than folding in here.
  Resolved (2026-08-27). Rule 5 now names the Publisher's write, in rule 8's form: it may read Settings and a folder of finished files, may read and write GitHub, and writes to disk only into a folder it is handed. The fetched state's home is named in the disk table -- the fetch area inside Pressless's own folder, never the site folder.

  The gate ran three loops and reached the ADR cap. It found that the first attempt made things worse: naming only the local write turned an omission into an exhaustive write list that excluded the Publisher's principal write to GitHub. All three lanes found that independently.

  Eighteen defects were verified and fixed across the run, most of them pre-existing rather than introduced here. Four items were filed rather than fixed: PRESS-0028, PRESS-0029, PRESS-0030, PRESS-0031. The cap was violent -- two thirds of the last loop landed on text the run itself wrote -- so the document is not re-gated as it stands.
  **Layman:** A design rule says the publishing part only reads things; it now also writes one folder, so the rule needs to say so.
  Kind: doc.
  Source: PRESS-0009 spec section 11, surfaced 2026-08-26 and not applied.

- ✅ [PRESS-0027] **The suite runs in a different order here than in CI.**
  pytest-randomly is installed on the maintainer's machine and auto-loads,
  so the suite runs in a random order here. CI installs only the dev extra
  -- pytest and ruff -- so it runs in file order. The gate script is shared
  and cannot drift, but the plugin set underneath it does.

  Random order is the better check: it is what catches a test that only
  passes because an earlier one ran first. The defect is that nobody chose
  it. A failure here may not reproduce there, and vice versa, and the
  seed is not recorded anywhere.

  Two ways out, and they are opposite: declare pytest-randomly in the dev
  extra so CI randomises too, or pin the order for both. Declaring it is
  the better one -- it makes the stronger check the shared one -- and it
  costs a dependency the packaged artefact never sees, since the dev extra
  is not a runtime dependency.

  Noticed because a subagent reported test order varying between two runs
  and the claim was checked rather than taken.

  Blocked-by: nothing.
  Resolved (2026-08-31): took the bullet's own better option and
  declared the plugin in the dev extra, so the stronger check is the
  shared one. CI installs that extra, so both sides now randomise, and
  the seed printed in the run header reproduces any failure. The order
  dependence this could expose was looked for before declaring it --
  five seeds without the archive and two with it, all green. CLAUDE.md's
  list of what the gate needs named two tools and now names three.
  **Layman:** Tests run in a random order on the maintainer's machine and a fixed order on GitHub, so a failure in one place may not show up in the other.
  Kind: test.
  Source: observed while implementing PRESS-0009, 2026-08-27.

- ✅ [PRESS-0029] **ADR-0005's Decision forbids the cache its own Consequences grant.**
  The Decision paragraph reads that Insights may read Settings and talk to
  Google, and nothing else. Its own last Consequence calls Insights the one
  part allowed a cache, and docs/design.md rule 8 grants it one cache file
  by name.

  A builder reading the Decision alone builds no cache, and Google's rate
  limit is the reason the cache exists.

  Found by a lane during the PRESS-0026 design gate. Not carried into
  design.md, which is already correct; ADR-0005 is a contract document with
  its own gate ahead of it.
  Resolved (2026-09-07). ADR-0005's Decision now reads "may read
  Settings, talk to Google, and keep one cache file, and nothing else",
  which is `design.md` rule 8's wording and agrees with the ADR's own
  last Consequence. Nothing else in the document described the cache.

  No rule 14 gate, and the reason is rule 14's own named instance: an
  amendment recording what was ACTUALLY BUILT does not re-arm the gate.
  The cache ships (PRESS-0101), its contract PRESS-0019 was gated to
  convergence, and rule 8 -- the line another part conforms to -- is
  unchanged. Nothing still to be built turns on the corrected words.
  **Layman:** One decision record contradicts itself about whether the dashboard may keep a saved copy of Google's answer.
  Kind: doc-fix.
  Source: PRESS-0026 design gate 2026-08-27, loop 7, lane finding on a cross-reference.
  Lanes: Insights.

- ✅ [PRESS-0032] **The leak sweep's history pass covers fewer identifiers than its other two.**
  scripts/local-ci.sh runs three leak surfaces. The tree and commit-message
  passes are fed the full five-fragment pattern. The history pass runs
  `git grep` over every revision with the three-fragment subset, and only
  the lines that pass finds are re-matched against the full pattern -- so a
  fragment outside the subset is never surfaced from history at all.

  Confirmed by execution 2026-08-27: the three-fragment pattern does not
  match the analytics id, so a commit whose files carried only that id
  would go unreported by the history pass while the tree pass would catch
  it in the working tree.

  This may be deliberate -- walking every revision with a wider pattern is
  the most expensive of the three passes, and the name fragments are the
  higher-value subset. Nothing records that reasoning either way, which is
  the actual defect: a narrowing nobody wrote down is indistinguishable
  from an oversight.

  Decide it, then either widen the history pattern or say in the script why
  it is narrower. The documentation half was fixed in the same gate --
  CLAUDE.md's hand-run history command used `git grep -l`, which prints no
  matched line, so the "only expected hits are the pattern lines" rule
  could not be applied to its output.

  Blocked-by: nothing.
  Resolved (2026-08-31): decided by measurement rather than by
  argument. The wide and narrow patterns time the same over this
  repository's revisions, so the expense that would have justified a
  deliberate narrowing does not exist, and the history pass now
  searches the same pattern as the other two. The fix was proved in a
  throwaway repository: a revision adding the analytics id, followed by
  one deleting the file, is invisible to both the tree pass and the old
  history pass and is caught by the new one. SELF is no longer a second
  search pattern -- only the self-exclusion literal it was already used
  as. CLAUDE.md's hand-run command carried the same narrowing and was
  widened with it.
  **Layman:** The check that stops private details reaching the public site looks for five things in today's files and only three in the older ones.
  Kind: security.
  Source: CLAUDE.md gate 2026-08-27, loop 3, code-side finding surfaced by two lanes and confirmed by execution.
  Lanes: CI.

- ✅ [PRESS-0033] **Nothing names the promises a Pressless release may not break.**
  versioning.md section 3 says SemVer is written for something other
  code imports, which Pressless is not -- so "the public API" has no
  referent here and each project must name its own breaking surfaces,
  once, in docs/standards/versioning-overrides.md. That file does not
  exist; docs/standards/ holds only its README. Section 3 calls it the
  one override a project otherwise following the global set still writes,
  and the only path a merge or an audit can be told to open.

  Section 4 puts a 0.x project's 1.0 exit condition in the same file.
  Pressless HAS that condition and it is good -- ROADMAP.md section
  Milestones, agreed with the user 2026-08-25 -- but it is not where the
  standard says an auditor will look. The fix is a pointer rather than a
  copy: one fact, one home.

  What is genuinely missing is the surface list. Without it every future
  release re-argues whether it broke something, and the argument happens
  under release pressure with no record of what was promised.

  Blocked-by: nothing. Needs a decision from the user on which surfaces
  count, which is why it is filed rather than written.
  Resolved (2026-08-27). docs/standards/versioning-overrides.md holds both
  answers section 3 and section 4 ask each project for: the breaking surfaces,
  and the 1.0 exit condition stated in one line here as section 4 requires.
  The surfaces are the user's decisions of 2026-08-27 -- setup state survives an
  upgrade, published addresses are frozen -- plus the writer's own files, which
  the user deferred. What is deliberately NOT a surface is named too, each with
  its own reason. docs/standards/README.md corrected in the same change: it
  called an overrides file deltas-only, and this one holds answers rather than
  deltas.

  Gated with review-contract --genre standard, three loops to the cap, three
  cold lanes each. The cap was violent -- most of the last loop landed on text
  the run itself had written -- so the document is not re-gated as it stands.
  Its loop log carries the detail. PRESS-0034 carries the one question the gate
  raised and did not decide.
  **Layman:** Writes down what Pressless promises never to break, so a future version cannot break it by accident.
  Kind: doc.
  Source: in-session-2026-08-27, versioning.md sections 3 and 4.
  Lanes: docs.

- ✅ [PRESS-0034] **The milestone version numbers may not be reachable under the 0.x ladder.**
  versioning.md section 4: inside 0.x a BREAKING change bumps the minor
  and everything else, a new capability included, bumps the patch. The
  Milestones section plans v0.1.0, then v0.5.0 adding the keyring, the
  Publisher, undo, the editor box, the one button and setup -- all
  additive. Under section 4 those are patch bumps, so v0.5.0 is
  unreachable without four breaking releases in between.

  Raised by one lane as an open question and filed as a finding by
  another on the next loop, both cold.

  Three readings, and the user decides which:
  1. The milestone names are labels for which signs of success hold, not
     cut versions. Milestones' own opening line supports this -- "A
     version number here says WHICH OF THE ELEVEN SIGNS OF SUCCESS HOLD".
     Nothing changes but a sentence saying so.
  2. They are literal targets, in which case this is a departure from
     section 4 and docs/standards/versioning-overrides.md is where it has
     to be recorded.
  3. Renumber the milestones to what the ladder produces.

  Not fixed by the gate that found it: which one is true is a decision,
  and guessing it would put a wrong rule in the file that governs every
  release.

  Blocked-by: a decision from the user.
  Resolved (2026-08-27): the user chose reading 1 -- the milestone
  numbers name goalposts, not cut releases. Recorded in
  docs/standards/versioning-overrides.md, under what would make this
  1.0, rather than in ROADMAP section Milestones: that section's intro
  is held in the roadmap store and no verb amends one, so a hand edit
  there is discarded by the next render.
  **Layman:** Checks whether the version numbers in the plan -- 0.1, 0.5, 1.0 -- are the numbers the rules would actually produce.
  Kind: investigate.
  Source: versioning gate on PRESS-0033, loops 2 and 3.
  Lanes: docs.

- ✅ [PRESS-0035] **The Marks archive test has never run: it looks for the generator one folder too high.**
  tests/test_marks_archive.py resolves the sibling generator at
  parents[2]/tools, which is one level above the workspace that holds it,
  so the file is never found. _load_build_blog() catches every exception
  and returns None, and the test then skips with a message saying the
  generator is not on this machine -- which is false here. So PRESS-0004
  INV-5, which its own spec calls the proof of the migration's S2, has
  produced no result on any machine, and the skip is indistinguishable
  from the expected one.

  tests/test_store_archive.py finds the same file by globbing one level
  deeper, which is the fix; that test is the evidence the path is
  reachable. Making it run may turn it red, which is why this is its own
  item rather than a change inside PRESS-0005.

  Blocked-by: nothing.
  Resolved (2026-08-31): the loader now globs both shapes, as
  tests/test_store_archive.py already did, and borrows that file's
  _exec_module helper because ruff S112 rejects the inline
  try/except/continue. INV-5 ran for the first time and came back
  green: every raw-text entry in the archive matches wpautop(), no
  mismatch, and both precondition sets are empty. It was expected to
  go red and did not, so nothing further was filed. mutation_probe
  against the shipped marks.py killed one escaping and two paragraph
  mutants through this test alone. The unreachable-generator skip was
  re-checked from a checkout where the sibling is absent and still
  skips cleanly.
  **Layman:** The test that proves twelve years of writing survives the move has never actually run once -- it looks for the old site's code in the wrong folder and quietly skips instead of saying so.
  Kind: fix.
  Source: in-session-2026-08-28, found while building PRESS-0005.

- ✅ [PRESS-0036] **Two accepted documents disagree with PRESS-0006's spec, and neither is corrected.**
  PRESS-0006's spec records both in its § 11 and corrects neither,
  because each belongs to a document with its own accepted status.

  `docs/design.md`, under *What Import brings across*, cites the count of
  published comments in the sentence telling Import to carry them. Import's
  population is published, draft AND private -- PRESS-0005 § 7 fixes that --
  so the number of comments Import carries is larger than the figure quoted
  there. Measured while gating PRESS-0006; the published-only figure is what
  the document names.

  `docs/specs/PRESS-0005-store.md` § 1 lists the photographs among what
  PRESS-0006 covers. PRESS-0006 settles only where an original sits; its
  name and everything else is PRESS-0016's, which is what
  `versioning-overrides.md` § The breaking surfaces already says.

  Neither changes what anyone builds today, which is why the gate left them.
  Both will mislead the next reader.

  Blocked-by: nothing.
  Resolved (2026-09-07). Both documents.

  `design.md`'s Import bullet no longer quotes comment counts. The figures
  were the published-only ones and Import's population is every post
  (PRESS-0005 §7), so they understated what it carries -- and the standing
  rule here is to avoid counts rather than to correct them, since a stale
  number is worse than none. The bullet now states the rule and says
  outright that comments on drafts and private posts come across too.

  PRESS-0005 §1 said photographs are PRESS-0006's. PRESS-0006 settles only
  where an original SITS; the name and everything else is PRESS-0016's,
  which `versioning-overrides.md` § The breaking surfaces already says.

  No rule 14 gate on either: this bullet's own body records that neither
  changes what anyone builds today, which is the No branch. Swept for the
  counts elsewhere in the tree -- nothing else carried them.
  **Layman:** Two documents we already signed off say things the new plan proved wrong; nobody has gone back to fix them.
  Kind: doc-fix.
  Source: in-session-2026-08-31, found while gating PRESS-0006.

- ✅ [PRESS-0037] **A spec's mechanical checks report themselves clean when they did not run.**
  `spec_lint` returns `ok: true` with `findings: []` while its three
  test-surface checks are listed in `skipped[]` and `surfaces_checked` is
  false: the verb resolves a surface only in a `tests/features/<name>/`
  shape, which this project does not use, so no spec here can ever turn
  that check on. `doc_citations` returns `count: 0` and says in its own
  hint that this is SILENT rather than clean -- it read backticked spans it
  could not resolve.

  So a clean-looking envelope covers checks that never ran, and the work
  falls to the session: resolve the `*Test:*` clauses by hand, and resolve
  the cited symbols by hand. That was done for PRESS-0006 and is recorded
  in its packet, but nothing tells the next spec author to do it.

  Write it into CLAUDE.md beside the existing test traps -- it is the same
  class as `test_marks_is_pure` passing against an empty file. Filed rather
  than written now because adding an instruction to CLAUDE.md re-arms rule
  14's gate, which is a cost this session should not spend silently.

  Blocked-by: nothing.
  Resolved (2026-09-11). CLAUDE.md § Build and test says spec_lint skips
  test surfaces here and that each *Test:* clause is resolved by hand
  before its item ships; gated, loop 4.
  **Layman:** Two of our automatic document checks return a tick even when they checked nothing, and a future session will read that tick as a pass.
  Kind: doc.
  Source: in-session-2026-08-31, met while gating PRESS-0006.

- ✅ [PRESS-0038] **Close the check-code whole-tree sweep: five verified findings fixed, six dismissed.**
  Fifteen tools ran; only shfmt was owed a line and skipped, for want
  of an .editorconfig section selecting *.sh. Fixed: a dead `*/-` case
  pattern in .githooks/pre-commit that `*-` already subsumed (verdict
  diff over the real population moved 0 of 7); `usedforsecurity=False`
  on both copies of the git blob hash, which leaves the digest
  byte-identical on empty, text and binary input so PRESS-0009 INV-4
  holds, and lets the hash work under a FIPS policy; an unused
  `_valid_settings` helper left over from the PRESS-0001 red run;
  `unparseable` -> `unparsable`; three lines over the project's own
  declared 100-column limit.

  Six findings dismissed to .ants_review_falsepos.jsonl with reasons:
  bandit B310 / ruff S310 (every URL is built from a hardcoded https
  module constant), B314 defusedxml (the input is the writer's own
  local export, in tests skipped by default), four of the six vulture
  hits (spec-declared surface, an unbuilt consumer, and framework
  dispatch pytest and HTMLParser perform by name), B905 zip strict
  (the unequal-length case is handled deliberately two lines below),
  and the mypy/pyright correlated-optional and test-kwargs clusters.

  Gate green after the fixes: 66 tests collected and passed, leak
  sweep clean on all three surfaces.
  **Layman:** The automatic code checkers were run over the whole project; five real problems were fixed and six false alarms were written down so nobody re-investigates them.
  Kind: audit-fix.
  Source: check-code --tree 2026-08-31.

- ✅ [PRESS-0039] **Four atomic writers call os.replace with no fsync, so three specs promise durability the code does not have.**
  Found by three lanes independently -- the strongest signal in the
  sweep. settings.py:192, credentials.py:242, store.py:246 and
  insights.py:362 all use temp-plus-rename and none calls fsync.
  rename(2) orders the namespace, not the data, so a power loss or
  kernel panic can commit the rename before the blocks.

  Three specs claim the protection: PRESS-0001 4.4 "never a truncated
  one", PRESS-0005 INV-3 and 4.5 "the previous file rather than half an
  entry", PRESS-0002 4.4. On ext4 the auto_da_alloc heuristic usually
  covers it; that is the filesystem's luck rather than the code's, and
  Windows is a first-class target.

  Worst consequence is credentials': _write_file reads the file first
  and does not catch, so a truncated one makes read() AND write() raise
  permanently, with no message saying the recovery is deleting it.

  NOT VISIBLE TO THE TEST SUITE: PRESS-0001 INV-5's fixture patches
  os.replace, so the test that exists to prove this cannot see it.

  The fix is one shared _atomic_write helper, which PRESS-0006 will
  need three more copies of if it is not written first.

  AND THE COPIES HAVE ALREADY DIVERGED -- a separate defect from the
  missing fsync, filed here because it is the same four call sites and
  the same fix. Verified in source: only store.py:246 names the newline
  explicitly. settings.py:192, credentials.py:242 and insights.py:362
  do not, so on Windows those three write CRLF where store writes LF.

  For settings and credentials that is harmless to JSON but means the
  file PRESS-0001 4.2 calls a shape the installation carries between
  machines is not byte-identical across them. For insights it is
  harmless outright: the cache is never published and never diffed.

  The point is that four copies of one idiom already disagree on one
  parameter BEFORE PRESS-0006 adds three more, which is the argument
  for extracting the helper now rather than later.

  design.md's Persistence section states UTF-8 and LF line endings
  written explicitly, unconditionally, so either those three sites are
  wrong or the rule needs scoping to files git sees. The document side
  is PRESS-0060.

  Progress (2026-09-02): NOT started, because the prescribed fix cannot
  be built as written. Verified in the accepted specs: PRESS-0001 INV-1
  says settings.py imports no network module and no other pressless
  module, and PRESS-0002 INV-1 says credentials.py imports no other
  pressless module. A shared _atomic_write helper is a pressless
  module, so importing it breaches both -- and neither invariant is
  incidental: design rule 10 and PRESS-0001's depends-on-nothing are why
  they read that way. Verified in source: settings.py, credentials.py
  and store.py import no pressless module today; insights.py imports
  Settings. PRESS-0005 INV-1 forbids only the network and
  pressless.marks, so store.py could take a helper; the other two
  cannot. So the choice is between adding fsync inline at each of the
  four sites -- surgical, no invariant touched, and the duplication this
  item objects to -- or amending two accepted specs' INV-1 to permit one
  stdlib-only helper, which is a design change owing CLAUDE.md rule 14's
  gate on both. Inline looks right for the durability half, with the
  helper question filed separately since PRESS-0006 adds more copies.
  Also verified: no os.fsync anywhere in the tree, and on the newline
  half store.py's writer already names it while settings.py,
  credentials.py and insights.py do not -- that half needs no decision
  and can land with the fsync. The directory fsync that makes os.replace
  durable needs a platform guard: a directory cannot be opened for fsync
  on Windows, which is a first-class target here.

  Resolved (2026-09-02): each of the four sites now flushes and fsyncs
  the temporary's descriptor before os.replace, and the three that left
  the newline to the platform now name it, so all four write LF as
  design.md's Persistence rule requires.

  Built INLINE rather than as the shared helper this item prescribes,
  for the reason the progress note above records: that helper is
  unbuildable without amending two accepted specs' INV-1. The helper
  question is NOT closed by this item -- PRESS-0006 will add more copies
  of the idiom, and extracting it is still a design change owing rule
  14's gate on PRESS-0001 and PRESS-0002.

  Scoped to the DATA fsync. The directory fsync is deliberately not
  here: syncing the temporary before the rename is exactly what the
  three specs promise -- the old file or the new one, never a truncated
  one -- while a directory fsync only makes a completed save survive a
  power cut, which no spec promises, and it is the half needing the
  Windows platform guard.

  No document change was owed: the code now conforms to design.md as
  written, so the scoping question that paragraph raised does not arise.
  PRESS-0060 is untouched -- it is about PRESS-0005 4.2, not this.

  Tests: tests/_durability_watch.py records mkstemp, fsync and replace
  in order and asserts each rename was preceded by an fsync of that
  temporary's own descriptor. It reads the file size AT the sync, so an
  fsync with no flush ahead of it fails too -- that mutation was run and
  caught, and it leaves no trace on disk for any assertion over the file
  to find. The newline half asserts what the code named, not the bytes,
  because os.linesep is LF here and a byte assertion passes against the
  defect. All seven tests were red before the change; gate green.

  Not verified on Windows: the test box deliberately has no Python
  (CLAUDE.md), and there is no packaged executable yet.

  Tidied (2026-09-02): a garbled duplicate of three paragraphs above sat
  at the end of this body, written with literal backslash-n sequences by
  a bad tool payload. It could not be removed until the Ants MCP gained
  op:set_body, and this body was rewritten with that verb.
  **Layman:** A power cut at the wrong moment could leave a file empty even though the code was written to make that impossible.
  Kind: review-fix.
  Source: review-code 2026-08-31 lanes settings/credentials/store/insights.

- ✅ [PRESS-0040] **Both network modules use except OSError as their typed-failure seam, and http.client.HTTPException is not one.**
  Confirmed by execution: issubclass(http.client.HTTPException,
  OSError) is False.

  insights.py:222 and publisher.py:326 both catch OSError as the seam's
  signal for "no answer". IncompleteRead (a truncated response body),
  BadStatusLine, LineTooLong and InvalidURL all inherit from Exception.
  urlopen can also raise a bare ValueError.

  Both module docstrings state that every failure is one of the typed
  exceptions; both are false.

  In insights it skips the documented stale-cache fallback, so a writer
  holding a good cache gets an unexpected-error screen instead of
  yesterday's numbers marked stale. In publisher it is worse: on the
  reference update it defeats OutcomeUnknown, which is the one place
  the design has decided it must never guess.

  Fix in _Urllib.request in both, catching (OSError,
  http.client.HTTPException, ValueError) and re-raising as OSError, so
  the seam contract is kept where it is implemented.
  Resolved (2026-09-02): _Urllib.request in both modules now catches
  http.client.HTTPException and ValueError and re-raises them as
  OSError, so the seam's contract is kept where it is implemented
  rather than at each call site. The raised error names only the
  host, so INV-7 still holds. Both module docstrings claimed every
  failure is one of the typed exceptions; that is now true.
  **Layman:** A half-received reply from the network escapes the app's error handling and shows an unexpected-error screen instead of the friendly message.
  Kind: review-fix.
  Source: review-code 2026-08-31 lanes insights/publisher.

- ✅ [PRESS-0041] **Neither network module sets a urlopen timeout, so a black-holed connection hangs forever.**
  Confirmed by execution: the string "timeout" appears nowhere in
  either insights.py or publisher.py. urlopen with no timeout uses the
  global default socket timeout, which is None unless something sets
  one, and nothing in src/ does.

  Not "slow" -- forever, with no cancellation path.

  It defeats insights' stale-cache fallback and design.md rule 8's
  promise that everything from S1 to S10 still works when Google is
  unreachable, because the code never reaches the point of raising
  Unreachable. In publisher, a hang on the PATCH means the writer never
  learns whether the publish went out.

  socket.timeout is a TimeoutError and therefore an OSError, so it maps
  onto the existing Unreachable / OutcomeUnknown handling once set.
  Expose it as a parameter so a test can drive it.

  NO TOOL CATCHES THIS. Checked: bandit B113 (request_without_timeout)
  reads the requests and httpx modules only -- its plugin source does
  not mention urllib. This is a gap in the available tooling rather
  than in how check-code was configured.
  Resolved (2026-09-02): a thirty-second timeout in both modules,
  passed on every request and exposed as a constructor argument so a
  test can drive it. It bounds each socket operation rather than the
  whole request, so a large first publish that keeps making progress
  is not cut off.

  Measured against a socket that accepts and never answers:
  TimeoutError in 0.44s at a 0.4s bound, where the old code waited
  indefinitely. socket.timeout is an OSError, so it lands on the
  existing Unreachable / OutcomeUnknown handling unchanged.
  **Layman:** If the network goes strange in a particular way, the app stops responding and never recovers on its own.
  Kind: review-fix.
  Source: review-code 2026-08-31 lanes insights/publisher.

- ✅ [PRESS-0042] **The owner-only guarantee on the fallback credentials file is asserted and never verified.**
  The sweep's one raw CRITICAL, and it stays CRITICAL after
  calibration.

  ADR-0003 states a CAPABILITY test -- "where a file cannot be made
  private to one user there is no fallback: setup stops and says so".
  credentials.py:213 implements a PLATFORM proxy instead: it refuses
  Windows and allows everything else.

  tempfile.mkstemp requests 0600, but a mount's fmask / file_mode
  overrides it on every filesystem that does not enforce POSIX modes --
  vfat, exFAT, NTFS, CIFS/SMB and many FUSE mounts -- where the result
  is typically 0644 or 0666 and chmod returns EPERM. os.replace carries
  that permissive mode onto the target. credentials.py:231-245 never
  stats the result, so write("file", ...) returns None for success with
  the key readable by anyone on the machine.

  WHY THIS IS NOT OUT OF SCOPE FOR A SINGLE-USER APP: PRESS-0002 3
  decision 1 names the exact scenario as its own justification -- "the
  writer chooses where Pressless sits, which may be a shared or
  removable drive". Windows is refused for this reason; Linux on a USB
  stick is the same defect and is allowed. 4.6's measurement was taken
  on ext4 and is asserted, never checked, at runtime.

  Fix: os.fstat(handle).st_mode & 0o077 on the mkstemp descriptor
  BEFORE the secret is written into it; discard and raise NoStore where
  any group or other bit is set. Checking the temp rather than the
  target means the secret never touches a permissive filesystem at all,
  and it costs one syscall on a path that already exists.

  Pair with the read side: credentials.py:258 follows symlinks and
  checks neither ownership nor mode, so on the same drive another user
  can substitute a file and read() hands their token to the Publisher.
  Resolved (2026-09-02): _write_file now reads the mode off the
  descriptor mkstemp returned, before the secret is written into it, and
  raises NoStore where any group or other bit is set. That is ADR-0003's
  capability test rather than the platform proxy that stood in for it,
  and checking the temporary rather than the target means the secret
  never reaches a filesystem that cannot keep it private. One syscall on
  a path that already existed. Test
  test_a_folder_that_cannot_keep_a_file_private_is_refused, proven red
  first with DID NOT RAISE; it fakes fstat, since that is the one call
  reporting what the mount actually granted. Verdict space read whole
  rather than sampled: only the owner bits pass, so 0600 and 0700 are
  allowed and every mode carrying a group or other bit is refused.
  PRESS-0002's write table, its § 4.6 measurement and its § 10 table now
  say so. The read side is NOT done and is filed as PRESS-0085 -- it
  needs a decision that contradicts _write_file's own written design
  choice, so it owes a rule 14 gate rather than a quiet edit.
  **Layman:** On some kinds of drive the file holding the publishing key can end up readable by anyone, and the app reports success anyway.
  Kind: security.
  Source: review-code 2026-08-31 lane credentials.

- ✅ [PRESS-0043] **A missing or empty site folder deletes the whole published site in one commit and reports success.**
  Raised from the lane's HIGH to CRITICAL in calibration: it needs no
  adversary and no unusual input.

  Confirmed by execution: Path.rglob("*") on a non-existent directory
  returns an empty iterator with NO exception, and publish() has no
  is_dir() guard. So publisher.py:168 gives local == {}, and :179-182
  puts every unprotected remote path into `removed`. A clean Outcome is
  returned.

  Reached by a mis-set site_folder, an unmounted drive, or a Builder
  that failed before writing. Nothing in the module or in Settings
  guards it, and ADR-0002 says this class is uncaught downstream.

  Fix: precondition at the top of publish() -- refuse a folder that is
  not a directory -- plus a refusal when `uploaded` is empty and
  `removed` covers the whole remote set. A full wipe is never a
  legitimate publish.
  Resolved (2026-09-02): two preconditions in publish(). A folder that
  is not a directory is refused before the first request; a publish that
  would remove every unprotected path while writing none is refused
  after the listing is read and before the first write. Both raise
  PublishError, and the spec's failure table carries both. Tests
  test_a_site_folder_that_is_not_a_directory_is_refused and
  test_a_publish_that_would_empty_the_site_is_refused, each proven red
  first with DID NOT RAISE. No existing publish fixture reaches either
  guard -- confirmed by reading the fixtures, not by running them.
  **Layman:** If the folder the app publishes from is wrong or empty, it wipes the live site and tells you it worked.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane publisher.

- ✅ [PRESS-0044] **The untouchable rule has two diverged implementations, and the one that silently protects nothing is the safety-critical one.**
  Raised from HIGH to CRITICAL: with the item above, this is the
  site-destruction pair. The untouchable list is the single guard
  against the deletion PRESS-0009 2 calls unrecoverable.

  publisher.py:401-409 does `path.split("/", 1)[0] in untouchable`.
  publisher.py:412-422 (_within_prefix) rstrips a trailing slash and
  accepts multi-segment values, and its docstring claims "the same rule
  4.4 gives the untouchable list". It is not the same rule.

  Confirmed by execution:
    untouchable='CNAME/'          protects 'CNAME'           -> False
    untouchable='docs/robots.txt' protects 'docs/robots.txt' -> False
    _within_prefix('docs/robots.txt', 'docs/')               -> True

  A nested entry protects NOTHING -- not even itself -- because only a
  path's first segment is compared against the whole entry.

  Nothing enforces the form: settings.py:96-101 validates only
  isinstance(entry, str). So a hand-edited settings.json, or the Setup
  code that has not been written yet, disables the guard with no error
  at any layer.

  Fix on both sides: normalise in _is_protected, and reject a malformed
  entry in settings.py's loader so it is loud rather than inert.
  Resolved (2026-09-02): _is_protected now ignores a trailing slash on
  an entry, and settings.load refuses an entry it cannot resolve to a
  root name -- one naming a path inside a directory, or empty. Both
  sides move because a hand-written settings file reaches the Publisher
  without passing the loader. A trailing slash is not refused at load:
  it names one root entry unambiguously. _within_prefix's docstring no
  longer claims a rule it does not share. Verdict diff of old against
  new over the real population: 5 of 110 moved, every one a
  trailing-slash entry and every one toward more protection; no
  well-formed entry changed verdict.
  **Layman:** The list of files the app promises never to touch stops working if an entry is written in a slightly different but reasonable form -- with no error anywhere.
  Kind: security.
  Source: review-code 2026-08-31 lane publisher.

- ✅ [PRESS-0045] **No Content-Type header, so all four JSON writes go to GitHub as form-encoded.**
  Confirmed by execution against urllib's own handler: with a JSON body
  and no Content-Type set, the header actually sent is
  "application/x-www-form-urlencoded". publisher.py:315-319 sets
  Authorization, Accept and User-Agent and no Content-Type.
  AbstractHTTPHandler.do_request_ inserts that default whenever
  request.data is not None.

  PRESS-0009 4.3 specifies four JSON writes against a documented JSON
  API.

  Whether GitHub tolerates it cannot be settled from here -- 10 of that
  spec declares the live API an unrunnable region, and the test double
  never runs _Urllib, so this is precisely the defect class the suite
  cannot see. If GitHub does not tolerate it, every write fails on the
  first real publish.

  Fix: add "Content-Type": "application/json". One line, and it removes
  the largest unverified assumption in the module.
  Measured (2026-09-02) against the live API, in the same throwaway
  repository PRESS-0072 used. Both halves of this item are now settled,
  and they point opposite ways.

  The header claim is CONFIRMED. Replicating publisher.py's headers --
  Authorization, Accept, User-Agent, no Content-Type -- and reading
  urllib's own request object after the call:

    Content-Type actually transmitted: application/x-www-form-urlencoded

  So the module really does describe its JSON as form-encoded.

  The CONSEQUENCE claim is refuted. GitHub accepts it: the same POST to
  git/blobs returned 201, as did the control carrying
  Content-Type application/json. So "if GitHub does not tolerate it,
  every write fails on the first real publish" does not happen -- it
  tolerates it.

  This item stays open and the one-line fix is still right: sending a
  header that contradicts the body is wrong whether or not the far end
  is forgiving, and tolerance measured today is not a guarantee. But it
  is no longer the largest unverified assumption in the module, because
  it is no longer unverified. Reprioritise it as an ordinary correctness
  fix rather than a release blocker.
  Resolved (2026-09-04). _call now sets Content-Type: application/json,
  but only where a body exists. The condition is not decoration: measured
  against urllib's own handler, a body-less GET has no default inserted,
  so declaring a type for a request with no body would be a second wrong
  claim rather than a fix. No spec invariant governs request headers, so
  no document was edited. A regression test asserts the header on every
  §4.3 write and its absence on every body-less request; a mutation probe
  killed all three routes the defect could return by -- dropped as
  redundant, set unconditionally, and set to the wrong value.
  **Layman:** The app tells GitHub its messages are one format while actually sending another.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane publisher.

- ✅ [PRESS-0046] **OutcomeUnknown covers only the OSError branch, the rate-limit handling has three defects, and fetch_previous is not atomic.**
  Three MEDIUMs in one module, grouped because they share the failure
  path.

  OUTCOME (publisher.py:219-222, :343-345). A 5xx ANSWER to the
  reference update raises plain PublishError, though a 502 after the
  ref was applied leaves state exactly as unknown as a dropped
  connection. PRESS-0009 6 generalises every non-OutcomeUnknown row to
  "unchanged", so the Face would tell the writer his site had not moved
  when it may have -- the S6 breach 2 says the design exists to
  prevent. Fix: with outcome_unknown set, map any status outside {200,
  201, 409, 422} to OutcomeUnknown; 409/422 prove refusal and stay
  Conflict.

  RATE LIMITS (publisher.py:441-459, :465-466). (a) GitHub's PRIMARY
  limit answers 403 with x-ratelimit-remaining: 0 and no Retry-After,
  so it falls through to Refused and tells the writer to re-enter a key
  that is fine; x-ratelimit-reset is never read. (b) A hintless 429
  waits PACE_SECONDS, so MAX_RETRIES = 4 exhausts in about four seconds
  against GitHub's documented 60. (c) max(float(after), 0.0) has no
  upper bound, so Retry-After: 3600 becomes a one-hour blocking sleep.

  FETCH (publisher.py:282-285). fetch_previous is not atomic and does
  not clear `into`, so a partial failure leaves a hybrid of previous
  and pre-existing files that the Face cannot distinguish from a
  complete fetch. Undo is PRESS-0009 2's highest-value safety feature
  and publishing a hybrid is the failure it must not produce.
  Resolved (2026-09-04): all three fixed in f375cc6, each test run red
  against the old code first. OUTCOME narrowed from the finding's own
  prescription: it asked for every status outside {200, 201, 409, 422},
  which would contradict §6's Refused row and hide a rejected key behind
  "your site may have moved". Only a 5xx is genuinely ambiguous, since
  GitHub authenticates and validates before it acts. RATE LIMITS all
  three: the primary limit's x-ratelimit-reset is read, a hintless breach
  waits the documented minute, and a hint too long to honour raises
  RateLimited rather than sleeping. Verdict-diffed over 96 status/header
  combinations -- 8 moved, 88 unchanged, including every 403 carrying no
  rate-limit header. FETCH stages inside the target and moves into place
  only once every file is fetched. Spec §4.3, §4.5, §6 and §10 updated;
  rule 14 answered No in the commit body.
  **Layman:** Three separate ways the publishing step can mislead the writer about what happened.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane publisher.

- ✅ [PRESS-0047] **An entry saved with Windows line endings is rejected, and the message misstates the cause.**
  store.py:139-144 does text.partition("\n\n"). A CRLF file contains
  "\r\n\r\n" and therefore no "\n\n" substring, so partition finds no
  separator and every CRLF entry raises StoreError "has no blank line,
  so where the header ends and the body begins is undecidable".

  Confirmed by execution against a CRLF fixture.

  PRESS-0005 1 (S3) invites the writer to open entries without
  Pressless, the app ships on Windows, and a Windows editor that
  normalises on save turns his own entry into an unreadable file with a
  diagnosis that sends him hunting for something that is not the cause.

  PRESS-0005 4.2 pins CRLF on the WRITE side and is silent on the read
  side, so which side is wrong is a contract question -- see the
  document item filed alongside this. The error text is wrong either
  way.

  Fix: accept "\r\n\r\n" as a separator on read, keep writing LF (4.2
  already normalises), or at minimum detect \r\n and say so.
  Resolved (2026-09-02): read() now accepts both spellings of the blank
  line that ends the header and takes whichever comes FIRST. Order is the
  part that matters -- a body may hold blank lines of its own, so a reader
  trying "\r\n\r\n" ahead of "\n\n" splits inside the body and reports a
  header line with no colon. That mistake has its own test, which passes
  before the fix and so was proved by mutation rather than by a red run.

  The body is unchanged by the fix: §4.4 forbids a repair and INV-5 keeps
  every line break the writer typed, so a CRLF body stays CRLF. read()
  still decodes bytes rather than opening text, so no newline translation
  reaches it. Writing is untouched -- §4.2 already pins LF there.

  Took the "accept \r\n\r\n on read" branch this item offered rather than
  the minimum "detect and say so". The standing requirement is that the
  app runs on Windows as well as on Linux, and a message that correctly
  names the cause still leaves the writer unable to open his own entry.

  This does not settle the contract question. PRESS-0005 is silent on the
  read side, so nothing in it was contradicted, but nothing in it now
  states the behaviour either -- PRESS-0060 still owns that, and its
  choice is now recording what was built rather than deciding it.
  **Layman:** Open an entry in a Windows editor, save it, and the app says the file has no blank line -- pointing at a blank line that is plainly there.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane store.

- ✅ [PRESS-0048] **Three holes in the extra-field guard silently corrupt an entry, including replacing the writer's title.**
  store.py's _refuse_what_the_format_cannot_carry checks an extra
  field's name for newline and carriage return, and for nothing else.
  All three confirmed by execution.

  1. COLON IN THE NAME (:315-317). extra=(("A:B","v"),) writes "A:B: v"
  and reads back as ('A', 'B: v').

  2. NAME COLLIDING WITH A RECOGNISED FIELD (:236) -- the worst of the
  three, and worse than the lane reported. read's loop is last-wins, so
  Entry(title="Real", extra=(("Title","Other"),)) reads back with
  title='Other' and extra=(). The writer's actual title is REPLACED and
  the extra field disappears. With "Slug" the file becomes permanently
  unreadable via the stem check at :182.

  3. NEAR MISS (:157-171). Matching is exact and the name side is never
  stripped, so " Title: x" routes to extra and write() then emits an
  empty "Title: " alongside the original line.

  The exposed caller is Import (PRESS-0007), which builds extra from
  the WordPress export -- so fixing this before Import is written is
  the difference between a refusal and a corrupted archive.

  Fix: refuse ":" in a name, refuse a name in RECOGNISED_FIELDS, refuse
  an empty name; strip the name before comparing.
  Resolved (2026-09-02): all three, and each was reproduced before the
  fix rather than taken from the report.

  The guard now refuses an extra name that is empty once stripped, that
  contains a colon, or that matches a recognised field once stripped.
  read() compares the header name stripped, so a near miss is the field
  it looks like rather than a new one -- which is what stopped
  " Title: x" reading back as an empty title and then emitting a second,
  empty Title line beside the original.

  The collision test is parametrized over RECOGNISED_FIELDS itself
  rather than a copy of it, so a field added to the format is refused
  here too instead of the list going quietly out of date.

  An ordinary extra field still survives a round trip, asserted -- the
  guard could otherwise have been met by refusing every extra, which
  would break ADR-0001's promise in the act of keeping it. Five
  mutations killed, including that over-strict one.

  The archive conformance run passes with the stricter guard, so the
  real export carries no extra field this refuses. That matters for
  PRESS-0007: Import builds extra straight from the export, and this
  landing first is the difference between a refusal and a corrupted
  archive.
  **Layman:** An unusual field name in an entry file can quietly overwrite the entry's title or scramble its contents.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane store.

- ✅ [PRESS-0049] **A settings file with one undecodable byte escapes load() and save() as neither NotSetUp nor SettingsError.**
  Confirmed by execution: the escape is a UnicodeDecodeError, which is
  a ValueError and NOT an OSError.

  settings.py:70 does target.read_text(encoding="utf-8") inside a try
  whose arms catch FileNotFoundError and OSError. Neither matches, so
  it escapes load() uncaught. PRESS-0001 4.3's row -- "File present,
  not valid JSON or not decodable as UTF-8 -> SettingsError, naming the
  file" -- is not implemented.

  The intended catch EXISTS, at :78, as except (ValueError,
  UnicodeDecodeError) around json.loads(text) where text is already a
  str -- so json.loads can never raise UnicodeDecodeError there. The
  guard sits in the one place it cannot fire and is absent from the
  place it can. save() repeats it at :154/:162.

  The module's own docstring at :7-9 names the triggering scenario: a
  cp1252 write on Windows of an accented site_folder, "written here and
  unreadable there".

  Consequence: PRESS-0011, which will handle NotSetUp and
  SettingsError, gets an exception in neither family, so a one-byte
  corruption crashes rather than being reported.

  Fix: catch UnicodeDecodeError before the OSError arm at both sites,
  and drop the unreachable one from :78 and :162.
  Resolved (2026-09-02): both reads now catch UnicodeDecodeError, and
  the unreachable half is dropped from both json arms rather than left
  there reading as cover -- json.loads is handed a str and can never
  raise it.

  The fix is small; what made it worth checking carefully is that the
  guard already existed, one block down, in the one place it could not
  fire. A reader scanning for it finds it and moves on.

  One mutation, killing both tests -- load() and save(), the second
  reached while the writer is trying to save.
  **Layman:** One corrupted character in the settings file crashes the app instead of producing the friendly message that was written for exactly that case.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane settings.

- ✅ [PRESS-0050] **The one unguarded get_keyring() breaks a contract the rest of the module keeps exactly.**
  credentials.py:62 is the only get_keyring() call in the module
  outside a try; write() at :119-124 and _read_keyring() at :167-172
  are both guarded. So an untyped exception escapes choose().

  This breaches PRESS-0002 4.3's "Every one of these is typed, and that
  is a requirement rather than tidiness", and the named consequence is
  that the Face's last-resort catch tells the writer something
  unexpected went wrong during setup.

  Reachable with no adversary. keyring's core.load_config() reads
  ~/.config/python_keyring/keyringrc.cfg and calls load_keyring()
  outside its own except guard, so a stale config naming an uninstalled
  backend -- the ordinary state after uninstalling keyrings.alt --
  raises ModuleNotFoundError straight through choose(). class_.priority
  can also raise RuntimeError by the library's documented convention.

  Fix: wrap :62, raising CredentialError naming the exception type.
  NoKeyringError cannot arise here, so the existing discriminator is
  unaffected.
  Resolved (2026-09-02): choose()'s get_keyring() is wrapped, raising
  CredentialError naming the exception type.

  The guard is deliberately narrow and a second test holds it there.
  NoKeyringError comes from the probe write below rather than from the
  load, and it is §4.2's discriminator for "no store at all" -- widening
  the new guard over the probe would stop the file fallback ever firing,
  and a machine with no store would be told its store is broken. Two
  mutations killed, including that widening.
  **Layman:** A leftover setting on the machine can make setup fail with an unexpected-error screen instead of a clear message.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane credentials.

- ✅ [PRESS-0051] **A third-party backend's own error message can carry the secret into an exception INV-6 says never holds one.**
  credentials.py:120-124 interpolates {exc} into a CredentialError, and
  uses `from exc`. exc is a message produced by an arbitrary third-party
  backend that was JUST HANDED the secret as an argument. The module
  has no control over what a backend puts in its message, and `from
  exc` additionally exposes it through __cause__ to anything that
  formats the chain -- a traceback, or PRESS-0003's rolling log.

  WHY THE TEST CANNOT SEE IT: PRESS-0002 5's INV-6 test uses patched
  stores, so it proves only that the module's own literals are clean.
  The invariant is stated absolutely and is checked against a
  substitute that cannot breach it.

  Fix: on this one site interpolate type(exc).__name__ instead of
  {exc}, and use `from None` so the cause cannot carry the value into a
  formatted chain. The other interpolation sites (:78, :171, :240,
  :248, :262, :267) never have a secret in scope and can keep {exc}.

  See also the document item on INV-6's test surface.
  Resolved (2026-09-02): the site now names the exception TYPE rather
  than the backend's message, and raises from None. Both halves were
  needed and the second is the one a str/repr assertion cannot see --
  __cause__ is formatted by a traceback and by PRESS-0011's rolling log,
  so from exc would have carried the value there even with a clean
  message.

  A new test hands the module a backend whose exception message quotes
  the secret, which is what the existing INV-6 test could not do, and
  asserts the formatted exception chain as well as str and repr. Three
  mutations killed: the original defect, the clean-message-but-from-exc
  case, and an over-correction naming nothing at all.

  One correction to this item's own reasoning, recorded because it was
  checked: the other {exc} sites were said never to have a secret in
  scope, and _write_file does take one. What makes its three sites safe
  is narrower -- their exceptions come from mkstemp, fstat and the write
  syscalls, none of which is handed the value, and an OSError's message
  is an errno and a path. They keep {exc}.

  The document item on INV-6's test surface is untouched by this. The
  new test sits beside INV-6 rather than replacing its clause, so the
  spec still describes a test that proves less than the invariant
  claims.
  **Layman:** If the password store fails in an unusual way, its complaint could quote the publishing key back into an error message.
  Kind: security.
  Source: review-code 2026-08-31 lane credentials.

- ✅ [PRESS-0052] **Both network modules let the Authorization header follow a cross-host redirect.**
  Found by two lanes independently.

  Confirmed by execution: urllib's HTTPRedirectHandler.redirect_request
  source contains no Authorization handling at all -- it copies every
  header except the content headers onto the redirect target, including
  a different host, and follows up to 10 hops. The requests library
  strips Authorization on a cross-host redirect; urllib does not.

  publisher.py:126-131 carries "Authorization: Bearer <the publishing
  key>", which can rewrite the writer's whole site. insights.py:137
  carries the Google OAuth token.

  TLS to a pinned hostname makes this unlikely rather than impossible,
  and neither API legitimately redirects here.

  Fix, once, shared: an opener whose redirect handler strips
  Authorization on a host change, or refuses 3xx outright.
  Resolved (2026-09-02): both modules build their opener with a
  redirect handler that drops Authorization when the origin changes,
  where origin is scheme, host and port. A same-origin redirect keeps
  the header, so a renamed repository's 301 still works.

  "Fix once, shared" was not available. Each module's INV-1 forbids
  importing any pressless module but Settings, so a shared helper
  would breach both; two copies is below the Rule of Three.

  Proved over real sockets outside the tree: a cross-origin redirect
  is still followed and the target sees no Authorization header, a
  same-origin one still carries it. The committed tests open no
  socket, per both test files' own rule.
  **Layman:** If a server redirected the app somewhere else, it would hand over the publishing key or the Google token to whoever answered.
  Kind: security.
  Source: review-code 2026-08-31 lanes insights/publisher.

- ✅ [PRESS-0053] **Both file formats refuse a newer version on read and silently downgrade it on write.**
  Found by two lanes independently, same shape in both modules.

  settings.py:170-172 -- save() carries an existing file's unknown
  keys forward while unconditionally stamping version: 1, and never
  looks at the version it read. credentials.py:222-229 -- _write_file
  never checks the existing version, while _read_file:191-196 does.

  So the same file that the read path refuses "rather than guessing at
  it" is guessed at on the write path. An older build run over a file
  written by a later Pressless produces a file labelled v1 still
  carrying v2's keys; the old build then reads it and the new build
  rejects its own settings.

  Unreachable until a v2 exists, which is exactly why it is cheap to
  fix now.

  The code matches PRESS-0001 4.2 as written, so that document needs
  the write-side row too -- filed separately.
  Resolved (2026-09-02): both write paths now refuse a file whose
  version this build does not write, so neither relabels a file another
  Pressless wrote.

  Both checks look only at a file that is THERE -- setup's first save has
  nothing to carry, and refusing it would make the app unusable from the
  start. A counter-case test in each suite holds that, and it is not
  decoration: the over-strict mutation kills five tests in settings and
  seven in credentials, so refusing everything is not a way to pass.

  Four mutations killed.

  The document side stays with PRESS-0057, as this item said: PRESS-0001
  §4.2 has no write-side version row, so the code matched the spec as
  written and the spec is what is short.
  **Layman:** An older copy of the app can quietly relabel a file written by a newer one, so neither can then read it properly.
  Kind: review-fix.
  Source: review-code 2026-08-31 lanes settings/credentials.

- ✅ [PRESS-0054] **A brace anywhere inside a colour mark silently kills the mark, and a deeply nested line crashes the parser.**
  Three defects in the scanner, grouped because they share the nesting
  path.

  BRACE COUNTING (marks.py:363). `if nests and text[i] == closes[0]:
  depth += 1` increments on ANY literal { character, not on a mark
  opener. PRESS-0004 4.5 says "a nested {...} opener increments a depth
  counter". So `{accent}the set {x} of things{/}` consumes the real
  {/} as a decrement, _closes_at returns None, and the whole line falls
  out as literal text -- the writer silently loses his colour for
  typing a brace. A balanced variant shifts the boundary instead. Same
  for muted, the hex colour and rainbow. 6 has no failure row for it.

  UNBOUNDED RECURSION (:388 and :491). _scan recurses per nesting level
  and node_html recurses again on render, with no depth bound. About
  5 KB on one line raises an uncaught RecursionError, where 6 promises
  literal text for malformed input and names photo_src as the only
  thing that raises. Fix with a depth cap that falls back to literal --
  the degradation the module already documents.

  QUADRATIC SCAN (:352-366). _closes_at scans to end of line at every
  position where an opener matches and no closer exists. The asterisk
  family is short-circuited by the adjacency guards at :380-382; the
  brace marks have no such guard. "{accent}a" * 5000 is on the order of
  2.25e8 steps.
  Resolved (2026-09-02), all three, each reproduced before the fix.

  Brace counting fires on an opener now, any brace mark's and with the
  argument validated, which keeps the {accent}{muted}x{/}{/} nesting the
  scanning section names as one it must accept. No spec change: §4.5
  already says a nested opener increments the counter, so this was code
  diverging from the contract.

  Nesting is bounded at 64, past which the rest of the line is literal.
  No amendment either: §6 already promises literal text for malformed
  input and names photo_src as the only thing that raises, so an
  implementation raising RecursionError breached it as written. The
  number is how that promise is kept rather than a new promise -- if the
  spec should pin it, that is a document item and not this one.

  The quadratic scan is reduced rather than removed, and it is worth
  saying which: whether the closer occurs at all is now checked once, so
  4000 unclosed openers went from 8.2s to 0.04s, but the check is still
  quadratic in C. 20000 openers is 0.65s.

  Verdicts diffed over the real population -- 729 posts, 11,221 lines,
  173 containing a brace -- and ZERO moved between the old scanner and
  the new one. That is the writer's real prose, NOT the marks archive
  conformance run, which cannot run on this machine because it needs a
  generator in a private workspace. Evidence the change is surgical on
  real text; not a substitute for INV-5.

  Five mutations killed, including narrowing the brace family to one
  mark and dropping the argument check.
  **Layman:** Type an ordinary curly bracket inside coloured text and the colour silently vanishes from the published page.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane marks.

- ✅ [PRESS-0055] **The photograph mark's name reaches the caller's file world unconstrained, though the spec says the escapes are that boundary's whole defence.**
  marks.py:208's _PHOTO_ARG captures `name` as any run of characters
  except | and }. marks.py:177 does
  _escape_attr(photo_src(node.name)) -- so the escape happens AFTER
  photo_src has already been called on the raw string.

  What reaches the caller: "../../../../etc/passwd", "..\\..\\", a
  leading /, a NUL, a URL. Also "{photo:   }", since the pattern admits
  a whitespace-only argument.

  PRESS-0004 5 states "INV-4 and INV-8 are that boundary's whole
  defence, and there is no other sanitiser downstream". `name` passes
  through NEITHER on its way into photo_src, so that sentence is not
  true of this path.

  The HTML sink itself is safe -- _escape_attr cannot be broken out of,
  and the lane confirmed every other sink in the module is escaped. It
  is the CALLABLE argument that is unconstrained.

  The consumer that will build a path from it is PRESS-0008, not yet
  written. Constraining the grammar now is a one-line change;
  constraining it after two callers exist is a contract change.

  Fix: bar /, backslash, } and control characters in the name group.
  Assessed 2026-09-02, not started, and what it needs is now precise.

  Confirmed in the spec: PRESS-0004 pins no pattern for the photograph
  name anywhere. So the code is not contradicting a written rule -- but
  §5's "INV-4 and INV-8 are that boundary's whole defence, and there is
  no other sanitiser downstream" is FALSE of this path, since the name
  reaches photo_src through neither.

  That makes the fix two halves, and only one of them is free. Making
  the code defend the boundary is what turns that sentence true. But the
  constraint itself -- bar /, backslash, } and control characters, and
  refuse a whitespace-only name -- is a rule an implementer has to be
  TOLD, and nothing in the spec says it today. Adding it changes what a
  conformer builds, so it re-arms CLAUDE.md rule 14 and owes the full
  gate. review-contract --quick is forbidden for a gate another rule
  mandates, so there is no cheap route.

  Still worth doing soon for the reason this item already gives: the
  consumer that will build a path from the name is PRESS-0008, which is
  not written. One caller makes this a grammar change; two make it a
  contract change.

  Sequence, so the next session does not have to work it out: amend
  PRESS-0004 §4.2 with the name's grammar and §5 with an invariant
  holding it, gate the spec, then write the code and the test.
  Second reason to sequence it carefully, found while assessing it and
  better than the first: narrowing the name's grammar narrows what
  INPUT is accepted. A photograph mark whose name contains a slash stops
  forming a mark and becomes literal text on the page.

  Whether the writer's own twelve years contain such a name is exactly
  what INV-5's archive conformance run would answer, and that run cannot
  execute on this machine -- it needs a generator in a private
  workspace. The verdict diff used for PRESS-0054 does not substitute:
  the export is WordPress HTML rather than Pressless marks, so it says
  nothing about photograph marks.

  So the fix wants either that run, or a deliberate decision that a name
  with a slash was never valid and any entry carrying one is to be
  corrected. That is a decision, not a detail, which is a further reason
  the spec amendment comes first.
  DEFERRED TO ME by the user 2026-09-04, so this is the decision rather
  than a proposal. It differs from the two branches this bullet describes,
  and the difference is the point.

  DO NOT bar the slash wholesale. That is the only part of the fix that
  could turn an existing entry into literal text on the page, and it is
  the only part the archive run was needed to make safe. Every hazard this
  bullet actually names is reachable without it.

  The grammar to amend PRESS-0004 4.2 with: refuse a backslash, a colon,
  any control character, a leading slash, any `..` segment, and a name
  that is whitespace only. Allow an interior slash.

  Why that covers the named exposure. "../../../../etc/passwd" and
  "..\\..\\" carry a `..` segment; a leading slash is barred outright; NUL
  is a control character; a URL and a Windows drive path both need the
  colon. Traversal above the handed folder requires `..` or a leading
  slash, so barring those two closes it whatever the interior looks like.
  An interior slash alone is a plausible folder name a writer would use
  and is not a traversal.

  This needs no archive run, which is what unblocks it. If that run ever
  becomes available it can still tell us whether a `..` or a colon appears
  in a real name -- but those are corrections rather than a question,
  because no such name was ever meant to work.

  Sequence is unchanged and still applies: amend 4.2 with the grammar and
  5 with an invariant holding it, gate the spec, then the code and test.
  Section 5's claim that the escapes are the boundary's whole defence
  becomes true only when the code enforces this.
  Resolved (2026-09-06), folded into PRESS-0059's gate on the user's
  instruction, since both amend the same two sections and one gate then
  covers both.

  The decision recorded above was followed except on the slash, and the
  reason is new evidence rather than a change of mind: the 4b sweep found
  that PRESS-0006's INV-11 already refuses a photograph name carrying a
  separator, with a shipped test, so a photograph in a subfolder could be
  written into an entry and never stored. Put to the user, who barred the
  slash in Marks. The two contracts now agree, and Marks is the stricter of
  the two.

  The archive run was never needed: it could only have spoken about
  WordPress HTML, which carries no Pressless photograph marks.

  Grammar, code and test all landed. Five mutations killed, one per route
  the invariant's own breakage clause names.
  **Layman:** A photo name in an entry is passed straight out to whatever looks the file up, without being checked first.
  Kind: security.
  Source: review-code 2026-08-31 lane marks.

- ✅ [PRESS-0056] **Five unpinned Insights behaviours: a backwards clock, the cache folder, the property id shape, one cache slot, and a zero-visitor report.**
  All five follow from the module having no spec (filed separately);
  grouped because one document decides them together.

  BACKWARDS CLOCK (insights.py:180). The freshness test is one-sided:
  `now() - fetched_at < max_age_seconds`. Confirmed -- a negative age
  always passes, so after an NTP correction, a manual clock change or a
  restored backup the cache reads FRESH forever and shows old numbers
  labelled current, which is worse than showing them stale. Fix:
  require 0.0 <= age < max_age.

  CACHE FOLDER (:150-151). cache_path takes a caller-supplied folder
  with no relationship to settings.site_folder, while the comment at
  :41-42 asserts "never the site folder, which is published in full".
  If the Face passes it, the Builder copies it and the Publisher
  uploads it -- country-level readership data becomes publicly
  fetchable. The module asserts an invariant it cannot keep. Fix:
  refuse a folder that is, or is under, settings.site_folder.

  PROPERTY ID SHAPE (:202). design.md and PRESS-0001 both fix it as
  numeric; settings.py:137 type-checks only, while repository,
  site_folder and store all get shape checks eleven lines earlier under
  the stated reasoning "Shape, not merely type". A pasted G- tag gives
  "Google answered 404" instead of a sentence naming the confusion.

  ONE CACHE SLOT (:322-325). _cached rejects any other window and
  _store overwrites, so the moment the dashboard offers a second window
  the quota guard protects nothing -- one API call per click.

  ZERO VISITORS (:253-256). GA4 omits default-valued fields; if totals
  is absent on a zero-row report, a quiet week raises instead of
  returning zero. Open: unverified against the live API.
  Progress (2026-09-04): items 1, 2 and 5 fixed in 21969df, each proved
  red first. The freshness test is bounded at both ends; read() refuses a
  cache folder inside the site folder before any request; a window with no
  rows and no total reads as zero. That last is deliberately narrow -- an
  answer carrying rows but no total is still refused, since summing them
  is the overstated number that refusal exists to keep out -- and remains
  unverified against the live API, as the finding said.

  Items 3 and 4 are NOT done, and neither is a coding decision. Item 3
  (property id shape) needs a PRESS-0001 §4.3 row: that table enumerates
  the shape refusals and does not list this field, so adding the check
  re-arms CLAUDE.md rule 14. §4.1 and design.md already call the field
  numeric, so the check conforms to them -- it is the refusal table that
  is silent. Item 4 (one cache slot) is a design question the module has
  no spec to answer: it is latent until the dashboard offers a second
  window, so it belongs with PRESS-0063. Both put to the user.
  Resolved (2026-09-04): items 1, 2 and 5 in 21969df; item 3 in 7583759
  with the PRESS-0001 §4.3 amendment, gated by review-contract to its cap
  (loops 4 and 5, ten verified and ten fixed, plus one filed as
  PRESS-0091). Item 4 is NOT fixed and is not outstanding here: the user
  routed the one-cache-slot question to the Insights spec, PRESS-0063,
  which is where how many windows to cache gets decided. It is latent
  until the dashboard offers a second window.

  The gate paid for itself twice over on the way. It found that loop 4's
  own fix left save()'s version gate looser than load()'s, so a file
  load() refuses was one save() would relabel and carry forward -- the
  PRESS-0053 harm by the route PRESS-0066 closed on the read side only.
  Fixed in 5ad9a4e. It also found §4.3 pinned no character set for
  repository while the code enforces one, and that INV-2's own fixture
  cannot falsify its "neither is the other" clause.
  **Layman:** Five things the analytics part does that nobody ever decided, each of which can mislead or misfire.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane insights.

- ✅ [PRESS-0057] **PRESS-0001 has three gaps the code cannot be blamed for: no write-side version row, shape checks for three fields of five, and an INV-5 fixture that cannot see what it tests.**
  DOCUMENT SIDE. Gate with review-contract
  docs/specs/PRESS-0001-settings.md --genre spec. None of these is a
  code defect: the code conforms to what is written.

  1. 4.2 says the file is "written from the schema, never from what was
  read", and there is no row deciding what save() does when the
  existing file's version is NEWER than this build's. The read table
  refuses such a file; the write table has no equivalent. See
  PRESS-0053.

  2. 4.3 requires shape validation for repository, credentials.store
  and site_folder, and type-only for untouchable and
  analytics_property_id -- though 2 calls the untouchable list the
  Publisher's WHOLE protection, and an entry that is empty or
  mis-segmented silently protects nothing (PRESS-0044). The property id
  is the one field design.md says is easy to confuse, and it is the one
  with no shape check (PRESS-0056).

  3. INV-5's prescribed fixture patches os.replace, so the invariant
  that exists to prove a crash never leaves a truncated file cannot
  observe the missing fsync that makes the claim untrue (PRESS-0039).
  The test surface needs to name durability, not just atomicity.

  Also open, raised by the lane and not settled: after any save() the
  file's mode becomes 0600 from mkstemp, discarding whatever it had.
  Nothing specifies the mode.
  2026-09-04: the 0600 note in this bullet's tail has a Store-side twin.
  PRESS-0074 item 3 raised the same unsettled question about store.py's
  write, and measurement there confirms the behaviour on both paths -- a
  fresh write is 0600, and a rewrite narrows an existing 0644 back to it.
  Nothing specifies the mode in PRESS-0001 or PRESS-0005.

  Settle it once here and apply the answer to both documents. Deciding it
  in one alone is a direction change in that document and leaves the other
  saying nothing, which is how the two drift. PRESS-0074 is closed on
  every other count and defers this item rather than pre-empting it.
  Decision (2026-09-06, user): every file Pressless writes is readable by
  its owner alone. That is what mkstemp already produces on both paths, so
  the rule records shipped behaviour rather than changing it, including the
  narrowing of a previously wider mode on rewrite. Specify it in PRESS-0001
  and PRESS-0005 together, in the same words, per this item's own warning
  against deciding it in one alone.

  Items 1 and 2 were checked against the current document and are already
  closed by later work. Item 1: 4.4 now states the write-side version
  refusal by 4.2's own test, and save() implements it (PRESS-0053). Item 2:
  4.3's shape row now covers untouchable and analytics_property_id, and
  load() validates the property id as ascii digits (PRESS-0044, PRESS-0056).
  Only item 3 and this mode question remain live.
  Resolved (2026-09-06). Items 1, 2 and 3 were checked against the current
  document and were ALREADY CLOSED by work that landed after this review was
  written: 4.4's write-side version refusal (PRESS-0053), 4.3's shape row for
  untouchable and analytics_property_id (PRESS-0044, PRESS-0056), and 4.4's
  sync with its own 10 row (PRESS-0039). Adding durability to INV-5's wording
  would have changed nothing anyone builds, so it was not written.

  Only the file-mode tail was live. Settled per the user's decision: every file
  Pressless writes is readable by its owner alone. Stated in PRESS-0001 4.4 with
  INV-8, and in PRESS-0005 4.5 with INV-11, in the same words, because either
  alone leaves the other silent.

  Gated with review-contract, two loops, three cold lanes each. Twelve verified,
  twelve fixed, none dismissed, empty tail. Cap reached at loop 2 and it was a
  VIOLENT cap -- three of the final loop's five findings landed on text loop 1
  had written. Six of the twelve landed inside the span that armed the gate.

  What the gate caught that the author could not: the rule was written
  unconditionally from a Linux measurement, while ADR-0003 records that Windows
  cannot deliver it and stops setup instead; INV-8's assertion proved only that
  nobody ELSE could read the file, passing against 0400 and 0000; and after the
  rule was scoped to filesystems enforcing POSIX modes, its test still skipped on
  os.name, which cannot see a mount. That guard is now the capability mkstemp was
  granted, shared in tests/_mode_support.py.

  Two things filed rather than folded in. PRESS-0097: Settings and the Store
  trust the mode mkstemp asked for where Credentials checks what was granted --
  adding that check would change behaviour on a drive where saving works today,
  which is not what was approved. And PRESS-0005 still owes its OWN review-contract
  gate: its 4.5 and INV-11 changed direction, and a document is not gated by
  appearing in another document's packet.

  Collateral fixed: SECURITY.md carried the same unconditional sentence,
  published hours earlier in a public repository.
  Correction (2026-09-06, later the same day): the line above saying
  PRESS-0005 still owes its own gate was true when written and is now
  false. That gate RAN -- two loops, three cold lanes each, thirteen
  verified and thirteen fixed, empty tail, cap reached. Loop-log rows 8
  and 9 of docs/specs/PRESS-0005-store.md carry it.

  Do not re-run it on the document as it stands. Only two of the thirteen
  findings touched the change that armed the gate, so the run was an audit
  rather than a gate, and PRESS-0005 is at the size where a spec starts
  paying for itself twice. What re-arms it is an authoring edit that
  changes direction, not this one.

  That run filed PRESS-0098 (list_slugs hands back names path_for refuses)
  and PRESS-0099 (nothing can remove an entry, though the design says a
  deleted entry is pruned). Neither was folded in; both need a decision.
  **Layman:** The settings design document is missing rules the code was never told to follow.
  Kind: doc-fix.
  Source: review-code 2026-08-31 lane settings -- document side.

- ✅ [PRESS-0058] **PRESS-0002's write table has no version row, and INV-6's test surface cannot detect the breach INV-6 forbids.**
  DOCUMENT SIDE. Gate with review-contract
  docs/specs/PRESS-0002-credentials.md --genre spec.

  1. 4.3's read table refuses a file from a later version "rather than
  guessing at it"; the write table has no such row, so the same file is
  guessed at on the other side. 2 point 4 flags exactly this class --
  "an on-disk shape an installation carries forward" -- and the
  contract implements the refusal in one direction only. Code side is
  PRESS-0053.

  2. INV-6 says no exception this module raises contains a secret
  value, and 5's test surface uses PATCHED stores. So it proves only
  that the module's own literals are clean, and cannot see a real
  backend's message being interpolated into a CredentialError
  (PRESS-0051). An invariant whose test substitutes the thing that
  would breach it is not falsifiable.

  3. Related, and the sharper one: ADR-0003 states a CAPABILITY test
  for the fallback file, and neither that ADR nor this spec gives it a
  test surface -- 4.6's measurement was taken once, on ext4, by hand.
  PRESS-0042 is the code side; the contract needs an invariant that
  binds at runtime.
  Resolved (2026-09-06). All three items were the document lagging behind
  shipped, tested code rather than a rule anyone still had to write.

  Item 1: the write table gained the version row its read side already
  carried. Item 2: INV-6's clause gained the failing store that makes it
  falsifiable, since every store in that suite is patched. Item 3:
  ADR-0003's capability test became INV-11, where before it was named in
  the coverage table and bound by no invariant.

  The gate is what earned this item its cost: two loops, six cold lanes,
  seventeen verified and seventeen fixed, tail empty, and FOUR code
  defects filed as PRESS-0100 and since fixed. The sharpest was a leak
  whose other half had been left: PRESS-0051 hardened write()'s keyring
  failure and left the read path folding the backend's own message in.

  Loop 6's row records the rest, including two errors of my own that each
  credited the wrong refusal for holding the file-store tests back.
  **Layman:** The credentials design document asks for a guarantee and then checks it in a way that cannot fail.
  Kind: doc-fix.
  Source: review-code 2026-08-31 lane credentials -- document side.

- ✅ [PRESS-0059] **PRESS-0004 has four passages the marks lane found wrong or unfalsifiable, including a trust-boundary sentence that is not true.**
  DOCUMENT SIDE. Gate with review-contract
  docs/specs/PRESS-0004-marks.md --genre spec.

  1. 5 says "INV-4 and INV-8 are that boundary's whole defence, and
  there is no other sanitiser downstream". FALSE of the photograph
  name, which passes through neither on its way into photo_src
  (PRESS-0055). This is the sentence an implementer of PRESS-0008 would
  rely on.

  2. 4.5 says a nested "{...} opener" increments the depth counter and
  the code increments on any literal brace (PRESS-0054). One side is
  wrong and 6 has no failure row either way, so a writer losing his
  colour has no documented explanation.

  3. 4.2's table specifies alt="" on every photograph. An empty alt
  declares a DECORATIVE image; these are content images on a public
  writing site, so a screen-reader user gets nothing where a caption
  exists and could have been referenced. 9's out-of-scope list does not
  mention accessibility, so this reads as unexamined rather than
  decided. Both document and code are on the wrong side.

  4. 4.6 and INV-4 state the text-escaping rule unconditionally, with
  no carve-out for rainbow -- which escapes one character at a time, so
  the "leave an existing character reference alone" branch can never
  fire inside it and &nbsp; reaches the page literally. A per-character
  span cannot hold an entity together, so the spec should say so.

  5. Open, and unverifiable from this tree: INV-5 claims byte-identity
  with a wpautop() in a sibling workspace that is not present here, so
  nothing in this repository can check it.
  Decision (2026-09-06, user) on item 3: a photograph's caption becomes its
  description where one was written, and a photograph with no caption stays
  decorative. Reuses text the writer already types, so it adds no step to
  placing a photograph. This settles the accessibility question 4.2's
  unconditional empty alt left unexamined; 9's out-of-scope list is not the
  place for it.
  Resolved (2026-09-06). Every item has a disposition.

  Item 1 fixed: §5 now names both routes out of Marks -- the HTML, defended
  by INV-4 and INV-8, and the photograph name, which leaves through
  photo_src before any escaping and is defended by INV-9.

  Item 2 needed no rule change: PRESS-0054 had already fixed the code side
  and found the spec right. §4.5 now says an opener increments the counter
  and a typed brace does not, and §6 gained the nesting-bound row
  PRESS-0054 left as a document question.

  Item 3 fixed in both places: a written caption is the description, no
  caption stays decorative (INV-10), and the code follows.

  Item 4 needed NO document edit. PRESS-0070 decided that finding the other
  way on 2026-09-04 -- the escaping rule was right as written and _rainbow
  was fixed instead. What the gate did find was next to it: §4.2 said one
  span per character where the unit is a whole character reference.

  Item 5 fixed: §5, §7 and §10 named the export as INV-5's only skip
  condition; the oracle in a private workspace is a second one.

  Gate: two loops, six cold lanes, twenty-one verified and twenty-one
  fixed, tail empty. Thirteen predated the change being gated, so the run
  was substantially an audit. Loop 4's row records the rest.
  **Layman:** The markup design document overstates what protects the published page, and specifies an accessibility choice nobody examined.
  Kind: doc-fix.
  Source: review-code 2026-08-31 lane marks -- document side.

- ✅ [PRESS-0060] **PRESS-0005 claims extra fields are kept byte-for-byte, and they are not; its read side is also silent on line endings.**
  DOCUMENT SIDE. Gate with review-contract
  docs/specs/PRESS-0005-store.md --genre spec.

  1. 4.2 says an unrecognised field is "kept byte-for-byte" and INV-4
  asserts byte-identical after read-then-write. Both are false, and
  measured:

    before b'...\nX:   spaced   \n\nbody\n'
    after  b'...\nCategories: \nTags: \nX: spaced\n\nbody\n'

  The round trip strips the value's surrounding whitespace AND injects
  Categories: and Tags: lines that were never in the file. The lane
  judged the DOCUMENT the wrong side for the stripping, since 4.2
  mandates the same normalisation for recognised fields and lists -- so
  the claim should be "preserved, with surrounding whitespace
  normalised". The injected lines were not reported by the lane and are
  mine; whether they are wanted is open.

  2. 4.2 pins LF on the WRITE side and says nothing about the read
  side, so whether a CRLF entry is meant to be readable is undecided --
  which is what makes PRESS-0047 a contract question rather than an
  obvious bug. The app ships on Windows and S3 invites external
  editing, so the document should choose.

  3. ADR-0001 has no version marker in the entry format, deliberately,
  while settings.py carries FILE_VERSION. Noted by the lane as a
  recorded choice rather than a defect; confirm it is still wanted
  before Import (PRESS-0007) writes twelve years of entries.
  Progress (2026-09-02): item 2 narrowed by PRESS-0047, which shipped the
  code side. read() now accepts a CRLF blank line as the header separator
  and leaves the body exactly as found; write is unchanged and still pins
  LF. So this item's item 2 is no longer a choice the document has to
  make -- it is a behaviour the document has to STATE, which per rule 14's
  carve-out records what was built and does not re-arm the gate on its
  own. Items 1 and 3 are untouched and still open.
  Progress (2026-09-02, second note): item 1 is WIDER than this bullet
  records, found by the review-contract run on PRESS-0005 and filed here
  rather than carried into that document.

  The byte-for-byte promise for unrecognised fields is stated in THREE
  places, not one: PRESS-0005 (§4.2 and INV-4), ADR-0001, and design.md
  § Persistence. PRESS-0005's two were corrected in that run — measured,
  `X-Note:  spaced  ` reads back as ('X-Note', 'spaced') and re-emits as
  `X-Note: spaced`, so the field survives but the line's spacing does
  not, and an implementer taking the word literally builds a different
  `extra` contract. The other two documents still say byte-for-byte, so
  they now disagree with the spec where before all three agreed and were
  wrong together.

  Fixing those two is a policy statement about the format's promise
  rather than a sentence repair, and each belongs to its own gate, which
  is why this run filed it instead. The open half of item 1 — the header
  lines the round trip injects — is untouched and still needs a decision.
  Item 1's open half is DECIDED (2026-09-02, by the user): the round trip
  stops injecting Categories: and Tags: lines. An entry the writer never
  gave them to comes back without them.

  The reason, in his words rather than the format's: the design promises
  everywhere else that his files survive the round trip, and twelve years
  of imported entries would otherwise every one gain two empty lines they
  never had. Predictable shape was the argument the other way, and it
  lost to not silently editing files nobody asked Pressless to change.

  This is a change of direction for work still to come, so the code side
  owes PRESS-0005 an amendment and rule 14's gate, and the amendment
  should be written before the code rather than after. What it must say
  is narrower than deleting a feature: the emitted header carries the
  recognised fields the entry ACTUALLY HAS, plus its unrecognised ones,
  and nothing else.

  Still open and untouched: item 3, and the wider half of item 1 -- ADR-0001
  and design.md still promise byte-for-byte where PRESS-0005 now says
  preserved with surrounding whitespace normalised, so those two now
  disagree with the spec where before all three agreed and were wrong
  together. Each belongs to its own gate.
  Progress (2026-09-03): PRESS-0005's §4.2 wording moved again, in the
  review-contract run that gated PRESS-0067 item 6. A cold lane found
  that §4.2 still asserted "ADR-0001's promise is that nothing is
  dropped or altered, and that holds" — which is both a misquotation
  (ADR-0001 says *preserved byte-for-byte and never dropped*) and a
  contradiction of the same bullet, which strips spacing and re-spells
  the separator.

  §4.2 now quotes ADR-0001 as written and states the departure: the
  field is never dropped and its name and value survive; the surrounding
  spacing is not kept byte-for-byte.

  That does NOT close this item. It makes PRESS-0005 honest about the
  gap rather than closing it, so the wider half of item 1 stands exactly
  as recorded — ADR-0001 and design.md still promise byte-for-byte, and
  each is its own gate. What has changed is that PRESS-0005 now names
  the disagreement instead of papering over it, so whoever takes those
  two documents has the sentence to work from.

  Also unresolved and worth knowing before that gate: whether ADR-0001's
  "anything the parser does not recognise" means the MARKS parser or the
  entry parser. In ADR-0001 the sentence sits under the styling set,
  which reads as marks; `versioning-overrides.md` glosses it the same
  way. If it is marks-only, the Store's header stripping never breached
  it and the wider half of item 1 is a wording fix. If it reaches header
  fields, it is a breaking-surface question. Nobody has decided, and the
  answer changes how big that gate is.
  Worked 2026-09-04. Item 1's decided half is DONE, spec first then code,
  as this bullet sequenced it.

  PRESS-0005 4.2 and 4.5 now say the emitted header carries only the
  recognised fields the entry has; _entry_text implements it; two tests
  pin it, one asserting the emitted BYTES because a re-read cannot tell an
  omitted line from an empty one. The archive round trip passes, so the
  writer's real entries survive the rule. Gate green, 187 passed.

  The gate ran to the spec cap of 2 and is recorded in the spec's own loop
  log as rows 6 and 7. Ten verified findings, ten fixed. Roughly three fell
  inside the amended span; the rest were pre-existing, so it was as much
  audit as gate. Two are worth knowing here: decision 4 credited the
  sibling generator's safe_slug with a post-id fallback that belongs to its
  caller -- found by all three lanes of loop 7, and it would have had
  Import resolve a large share of drafts to the empty slug; and 7 stated
  its stub rule unconditionally, so an implementer would have stubbed out
  the shipped module to get this amendment's red run.

  FILED, NOT FIXED: PRESS-0093, the code half of a gap loop 7 found in
  4.3 -- publish onto a destination differing only in the suffix's case
  succeeds, leaving one folder holding two files that name one slug. A
  docs gate may not edit code.

  STILL OPEN on this item, unchanged:
  - Item 3, ADR-0001 having no version marker. Needs a confirmation that
    the choice is still wanted before Import writes twelve years.
  - Item 1's WIDER half. ADR-0001 and design.md still promise unrecognised
    fields byte-for-byte where PRESS-0005 now says preserved with
    surrounding spacing normalised. Each is its own gate, and both are
    still blocked on the question this bullet already records: whether
    ADR-0001's "anything the parser does not recognise" means the MARKS
    parser or the entry parser. Nobody has decided, and the answer changes
    how big that gate is.

  Item 2 was already closed before this session: 4.2 states the read side's
  line endings in its blank-line bullet.
  Resolved (2026-09-08). Both open halves decided by the user and
  applied. Item 1's WIDER half: ADR-0001's "anything the parser does not
  recognise" means the MARKS parser. It sits under the styling set and
  versioning-overrides.md already glossed it that way, so the ruling
  confirms the reading rather than changing it, and the Store's header
  normalisation never breached ADR-0001 at all. ADR-0001 now says which
  parser, and says outright that it is not a promise about the entry
  header. design.md was the document making the wider claim -- "a header
  field it has no use for -- kept byte-for-byte" -- and that half is
  false: measured, `X-Odd: spaced value ` writes out as `X-Odd: spaced
  value`, and the field order is the emitted one rather than the file's.
  Corrected to match PRESS-0005 4.2, which already stated the departure.
  Item 3: the entry file keeps NO version marker, confirmed before
  Import writes twelve years. The reasoning recorded for a later reader
  -- an entry file is meant to be plain text the writer can open and
  edit, and a file carrying no marker can always be read as the first
  format, so the choice is not the one-way door it looks like. Rule 14:
  both edits record what the code already does and settle a question the
  documents left open, so neither changes a line a conformer writes and
  no gate ran. A measurement trap worth recording: my first round-trip
  test reported byte-for-byte because store.write puts a published entry
  in published/ rather than back over the file read from entries/, so it
  compared the untouched original against itself. Checking the returned
  path is what exposed it.
  **Layman:** The entry-format document promises the file comes back exactly as it went in, which is measurably untrue.
  Kind: doc-fix.
  Source: review-code 2026-08-31 lane store -- document side.

- ✅ [PRESS-0061] **PRESS-0009 generalises every failure to "the site is unchanged", which its own 4.3 does not support, and misdescribes its own prefix rule.**
  DOCUMENT SIDE. Gate with review-contract
  docs/specs/PRESS-0009-publisher.md --genre spec.

  1. 6's table generalises every non-OutcomeUnknown row to "unchanged".
  4.3 supports that only for an interruption EARLIER than the reference
  update. A 5xx ANSWER to the PATCH leaves state exactly as unknown as
  a dropped connection, so the Face would tell the writer his site had
  not moved when it may have -- breaking S6, the one promise 2 says the
  design exists to keep. Loop 1 of the gate split this row for the
  OSError case and did not reach the status case. Code side is
  PRESS-0046.

  2. 4.5 and the _within_prefix docstring both say it applies "the same
  rule 4.4 gives the untouchable list". Measured, it does not --
  _within_prefix accepts a trailing slash and multi-segment values and
  _is_protected accepts neither (PRESS-0044). One rule, two
  implementations, and the document asserts they agree.

  3. 9 assigns "progress reporting during a slow first publish" to the
  Face, and publish() exposes no callback while blocking for at least
  862 seconds of pacing alone on ADR-0002's own first-publish figure.
  Either the code needs a hook or 9 needs to say progress means an
  indeterminate wait.

  4. Open: 4.2 says all three entry points resolve the default branch
  "from the repository itself once per call", and root_entries and
  fetch_previous use commits/HEAD instead. Equivalent on GitHub today.
  Drift or deliberate shortcut is undecided.
  Progress (2026-09-05). All four items settled in the document; the gate this
  bullet asks for has NOT run yet, so the item stays open.

  Item 1 was already fixed and is not re-fixed: section 6 now carries its own
  row and prose for a server error answering the reference update, and section
  4.3 backs the unchanged verdict on every other row. Verified rather than taken
  on trust.

  Item 2 fixed. Section 4.5 called the prefix rule "the same rule 4.4 gives the
  untouchable list". Measured, only the trailing-slash tolerance is shared:
  _within_prefix accepts a multi-segment value, and settings.load refuses an
  untouchable entry carrying an interior slash. The docstring had already been
  corrected; the spec had not. Code side stays PRESS-0044.

  Item 3 fixed. Section 9 gave progress reporting to the Face while publish
  takes no callback and returns only once the commit is made. It now says what
  the Face can show -- that a publish is running, not how far through. A hook
  stays open as a later choice; no code changed.

  Item 4 fixed, the user deciding to correct the document rather than the code.
  Measured: publish resolves the default branch and then reads that branch's
  head; root_entries and fetch_previous read commits/HEAD, which resolves to the
  same branch's head in one request. No behaviour a user sees differs.

  NEXT: review-contract docs/specs/PRESS-0009-publisher.md --genre spec. Commit
  975bdec is its baseline.
  Resolved (2026-09-05). The gate this bullet asked for has run:
  review-contract on docs/specs/PRESS-0009-publisher.md, genre spec, two
  loops of three cold lanes, twelve verified and eleven fixed. Cap reached
  and calm -- none of loop 2's findings landed on text loop 1 wrote.

  Loop 1 fixed six. The Status line still surfaced design rule 5's missing
  write as open while section 11 records it closed by PRESS-0026. Section
  4.4 was credited by 4.5 and 10 with a trailing-slash tolerance it never
  stated; executed, settings.load accepts "CNAME/" and stores the slash,
  so an entry compared exactly protects nothing. INV-5's test clause fails
  a conforming module, which sends force explicitly false. INV-9 said
  RateLimited is raised only once the bound is exhausted, which 4.3's
  too-long branch contradicts. Section 4.3 now says what a limit naming no
  usable interval waits. Section 4.5's "nothing lands in into" was false --
  staging is inside it, and staging beside it makes the last step a
  cross-filesystem copy.

  Loop 2 fixed five and filed one. All three lanes found section 6 giving
  RepositoryMissing to any repository resolving to nothing; executed, only
  the request naming the repository itself yields it, so the Face's setup
  branch for a mistyped repository was dead. "Every row but one says
  unchanged" against two unknown rows. Section 7's "every test hands in a
  double" against an import walk and three client tests.

  Filed rather than applied, a docs gate not editing code: PRESS-0095 (a
  malformed blob answer escapes the typed contract) and PRESS-0096
  (design.md admits one unknown-outcome case where section 6 has two).

  Recorded: the gate was armed by 975bdec and not one of the twelve
  findings landed inside that span, so this run was an audit of the whole
  document rather than a gate on its trigger.
  **Layman:** The publishing document promises the site is untouched after any failure, and there is one case where nobody can know that.
  Kind: doc-fix.
  Source: review-code 2026-08-31 lane publisher -- document side.

- ✅ [PRESS-0062] **PRESS-0006 has an invariant that cannot pass against correct code, and two failure-table rows that collapse distinctions the Store makes.**
  DOCUMENT SIDE, and PRESS-0006 HAS NO CODE YET -- all 24 hits for its
  symbols are in the spec itself, which is what makes fixing it now
  cheap. Gate with review-contract
  docs/specs/PRESS-0006-pages-furniture-comments.md --genre spec.
  Distinct from PRESS-0036, which covers two OTHER documents
  disagreeing with this one.

  1. INV-11 requires asserting that the module's public names are
  exactly PRESS-0005 4.1's list plus this spec's 4.1. store.py declares
  no __all__, so its namespace also carries os, re, tempfile,
  dataclass, datetime, Path and annotations -- an implementer taking
  the invariant literally gets a RED test against correct code. Loop 2
  of that spec's own gate caught this shape once already. Fix: add
  __all__ to store.py and have INV-11 assert against it.

  2. 6's row "A folder is missing | Reading lists nothing" does not
  separate the HANDED folder from the SUB-folder. list_slugs raises
  StoreError for a handed path that is not a directory and returns ()
  for a missing published/. An implementer building list_html from that
  row makes a mistyped folder return silence.

  3. read(path) raises EntryNotFound; 6 has read_comments(path) return
  (). Both take a path and disagree, with nothing in the surface naming
  which applies. The comments choice is well argued; it should be
  stated on read_comments in 4.1 rather than only in a failure table.

  4. Open, and it reaches PRESS-0007 and PRESS-0012: does PRESS-0005 3
  decision 5's Store-wide slug uniqueness extend to templates and
  comments? exists() checks only published/ and drafts/.
  Resolved (2026-09-05). All four items done, and two changed shape once read
  against the code rather than against this bullet. The bullet's premise that
  PRESS-0006 has no code yet is STALE: store.py carries its whole surface and
  tests/test_store_extras.py implements every invariant. So item 1 needed no
  __all__ -- the shipped test already excludes imported names by reading the
  module's AST -- and the fix was to state that rule in INV-11. Item 2's folder
  row was split; item 3 put read_comments' empty result on the call in 4.1;
  item 4 became decision 11, the user deciding slug uniqueness covers entries
  only.

  Then the gate, two loops, three cold lanes each, capped and calm. Fourteen
  verified, fourteen fixed, none dismissed. Loop 3 found seven, not one a Q1 --
  every defect was a rule the code keeps that the document never stated,
  including two the project had already measured by mutation probe and fixed in
  the tests without writing back: INV-10's byte half cannot fail on Linux, and
  INV-11's clause had no backslash case. Re-measured both here. All three lanes
  found the zoned comment date, which PRESS-0090 left unwritten on purpose
  because naming it re-arms this gate; it is INV-12. One Q2 was a leak risk in a
  public repository -- INV-11 said to use a name the archive actually carries,
  where section 7 forbids the archive reaching a fixture.

  Loop 4 found seven more and falsified a rationale loop 3 had just written: the
  Store CAN see two comments sharing an identifier, since each call is handed
  the whole set. INV-13 follows, decided by the user. Its code and test halves,
  with two other test-case gaps, are PRESS-0094 -- filed rather than done, since
  a docs gate does not edit code.
  **Layman:** The newest design document asks for a test that would fail against code that is working correctly.
  Kind: doc-fix.
  Source: review-code 2026-08-31 lane store -- PRESS-0006 read as a contract.

- ✅ [PRESS-0063] **insights.py is the only module with no spec, and its source cites five invariant ids that resolve to nothing a reader may read.**
  Every sibling module names a docs/specs/PRESS-NNNN document. This one
  names its own test file: insights.py:3-4 says "its invariants are
  written down in tests/test_insights.py's header, there being no
  docs/specs file for it". The shipped source then cites INV-1, INV-2,
  INV-7, INV-8 and INV-14, which resolve to nothing outside that
  header.

  This is the circularity verify-delivery exists to catch: the tests
  cannot falsify a contract they ARE.

  spec-format.md 1 may well have answered "no spec" correctly for the
  BUILD decision, and the roadmap records that reasoning. The
  consequence is separate: behaviours that needed deciding were decided
  silently by whatever the tests happened to assert. PRESS-0056 lists
  five of them -- the timeout, the backwards clock, the cache folder,
  the window keying, the property id shape and the zero-visitor report
  -- and each is a question with no answer anybody can breach.

  Route: write-spec for docs/specs/PRESS-0019-insights.md, carrying the
  invariant list currently in the test header, then review-contract.
  Not a code fix.

  Found by the lane that was told it was the only contract review the
  module had ever had.

  SHARPER THAN THE LANE PUT IT: PRESS-0019 is marked SHIPPED. So this
  is not a module awaiting its contract -- it is the only module the
  project has declared done without one, while its own bullet says of
  PRESS-0002 "That contract is written and accepted" and treats that as
  the normal state. Every other shipped module (PRESS-0001, 0002, 0004,
  0005, 0009) names a spec. Whatever is written should therefore be a
  contract for code that already exists and is relied on, which is a
  different job from specifying work not yet done: fold in what the
  implementation settled, and mark as OPEN the questions PRESS-0056
  lists rather than inventing answers the code has not been built to.
  Carries an obligation from PRESS-0056 (2026-09-04, user's decision):
  item 4, the single cache slot. _cached refuses any window but the one
  stored and _store overwrites, so the quota guard protects nothing the
  moment the dashboard offers a second window. Nothing is broken while
  only one window is offered, and how many to cache is a design question
  this spec is the place to answer. Deciding it changes the cache file
  format, so it wants a CACHE_VERSION bump.
  Decision (2026-09-06, user) on the obligation carried from PRESS-0056
  item 4: the cache keeps one report per time span rather than a single
  slot, so offering a second span does not disable the quota guard.
  This changes the cache file's format and therefore wants a CACHE_VERSION
  bump, which the new spec is the place to specify.
  Resolved (2026-09-06). docs/specs/PRESS-0019-insights.md exists, is gated
  and is accepted; the module and its test header now point at it rather
  than at each other.

  WHAT IT CARRIES. INV-1 to INV-16 from the test header, unchanged in
  number because the module cites several by id. INV-19 to INV-26 for
  behaviours the header never named and the PRESS-0039 to PRESS-0056 fixes
  settled -- the cross-origin token drop, the request timeout, the seam's
  OSError promise, the backwards clock, the cache-folder refusal, the
  cache's durability and line endings, the carried detail, the
  zero-visitor reading. Every test in the file is now claimed by an
  invariant and every invariant names a test.

  THE OBLIGATION IS DISCHARGED as a specification, not as code: the cache
  holds one report per span (INV-17, INV-18, CACHE_VERSION 2), and
  PRESS-0101 builds it.

  OPEN, marked open rather than answered: the zero-visitor reading is
  still unverified against the live API, and PRESS-0074's question about
  the aggregate row is unsettled.

  THE GATE WAS WORTH ITS LANES. Fifteen verified across two loops, and the
  sharpest was mine: I wrote that the cache answers only when Google is
  unreachable, where the code falls back on every typed failure --
  executed, a 401, a 429 and a 500 each return a stale reply. A conformer
  would have narrowed the handler and taken the dashboard down on an
  expired token. Loop 2 was violent (five of six on this run's own text),
  so the document routes to implementation rather than a third read.

  ALSO WORTH RECORDING: every one of the sixteen test names in the first
  draft was invented and wrong. Resolving them against the file rather
  than recalling them is what caught it, before any lane was spent.
  **Layman:** The analytics part of the app has no design document, so its rules live only in its own tests -- which cannot prove themselves wrong.
  Kind: doc.
  Source: review-code 2026-08-31 lane insights.

- ✅ [PRESS-0064] **Two modules that share a folder each document it as holding only their own file, and following either literally deletes the publishing key.**
  Found by two lanes independently. A TRAP FOR THE NEXT IMPLEMENTER
  rather than a live defect -- neither module actually sweeps, and I
  checked: both _discard functions unlink only their own named temp
  path.

  settings.py:232 -- "Leave nothing behind in the folder but the
  settings file (5 INV-7)".
  insights.py:338 -- "Replace the cache with this reply, leaving
  nothing else in the folder."

  design.md:344 puts drafts, photograph originals, the settings file,
  the rolling log, the fetch area, the Insights cache AND ADR-0003's
  owner-only credentials fallback in that same folder.

  Why this is worth an item rather than a shrug: PRESS-0001's own gate
  already had to narrow an over-broad cleanup claim over this folder
  ONCE (recorded on the roadmap), and the same phrasing has now
  reappeared in a second module. An implementer who reads either
  docstring literally and adds a tidy-up deletes the key that can
  rewrite the site.

  Fix: both docstrings to say "leaving no temporary file of its own
  behind", and PRESS-0001 INV-7's wording checked to match.
  Resolved (2026-09-06): three docstrings, not two. credentials.py's
  _discard carried the same sentence and this item did not name it -- the
  module guarding the publishing key. settings.py and credentials.py now
  say they remove this call's own temporary file and nothing else;
  insights.py's _store says it leaves no temporary behind. store.py's
  _discard already read correctly, from PRESS-0067 item 7, and was the
  model rather than new wording.

  PRESS-0001 INV-7 was checked and needed no change: it already reads
  "An addition rule, never a cleanup rule" and names the other parts
  keeping files in that folder. So no spec was amended and no
  review-contract gate is owed by this item.

  The three modules are scraped by their own tests via inspect.getsource,
  so a docstring is not outside write-code's scope the way a comment is.
  Those scrapes walk ast.Import and ast.ImportFrom only, so none could be
  broken or silently satisfied by this edit. Verified before editing.
  Gate green.
  **Layman:** Two files carry a comment that, if a future developer believes it, would make them delete the writer's publishing key.
  Kind: doc-fix.
  Source: review-code 2026-08-31 lanes insights/settings -- cross-cutting.

- ✅ [PRESS-0065] **SECURITY.md ships its trust-boundary section unfilled, under a header saying an empty policy is worse than no file.**
  SECURITY.md's Trust boundaries section reads, verbatim, "(Filled once
  design names them.)" -- while the file's own header says "Delete this
  file if this project has no trust boundary ... an empty policy is
  worse than no file -- it claims a promise nobody is keeping." The
  Supported versions and Reporting a vulnerability sections are
  likewise still their template prompts.

  This is not cosmetic. It was the missing input to this sweep's
  threat-model calibration: review-code 4 part 3 requires re-ranking
  raw lane severities against the project's documented threat model,
  and there is none, so the calibration was done against design.md,
  ADR-0003, PRESS-0009 2 and CLAUDE.md instead and had to say so.

  The design HAS now named the boundaries -- the writer's own text
  becoming HTML on a public site (PRESS-0004 5), the publishing key at
  rest (ADR-0003), two third-party APIs over the network, and the entry
  files on disk. Four lines would fill the section.

  Also confirm the intended answer for a pre-1.0 project on Supported
  versions, and pick a private reporting channel that is not the public
  issue tracker -- this repository is public.
  Decision (2026-09-06, user): reports go through GitHub's private
  vulnerability reporting rather than an email address, so nothing is
  posted publicly and no address of the writer's is published. The feature
  needs switching on in the repository settings, and the policy is written
  around it.
  Resolved (2026-09-06): all three template sections filled, and the
  "delete this file" prompt removed because the design now answers it.

  The four boundaries were checked in their own documents rather than taken
  from this bullet: the markup boundary sentence in PRESS-0004 5, ADR-0003's
  own words for the key at rest (it already requires owner-only permissions
  on the fallback file, which is what PRESS-0057 has just specified for
  every file Pressless writes), Insights and the Publisher for the two
  network services, and the Store, Settings and the cache for files read
  back off disk.

  The markup bullet deliberately does NOT repeat PRESS-0004 5's claim that
  the escapes are that boundary's whole defence. PRESS-0059 item 1 and
  PRESS-0055 have that sentence open as FALSE of the photograph name, so
  writing it into a public security policy would have published a claim
  this project already knows is untrue. It says the gaps are tracked
  instead.

  Reporting channel: GitHub's private vulnerability reporting, per the
  user's decision. Enabled on the repository and verified enabled:true, so
  the policy's claim about the Security tab is true rather than aspirational.

  Not gated with review-contract: nothing is built from a security policy
  and nobody conforms to it, so CLAUDE.md rule 14 puts it out of scope.
  Leak sweep clean on all three surfaces.
  **Layman:** The security policy file promises to list what the app protects and against what, and that section is still the template placeholder.
  Kind: doc-fix.
  Source: review-code 2026-08-31 synthesis -- threat model.

- ✅ [PRESS-0066] **Settings low cluster: the version gate accepts true and 1.0, the repository gate admits query strings, and two rare escapes.**
  All confirmed by execution unless noted.

  1. :84 -- `version != FILE_VERSION`. In Python True != 1 is False and
  1.0 != 1 is False, so {"version": true} and {"version": 1.0} both
  load as if they were 1, where 4.3 requires SettingsError for anything
  that is not 1. Elsewhere this module isinstance-checks carefully.
  This sits on the gate protecting every future migration.

  2. :116-120 -- the owner/name shape gate. Confirmed accepted:
  'o/n?x=y' (adds a query string to every GitHub API call), 'o/n#frag',
  'o/n%2fz' (decoded server-side), 'o/n ' and 'o/n\tz' -- the last two
  not reported by the lane and found in verification. Input is the
  writer's own file so the blast radius is small, and CR/LF is blocked
  by urllib rather than here. NOT the dismissed urlopen finding: that
  one is the scheme, this is the path.

  3. :77 -- deeply nested JSON raises RecursionError, which is neither
  NotSetUp nor SettingsError. Same family as PRESS-0049, far cheaper.

  4. :186-192 -- if os.fdopen itself raises, the raw fd from mkstemp is
  never closed; _discard unlinks the path but leaks the descriptor.
  Rare, real.

  5. :235-236 -- `except OSError: pass` in _discard is the justified
  kind but carries no inline comment saying why. NOTE: the lane tagged
  this [tool: bandit B110] and that attribution is WRONG -- bandit at
  the LOW threshold returns zero B110 hits, because that rule fires on
  bare except:/except Exception:, not a typed except OSError. Logged to
  the false-positive ledger.
  Resolved (2026-09-04): all five closed in 0a1c559. Every claim was
  re-confirmed by execution first -- the stale line numbers aside, all
  five were real. Item 1 now checks the type with the value, since a bool
  is an int in Python. Item 2 states GitHub's own name grammar; the
  second-slash clause went with it as dead code. Verdict-diffed over 46
  values: 18 moved, every one a reject that belongs, and all twelve real
  repository names still load. Items 3 and 4 are one-line and one-block
  fixes. Item 5 wanted no code change and now carries its reason inline;
  the [tool: bandit B110] attribution stays wrong and stays in the ledger.
  Spec §10 corrected -- it claimed nothing checked the version and
  repository shapes, which these tests now do.
  **Layman:** Small holes in the settings file checks that let through values nobody intended.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane settings -- low cluster.

- ✅ [PRESS-0067] **Store low cluster: Windows reserved slugs, a TOCTOU in _move that defeats INV-10, and four smaller round-trip gaps.**
  1. :285-292 -- TOCTOU in _move. `if target.exists(): raise
  SlugInUse(...)` then os.replace. Between the check and the rename a
  second copy of the app -- which 6 names as a real case -- or a hand
  copy can create the destination, and os.replace destroys it
  silently. That is precisely what INV-10 exists to make impossible.
  Fix: os.link then unlink on POSIX (link fails EEXIST), os.rename on
  Windows; keep exists() only for the friendly message.

  2. :50 -- _LEGAL_SLUG admits the Windows reserved device names con,
  aux, nul, prn, com1-lpt9. published/nul.txt cannot be created on
  Windows even with an extension, so an entry saves on Linux and fails
  on Windows. 6 names the path-length trap and not this one.

  3. :110 -- the .txt suffix match is case-sensitive while
  path_for(...).is_file() at :90 is not on Windows, so a file named
  entry.TXT makes exists() true and list_slugs blind to it.

  4. :108 -- a stray file named exactly ".txt" yields an empty slug,
  which then raises out of path_for in every caller that round-trips a
  listing.

  5. :252-254 -- `except BaseException: _discard; raise` re-raises
  non-OSError failures raw, so write() can raise outside the StoreError
  contract 4.1 and 6 state -- a UnicodeEncodeError from a lone
  surrogate in a body, a TypeError from a non-str category.

  6. :229 -- strftime truncates microseconds, so write-then-read does
  not return an equal datetime. No invariant covers it.

  7. :354-359 -- no sweep of orphaned .entry-*.tmp files, so kill -9
  leaves litter against 4.5's "leave nothing behind".
  Progress (2026-09-02): items 1 and 4 shipped; the item stays open for
  the other five.

  Item 1 (TOCTOU): the refusal is now made by the move rather than by the
  exists() check -- os.link then unlink on POSIX, os.rename on Windows,
  both raising FileExistsError instead of replacing. The check stays for
  the friendly message, which is what this item prescribed. Trade-off
  taken knowingly: the POSIX route needs a filesystem with hard links, so
  on one without them a move raises StoreError with the system's own
  message rather than racing quietly. Tested by simulating the window --
  the destination stays on disk and only the check is blinded -- so the
  test is deterministic and an implementation resting on the check fails
  it.

  Item 4 (a file named exactly ".txt"): no longer listed, so no caller
  round-trips an empty slug back through path_for.

  NOT done, and items 2 and 3 are blocked rather than merely queued.
  Both are Windows-parity defects whose fix contradicts the accepted spec,
  so each owes CLAUDE.md rule 14's gate on PRESS-0005:

    2. Windows reserved device names. The spec states "A slug is one or
       more of a-z, 0-9 and -, and nothing else", so `nul` is legal by
       the contract and rejecting it narrows what the document allows.

    3. The .TXT suffix. The spec fixes the entry file as <slug>.txt; a
       case-insensitive match widens that, and matching case-insensitively
       on Windows alone makes the listing platform-dependent, which is its
       own problem.

  Items 5, 6 and 7 are queued and unblocked. Item 5 in particular needs a
  read of what §4.1 and §6 actually promise about which exception type
  escapes write(), which was not done here.
  Progress (2026-09-02, second note): items 2 and 3 shipped. Four of
  seven done; items 5, 6 and 7 remain and the item stays open.

  Both needed PRESS-0005 amended first, because both contradicted it —
  the spec made `nul` a legal slug and fixed the file as `<slug>.txt`.
  The user took both decisions, the amendment ran through rule 14's gate
  (review-contract, two loops to the spec cap, fourteen verified
  findings), and the code was written after it rather than before.

  Item 2: the device names are refused in the one place a name becomes a
  path, so `path_for` and `exists` refuse them as `write` does. Measured
  while gating: `safe_slug("NUL")` returns `nul`, so Import really can
  produce one — and no entry in the export resolves to one today, so
  nothing existing is affected. The whole set is tested, not one member,
  plus six near misses, because refusing too widely would stop an
  ordinary title being addressable.

  Item 3: `list_slugs` and `exists` now share ONE matcher that compares
  the suffix ignoring case. Sharing it is the fix rather than a tidy-up —
  the defect was never in either alone but in the pair disagreeing, and
  the test asserts them together. Proved by mutation that fixing one
  alone fails it. `path_for` still composes exactly, and §4.3 states what
  that costs on Linux.

  Also settled on the way: `exists` raises `StoreError` on an illegal
  slug rather than answering `False`. It always did, through `path_for`;
  the contract now says so, which matters because PRESS-0012 asks it
  about a name the writer typed.

  NOT proved: that any of this behaves as intended ON Windows. The suite
  runs on Linux, and the test box has no Python by design. §10 carries a
  row saying so. PRESS-0022 is where it becomes observable.
  Progress (2026-09-03): items 5 and 7 closed; six of seven done. Item
  6 is in flight and the item stays open.

  Item 5 (the exception contract). The finding named §4.1 and §6 as
  stating a StoreError-only contract for `write`. Neither does — no
  sentence there says which exception types may escape. INV-9 is what
  covers it: "a value the format or the file system cannot carry is
  refused with `StoreError` and nothing is written". A lone surrogate in
  a body is such a value, and `write` raised `UnicodeEncodeError`.
  Measured before fixing.

  `_write_atomically` now catches `UnicodeError` beside `OSError`. The
  up-front check could not have caught it — it reads header values, not
  the encoded bytes — so the refusal has to come from the write. The
  finding's other example, a `TypeError` from a non-str category, was
  NOT fixed: that is a caller passing the wrong type, and turning it
  into a `StoreError` would hide the caller's bug rather than keep a
  promise. The comment on the catch says so.

  Two tests, and the second is the counter-case: INV-9's table gains a
  lone-surrogate body, and a new test asserts a `KeyboardInterrupt`
  mid-save escapes as itself. Without it the rule could be met by
  catching everything, which would report an interruption the writer
  caused as a fault in his entry. Mutation-probed both directions and
  both mutants died.

  Item 7 (orphaned temporary files) — DECLINED, and the finding's cited
  authority does not exist. "Leave nothing behind" is not in §4.5; it is
  `_discard`'s own docstring paraphrasing itself, which is where the
  finding read it. So no contract is breached. Every error route already
  discards the temporary, `BaseException` included, so only a killed
  process leaves one; `list_slugs` matches the suffix and never lists it;
  and a sweep could not tell an orphan from a second copy of Pressless
  writing its own, mkstemp names being random. That would need an age
  heuristic and a race, for litter nothing can see. The docstring now
  states what is true and why there is no sweep, so the next reader does
  not re-derive it. Decided by the user.

  Item 6 (the Date field) is in flight. Measured first, and it is worse
  than the finding says: microseconds truncate, but an aware `datetime`
  silently loses its zone — one written at 21:32:00+02:00 reads back as
  21:32:00, moving the entry two hours. The user chose to refuse an
  aware `datetime` and keep truncating the fraction, because refusing
  that too would reject `datetime.now()`. That contradicts what
  PRESS-0005 allows, so the spec was amended first and CLAUDE.md rule
  14's gate re-armed; the code follows the gate.
  Resolved (2026-09-03): all seven items closed. Five fixed, one
  declined with its reason recorded, one narrowed.

  Item 6 landed last and needed the spec amended first, because refusing
  an aware `datetime` narrows what §4.1's `datetime` annotation allows.
  The user took the decision, `review-contract` ran to the spec cap of 2
  on PRESS-0005 — twelve verified findings, all fixed — and the code was
  written after it. Measured before any of that: an aware `datetime`
  written at 21:32:00+02:00 read back as 21:32:00, and since decision 4
  makes the date supply every address segment but the last, near midnight
  that is a different published address. Worse than the finding said,
  which reported the microsecond half alone.

  The zone is refused and the fraction is truncated, because the losses
  differ: nothing recovers an offset, so the caller is made to decide and
  §4.2 names the decision so Import and the archive test make the same
  one, while a fraction misorders nothing and refusing it would reject
  `datetime.now()`. Two test cases pointing opposite ways; the positive
  one is what stops the rule being met by refusing every `datetime` the
  format cannot hold exactly, proved by a mutation that widens it.

  Item 5 was narrowed on the evidence. The finding named §4.1 and §6 as
  stating a StoreError-only contract and neither does; INV-9 is what
  covers it. So the `UnicodeEncodeError` half was fixed and the
  `TypeError` half deliberately was not — a caller passing a non-str
  category has a bug, and a `StoreError` would hide it.

  Item 7 was declined. Its cited authority does not exist: "leave nothing
  behind" is not in §4.5 but in `_discard`'s own docstring. Every error
  route already discards the temporary, only a killed process leaves one,
  nothing lists it, and a sweep could not tell an orphan from a second
  copy of Pressless writing its own.

  NOT proved, and the same row §10 already carries: none of this is
  observed on Windows. The suite runs on Linux and the test box has no
  Python by design. PRESS-0022 is where it becomes observable.

  Surfaced, not fixed: `write_comment` formats a comment date with the
  same `_DATE_FORMAT` and has no zone guard. Comments are PRESS-0006's
  contract and §9 puts them out of PRESS-0005.
  **Layman:** Small entry-handling problems, including one where two copies of the app running at once could overwrite an entry.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane store -- low cluster.

- ✅ [PRESS-0068] **Credentials low cluster: a PyInstaller build may report every Windows machine as having no credential store, plus three smaller items.**
  1. PACKAGING RISK, and it belongs to PRESS-0022 rather than to this
  file. Every keyring backend, Windows included, is discovered through
  the keyring distribution's entry_points.txt via
  metadata.entry_points(group='keyring.backends'). A PyInstaller bundle
  that does not collect that metadata registers NO backend, so
  _detect_backend falls to fail.Keyring, the probe raises
  NoKeyringError, and on Windows choose() therefore raises NoStore --
  on EVERY machine, with a message asserting the machine has no
  credential store. The discriminator cannot distinguish "no metadata"
  from "no store". Fix in the packaging item: --copy-metadata keyring
  plus pywin32-ctypes. Recorded here so PRESS-0022 inherits it.

  2. :157-163 -- ChainerBackend.delete_password returns on the first
  member that does not raise NotImplementedError, and a member holding
  nothing raises PasswordDeleteError, which the chainer does not catch
  and _delete_probe swallows. So the probe can be left PERMANENTLY in
  the writer's real keyring as Pressless / pressless-store-probe. Not a
  secret, but 4.2's "only then deletes it" reads as an assurance. Fix:
  delete via the answering member, not via the chain.

  3. :131 -- sys.platform.startswith("win") is correct for CPython on
  Windows but false under Cygwin and MSYS2. Marginal, and PRESS-0042's
  mode check subsumes it correctly.

  4. :180 onward -- failure messages carry the account name and the
  full filesystem path, both of which identify the writer. Not a
  repository leak; a bug-report and log-attachment exposure, and it
  interacts with PRESS-0003's rolling log.
  Item 1 fold-back (2026-09-02): the DIAGNOSIS holds and the prescribed
  FIX does not. Measured while writing the PRESS-0022 spec, against
  PyInstaller 6.20.0 and keyring 25.7.0.

  PyInstaller ships hook-keyring.py in its own hooks directory, and its
  two effective lines are exactly what this item asks for --
  collect_submodules on keyring.backends, and copy_metadata on keyring.
  It ships hook-win32ctypes.core.py for the Windows half, and keyring's
  own metadata declares pywin32-ctypes on win32, so a Windows runner
  installs it without being told to. Two onedir bundles were built, one
  with the prescribed flag and one without: identical entry points, and
  both resolved a real chained backend. The flag changes nothing.

  So taking it would be a charm rather than a fix, and worse, an
  invisible one -- a flag duplicating a shipped hook stops meaning
  anything the day the hook changes, and nothing would notice. PRESS-0022
  section 4.3 records the measurement and closes the risk with a check on
  the built artefact instead, which holds whatever the hooks do. That is
  its INV-6, and the gate found and fixed a hole in it: read the store
  KIND, never the member name alone, because PRESS-0002 section 4.2
  returns a file store off Windows and a member name is therefore
  present in exactly the broken case.

  What is NOT settled is Windows. keyring.backends.Windows imports
  win32ctypes inside a function and forces a demand-import, which is the
  shape static analysis is least likely to follow. Only running the
  artefact on Windows answers it, which is what PRESS-0022 is for.

  Items 2, 3 and 4 are untouched and this item stays open for them.
  Progress (2026-09-04). Item 2 is FIXED. _answering_member now returns
  the member rather than its name, choose() hands that member to
  _delete_probe, and the delete is addressed to it; _member_name carries
  the naming half. Deleting through the chain was the defect: its
  delete_password returns on the first member that does not raise
  NotImplementedError, a member holding nothing raises
  PasswordDeleteError, and the best-effort catch swallowed it, so the
  probe stayed in the writer's real keyring for good. No spec was edited
  -- §4.2 already asserts the probe is deleted and INV-7 already requires
  the delete to come after the walk, so this implements both rather than
  narrowing either, and rule 14 asked for no gate.

  INV-7's own fixture cannot see this defect: its chain records a delete
  and pops from its own empty values, so the ordering assertion passes
  while the holder keeps the probe. The new test asserts the EFFECT --
  the answering member holds nothing afterwards -- against a chain that
  raises PasswordDeleteError the way the library does. A mutation probe
  killed all four routes: delete sent to the chain, the caller dropping
  the member argument, delete sent to the first member instead of the
  answering one, and the name taken from something other than the member.

  Item 3 is DECLINED. sys.platform.startswith("win") is false under
  Cygwin and MSYS2, but the finding's own assessment is that PRESS-0042's
  mode check subsumes it, and the supported install path is the packaged
  artefact (PRESS-0022), where sys.platform is win32. Running from source
  under those shells is not an install route this project offers.

  Item 4 is OPEN and needs a decision, not a fix. Confirmed as a real
  exposure: `account` is Settings.credentials.github_account, so a
  credential failure names the writer's own account, and `target` is a
  full path carrying his home directory. Nothing here is a repository
  leak, and no invariant covers it -- INV-6 forbids naming the SECRET and
  says nothing about the account -- so quieting these messages is a new
  rule, which means amending PRESS-0002 §4.3 and re-arming rule 14's
  gate. It also trades diagnosability against anonymity, and it interacts
  with PRESS-0003's rolling log. Put to the user rather than decided here.
  Item 4, the two options put to the user (2026-09-04), neither chosen
  yet: (a) leave the messages as they are and revisit when PRESS-0003's
  rolling log exists, since that is what turns a one-off message into a
  stored record; or (b) drop the account name and shorten the path now,
  which means amending PRESS-0002 §4.3 and paying for rule 14's gate.
  Nothing else in this item is outstanding.
  Item 4 decided by the user (2026-09-07), jointly with PRESS-0087 and
  recorded there: one rule for every failure surface — no key, no account
  name, no full path in anything printed or recorded. Neither option as
  filed was taken; the rule is written now and applied when PRESS-0003
  and PRESS-0011 build the surfaces it governs.
  Item 4's surface is wider than this body records (found 2026-09-08 while
  gating docs/design.md for PRESS-0003). The item names credentials.py
  from line 180 onward. settings.py raises one too, carrying BOTH
  forbidden things in a single message: the target path and the repository
  in owner/name form, which is the account. So the fix is not confined to
  one module -- it is every message that interpolates a target or an
  account.

  The rule those messages must now meet is in docs/design.md section
  Logging: nothing shown or written down carries a credential, an account
  name either secret is filed under, or a full filesystem path, and the
  part that RAISES leaves them out rather than the Face stripping them.
  The substitutes are there too -- a location is a label, a repository is
  its short name.
  Item 4 is FIXED (2026-09-09), by PRESS-0117 rather than here. The
  rule the item deferred to is applied: credentials.py names neither
  the account nor the path in any message, and INV-6 now asserts all
  three clauses rather than the secret alone.

  The item's own note that the surface is wider than this module was
  right and understated. Settings, Publisher and Insights carried it
  too, and every OSError site leaked the path a second time through the
  error's own words.

  Items 1, 2 and 3 remain as recorded: 1 closed by PRESS-0022's check
  on the built artefact, 2 fixed, 3 declined. Nothing in this item is
  outstanding.
  Shipped 2026-09-09. All four items are resolved: 1 closed by
  PRESS-0022's check on the built artefact, 2 fixed, 3 declined, 4 fixed
  by PRESS-0117. Delivering item 1's check is PRESS-0022's, not this
  item's.
  Fold-back from PRESS-0022 (2026-09-11): item 1's prescribed build flags
  are superseded, as PRESS-0022 § 4.3 measured. PyInstaller's shipped hooks
  collect keyring's metadata, and the check is INV-6 instead -- the built
  artefact must report a keyring store. A local AppImage built that day
  reported "store: keyring kwallet DBusKeyring". This fold-back reaches item 1 only; items 2 to 4 stand as the Shipped note above records them. Corrected 2026-09-21: it read "Items 2 to 4 stay open", which contradicts that note three lines above it in this same bullet, and PRESS-0117's own record of fixing item 4.
  **Layman:** Once the app is packaged, Windows users could be told their PC has no password store when it does.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane credentials -- low cluster.

- ✅ [PRESS-0069] **Publisher low cluster: a crafted tree entry can write outside the fetch folder, the key sits in a frame local INV-7 cannot reach, and five smaller items.**
  1. :282 -- `target = Path(into) / path` with path taken verbatim from
  GitHub's tree listing, no containment check. A crafted tree entry
  containing .. writes outside `into` (CWE-22). Requires a hand-built
  git object, hence low, but the fix is one line: reject unless
  (into / path).resolve().is_relative_to(into.resolve()).

  2. :315-319 -- INV-7 is tested on str() and repr(), but the key also
  lives as a VALUE in the local headers dict of the frame that raises.
  Any locals-dumping traceback handler or crash reporter in the Face
  exposes it. Not a defect in this module today; it is a hole in what
  INV-7 can promise, and PRESS-0011 is where it becomes one.

  3. :392-398, :171-177 -- _local_files reads EVERY file of the site
  into one dict before anything is compared, and b64encode + json.dumps
  + .encode add about three further copies of each uploaded file.
  ADR-0002 puts the first publish at ~862 files; on a
  photograph-carrying site that is a large resident set on a modest
  Windows box.

  4. :419-422 -- `if not prefix: return True` runs BEFORE rstrip("/"),
  so prefix="/" selects nothing rather than everything.

  5. :465-468 -- a 404 on git/blobs/{sha} or commits/{branch} raises
  RepositoryMissing ("settings.repository resolves to nothing"), a
  false diagnosis for a missing blob or branch.

  6. :163, :220, :280 -- branch name and sha are interpolated into URLs
  unencoded; git permits % and # in a refname and a non-ASCII branch
  raises UnicodeEncodeError out of urlopen.

  7. :395-397 -- rglob("*") + is_file() follows file symlinks and
  includes dotfiles, so anything the Builder leaves in the site folder
  -- a .git/, an editor temp file, a symlink pointing outside -- is
  published verbatim.
  Resolved (2026-09-02) for items 1, 4, 5, 6 and half of 7. Items 2 and
  3 are not closed here and are filed as PRESS-0087 and PRESS-0088; the
  unresolved half of item 7 is PRESS-0089.

  Item 1: both sides resolved and compared before the write, so a tree
  entry carrying .. is refused. Item 4: the empty test now runs AFTER
  the strip, so a prefix of "/" selects the whole site rather than
  nothing. Item 5: only a 404 on the repository itself is
  RepositoryMissing now -- the rest say the repository is there and what
  was asked for inside it is not. No spec change was owed: §6 already
  gives that type one meaning, so this was code diverging from the
  contract. Item 6: refname and sha are percent-encoded, slashes kept,
  since a refname may legitimately be several segments deep.

  Item 7 split. The symlink half is closed: is_file() follows a link, so
  a link left in the site folder had its target read and published to a
  public site. The dotfile half was NOT guessed at -- .nojekyll is a
  dotfile a site needs, and the default untouchable list names it, so a
  blanket skip would break the published site. What it needs first is a
  rule about what the site folder may contain, which is PRESS-0089.

  Five mutations run and all five killed.
  **Layman:** Smaller publishing issues, including one where a crash report could expose the publishing key.
  Kind: review-fix.
  Source: review-code 2026-08-31 lane publisher -- low cluster.

- ✅ [PRESS-0070] **Marks and Insights low cluster: rainbow breaks character references, and five smaller Insights items including silent cache failure.**
  MARKS
  1. :163-171 -- _rainbow escapes one character at a time, so
  _CHAR_REF_OR_AMP's "leave an existing character reference alone"
  branch can never fire inside a rainbow: every & becomes &amp;. So
  {rainbow}A&nbsp;B{/} puts a literal &nbsp; on the page. INV-4 and 4.6
  state the rule unconditionally -- see PRESS-0059 for the document
  side.
  2. :168 -- each non-space rainbow character emits about 45 bytes, a
  ~45x output amplification with no bound; a 10k-character line yields
  ~450 KB of HTML on the published page.
  3. :208 -- {photo:    } yields Photo(name=" ") and photo_src(" ") is
  called. Fail-safe today; folded into PRESS-0055's grammar fix.
  4. :489 -- to_html is public surface and raises a bare KeyError on a
  Span/Photo whose mark is not a table row. 6 documents no such mode.

  INSIGHTS
  5. :359-377 -- every cache-write failure is silent. If target.parent
  does not exist, mkstemp raises on every call, the cache is never
  written, every dashboard open refetches, and the quota guard is
  permanently off with NO observable difference from working
  correctly. The swallow is right; the invisibility is not, against
  design.md's promised rolling log (PRESS-0003).
  6. :204 -- {"startDate": f"{days}daysAgo", "endDate": "today"} is
  days+1 calendar days and its last day is incomplete, so the same
  28-day question answered twice in a day gives two numbers. Fix:
  "yesterday".
  7. :144, :226 -- the HTTP error body is read and DISCARDED. Google's
  400 body says which field was rejected, and design.md's Show details
  toggle then has nothing to show. Carry a length-capped excerpt on the
  exception, never in the writer-facing sentence.
  8. :362 -- no newline="", so this writes CRLF on Windows against
  design.md's "LF line endings written explicitly". settings.py:191
  does the same, so the two have not diverged. Document side is
  PRESS-0060.
  Progress (2026-09-04): item 7 fixed in 21969df -- a capped excerpt of
  Google's error body now rides on the exception, never in the
  writer-facing sentence.

  Item 8 needs NO code change and is closed on inspection: it reports
  insights.py and settings.py writing CRLF for want of a newline argument,
  and both already name one. PRESS-0039 covers it.

  Item 3 belongs to PRESS-0055 by the finding's own words. Item 5 (silent
  cache-write failure) needs the rolling log PRESS-0003 files -- the
  swallow is right and the invisibility is not, and there is nowhere yet
  to make it visible. Item 6 (the window ends at "today", so the same
  question answered twice in a day gives two numbers) has a named fix, but
  it changes what the writer reads on the dashboard and an existing test
  pins the current range; put to the user rather than decided here. Marks
  items 1, 2 and 4 are untouched -- a separate file and a separate
  reading.
  Progress (2026-09-04), on the user's decisions. Item 6 is DECIDED, not
  fixed: the window goes on ending at "today". The fresher number was
  chosen over the one that holds still, and the code now says so at the
  dateRanges site so the next reader does not "fix" it. Item 5 is routed
  to PRESS-0003, which files the rolling log -- the swallow is right and
  there is nowhere yet to make it visible.

  Still open, and all in marks.py: items 1, 2 and 4. Item 4 (to_html
  raising a bare KeyError on a mark that is not a table row) looks like a
  decline on the precedent set for PRESS-0067 item 5 -- parse() turns an
  unknown mark into literal text by §6, so reaching that line means a
  caller hand-built a Document, which is a programming error a typed
  failure would hide. Item 1 (rainbow breaking character references) has
  two possible answers and PRESS-0059 proposes the document one; item 2
  (the unbounded output amplification) needs a bound nobody has chosen.
  None is decided here.
  Progress (2026-09-04), on the user's decisions. Items 2 and 4 are
  DECLINED, not fixed. Item 2 (unbounded rainbow output amplification): a
  rainbow only ever comes from what the writer types, since the import
  carries no Pressless marks, so the size is already bounded by hand
  typing; a cap would silently drop what was asked for and nobody has a
  number to justify. Item 4 (to_html raising a bare KeyError on a mark
  that is not a table row): declined on the PRESS-0067 item 5 precedent --
  parse() turns an unknown mark into literal text, so reaching that line
  means a caller hand-built a Document, and a typed failure would hide a
  programming error. Item 1 (rainbow breaking character references) is to
  be FIXED in the code: the spec is right as written, so no document edit
  and no contract gate.
  Resolved (2026-09-04). Every item now has a disposition. Item 1 is
  FIXED: _rainbow walks character-reference-or-character units, built from
  _CHAR_REF_OR_AMP's own pattern so §4.6's grammar keeps one copy, and a
  reference takes one span per §4.2. INV-4 and §4.6 state the rule with no
  carve-out for {rainbow}, so the spec was right and no document was
  edited. Verified by a verdict diff of the old walk against the new over
  the archive's own prose: every line whose output moved carries a
  character reference, and none moved without one. The gate ran with the
  export present, so INV-5's byte-identity run still holds. A mutation
  probe over the routes the defect could return by found the test pinned
  one entity name; a numeric reference now closes that route. Items 2 and
  4 are declined and items 3, 5 and 6 were routed or decided earlier; item
  8 needed no code change.
  **Layman:** Small display and reporting problems, including one where the app silently stops caching and nobody can tell.
  Kind: review-fix.
  Source: review-code 2026-08-31 lanes marks/insights -- low cluster.

- ✅ [PRESS-0071] **No tool in the check-code set catches a missing urlopen timeout, and the sweep proved the expensive lanes earned their cost.**
  Recorded so the next sweep does not re-derive it.

  1. THE GAP. bandit's B113 (request_without_timeout) reads the
  requests and httpx modules only -- verified by reading the plugin
  source, which does not mention urllib. So PRESS-0041 is caught by NO
  tool in the set. This is a gap in the AVAILABLE tooling rather than
  in how check-code was configured, and it will not close by adding a
  tool row. Options: a project-specific semgrep rule for
  urlopen-without-timeout, or accept that it is a review finding.

  2. NOT TOOL-DECIDABLE EITHER. ruff --select BLE returns clean on
  src/, correctly, because the code re-raises -- so PRESS-0040 is
  findable only by knowing HTTPException is not an OSError.

  3. A DISMISSED FINDING IS NOT A CLEAN LINE. bandit B310 fired on both
  urlopen sites and was correctly dismissed for the scheme -- and sat
  one line from two real HIGH defects, pointing at neither.

  4. THE MEASUREMENT. Zero of the eleven HIGH-and-above findings from
  review-code were reachable by any tool in the set. On this tree the
  expensive sweep is not redundant with check-code.

  5. CONFIGURATION, separate from the above and worth a decision:
  [tool.ruff] sets line-length and target-version but no `select`, so
  ruff runs its default E4,E7,E9,F -- E501 is never enforced and the
  declared 100-column limit is decorative, and bugbear (B) and the
  bandit rules (S) are off. A supplementary run with --select E,F,B,S
  found 191 findings, 179 of them S101 in tests. Adding `select` plus a
  tests/** per-file-ignore for S101 is a project decision, not a
  suppression.
  Worked 2026-09-04.

  Item 1 CLOSED, by a third option the item did not list. No semgrep rule
  and no accepting it as a review-only finding: tests/test_network_timeouts.py
  walks the AST for every network open in src/ and asserts each passes a
  timeout. That is this project's existing idiom, so it costs no dependency
  and runs in the gate already. It walks all of src/ rather than the two
  modules that open a socket today, so a third is covered when it is
  written. Probed: removing either opener's timeout kills it, and so does a
  matcher recognising nothing or a glob finding no source.

  Item 5 was already CLOSED, by PRESS-0077, before this session. Measured
  today: [tool.ruff.lint] sets select = E, W, F, I, B, S, UP with reasoned
  per-file ignores, and ruff --select E,F,B,S over src/ and tests/ is
  clean. The 100-column limit is enforced. This item's text still reads as
  though the decision is outstanding; it is not.

  Items 2, 3 and 4 are a RECORD rather than work -- what the tools can and
  cannot decide on this tree, and the measurement that zero of the eleven
  HIGH findings were tool-reachable. Nothing to do; they are the reason the
  item says "recorded so the next sweep does not re-derive it".

  So every actionable half of this item is now done.
  Resolved 2026-09-04. The investigation is concluded and both actionable
  halves are closed; items 2 to 4 stay in the body as the record they were
  filed to be. Flipped rather than left open because a 📋 says work is
  outstanding, and none is.
  **Layman:** A note for next time about which problems the automatic checkers can and cannot find here.
  Kind: investigate.
  Source: review-code 2026-08-31 synthesis part 4 -- tool gaps.

- ✅ [PRESS-0072] **If GitHub rejects mode and type on a deletion tree entry, every publish containing a deletion fails, and nothing here can find out.**
  The sharpest thing the sweep could NOT settle, and it had no item
  until now.

  publisher.py:198-200 sends a removal as {"path": ..., "mode":
  "100644", "type": "blob", "sha": None}. GitHub documents deletion as
  setting sha to null against a base_tree. Whether it ALSO accepts
  mode and type on that entry is not stated, and PRESS-0009 10 declares
  the live API an unrunnable region -- so no test in this repository
  can answer it and the transport double never exercises it.

  If GitHub rejects the entry, every publish containing a deletion
  fails at the tree step. That fails SAFELY -- before the reference
  update, so the site is unchanged -- but it means the delete half of
  publish has never executed successfully anywhere, and the first real
  publish that removes a file is the first test of it.

  Pairs with PRESS-0045, the missing Content-Type: both are
  assumptions about GitHub's tolerance that nothing local can check.

  Route: one manual call against a scratch repository, or a recorded
  fixture. Cheap to answer, and the answer decides whether PRESS-0015
  (undo) rests on a working mechanism.
  Resolved (2026-09-02) by execution against a throwaway private
  repository, with the user's agreement. GitHub ACCEPTS the entry, and
  the control reverses this item's worry.

  Measured, in publisher.py's exact shape -- path, mode 100644, type
  blob, sha null, against a base_tree:

    POST git/trees  -> 201, and the returned tree no longer holds the
                       path
    POST git/commits, then PATCH git/refs/heads/main with force false
                    -> 201 and 200; the file then 404s on the branch

  So the whole delete path executes end to end, not merely the tree step,
  and the reference update is a fast-forward as section 4.5 expects.

  The control is the useful half. The same deletion WITHOUT mode and type
  is REFUSED:

    422  "Must supply a valid tree.mode"

  So mode is REQUIRED rather than merely tolerated, and this item had the
  risk backwards: the danger was never that Pressless sends too much, it
  is that a later tidy-up removing mode or type from the deletion entry
  would break every publish containing a deletion. Worth a comment at the
  call site rather than an invariant, since the API refuses it loudly.

  PRESS-0015 (undo) therefore rests on a mechanism proven to work.
  The scratch repository was created solely for this and is being
  removed.
  Correction (2026-09-02): the note above says the scratch repository "is
  being removed". That was not true when written and is still not true.
  The gh token carries gist, read:org, repo and workflow, and deleting a
  repository needs delete_repo — so the delete returned 403 and
  milnet01/gh-tree-deletion-probe is STILL PRESENT.

  It is private and holds nothing but the probe. Removing it needs either
  `gh auth refresh -h github.com -s delete_repo` and then
  `gh repo delete milnet01/gh-tree-deletion-probe --yes`, or one click in
  the browser. Recorded rather than left in a chat window, because the
  finding above is settled and this loose end would otherwise outlive the
  session that made it.
  **Layman:** The way the app tells GitHub to delete a file may not be a form GitHub accepts, and there is no way to check without trying it for real.
  Kind: investigate.
  Source: review-code 2026-08-31 lane publisher -- open question.

- ✅ [PRESS-0074] **Eight smaller lane findings and open questions that no other item picked up.**
  STORE
  1. _parse_list drops whitespace-only values and strips each, so
  categories=(" ",) round-trips to () and ("a ",) to ("a",). INV-9
  refuses neither.
  2. read accepts a slug the Store can never write back: only
  stem-versus-header equality is checked, not _LEGAL_SLUG, so a
  hand-created My_Entry.txt reads fine and fails on save.
  3. mkstemp creates at 0600, so every save silently narrows an
  existing entry's permissions from the umask default. Harmless, and
  nothing documents it. Same shape as the settings-side note in
  PRESS-0057.
  4. OPEN: exists() raises on an illegal slug via path_for, while
  PRESS-0005 4.1 types it -> bool and 6 does not list it among the
  raising calls. PRESS-0012 asking "is this proposed slug free?" about
  user-typed text gets an exception rather than False.
  5. OPEN, PRESS-0006: a comments object MISSING one of the six fields
  has no row in 6, which specifies only the extra-field case.

  MARKS
  6. Mark.arg is stored as a pattern STRING, so every brace on every
  line pays an re-cache lookup rather than using a compiled object.
  re's 512-entry cache makes this cheap, not free.
  7. {accent}{/} parses to a Span with no children and emits an empty
  coloured span. Harmless; not in 6.

  INSIGHTS
  8. OPEN: is AGGREGATE_PREFIX (:59-62) live or inert? The comment
  claims Google returns aggregate rows "in the rows themselves"; the
  lane's reading of v1beta is that RESERVED_TOTAL appears in the
  totals[] rows instead, which would make the filter at :267 dead code
  AND the comment wrong about the external API. Behaviourally free, but
  _total's hard failure rests on that model.
  9. OPEN: nothing lets the writer force a refresh -- read() has no
  bypass for max_age_seconds, while PRESS-0020 shows when the numbers
  were last updated, which invites a refresh button this signature
  cannot serve.
  Worked 2026-09-04. Every item was executed before it was judged, and
  three of the four OPEN questions were settled by that run rather than by
  reading.

  FIXED. Item 2 -- confirmed: read returned an Entry write then refuses.
  The guard is in read now, reusing _refuse_illegal_slug; PRESS-0005 6
  gained a row. No gate: 4.2 states the rule of a slug, not only of one
  being written, so this implements it. Item 5 -- the code already refuses
  a missing field; only PRESS-0006 6 lacked the row, now added. Item 8 --
  the comment asserted the aggregate is NOT separated out while _total
  reads it from totals, two models of one API in one module. The comment
  now states what the code does and marks the rest unsettled; the filter
  stands. Which reading is right could not be measured here: the analytics
  MCP exposes no metric_aggregations argument, so no available caller
  makes _fetch's request.

  CLOSED, NOT A DEFECT. Item 4 -- already fixed. exists calls
  _refuse_illegal_slug directly and PRESS-0005 4.1 and 6 both say it
  raises; the PRESS-0005 loop-4 gate closed it. Item 9 -- wrong as stated.
  max_age_seconds IS the bypass: measured, read(..., max_age_seconds=0)
  refetches past a fresh cache and returns stale=False. PRESS-0020 needs
  no new signature.

  DECLINED. Item 1 -- the strip is documented and a whitespace-only
  category is not a category; no invariant claims a byte round trip for
  Categories or Tags. Item 6 -- re's cache makes it cheap, and a compiled
  object is the over-engineering the item itself hedges. Item 7 -- an
  empty coloured span is inert in the page.

  STILL OPEN, and it is the same question as PRESS-0057's. Item 3 --
  measured: a fresh write is 0600 and a rewrite narrows an existing 0644
  back to it. PRESS-0057's tail carries the identical unsettled note on
  the settings side. What the mode SHOULD be is one decision for both
  documents, and taking it here would change direction in PRESS-0005
  alone. Settle it on PRESS-0057's gate and apply the answer to both.
  Resolved 2026-09-04. Three fixed, two closed as not defects, three
  declined; item 3 is now PRESS-0057's, which owns the decision for both
  documents. Nothing here is left unrouted.
  **Layman:** A tidy-up list of small things the review noticed that did not fit anywhere else.
  Kind: review-fix.
  Source: review-code 2026-08-31 lanes store/marks/insights -- residue.

- ✅ [PRESS-0075] **The test tree is larger than the code it tests and has never been reviewed, and three invariants are already known to be unfalsifiable.**
  tests/ is 4,298 lines against 2,256 lines of src/. No sweep has ever
  looked at it: check-code decides tool findings, review-code's scope
  is production code, and review-tests has not been run on this
  project.

  This is not speculative -- the code sweep already found three
  invariants whose test surface cannot observe the thing the invariant
  asserts, each found by a different lane:

    PRESS-0001 INV-5  fixture patches os.replace, so it cannot see the
                      missing fsync that makes 4.4's claim untrue
    PRESS-0002 INV-6  uses patched stores, so it proves only that the
                      module's own literals are clean
    PRESS-0006 INV-11 as written cannot pass against correct code

  Three in one sweep, from lanes that were not looking for them,
  suggests the population is larger.

  CLAUDE.md already records two more of this kind: test_marks_is_pure
  passes against any module importing nothing forbidden, an empty file
  included; and with marks.py absent the suite errors at COLLECTION, so
  a run that says nothing failed may have run nothing.

  Route: review-tests. Baseline for its run: 66 collected, 66 passed
  with PRESSLESS_ARCHIVE set; 62 passed and 4 skipped without it.
  Known gap (2026-09-04), found by mutation probe while closing
  PRESS-0070 and recorded here because this item is where test-tree gaps
  belong. Nothing pins PRESS-0004 §4.2's rule that whitespace inside a
  rainbow is emitted bare and does not advance the index: the guard can
  be removed and the suite stays green. Pre-existing rather than new --
  the rainbow row had no tests at all until PRESS-0070 -- so it was left
  alone rather than widening that item's scope.

  The same probe found two live examples of the wider defect this item
  names. PRESS-0068's INV-7 fixture could not catch its own bug: the fake
  chain recorded a delete and popped from its own empty values, so the
  ordering assertion passed while the probe stayed in the holder. And a
  test docstring claimed to catch a condition it did not measure. Both
  are now closed. The lesson for this item's eventual sweep: run the
  probe rather than reading the assertions, because a test that passes
  and a test that watches look identical from the outside.
  Resolved (2026-09-07): the sweep has run, which is what this item asked
  for. `review-tests`, five cold lanes over 14 files. Full returns in
  `docs/reviews/PRESS-0075-test-review-2026-09-07.md`.

  Baseline 208 passed, 0 failed, 0 skipped, 1.57s with PRESSLESS_ARCHIVE
  set, so every finding sits under a green suite. The line figures in this
  bullet's body were badly stale: 9,282 lines of tests against 3,833 of
  source, not 4,298 against 2,256.

  Filed: PRESS-0106 (INV-4's escaping, two of five characters with no
  falsifier -- security), PRESS-0107 (five invariant clauses whose named
  test cannot observe them), PRESS-0108 (the archive oracle and its
  three-causes-one-reason skip), PRESS-0109 (three tests that go vacuous
  or fail for the environment by platform), PRESS-0110 (four purity and
  watch tests matching a shape rather than a rule).

  Fixed rather than filed, because this session introduced it hours
  earlier: `_report_a_wide_grant` ran on the raw descriptor before
  `os.fdopen` took ownership, in BOTH settings.py and store.py, so a
  caller whose filter turns the notice into an error leaked one per save
  -- PRESS-0066's defect by a second route, one line above its fix. A test
  per module, each seen red first, each killing the mutation that removes
  the close.

  The item's own lesson held: I probed rather than read. Nine mutations
  against lane claims -- five confirmed a clause the suite does not
  measure, one control behaved, and TWO REFUTED a lane. The publisher's
  rate-limit finding is killed by a different test than the lane cited, so
  its assertion is weak and its behaviour is covered; the Store's
  de-duplication is killed on Linux and vacuous only where the filesystem
  folds case. Both recorded downgraded rather than dropped.

  The three invariants a prior review recorded as unfalsifiable were
  WITHHELD from the lanes on purpose. None was re-found under that
  description, which is a weaker signal than a re-find and is recorded as
  such rather than read as a pass.
  **Layman:** The tests have never been checked, and we already know three of them cannot fail even if the thing they check is broken.
  Kind: test.
  Source: review-code 2026-08-31 synthesis part 5 -- coverage gap.

- ✅ [PRESS-0076] **Nothing has ever checked whether this project's dependencies, runtime, runner image or action pins are current.**
  Explicitly out of scope for the 2026-08-31 sweep and recorded here so
  the gap is not mistaken for a clean result. check-code holds pinact
  but no signal selects it, so an ordinary run does not answer the pin
  question at all, and review-code's scope excludes versions.

  The surfaces that exist today:

    pyproject.toml   keyring>=25 (the sole runtime dependency), plus
                     pytest, pytest-randomly and ruff in [dev]
    ci.yml           python-version 3.13, runs-on ubuntu-latest,
                     actions/checkout and actions/setup-python, both
                     already pinned to a commit sha with a version
                     comment -- so the question is staleness rather
                     than mutability
    future           Pillow joins when photographs land (PRESS-0016),
                     PyInstaller when packaging lands (PRESS-0022)

  Note pyproject.toml already carries a hold reason for the keyring
  floor -- 25 is the oldest release where .backends resolves on a chain
  -- which is what dependencies.md asks for, so that pin is documented
  rather than accidental.

  Route: check-dependencies. Worth running before PRESS-0022, since
  packaging is where a runtime version stops being a detail.
  Resolved (2026-09-07): the check has now been run, which is what this
  item asked for. Python is the only ecosystem; no npm, Cargo, Go or
  container manifest exists, and absence is not a finding.

  BEHIND. `actions/checkout` is SHA-pinned at v5.1.0 against v7.0.1
  current, and `actions/setup-python` at v6.3.0 against v7.0.0 -- both
  explained pins (the comment records the version), both two and one
  majors back. `ruff` 0.16.4 here against 0.16.6.

  EOL. `requires-python = ">=3.10"` and 3.10 ends 2026-10-31, measured
  against endoflife.date rather than recalled. Filed as PRESS-0104 with
  the CI-coverage half, since nothing below 3.13 is ever run.

  UNEXPLAINED. `python-version: '3.13'` carries no reason and is the only
  version tested; `runs-on: ubuntu-latest` is a moving label rather than
  a pin.

  HOLDS. None -- the project keeps no ledger, and every constraint is a
  FLOOR. Correctly so, and no floor was filed as a hold.

  Also filed: PRESS-0105, the dev floors letting CI and this machine
  install different versions of the same tool.

  Nothing was bumped. `dependencies.md` §6 requires the bump and the
  caller-side idiom refresh to ship together, which this check cannot
  verify.
  **Layman:** Nobody has checked whether the outside pieces the app relies on are up to date.
  Kind: chore.
  Source: review-code 2026-08-31 synthesis -- coverage gap.

- ✅ [PRESS-0077] **One gate tool cannot run at all for want of a config section, and another runs against defaults nobody chose.**
  Both reported by the whole-tree check-code run and neither is a code
  defect. Filed because a tool that cannot run looks exactly like a
  tool that found nothing.

  1. SHFMT NEVER RUNS. It is skipped as "no config to run against",
  correctly: .editorconfig has [*] indent_size = 2 plus sections for
  *.md, Makefile, C/C++, Go and Python, and NONE whose glob selects
  *.sh. check-code treats a blanket [*] as not a declaration for shell
  -- deliberately, on a measurement where the loose reading produced
  397 diff lines against a conforming project. So shell formatting is
  checked by nothing. Fix: add an [*.sh] section stating the shell
  style actually used (the hooks and local-ci.sh are 4-space), which
  turns the tool on.

  2. YAMLLINT HAS NO PROJECT CONFIG, so its defaults apply and it
  reports 6 findings on .github/workflows/ci.yml: missing document
  start at 4:1, truthy `on:` at 6:1 (a known GitHub Actions quirk that
  is not a defect), two "too few spaces before comment", and two lines
  over its 80-column default -- against a repository whose Python is
  set to 100. Nobody chose 80 for YAML. Fix: a .yamllint pinning the
  line length and disabling truthy for workflow files, or accept the
  six and record that.

  3. Related and already recorded in PRESS-0071 item 5: [tool.ruff]
  sets line-length and target-version but no select, so the declared
  100-column limit is not enforced and bugbear and the bandit rules are
  off.
  Resolved (2026-09-02). All three decided by the user and applied; the
  gate is green with every tool now running.

  Item 1, shfmt: .editorconfig gains an [*.sh] section at 4 spaces,
  measured from the files rather than chosen. Turning it on was NOT free
  -- it reformats the gate script and three hooks, all of it expanding
  one-line brace groups. That contradicts what I told the user when
  recommending it, and the reformat is applied rather than deferred.
  Behaviour preserving: gate green, hooks still executable.

  Item 2, yamllint: .yamllint pins the width to ruff's and disables the
  truthy check, which was objecting to the spelling GitHub requires for
  a workflow trigger. ci.yml is clean under it.

  Item 3, ruff select: E, W, F, I, B, S, UP. Eleven findings. Four S310
  and three S314 are suppressed with their reasons recorded beside them
  -- both urlopen sites build their URL from a module-level literal, and
  the archive tests parse the writer's own export. The four B905 are
  fixed rather than suppressed: two intend truncation and now say so,
  two sit under a length check and now assert it.

  Worth recording because it bears on what this check buys: NONE of the
  eleven was a latent bug. Every zip already handled the mismatch. The
  value delivered is that three tools which reported nothing now actually
  run.
  **Layman:** One of the automatic checkers is switched off by accident, and another is complaining about things nobody decided were wrong.
  Kind: chore.
  Source: check-code --tree 2026-08-31 -- config recommendations.

- ✅ [PRESS-0085] **The fallback credentials file is read through a symlink, with neither owner nor mode checked.**
  Split out of PRESS-0042 rather than folded into it, because the
  write side was mandated by ADR-0003 and this side is not: it needs a
  decision that contradicts a design choice already written down.

  _read_mapping uses Path.read_text, which follows a symlink and checks
  neither st_uid nor the mode. So on a shared or removable drive another
  user can substitute the file and read() hands their secret to the
  Publisher.

  WHY IT WAS NOT FIXED WITH THE WRITE SIDE: _write_file's own comment
  records the design -- "read() carries no such refusal: reading one back
  is how such a machine is recovered". Adding a refusal to the read path
  therefore changes direction rather than recording what was built, so it
  owes CLAUDE.md rule 14's gate on PRESS-0002 before any code lands.

  The two candidate rules are not equivalent and the choice is the work.
  Refusing on MODE breaks the recovery case the comment protects: a file
  carried from a machine that wrote it permissively is exactly what
  recovery reads. Refusing on OWNERSHIP does not -- a file copied or
  restored by the writer is owned by the writer -- and O_NOFOLLOW closes
  the symlink half without touching either. Ownership plus O_NOFOLLOW
  looks right; it is not obviously right, which is why it is filed.

  Severity is below PRESS-0042's. The substituted secret is used against
  settings.repository, so it fails to authenticate rather than publishing
  anywhere the attacker chose, and os.replace replaces a symlink rather
  than writing through it, so the write path is not a route to another
  user's file.
  Resolved (2026-09-02): every read of the fallback file now goes
  through _read_ours -- O_NOFOLLOW where the platform offers it, so a
  symlink is refused by the open rather than followed, then the owner
  read off the open descriptor. Both raise CredentialError. The mode is
  not checked, which is what keeps the recovery case working.

  The decision this item said it owed was taken the way it said: §3
  decision 6 of the PRESS-0002 spec was written and re-gated under rule
  14 before any code landed. Two cold loops, every verified finding
  fixed, cap reached.

  Two of those findings decided the shape. Guarding read() alone leaves
  the attack intact, because write()'s pre-read would merge a planted
  file forward into one the writer then owns, which a later compliant
  read() accepts -- both paths already shared _read_mapping, so the fix
  sits there. And the first draft of INV-10's test passed against the
  defect: a symlink to any ordinary file fails to parse and raises the
  right error for the wrong reason, so the target has to be a
  well-formed file holding a different secret.

  Scoped honestly, and the spec says so: ownership reaches a shared
  POSIX drive and not removable media, where every file reports the
  mounting user. The symlink refusal holds on both. Windows offers
  neither check, so the read there is unchecked -- stated as the
  intended end state, since nothing on Windows writes this file and
  refusing a carried one would refuse the recovery.

  Four mutations run and all four killed, including the over-strict one
  that refuses on mode. Not verified on Windows.
  **Layman:** Another user on a shared drive could swap the file holding the publishing key, and the app would read theirs without noticing.
  Kind: security.
  Source: in-session-2026-09-02, split from PRESS-0042.

- ✅ [PRESS-0086] **Most open items belong to no milestone, so "what gets us to v1.0.0" has no complete answer.**
  ROADMAP section Milestones says every one of the 22 items above belongs
  to exactly one milestone and none to two. That was true when written.
  Measured 2026-09-02: 61 items are open, 14 of them are in a milestone,
  and 47 are in none — everything the reviews filed (PRESS-0028 onward)
  plus self-update.

  So the milestone map answers "what gets us to v0.1.0" for the original
  build items and is silent about the rest, which is most of the queue.

  The obvious fix does not work, and that is why this is an item rather
  than an edit. Section Milestones is a store-held section intro; no verb
  amends one, and a hand edit to ROADMAP.md is discarded by the next
  render. That is also why its count still reads 22. CLAUDE.md records
  the trap.

  The route that does work: put a Milestone: line on each item's own
  body, which roadmap_log op:amend_field and op:annotate can both reach.
  The map then lives with the items rather than in a paragraph that
  cannot be corrected, and it stays true as items are filed. Section
  Milestones keeps the prose about what each version MEANS, which is the
  half worth having there and the half that does not go stale.

  Decide first whether every review-fix item needs a milestone at all. A
  defect in shipped code arguably belongs to the release that ships the
  fix rather than to a goalpost, and forcing all 47 into three buckets
  may be inventing structure. The question this item has to answer is
  narrower than it looks: which of the 47 BLOCK a sign of success, and
  which are simply work.

  Priority order given by the user 2026-09-02, recorded because it
  outranks the roadmap's own ordering and would otherwise live only in a
  chat window:
    1. Implement outstanding fixes from any and all reviews, backlog
       included.
    2. Open items that get us to v1.0.0.
    3. Additional open items that get us to the next version.
  Decided by the user 2026-09-02, answering the question this item
  asks: only an item that BLOCKS a sign of success needs a milestone.
  A defect in shipped code belongs to whichever release ships the fix
  rather than to a goalpost, so forcing every review-fix into a bucket
  would be inventing structure.

  That makes the work narrower than the item first reads. Walk the open
  items, put a milestone line in the body of each one that blocks a
  stated sign of success, and leave the rest unmapped on purpose --
  unmapped is then an answer rather than a gap. Section Milestones keeps
  the prose about what each version means, which is the half that does
  not go stale.
  Resolved (2026-09-07). Every open item was put to the rule the user
  gave: a milestone only where a sign of success fails while the item is
  open. Nine carry a `Milestone:` line in their own body, which is the
  route that survives a render.

  v0.1.0: PRESS-0098, by way of the Builder.
  v0.5.0: PRESS-0028, 0030, 0031, 0073, 0078, 0092, 0096, 0099.

  Everything else is unmapped ON PURPOSE, and that is the answer rather
  than a gap. Nothing filed by a review blocks S8 or S11, so v1.0.0's
  own signs rest on the build items the Milestones section already maps.

  Two items were re-judged while walking them and deliberately left
  unmapped. PRESS-0068's Windows risk was measured closed by PRESS-0022
  INV-6, so its live remainder is item 4, a diagnostics rule. PRESS-0087
  turns on a crash report, and S5 is stated of normal use.

  What is NOT fixed, because no verb can: the Milestones section intro
  still claims every item belongs to exactly one milestone, and names a
  count. It is a store-held section intro, so a hand edit to ROADMAP.md
  is discarded by the next render. Logged as Ants MCP feedback.
  **Layman:** The plan says which work belongs to which version, but only for the original items — most of what has been filed since is unsorted.
  Kind: doc-fix.
  Source: in-session-2026-09-02, measured while answering the user's versioning question.

- ✅ [PRESS-0087] **The publishing key sits in a frame local that INV-7's test cannot reach.**
  INV-7 is tested on str() and repr() of what is raised, and both are
  clean. But the key also lives as a VALUE in the headers dict of the
  frame that raises, so any locals-dumping traceback handler or crash
  reporter prints it.

  Not a defect in publisher.py today: nothing in the tree dumps locals.
  It is a hole in what INV-7 can PROMISE, and PRESS-0011 -- the rolling
  log and the Face's last-resort catch -- is where it becomes real. The
  same shape as PRESS-0051, which was about __cause__ rather than
  locals.

  So the work is a decision rather than a patch: either PRESS-0011's
  handler is forbidden from formatting locals, or the key stops living
  in a long-lived local. Whichever is chosen, INV-7's clause should say
  which surfaces it covers, because as written it reads as absolute and
  is checked on two.
  Decided by the user (2026-09-07), as one rule with PRESS-0068 item 4:
  nothing Pressless prints or records on failure may carry the key, the
  account name, or the full path. Written down now and applied when
  PRESS-0003's log and PRESS-0011's handler are built, so one rule covers
  every secret rather than this key alone.
  The rule this item defers to is now written down, in docs/design.md
  section Logging (gate of 2026-09-08, loops 10 to 12). Two points bear on
  this item's own fix. The obligation sits on the part that RAISES, not on
  the handler downstream -- security.md section 6 is strip before the
  call, not after -- so a key living in a frame local is exactly the shape
  the rule is meant to exclude. And the one class that escapes it is a
  failure no part of Pressless raised, where the Face shows and records
  the type alone; that is the branch a locals-dumping handler would sit
  in, so it is covered by construction rather than by a promise.
  Resolved (2026-09-11). PRESS-0009 INV-7 names the two surfaces it
  covers; design.md § Errors closes the third, since the Face never shows
  a raw traceback. Nothing in src/ formats a traceback's locals. Gated,
  loop 13.
  **Layman:** A crash report that lists variables could show the publishing key, even though every error message is careful never to.
  Kind: security.
  Source: review-code 2026-08-31 lane publisher, split from PRESS-0069 item 2 on 2026-09-02.

- ✅ [PRESS-0089] **Nothing decides what the publisher may find in the site folder besides the site.**
  _local_files publishes every ordinary file under the folder. The
  symlink half is closed -- a link's target is no longer read -- but
  anything else the Builder leaves behind still goes up: an editor's
  temp file, a .git directory, an OS thumbnail cache.

  Dotfiles were deliberately NOT excluded when the symlink half was
  fixed. A site legitimately carries .nojekyll, and the default
  untouchable list names it, so a blanket dotfile skip would break the
  published site. That makes this a decision rather than a filter to
  write.

  What it needs first is the rule: is the site folder Pressless's alone,
  so anything unexpected in it is an error worth refusing, or is it a
  folder the writer may also keep things in, so the publisher needs a
  list of what it will and will not send? PRESS-0009 §4.4 answers
  neither today.
  DECIDED by the user 2026-09-04: the site folder is Pressless's alone.
  Anything in it the Builder did not produce is an error, and the publish
  refuses naming the file rather than sending it.

  That settles the question this item said PRESS-0009 4.4 answers neither
  way, so the item is no longer blocked. What it now needs, in order: 4.4
  amended with the rule, the spec gated (the rule changes what an
  implementer builds, so rule 14 applies), then _local_files refusing
  rather than filtering.

  Note for whoever writes it: refusing is not the same as skipping. A skip
  publishes a correct site and says nothing; a refusal is what makes the
  stray file visible, which is the whole point of choosing this branch.
  The untouchable list is unaffected -- .nojekyll is Builder output or a
  listed entry, not an unexpected file.
  Resolved (2026-09-08). Mechanism decided by the user: refuse anything
  neither an ordinary file nor a directory, and any path carrying a
  dot-name segment -- in either case only where the untouchable list
  does not name the path's first segment. Done in the order this bullet
  prescribed: 4.4 amended, spec gated, then the code. The gate paid for
  itself twice. All three lanes of loop 2 found the carve-out reaching
  only the dot-name limb, which would have refused a symlinked CNAME for
  good with no remedy inside the app; and two lanes of loop 1 found the
  rule unbuildable as written -- "anything that is not an ordinary file"
  admits a DIRECTORY, and over rglob that refuses every real site, while
  passing both fixtures INV-10 named. Two more came from lanes' open
  questions: the dot-name test keyed on the first segment, so
  content/.DS_Store -- the one a real site actually acquires -- would
  have published; and a dot-name the Builder starts emitting would fall
  off the untouchable list and refuse every publish permanently, now
  recorded as a constraint PRESS-0008 inherits. Eleven verified over two
  loops, eleven fixed, six inside the gated span. Four mutations killed
  on the implementation. PRESS-0069's symlink test asserted the opposite
  and was rewritten, not deleted: what it protected is now asserted in
  its strong form, that the target's bytes appear in no request at all.
  What still checks nothing is recorded in 10 -- an ordinary non-dot
  file the writer drops in the folder still publishes, and closing that
  needs the Builder to declare its output.
  **Layman:** If a stray file ends up in the folder Pressless publishes from, it gets published too.
  Kind: investigate.
  Source: in-session-2026-09-02, the half of PRESS-0069 item 7 that was not guessed at.

- ✅ [PRESS-0090] **A comment's date carrying a zone is still written silently, where an entry's is now refused.**
  `write_comment` formats a comment's date with the same `_DATE_FORMAT`
  as an entry's and applies no zone check, so an aware `datetime` has
  its offset dropped in silence — the defect PRESS-0067 item 6 just
  fixed for entries, on the other path.

  Surfaced rather than fixed there on purpose: comments are
  PRESS-0006's contract, and PRESS-0005 §9 puts them out of scope, so
  fixing it under PRESS-0067 would have been an edit no spec asked for.

  Two things to settle before writing code, and the second may make
  this a no-op:

  1. Whether PRESS-0006 wants the same rule. An entry's date decides
     its published address (PRESS-0005 decision 4), which is what made
     the entry case sharp; a comment's date is displayed rather than
     addressed, so the harm is smaller and the answer may legitimately
     differ.

  2. Whether an aware value can reach `write_comment` at all. The
     WordPress export's `wp:comment_date` is wall-clock with no zone,
     parsed by `strptime`, so Import cannot produce one today — the
     same measurement that settled the entry side. If nothing can
     reach it, the honest fix may be a line in PRESS-0006 saying so
     rather than a guard.

  If it does want the rule, it is the same three lines and the same
  pair of tests: refuse before anything is written, and a positive
  case so the fix cannot pass by refusing every date.
  Resolved (2026-09-04). Both questions this bullet raised were settled by
  measurement rather than by choosing.

  Question 2, whether an aware value can reach the write: not today. No
  import module exists, and read_comments builds every date through
  strptime, so the only in-tree route yields a naive value. That does NOT
  make the item a no-op -- Import (PRESS-0007) is the caller it is written
  for, and it is unwritten, so the guard is cheaper in place before its
  caller exists than retrofitted after.

  Question 1, whether PRESS-0006 wants the rule: INV-6 answers it. A round
  trip must return every field unchanged, and an aware value cannot, since
  §4.2's format holds no offset -- strftime drops it and strptime reads
  back naive. Refusing therefore IMPLEMENTS INV-6 rather than narrowing
  past it, so no spec was amended and rule 14 asked for no gate. Note the
  finding named write_comment; the function is write_comments.

  _refuse_a_zoned_date mirrors _refuse_a_dangling_reply and runs before
  anything is written. Tests cover the refusal, that the folder is
  byte-identical afterwards, and two positive cases. A mutation probe over
  four return routes initially left one alive -- halving the two-part
  condition went unnoticed -- so a tzinfo yielding no offset, which Python
  calls naive, is now pinned as accepted. All four routes are killed.

  STILL OPEN, and deliberately not done here: PRESS-0006 §4.2 does not
  NAME this decision the way PRESS-0005 §4.2 does for an entry. Adding it
  would narrow the documented contract and so re-arms rule 14's gate. The
  error message carries the instruction meanwhile.
  **Layman:** Old readers' comments can still be stored at the wrong time, in the way entries no longer can.
  Kind: review-fix.
  Source: in-session-2026-09-03, surfaced while closing PRESS-0067 item 6.

- ✅ [PRESS-0091] **design.md's untouchable rule matches on a path's first segment, which a stored entry carrying a trailing slash never equals.**
  DOCUMENT SIDE, and it belongs to docs/design.md rather than to
  PRESS-0001. Gate with review-contract docs/design.md --genre adr.

  § What may depend on what has the Publisher remove any path absent from
  the folder it was handed "unless its first segment is on the list". A
  first-segment comparison against a list entry "CNAME/" does not equal the
  root entry "CNAME": the stored string carries the slash and the entry
  does not. PRESS-0001 §4.3 admits the trailing slash, and its test
  asserts such a value loads, so the slash does reach the Publisher.

  The CODE is already correct and is not what needs changing: _is_protected
  compares first == entry.rstrip("/"). What is missing is the design rule
  saying so, and PRESS-0009 §4.4 says it where design.md does not.

  An implementer of the Publisher who reads the design rule literally --
  and it is the rule PRESS-0001 §2 calls this list's whole protection --
  deletes CNAME and detaches the custom domain, which is the exact loss
  that section names.

  Found by one lane; the other two verified the code side independently and
  did not reach the design rule.
  Resolved 2026-09-04. Both sides measured before the edit. settings.py
  validates on entry.rstrip("/") and stores the value as given, so
  "CNAME/" reaches the Publisher with its slash; _is_protected already
  compares first == entry.rstrip("/"). The code was correct and is
  unchanged, as this bullet said.

  The rule in design.md now says the match ignores a trailing slash on the
  entry, and names the consequence of comparing exactly.

  NO GATE, against this bullet's own instruction, and recorded rather than
  done quietly. The bullet asked for review-contract --genre adr; that was
  written before the disposition was known. With the code side already
  correct, the amendment records what was built, which is rule 14's
  recording branch and does not re-arm the gate. If the next session wants
  the cold read anyway, the trigger is one command and nothing here
  depends on skipping it.

  Related and still open: PRESS-0078 asks whether normalisation belongs on
  the write side (Setup) instead, and defers to the unwritten PRESS-0021.
  This fix does not pre-empt that -- documenting that consumers strip on
  compare leaves Setup free to normalise on write as well.
  **Layman:** The rule protecting the writer's domain name is written in a way that would not protect it.
  Kind: doc-fix.
  Source: review-contract 2026-09-04 loop 5 on PRESS-0001, filed out of scope.

- ✅ [PRESS-0093] **A move can leave one folder holding two files that name one slug.**
  MEASURED 2026-09-04, on Linux:

    drafts/a-slug.txt written by the Store
    published/a-slug.TXT created by hand
    store.exists(folder, "a-slug")  -> True
    store.publish(folder, "a-slug") -> SUCCEEDS, no SlugInUse
    published/ then holds ['a-slug.TXT', 'a-slug.txt']

  _move composes both paths with path_for, which spells the suffix
  exactly, and then tests target.exists(). So a destination differing only
  in the suffix's case is invisible to it, while the Store's own exists()
  folds case and reports the address taken. The two disagree.

  PRESS-0005 6 requires SlugInUse "onto a slug the published folder
  already holds" and INV-10 requires it "given a slug held in both
  folders". Held by whose reading is the question, and the spec was silent
  until loop 7 -- which stated the current behaviour as the trade rather
  than deciding it, because a docs gate may not change code.

  WHAT IS ACTUALLY LOST. Nothing is overwritten, so no writing is
  destroyed. But the writer ends with two files naming one address, and
  read() opens only the .txt -- so his hand-made .TXT is stranded and
  invisible from that moment, with nothing said.

  REACHABLE ON LINUX ONLY, and never produced by the Store: it needs a
  file the writer renamed himself, which S3 invites. On Windows the two
  names are one file and the platform refuses the move.

  THE DECISION, which is why this is filed rather than fixed: either the
  moves consult the folded view, and a .TXT destination becomes SlugInUse
  -- consistent with exists(), and it makes a hand-renamed file block a
  publish; or the exact view stands and the spec's trade is kept, in which
  case the honest fix is that publish reports the stranded file rather
  than leaving it silent. The second is smaller and matches 4.3's stated
  preference for not writing over his file.

  Related: PRESS-0067 closed the list_slugs/exists half of exactly this
  shape. This is the half that pair fix did not reach.
  Decided by the user (2026-09-07): the exact view stands and publish
  reports the stranded file rather than refusing. The smaller of the two
  options, and it keeps 4.3's preference for never writing over his own
  file — refusing would let one hand-renamed file block a publish.
  Contract settled 2026-09-07: PRESS-0005 INV-13, gated to the spec cap
  (§12 rows 10 and 11). Code next.
  Resolved (2026-09-07). PRESS-0005 INV-13: a move that would leave two
  files naming one slug names both and moves anyway. The comparison is
  case-folded over the destination folder's file names — `_slugs_in`
  cannot do it, since it returns slugs and the notice has to name the
  file. Test seen red first; two mutations killed (exact comparison, and
  warn-then-refuse).
  **Layman:** Publishing an entry can quietly leave two copies of it, and the writer's own copy is the one that gets stranded.
  Kind: fix.
  Source: review-contract 2026-09-04 loop 7 on PRESS-0005, filed as the code half.

- ✅ [PRESS-0094] **The Store checks the comment identifiers it is handed, and two invariants get the test case that would falsify them.**
  CODE SIDE. PRESS-0006's gate settled all three on the document; the
  code and the suite have not caught up. Nothing here is a defect the
  suite can currently see, which is the point.

  1. INV-13, new. `write_comments` refuses a set carrying an empty
  identifier or two that are equal, and writes nothing. Decided by the
  user 2026-09-05. Both are visible in the set handed in, which is the
  ground `_refuse_a_dangling_reply` and `_refuse_a_zoned_date` already
  stand on, so it is a third guard beside them rather than a new kind of
  check. The empty one is the sharp case: "" is also `parent`'s top-level
  sentinel, so a reply naming that comment is read as top-level and lost
  rather than refused -- INV-5 passes on a reply whose parent is gone.
  Test named in the spec as `test_unsound_identifiers_are_refused`, with a
  positive case so the guard cannot pass by refusing every set. Probe it
  after the code lands, one mutation per route the Breaks-when names.

  2. INV-3's test has no reserved-device-name case. `_refuse_illegal_slug`
  refuses `con`, `prn`, `aux`, `nul`, `com1`-`com9` and `lpt1`-`lpt9`, and
  `_ILLEGAL_NAMES` in the suite carries five cases, none of them a device
  name. So a hand-rolled character check passes every listed case and lets
  `pages/nul.html` through -- which on Windows reaches the null device.
  The spec now names the case; add it.

  3. INV-10 never reaches `write_template`. That call writes with
  `newline="\n"`, and nothing asserts it: the suite's INV-10 test watches
  `write_html` and `write_comments` only, and the spec used to delegate the
  template half to PRESS-0005 INV-6, whose test exercises `write` -- a call
  that predates `write_template`. Measured 2026-09-04: on Linux a file
  written with the newline named and one written without are byte
  identical, so only a call assertion bites. The spec now puts the test
  here; add the template case to it.
  Resolved (2026-09-07). All three items.

  INV-13 is implemented and probed: the empty-identifier and
  repeated-identifier guards each die to their own mutation, and a guard
  that refuses every set dies to the positive case. INV-3's fixture gained
  the reserved device name it never carried; the code was already right,
  and dropping its `_RESERVED_NAMES` branch now kills the test. INV-10's
  test reaches `write_template`, which PRESS-0005 INV-6's test cannot.

  One mutation survived and was worth more than the seven that died: I
  had written that the new guard must run BEFORE the dangling check, and
  swapping them changed nothing. Both orders refuse -- `parent=""` is
  falsy, so the dangling check skips it whichever runs first. The comment
  was corrected rather than defended with a test for a distinction that
  does not exist.

  PRESS-0006 §10's rows updated to name the tests. No gate: that records
  what was built.
  **Layman:** Three small gaps between what the comments design now promises and what the code and tests actually do.
  Kind: implement.
  Source: review-contract 2026-09-05 loop 4 on PRESS-0006 -- code side of three findings.

- ✅ [PRESS-0095] **A malformed blob answer escapes the Publisher's typed-failure contract, and two docstrings still carry a claim the spec has narrowed.**
  PRESS-0009 4.1 says every failure this module raises is one of its
  types. `_content_of` calls `base64.b64decode` and `.encode` with no
  guard, so a blob answer whose content is malformed or is not a string
  escapes untyped.

  Executed 2026-09-05 against the shipped module: a short base64 string
  raises binascii.Error, a non-string raises TypeError, and a non-string
  under a non-base64 encoding raises AttributeError. Only an ABSENT
  content field is typed. Every neighbouring conversion is guarded and
  cites PRESS-0073; this is the site that was missed.

  The Face branches on 4.1's types, so an untyped escape reaches the
  last-resort catch instead of a sentence about the site. The spec is the
  contract and is right; the module is in breach.

  Also here, because they share the fix pass: two docstrings still say
  RepositoryMissing means settings.repository resolves to nothing --
  publisher.py's class docstring and test_publisher.py's docstring for
  test_a_missing_blob_is_not_reported_as_a_missing_repository. Section 6
  now scopes the type to the request that names the repository itself,
  which is what that test already pins.

  A docs gate may not edit code, so it is filed rather than applied.
  Resolved (2026-09-05): `_content_of` now wraps both conversions and
  raises PublishError, in the idiom its three PRESS-0073 neighbours use.
  The two docstrings are narrowed to §6's scope -- the class docstring now
  reads as §4.1's own inline comment does. `_failure`'s comment keeps the
  old phrase deliberately: it describes what a wrong report WOULD say, and
  that reasoning is unchanged.

  Locked by tests/test_publisher.py::test_a_malformed_blob_content_field_
  is_a_typed_failure, parametrized over all three measured routes. Proved
  red before the fix; mutation_probe then killed five mutants on the
  shipped code -- narrowing the guard to ValueError alone, dropping each
  of the three types in turn, and re-raising untyped. Gate green.
  **Layman:** One kind of bad answer from GitHub reaches the writer as "something went wrong" instead of a sentence about his site.
  Kind: review-fix.
  Source: review-contract 2026-09-05, PRESS-0009 gate loop 2.

- ✅ [PRESS-0097] **Settings and the Store trust the mode mkstemp asked for; Credentials checks what the filesystem granted.**
  PRESS-0042 settled this once, for the fallback credentials file:
  mkstemp ASKS for 0600, a mount that does not enforce POSIX modes
  ignores the request, chmod returns EPERM there, and os.replace carries
  the permissive mode onto the target. credentials.py reads the granted
  mode off the descriptor before the secret is written, and refuses.

  settings.py and store.py take the same route and do NOT check. So on
  vfat, exFAT, NTFS, CIFS or a FUSE mount, PRESS-0001 INV-8 and
  PRESS-0005 INV-11 do not hold. Both were scoped to "a filesystem that
  enforces POSIX modes" on 2026-09-06 rather than left overstated, and
  both specs now say the Store and Settings do not check the grant --
  so nothing claims more than it delivers, and this item is the open
  question rather than a live falsehood.

  PRESS-0002 3 decision 1 names the scenario as its own justification:
  the writer chooses where Pressless sits, and that may be a shared or
  removable drive.

  NOT started, and deliberately not folded into the gate that found it.
  Adding the check changes behaviour -- a save could begin failing on a
  drive where it works today -- and the user's 2026-09-06 decision was
  that owner-only is the RULE, recording what already happens. Whether
  Settings and the Store should refuse like Credentials, warn, or carry
  on is a design question with a user in it.

  Cheap when taken: the check is one fstat on the descriptor mkstemp
  returned, and credentials.py already has the shape to copy.
  Decided by the user (2026-09-07): Settings and the Store carry on and
  warn once. Refusing would stop him saving his own writing on a memory
  stick, which is worse than the exposure; Credentials still refuses,
  because it holds a secret and his words are not one.
  Contract settled 2026-09-07 in BOTH documents: PRESS-0005 INV-11 and
  PRESS-0001 INV-8, each gated to the spec cap. The gate settled two
  things the decision did not: the predicate is `granted & 0o077`, not
  the skip guard's exact `0600`; and the Windows suppression keys on
  `os.name`, because the grant is identical there and INV-7 forbids
  looking anywhere else. Code next.
  Resolved (2026-09-07) in both modules. PRESS-0005 INV-11 and PRESS-0001
  INV-8: the granted mode is read off the descriptor as Credentials reads
  it, and where any group or other bit is set the write completes and
  says so.

  Two things the decision did not settle and the work did. The predicate
  is `granted & 0o077`, not the skip guard's exact `0600` — they differ on
  `0700`, and a `0644` fixture cannot tell them apart, which a mutation
  probe proved by surviving. And Windows is suppressed through an
  `_is_windows()` helper reading `sys.platform` at call time: `os.name` is
  unpatchable in a test because `pathlib` branches on it. Eight mutations
  killed across the two modules.
  **Layman:** On a memory stick or a shared drive the app cannot make its files private, and only the part holding your password notices.
  Kind: investigate.
  Source: review-contract 2026-09-06 PRESS-0001 loop 1, orchestrator 4b sweep.

- ✅ [PRESS-0100] **Credentials hardened one half of a leak and left the other, and its version check is looser than the file format it shares.**
  Three code defects found by PRESS-0058's gate. All are in
  credentials.py and its tests; the contract for each now says what the
  code should do, so this is the code catching up.

  1. THE LEAK'S OTHER HALF. PRESS-0051 fixed write()'s keyring failure to
  name the exception type and drop the cause, and left _read_keyring
  raising `f"...could not be read: {exc}"` with `from exc`. INV-6 says no
  exception this module raises contains a secret value, absolutely. A
  backend that quotes what it failed to read breaches it there, and the
  chained cause puts it in a formatted traceback and in the rolling log
  PRESS-0011 files. Found by two lanes.

  2. THE VERSION CHECK IS LAX. settings.py refuses a version that is not
  the integer this build writes -- `type(version) is not int or ...`.
  credentials.py uses `!=` on both its read and write paths, so `true` and
  `1.0` are accepted, because both equal 1 in Python. Two acceptance sets
  for one on-disk shape that an installation carries forward.

  3. THE TESTS GUARD ON THE PLATFORM, NOT THE CAPABILITY. INV-5, INV-6,
  INV-8, INV-10 and INV-11 all write through the file store, and
  test_credentials.py patches the platform check alone. write() correctly
  refuses any mount that does not enforce POSIX modes, so the suite goes
  RED against a correct implementation run from a memory stick or a
  mounted share. tests/_mode_support.py is the probe, and test_settings.py
  and test_store.py already import it.

  Each needs its test: a read failure from a store whose message carries
  the sentinel, a version of `true` refused on both paths, and the
  capability skip on the five clauses.
  Resolved (2026-09-06). All four items fixed and tested, each seen
  failing or probed first.

  1. The read path names the exception type and drops the cause, as the
  write path already did. 2. Both version checks are type-strict, so
  `true` and `1.0` are no longer accepted as version 1. 3. Six test
  clauses needing a successful file write take the capability probe rather
  than the platform patch -- proven by forcing the probe to report a
  permissive mount, where exactly those six skip. 4. INV-7's fixture makes
  its first member answer a truthy non-string, so the clause now kills a
  walk taking the chain's first non-None answer; that mutant passed
  before.

  Filed by a documentation gate and fixed as its own item, so the record
  shows where they came from.
  **Layman:** A failure while reading the publishing key could copy the store's own words into a message, and those words can contain the key.
  Kind: security.
  Source: review-contract 2026-09-06 PRESS-0058 gate loop 1.

- ✅ [PRESS-0101] **The Insights cache keeps one report per time span, so offering a second span stops disabling the quota guard.**
  The code side of PRESS-0019 §4.2, which is now specified and gated.
  PRESS-0063 wrote the contract and explicitly was not a code fix; this is.

  WHAT CHANGES. The cache file holds a `windows` object keyed by the day
  count rather than one report, so storing one span's reply leaves the
  others in place (INV-17). CACHE_VERSION goes to 2; a file of another
  version already reads as absent, so nothing migrates (INV-18) and the
  constant's value is the whole of that half.

  WHY IT IS NOT LATENT FOREVER. `_cached` refuses any span but the stored
  one and `_store` overwrites, so with two spans offered every click
  alternates and refetches. Google meters per property per hour, which is
  the only reason the cache exists. PRESS-0020 is what makes it real.

  TESTS. INV-17's is to be seen failing first, against the shipped
  single-slot cache. INV-18's is NOT: its behaviour already ships, so it
  passes on the run that introduces it, and demanding a red run there
  would mean building something broken to produce one. The spec says so.

  CARRIED FROM THE GATE, and needing a decision rather than code: §4.2
  requires the dashboard to offer a fixed and small set of spans, because
  the file grows one entry per distinct span asked for and nothing here
  can bound it. PRESS-0020's bullet names no span at all. And
  docs/design.md § State says the last reply is kept, singular -- true
  today, false once this ships, so that document needs widening with its
  own gate.
  Resolved (2026-09-07). The cache file holds a `windows` object keyed by
  the day count; CACHE_VERSION is 2. `_windows()` is the one place a file
  is read, so a foreign version is refused before any field is read and
  `_store` merges into what is already there rather than replacing it.

  INV-17's test was seen failing first against the shipped single-slot
  cache, on the eviction assertion itself. INV-18's passed on the run
  that introduced it, as PRESS-0019 § 7 says it must. Three mutations
  probed, one per route the two invariants' own *Breaks when* clauses
  name, plus INV-10's, and all three were killed. 197 pass with the
  archive key; ./scripts/local-ci.sh green.

  CARRIED ON, not done here: PRESS-0102 files the docs/design.md § State
  widening, which needs its own gate. PRESS-0020 must still name the
  fixed set of spans it offers -- nothing in this module can bound the
  file's growth (§ 4.2, § 10's "nothing checks this" row).
  **Layman:** Today the dashboard's cache holds one answer; offer a second time span and every click asks Google again.
  Kind: fix.
  Source: PRESS-0063 / PRESS-0056 item 4, user decision 2026-09-06.

- ✅ [PRESS-0102] **design.md § State says the last Insights reply is kept, singular, and the cache now keeps one per time span.**
  Carried out of PRESS-0019's gate and out of PRESS-0101's body, which
  is where it would otherwise have been lost once that item closed.

  PRESS-0019 § 11 names it: § State is written in the singular, which was
  true while the cache held one report. PRESS-0101 shipped the
  windows-keyed cache on 2026-09-07, so it is false now.

  design.md is a contract document and this changes direction for a
  reader, so the widening runs review-contract --genre adr rather than
  landing as a plain edit.
  Resolved (2026-09-07). `design.md` § State now reads "the last reply
  for each time span asked for", matching the windows-keyed cache
  PRESS-0101 shipped. The "nothing else in Pressless may keep one" rule
  is untouched, and rule 8 already said "one cache file", which is still
  true -- one file, one entry per span.

  No rule 14 gate. This bullet said the widening would run
  review-contract --genre adr; that was written before the test was
  applied, and it is wrong. Rule 14's instance governs: this records
  what was built rather than directing a build, so a cold read before
  implementation has nothing left to protect. The build was the review.
  **Layman:** A design document still describes the old one-answer cache; it needs widening to match what now ships.
  Kind: doc-fix.
  Source: PRESS-0101 / PRESS-0019 § 11, in-session 2026-09-07.

- ✅ [PRESS-0103] **PRESS-0006's listings defer to list_slugs, whose contract just changed under them.**
  PRESS-0005 INV-12 (new, 2026-09-07) has `list_slugs`, `list_html` and
  `list_templates` return only names their own `path_for` accepts, and
  emit a `StoreNotice` per file passed over.

  `list_html` and `list_templates` are PRESS-0006's surface. That
  document says only "`list_html` and `list_templates` read file names
  and open nothing, as `list_slugs` does" -- a deferral about OPENING,
  not about filtering. So its implementer builds them unfiltered and
  silent, and INV-12's test fails on two of its three folders.

  PRESS-0005 section 11 now routes the rule and says neither document may
  state it alone. This is the other half.

  Two things the amendment must settle, both measured 2026-09-07:

  - `html_path_for` refuses a legal slug outside `FURNITURE_NAMES` for
    the furniture folder, and accepts the same name for pages. So the
    filter is what THAT listing's `path_for` accepts, not the shared slug
    rule alone.
  - Each listing sees only its own suffix, so the test fixture must be
    `My_Entry.html` for pages and `My_Entry.txt` for templates. A file
    whose suffix does not match was never a candidate and is passed over
    in silence.

  Not fixed inside the gate that found it: PRESS-0006 is accepted and has
  its own rule 14 gate ahead of it.
  Correction (2026-09-08). This bullet says an implementer "builds them
  unfiltered and silent", present tense, and that INV-12's test "fails
  on two of its three folders". Both are wrong about today's code, and I
  repeated the first in the packet for this item's own gate, where two
  lanes disputed it. Measured: `_only_usable` ships, and `list_slugs`,
  `list_html` and `list_templates` all route through it, calling each
  listing's own `path_for` and warning `StoreNotice` per file passed
  over. So the filter and the notice are IMPLEMENTED for all three
  listings, and PRESS-0006's amendment describes shipped behaviour
  rather than future work. The count was wrong in both directions too:
  an unfiltered implementation fails ALL THREE of the folders those two
  listings read, not two -- `html_path_for` refuses `My_Entry` under
  `pages` and `banner` under `furniture`, and `template_path_for`
  refuses `My_Entry`, all executed. What this bullet got RIGHT is the
  part that mattered: PRESS-0006 stated only the opening half of the
  deferral, so its document did not say what its code does, and a reader
  of that spec alone would have built the listings silent.
  Resolved (2026-09-08). PRESS-0006 4.4 now states its half of
  PRESS-0005 INV-12 -- the filter is each folder's own path_for, not the
  shared slug rule, executed both ways -- and defers the rule itself. 10
  names the test and which fixtures are this document's; 11 records the
  routing. Gated: two loops, eight verified, eight fixed, cap reached,
  tail empty. The gate found more than the amendment: PRESS-0005 11
  routes TWO rules here and only the listing one had been recorded, so 6
  gains the wider-grant row and 11 the bullet; INV-6 promised every
  field unchanged where a date's fraction is dropped, measured; INV-10's
  Breaks when named a breach that cannot happen, since on write "" and
  "\n" are byte-identical; and 7's comment-level population was
  undefined, which any per-comment filter turns into a refused archive.
  PRESS-0115 is filed for the falsifier the wider-grant rule still
  lacks. Two defects in my own packet, all three lanes catching both: a
  false verified-fact about the filter having no code, and a window
  running into PRESS-0005's loop log. Both recorded in the loop-5 row;
  the premise correction is the note above.
  **Layman:** The page and template listings promise to behave like the entry listing, which now skips and reports unusable files — but their own document was never told.
  Kind: doc-fix.
  Source: review-contract 2026-09-07 PRESS-0005 loop 10, all three lanes; filed as the neighbouring document's half.

- ✅ [PRESS-0104] **requires-python claims 3.10 and CI runs only 3.13, and 3.10 goes end-of-life next month.**
  `pyproject.toml` sets `requires-python = ">=3.10"`. `ci.yml` runs one
  job at `python-version: '3.13'`, so no version below that has ever been
  exercised -- the floor is a claim with nothing behind it.

  Measured 2026-09-07 against endoflife.date: 3.10 ends 2026-10-31, 3.13
  runs to 2029-10-31, 3.14 to 2030-10-31.

  Two decisions, and they are separate. WHAT the floor should be -- 3.10
  is about to stop getting security fixes, so keeping it means shipping
  on an unsupported runtime. And WHETHER CI proves it: a matrix over the
  floor and the newest is the usual answer, and it multiplies the minutes
  this project spends per push.

  Not decided here. `check-dependencies` reports the delta and does not
  judge whether a gap is safe to cross.
  Decided (2026-09-08, user): raise the floor to what CI actually
  exercises. `requires-python` becomes ">=3.13" and the single 3.13 job
  stands.

  The matrix was rejected on its own terms rather than on cost alone: it
  would spend per-push minutes proving support for a runtime that stops
  receiving security fixes on 2026-10-31, so the thing it buys expires
  before the work lands. Keeping 3.10 unexercised was rejected because
  an untested floor is a claim with nothing behind it, which is what
  filed this item.

  S4 packages an interpreter with the app, so the floor binds
  contributors and the gate, never the writer.
  Resolved 2026-09-08. requires-python is ">=3.13" and the single 3.13
  job stands.

  Verified rather than assumed: python3 --version is 3.13.14 here and the
  gate passes under the new floor. Blast radius was two lines and both
  were checked -- ci.yml already pins 3.13, and no document in the tree
  states a Python version at all, so nothing was made false.

  Noticed while in the file and NOT fixed, because it is not this item:
  pyproject.toml's [tool.pytest.ini_options] sets minversion = "7.0"
  while the dev floor is pytest>=9. Harmless today, since 9 clears 7, but
  the two disagree about the same thing.
  **Layman:** We promise the app runs on older Pythons than we have ever tested it on, and the oldest one stops getting security fixes in October.
  Kind: chore.
  Source: check-dependencies 2026-09-07, PRESS-0076.

- ✅ [PRESS-0105] **The dev floors let CI and the maintainer's machine install different versions.**
  Measured 2026-09-07: `pytest-randomly` is floored `>=4`, this machine
  holds 4.1.0, and a fresh `pip install -e '.[dev]'` takes 5.0.0 -- a
  major apart. `ruff` is floored `>=0.16` with 0.16.4 here and 0.16.6
  current.

  The floors are deliberate and `pyproject.toml` says why: a release that
  breaks the project should surface on the next CI run rather than months
  later. That reasoning holds. What it does not cover is the two
  ENVIRONMENTS drifting apart, which is PRESS-0027's shape returning --
  that item was filed because pytest-randomly was auto-loading here and
  absent in CI, so the two ran the suite differently.

  `scripts/local-ci.sh` being shared stops the two running different
  CHECKS. It does nothing about them running different VERSIONS.

  What this needs is a decision rather than a bump: whether the gate
  should report the versions it ran with, whether the dev floors should
  become ranges, or whether the drift is acceptable because a break shows
  up in CI by design.
  Decided (2026-09-08, user): keep the floors open and make the gate
  report what it resolved.

  `scripts/local-ci.sh` prints the versions of pytest, pytest-randomly
  and ruff it is about to run, so the same line appears in a local run
  and in the CI log and a mismatch is readable from either.

  Pinning both sides was rejected: it removes the early warning the
  floors exist for, which `pyproject.toml`'s own comment states. Silent
  acceptance was rejected because PRESS-0027 is what that looks like the
  second time -- there the two environments ran the suite differently and
  nothing said so.
  Resolved 2026-09-08. The gate prints ruff, pytest and pytest-randomly
  before running them, so the same line lands in a local run and in the
  CI log.

  Both branches were executed rather than only the happy one: an absent
  pytest-randomly prints a sentence saying the suite is running in file
  order, which is PRESS-0027's failure named in words instead of left as
  a missing line. The --docs path still exits before the step, since a
  documentation push runs none of these tools.

  The drift it reports is real today, measured on the first run: this
  machine holds pytest-randomly 4.1.0 and a fresh install takes 5.

  shellcheck clean, bash -n clean, gate green.
  **Layman:** The robot that checks our work and the laptop we work on can end up running different versions of the same tools.
  Kind: chore.
  Source: check-dependencies 2026-09-07, PRESS-0076.

- ✅ [PRESS-0106] **INV-4 names five characters to escape and two of them have no falsifier.**
  MEASURED 2026-09-07, with a control so the probe itself is trusted:

    remove .replace("&", "&amp;")  from _escape_attr -> suite GREEN
    remove .replace("'", "&#39;") from _escape_attr -> suite GREEN
    remove .replace('"', "&quot;") from _escape_attr -> 2 tests FAIL

  INV-4's only named test uses the fixture at tests/test_marks.py:241,
  which carries `"`, `<` and `>` and neither `&` nor `'`.

  The other candidate observer cannot see them either. It compares the
  attribute AFTER an HTMLParser round trip, and a bare `&` followed by a
  space is not a character reference -- so correct output and mutant
  output decode identically. The `'` half is unfalsifiable by that method
  for good: `_figure` and `_named_colour` emit only double-quoted
  attributes.

  Live harm: a photo name or caption carrying `&copy;` or `&amp;` renders
  the decoded character in `src`/`alt`, so the link breaks. PRESS-0004
  section 5's trust-boundary note says there is no sanitiser downstream.

  Fix shape: a caption fixture whose round trip separates them
  (`a&copy;b` decodes to `a©b` under the mutant), and assert the `'`
  clause on the BYTES rather than through the parser.
  Resolved (2026-09-07): test_escaping_text_and_attributes now carries an
  observer for each. The '&' clause uses a caption whose round trip
  separates correct output from mutant output; the apostrophe clause is
  asserted on the bytes, since both attribute writers emit double quotes
  and no parser can see it. mutation_probe against the shipped module,
  green baseline: both mutants killed, and the '"' control still dies.
  **Layman:** The rule that stops a photo caption breaking out of the page checks five characters; our tests only ever try three.
  Kind: test.
  Source: review-tests 2026-09-07 lane 4, confirmed by mutation probe with a control.

- ✅ [PRESS-0107] **Five invariant clauses have a named test that cannot observe them.**
  One shape, found independently by four of the five lanes: an invariant
  whose section 5 text has two or three clauses, mapped in section 10 to a
  test that observes only some of them.

  CONFIRMED BY PROBE (mutation survived, suite green):
  - PRESS-0019 INV-6's tie-break on country code. No fixture in
    test_insights.py ever presents a tie, so `sorted` can lose its
    secondary key -- and cached and fresh orderings then disagree, which
    is the breach INV-6's own Breaks-when names.
  - PRESS-0019 INV-24's "no temporary left behind". Observed only after a
    SUCCESSFUL read; both `_discard` calls can be deleted. The credentials
    side has this assertion and insights has no twin.
  - PRESS-0019 INV-25's length cap on Google's words. `text[:DETAIL_LIMIT]`
    can become `text` with nothing failing.

  NOT PROBED, read-verified:
  - PRESS-0019 INV-7 is stated absolutely and its test watches `str()` and
    `repr()` only. credentials.py raises `from None` and asserts on
    `traceback.format_exception`; insights.py:328 raises `from exc`.
  - PRESS-0002 INV-10's Test line requires asserting `write()` refuses the
    patched owner; only `read()` is exercised against it.

  Fix shape is per clause: give each unobserved half a case that separates
  the two candidate implementations.
  Fix shape, worked out 2026-09-07 and decided 2026-09-08. One
  falsifier per clause, then mutation_probe against the shipped module
  rather than a stand-in.

  INV-6 tie-break -- two countries with equal readers, handed in reverse
  code order, in a fresh folder because read() caches. Test only.

  INV-24 no-temporary -- force both arms of _store: patch os.replace to
  raise OSError for the first _discard, and json.dump to raise
  KeyboardInterrupt for the BaseException arm. Assert no temporary
  remains. Test only.

  INV-25 length cap -- send a body far longer than any plausible cap and
  assert the detail is shorter than the body. Do not import the constant:
  sharing the literal compares the module against itself, the trap
  CLAUDE.md records for test_settings.py. Test only.

  INV-7 chain -- CODE FIX, and it closes a real leak. insights.py::_fetch
  raises from the transport's exception. The transport is handed the
  publishing key in an Authorization header and nothing constrains what
  its OSError says, so the cause carries the key into any formatted
  traceback and into PRESS-0011's rolling log. Raise from None instead,
  and put the exception's type name in the existing detail field so
  diagnosability survives without touching the writer-facing sentence.
  Falsifier: a transport whose OSError quotes the key, asserting on
  traceback.format_exception. Precedent to copy verbatim --
  tests/test_credentials.py, the PRESS-0051 test that a backend quoting
  the secret does not leak it.

  PRESS-0002 INV-10 write half -- the symlink half is already covered.
  The gap is the patched owner: fstat is patched, read() is exercised,
  then reverted, and write() never is. Extend the existing fallback-read
  test so the fake stat carries an st_mode of 0o100600 alongside st_uid,
  then assert write() raises and the file still holds the original
  secret. Without st_mode a mutant dies on AttributeError in the
  capability check rather than on the assertion, which proves nothing.
  Test only.

  User decided (2026-09-08) the INV-7 code fix lands inside this item
  rather than as a separate security item -- the falsifier that proves it
  is one of the five already in scope. File the new tests under a
  PRESS-0107 heading, as PRESS-0051 did, so PRESS-0019 section 5 needs no
  amendment and the contract gate is not re-armed.
  User decided 2026-09-08, four answers, all as recommended.

  INV-7 is SEAM-HARDENING and not a live leak; the body above overstates
  it. Read against the shipped code: _Urllib.request writes its own
  message ("no answer from <netloc>") for the HTTPException and ValueError
  arms, and an HTTPError is RETURNED as a status rather than raised -- so
  no shipped path puts the key in __cause__. Transport is a published
  Protocol, so a substituted transport is the route, which is the same
  reasoning credentials.py already applies at its own backend seam
  (PRESS-0051, PRESS-0100). Do the fix: one line, and the inconsistency
  between the two modules is what made this hard to see.

  INV-25 pins the CAP rather than asserting the detail merely got
  shorter. The literal is written into the test by hand -- a loosened cap
  passes a shorter-than-the-body assertion, and importing DETAIL_LIMIT
  compares the module against itself.

  INV-24 interrupts the write with a private BaseException subclass, not
  KeyboardInterrupt. Same arm of _store, but pytest aborts the whole run
  on a real KeyboardInterrupt that escapes, so a later edit fails loudly
  instead of red.

  Two commits: the four test-only falsifiers, then the INV-7 falsifier
  paired with its code fix, per testing.md 1 step 6.
  Resolved 2026-09-08. Five falsifiers, one code fix, two commits.

  Eleven mutations run against the shipped modules, all killed. The four
  test-only clauses: the tie-break dropped from the sort key; _discard
  dropped from each of _store's two arms; the BaseException arm dropped
  entirely; the length cap dropped; the cap LOOSENED rather than dropped;
  write()'s pre-read bypassed; the ownership check removed from
  _read_ours. INV-7: the chain reverted to `from exc`; the raw message
  folded into detail; detail dropped.

  Two of those eleven exist because of decisions taken today. Loosening
  the cap passes a shorter-than-the-body assertion, which is what the
  plan called for. And folding the raw message into detail passes every
  assertion the INV-7 falsifier was authored with -- format_exception
  prints the exception's str(), never detail, so the chain assertion
  cannot see that field. The test gained an assertion before the fix
  landed and the red run was taken again against it.

  INV-7 was Route 1 and was proven red first, failing on the chain
  assertion with the key visible in the traceback. The other four were
  Route 4: the source was already correct, so there was no broken state
  to reach and the probe is the only evidence. Said plainly rather than
  called regression-locked.

  Gate green at 214 including the archive-gated tests.
  **Layman:** Several rules are only half-checked: the test named against each one watches part of what the rule promises.
  Kind: test.
  Source: review-tests 2026-09-07 lanes 1-5; three confirmed by mutation probe.

- ✅ [PRESS-0108] **The archive tests' oracle is unpinned, and their skip reports one cause of three.**
  Two defects in the same three files, which this project's CLAUDE.md
  calls the most important tests it has.

  THE SKIP REPORTS ONE CAUSE OF THREE. `_exec_module` swallows every
  `Exception`, so a SyntaxError in the sibling generator, a missing import,
  a failure in its module-level code, or a renamed export all land in a
  skip whose message asserts the file is simply absent. A rename silently
  stops all three tests in test_store_archive.py including the S2 round
  trip, and CI already skips them so nothing else notices. Asymmetry worth
  keeping: SystemExit is not an Exception, so a module-level exit ERRORS
  the run instead -- the two cannot-load cases behave oppositely.

  THE ORACLE IS WHATEVER SORTS FIRST. The generator is found by globbing
  the repository's grandparent directory and taking the first candidate
  that exports the three names. A stale checkout or a backup wins by sort
  order, and nothing in the output names which file was used. Each
  candidate is executed, up to four times per suite run.

  Fix shape: skip only on "no candidate found", and fail with the real
  reason where one exists but will not load; pin the oracle with an
  environment variable as PRESSLESS_ARCHIVE already does, and print the
  resolved path.
  Resolved (2026-09-08): tests/_archive_oracle.py is now the one loader
  for both archive suites. Absence is the only skip; a generator that is
  present and will not load, or has been renamed, is a failure carrying
  the real reason. Pinned with PRESSLESS_GENERATOR rather than taken by
  sort order, more than one unpinned candidate is a failure, and the
  resolved path is printed. All four branches verified by execution -- a
  pin naming no file, an unloadable generator, a renamed export, and the
  no-archive skip. The first three were silent skips before.
  **Layman:** The tests that prove twelve years of writing survive can quietly stop running, and say the wrong reason when they do.
  Kind: test.
  Source: review-tests 2026-09-07 lane 5.

- ✅ [PRESS-0109] **Three tests go vacuous or fail for the environment on a platform this project must ship to.**
  The suite treats mount capability as first-class in two places
  (`_mode_support` probes the mount rather than the platform; INV-13's
  test probes case-folding) and assumes it in three others.

  - tests/test_store.py:1027 -- on a case-folding filesystem the fixture
    cannot exist, so `again.count("ordinary") == 1` holds whatever the
    code does and the returns-once rule is verified nowhere. Green, no
    skip. MEASURED: the probe removing the de-duplication is KILLED on
    Linux, so the assertion is live here and vacuous on Windows and macOS.
    The identical condition IS guarded eleven lines later.
  - tests/test_store.py:486 and three more move tests assume the tmp_path
    mount supports hard links. Without them `os.link` raises EPERM and
    they fail indistinguishably from a real regression.
  - tests/test_publisher.py:1218 -- `Path.symlink_to` raises at SETUP
    where symlinks are unprivileged-forbidden, so the test errors rather
    than skipping. Its neighbour at :1271 is guarded.

  Fix shape: a capability probe beside `_require_posix_modes` for each,
  with a reason naming what the mount would not do.
  Resolved 2026-09-08. Three probes beside _require_posix_modes, applied
  at four sites.

  Two corrections to this item, both measured rather than read. It said
  ":486 and three more move tests" -- it is THREE, confirmed by making
  os.link raise and reading which tests broke with the archive suite
  running. And the two-files-one-slug phase was split into its own
  guarded test rather than skipped inside the one it lived in: skipping
  mid-test would have taken the two case-insensitive-suffix assertions
  down with it, on exactly the platform whose editors rename a file to
  .TXT.

  Evidence. With hard links and symlinks removed for one run, HEAD gives
  4 failed and this tree gives 4 skipped, each naming what the mount
  would not do. Each probe's SKIP branch was executed against a simulated
  absence, not only its pass branch -- this machine cannot offer a
  folding or link-less mount without root. The split test is live here:
  removing list_slugs' de-duplication kills it.

  Two probe results that were wrong before they were right, recorded
  because either would have read as evidence. Turning the set
  comprehension into a list left the closing brace, so pytest exited 4 on
  a syntax error and the probe reported "killed" -- a kill for the wrong
  reason. And the de-duplication list_slugs actually uses is in
  _only_usable, not _slugs_in; the latter feeds a membership test only,
  so set-versus-list there is semantically inert and its survival is not
  a coverage gap.

  Surfaced, not fixed: test_a_stranded_file_is_reported still carries a
  hand-rolled case-folding check rather than the shared probe, which is
  the two-copies-of-a-probe shape _mode_support.py itself warns against.

  Gate green at 215.
  **Layman:** Some tests quietly stop checking anything, or fail for the wrong reason, depending on the machine they run on.
  Kind: test.
  Source: review-tests 2026-09-07 lanes 1 and 2.

- ✅ [PRESS-0110] **Four purity and watch tests match a shape rather than the rule they name.**
  - tests/test_marks.py:324 -- INV-7's forbidden-import list is a
    seven-name DENYLIST. `http`, `ssl`, `ftplib`, `smtplib`, `httpx`,
    `xmlrpc`, `webbrowser`, `shutil`, `tempfile`, `glob` and `zipfile` all
    pass it. Sharpest as a contrast: test_settings.py:82 bans nine of
    those outright, so `import http.client` FAILS in the module allowed
    `os` and PASSES in the module INV-7 exists to keep off the network.
    An allowlist is the fix, and INV-7's own enumeration moves with it.
  - tests/test_marks.py:365 -- the `open` walk matches a bare `ast.Name`
    only, so `builtins.open(...)` and `__import__("pathlib")` pass.
  - tests/test_network_timeouts.py:63 -- `assert found` fires only at ZERO
    matches, so losing one of the two opener sites goes green while the
    file's headline claim becomes false. :54 uses `glob` rather than
    `rglob`, so a module in a subpackage is never walked at all.
  - tests/_durability_watch.py:69 -- each `os.replace` is paired with the
    last preceding `mkstemp` BY POSITION, and `watched_mkstemp` discards
    the path so the correct pairing cannot be made. A writer opening two
    temporaries before renaming either passes with one synced, which is
    PRESS-0039's exact failure. Shared by four writers' tests.

  Also recorded here because it is cheap and unrelated to any of the
  above: tests/_mode_support.py calls `tempfile.mkstemp`, which
  `_durability_watch` patches. If the probe runs after the watch is
  installed in one test, its throwaway becomes `opened[-1]` for the next
  `os.replace` and the assertion fails on correct code.
  Resolved (2026-09-08). All four items fixed and each proved by
  mutation probe rather than by reading. INV-7 is an allowlist, and the
  call walk matches open/__import__/import_module by any spelling,
  eval/exec/compile by bare name (re.compile is an attribute), and
  forbids naming builtins at all -- five mutations killed, and all four
  I could replay PASSED the pre-fix test. The open walk's builtins.open
  and __import__ holes are closed with it. test_network_timeouts now
  derives its rule from the source: every module importing network
  machinery owes a matched call, so renaming self._opener fails where it
  used to go green; glob became rglob. The durability watch pairs each
  rename with its own temporary BY PATH, which was PRESS-0039's failure
  living inside the test written to catch it, and that fix also removes
  the _mode_support probe collision recorded in this item --
  tests/test_durability_watch.py now locks the watch itself, four
  mutations killed, one of which (the synced-while-empty clause) was
  found by probing the fix. INV-7's enumeration moved with it, so the
  spec was gated: review-contract on PRESS-0004, two loops, nine
  verified and nine fixed, cap reached with an empty tail. Two of those
  nine were in the gated span; the rest was audit yield. Collateral
  corrected in the project CLAUDE.md and in PRESS-0005's
  What-checks-this row, both carrying a stale skip claim from
  PRESS-0108.
  **Layman:** A few tests check for one spelling of a problem, so the same problem written another way goes unnoticed.
  Kind: test.
  Source: review-tests 2026-09-07 lanes 2, 4 and 5.

- ✅ [PRESS-0111] **Re-section the roadmap into version blocks, which the format standard has required since 2026-09-06.**
  roadmap-format.md 3.2 made release blocks the default at every version.
  This project still carries the superseded single-block shape, one
  section holding every item.

  DONE: nine version sections plus a Backlog created with
  op:"create_section". They are empty; every item still sits in the
  original block.

  PENDING, and it needs the user to run it: the store has no op that
  moves an item between sections, so the move is direct SQL. The plan
  was verified read-only against the live store -- every item maps to
  exactly one destination and the totals add back to the full set.

    sqlite3 ~/.local/share/ants-terminal/roadmap.sqlite \
      ".read /mnt/Games/Scripts/Linux/Pressless_Backups/resection.sql"

  One transaction; nothing changes if any part fails. Then op:"render",
  confirm the item count is unchanged and no text moved, and commit.

  Backups, both integrity-checked, in
  /mnt/Games/Scripts/Linux/Pressless_Backups/ -- kept off the system
  drive at the user's instruction, and outside the public repository
  -- roadmap.sqlite.bak (before any change) and
  roadmap.sqlite.sections.bak (after the sections were created, the
  restore point for the SQL). Restore with
  sqlite3 <live> ".restore '<backup>'".

  Do NOT use roadmap_migrate to do this. Measured 2026-09-07: re-reading
  ROADMAP.md strips the trailing full stop from every plain-English
  summary line. Filed as Ants MCP feedback, with the missing move op.

  Not every item gets a version. PRESS-0086 decided an item earns one
  only when a sign of success fails while it is open, so the Backlog
  holding most of them is that decision rather than an oversight.
  Resolved 2026-09-08. The user ran the SQL; the store moved all 112 items
  into their version sections in one transaction, and the render followed.

  Verified after the fact rather than assumed: 112 items rendered against
  112 elements in the store, no id lost, exactly the two filed today
  gained, every pre-existing headline byte-identical, all 112 Layman lines
  still ending in a full stop, and nothing left pointing at the deleted
  P01 section.

  That last check is why this went through SQL rather than
  roadmap_migrate: migrate strips the trailing full stop from every Layman
  line, measured 2026-09-07.

  Deliberately lost, and recorded because a render discards silently
  otherwise: P01's own section intro, describing the phase-block structure
  this replaces. It restated roadmap-format.md 3.5 and workflow.md 5 and
  named a shape the roadmap no longer has.

  The backups stay at /mnt/Games/Scripts/Linux/Pressless_Backups/ until
  the new layout has been read once in anger.

  Ants MCP feedback stands: no roadmap verb moves an item between
  sections, which is what forced the direct write, and the direct write is
  refused from a Claude Code session.
  Moved (2026-10-15): the backups and resection.sql are now in the
  repository's local-archive/roadmap-store-backups-2026-09-08/, which
  git ignores, so they are still never published.
  **Layman:** The roadmap is one long list; the current house style wants it grouped by which version each thing lands in.
  Kind: chore.
  Source: roadmap-format.md 3.2, changed 2026-09-06; in-session 2026-09-07.

- ✅ [PRESS-0112] **design.md states the untouchable match's tolerance exhaustively, and PRESS-0009 now needs a second one.**
  design.md's untouchable paragraph reads "matched with any trailing
  slash on the entry ignored", which was an exhaustive statement of the
  tolerance when it was written.

  PRESS-0078 added a second tolerance on 2026-09-08: PRESS-0009 4.4 now
  folds case as well. PRESS-0009 4.4 names design.md as the rule's owner,
  so a maintainer conforming the code to that paragraph writes the exact
  comparison INV-2 now calls a breach.

  Filed rather than fixed inside the PRESS-0009 gate: design.md is a
  separate document with its own contract gate, and carrying the
  correction into the spec would have left the owner wrong.

  PRESS-0009 11 records the debt from its side.

  Second half, from the same loop: 4.4's closure protects BOTH directions,
  so the derivation that Setup and the Face perform must fold case the
  same way. An exact-cased filter against a case-folding Publisher leaves
  a stale entry such as Index.html on the list, after which index.html is
  never uploaded and never removed and the home page silently stops
  updating. That derivation is out of PRESS-0009's scope, so whichever
  document ends up owning Setup carries it.
  Resolved (2026-09-11). design.md's untouchable match ignores case and
  the trailing slash, and Setup's derivation compares names the same way;
  gated, loop 13. PRESS-0021 builds the derivation.
  **Layman:** The design document and the publisher's contract now disagree about how a protected filename is compared.
  Kind: doc-fix.
  Source: review-contract 2026-09-08 loop 1 lane 3, on the PRESS-0078 amendment.

- ✅ [PRESS-0113] **The retry waits the same interval every time, where GitHub prescribes an exponentially increasing one.**
  The session in publisher.py honours GitHub's retry hint and then waits
  that same interval again on every following attempt, bounded by the
  retry count. GitHub's rate-limit documentation asks for "an
  exponentially increasing wait" between retries, and warns that
  "continuing to make requests while you are rate limited may result in
  the banning of your integration".

  Not a correctness defect and not urgent: the wait IS honoured, a hint
  too long to honour raises rather than sleeping, and the bound raises
  rather than looping. PRESS-0046 fixed the interval a hintless breach
  waits. What is missing is only the growth between successive attempts.

  Split out of PRESS-0092, which flagged it as separate and has since
  been closed as void.
  Resolved (2026-09-08): the first retry waits exactly what GitHub
  asked; each after it waits twice the one before, clamped at
  MAX_WAIT_SECONDS rather than raising -- the existing refusal is for an
  interval GitHub itself named too long, and the growth is ours. Three
  mutations killed: the factor back to 1.0, the clamp removed, and
  growth starting on the first retry. PRESS-0009 4.3 gains the rule in
  the same commit as the code.
  **Layman:** If GitHub asks the app to wait and then asks again, the app waits the same amount each time instead of waiting longer, which is not what GitHub asks for.
  Kind: fix.
  Source: PRESS-0092 investigation 2026-09-08.

- ✅ [PRESS-0114] **Whether to keep pacing blob uploads a second apart, now that GitHub is measured not to require it.**
  A decision nobody has made, filed so it is not lost inside a closed
  item.

  The session waits PACE_SECONDS before every write after the first. On
  the first publish that is one second per changed file, so most of the
  run's wall clock is deliberate waiting rather than transfer.

  PRESS-0092 measured 550 blob POSTs accepted at a sustained 136 a
  minute with no secondary limit, so the pace is not what GitHub
  requires of blob creation. But GitHub's own documentation still gives
  "wait at least one second between each request" as general advice for
  writes, so the current behaviour is conservative rather than wrong.

  Not filed as a defect and not scheduled. The trade is a much faster
  first publish against departing from documented advice on the one run
  that matters most, and it is the user's call.

  Note the blast radius if it changes: the pace also spaces the tree,
  commit and reference writes, and those three ARE plausibly
  content-generating. Any relaxation should be scoped to blobs rather
  than applied to every write.
  Resolved (2026-09-08). Decided by the user: relax for blob uploads
  only. BLOB_PACE_SECONDS is 0.5 (120 a minute, under the 136 PRESS-0092
  measured accepted); the tree, commit and reference update keep
  PACE_SECONDS. _Session.write takes the pace its own request requires,
  so the wait is taken before a write and keyed on the write that
  follows -- applied after each write the tree would inherit the blob's
  half second. A first publish goes from about 14 minutes of waiting to
  about 7. Four mutations killed: one flat pace, the blob call not
  asking for the blob pace, the two values inverted, and the pace
  applied after the write. Correction worth recording: the option put to
  the user said 0.4s stays under 136 a minute, and 0.4s is 150 a minute;
  0.5s was used and the arithmetic checked before writing. Gated first,
  two loops, seven verified and seven fixed, and the second loop was a
  VIOLENT cap -- every finding landed on text this run or PRESS-0113
  wrote. The gate earned itself: all three lanes of loop 1 found that
  INV-9 knew one pace where 4.3 defines two, with no section 10 row, so
  a flat second would have passed every named test and the change would
  not have been built at all. Loop 2 found a hole in PRESS-0089's own
  work: INV-10 said "neither an ordinary file nor a directory" and a
  symlink to a directory answers is_dir(), so the invariant did not
  reach it while 4.4 did; the shipped code refuses it, but every fixture
  symlinked to a file, so the gap was green. A symlinked-directory
  fixture is added. PRESS-0116 is filed for the one finding surfaced
  rather than fixed.
  **Layman:** The first publish spends most of its time deliberately waiting between uploads. We now know GitHub does not ask for that wait, so we could drop it and make the first publish much faster.
  Kind: perf.
  Source: PRESS-0092 investigation 2026-09-08, offered to the user and not yet decided.

- ✅ [PRESS-0115] **The page, template and comments writers promise a permission notice nothing can falsify.**
  PRESS-0005 section 11 routes its permission rule to PRESS-0006, and
  PRESS-0006 section 6 now carries the row: every writer there shares the
  atomic write, which calls `_report_a_wide_grant`, so `write_html`,
  `write_template` and `write_comments` all emit `StoreNotice` where the
  mount granted more than owner-only.

  Nothing can falsify it. PRESS-0006 has no invariant for it, no test, and
  section 10 now says so. PRESS-0005's own falsifier --
  `tests/test_store.py::test_a_written_entry_is_owner_only` -- exercises
  `write`, an entry call, and reaches none of the three.

  So an implementer writing those three with a plain `open` plus
  `os.replace` loses the notice while every invariant in PRESS-0006 section
  5 still passes, INV-9 included: it records `os.replace`'s destination and
  not the descriptor's mode. That is INV-9's own `Breaks when`, one step
  further on.

  The test needs `tests/_mode_support.py`'s `_require_posix_modes` guard,
  because the rule holds only on a filesystem that enforces modes.

  Blocked-by: nothing.
  Resolved (2026-09-08), the same day it was filed.
  tests/test_store_extras.py::test_every_writer_here_reports_a_wider_grant
  covers write_html, write_template and write_comments;
  ::test_an_ordinary_write_here_says_nothing is the negative half,
  without which an inverted predicate warns on every save and the suite
  stays green. Guarded on the capability rather than the platform, using
  _mode_support's _require_posix_modes. Three mutations killed: the
  notice never emitted, the predicate inverted, and the notice no longer
  naming the file. PRESS-0006 10's row named no test and now names
  these.
  **Layman:** Three of the app's save routines promise to warn you when a drive cannot keep a file private, and no test checks that they do.
  Kind: test.
  Source: review-contract 2026-09-08 PRESS-0006 loop 2.

- ✅ [PRESS-0116] **Five failure rows share one type, and the Face is told to give each its own sentence.**
  PRESS-0009 section 6 gives five rows the bare `PublishError`: the handed
  folder is not a directory; `fetch_previous` cannot write into the folder;
  the folder holds a stray; the publish would remove every unprotected path
  and write none; and something inside a repository that answers is absent.

  The same section then says the Face turns EACH ROW into the three-part
  sentence design.md Errors requires, and section 4.1 says none of the
  failure types carries a sentence for the writer. So the Face has no
  discriminator for five rows it is told to distinguish.

  It matters because the third part of that sentence -- what to do next --
  genuinely differs. A stray file means remove it. A full disk means free
  space. A folder that is not a directory means the setting is wrong. The
  second part is identical for all five: the site has not changed.

  The document already states the principle against sharing a type:
  `OutcomeUnknown` is its own type "so the Face has something to branch on
  -- a shared type would leave it unable to tell the two apart".

  The decision, and it is a decision rather than a fix: either give the
  refuse-before-any-write conditions their own types alongside the existing
  nine, or state in 4.1 and 6 that these five deliberately present as one
  class to the writer and name what the Face branches on instead.

  Surfaced by the gate rather than settled in it, because a docs gate may
  not take a design decision and may not edit code. PRESS-0011 is where it
  becomes real.

  Blocked-by: nothing, but PRESS-0011 is the caller that needs the answer.
  Decided by the user (2026-09-08): give them their OWN TYPES. Four or
  five small named failures beside the nine PRESS-0009 4.1 already
  declares, so the Face can give each its own third part. The ground is
  design.md's own Errors rule -- every message ends with what to do
  next, and "an error that does not say this leaves him stuck holding a
  fact" -- and for these five the next step genuinely differs: remove
  the stray file, free disk space or fix permissions, fix the folder
  setting, rebuild the site, retry or report. Under one shared type he
  would get one generic next step for five different situations, which
  is the failure that rule names. The alternative considered and not
  taken: keep one type and correct 6's wording, since design.md writes
  sentences per TYPE and a test walks that list -- smaller, but it buys
  the smallness by dropping the promise for four of the five.
  Resolved (2026-09-08): §4.1's five types are built and raised at the
  nine sites §6 gives them, and each is asserted by type name rather
  than by PublishError. Proved by mutation — downgrading each raise site
  to the base type reddens its test. The gate ran two loops on the
  amendment; the second corrected row 11, which recorded five fixes
  where the commit carried two.
  **Layman:** Five different things that can stop a publish all look identical to the part that has to explain them to the writer.
  Kind: investigate.
  Source: review-contract 2026-09-08 PRESS-0009 loop 1, lane A.

- ✅ [PRESS-0119] **The leak sweep misses two strings that identify the writer.**
  Found 2026-09-11 while measuring the archive for PRESS-0007. The sweep's
  pattern in scripts/local-ci.sh and CLAUDE.md catches his name's fragments
  and one spelling of the site's name, and misses a second spelling of it
  (with a separator between its two parts) and the old WordPress host name.
  Either could enter a document, a commit message or a review packet and
  pass the gate. Extending the pattern by writing those strings into this
  public repository would publish them, so the fix is a pattern that does
  not spell them: for example a separator-tolerant form of the spelling
  already present, and a hash comparison for the host. The maintainer's
  own memory for these sessions holds the exact strings.
  Resolved (2026-09-11): the pattern in scripts/local-ci.sh tolerates one
  separator in the site's name, and further strings come from the
  machine-local key ants.pressless.leakPatterns, set on the maintainer's
  machine. CLAUDE.md's hand sweep now runs the gate's own leak step. Its
  review found tag messages unswept, so the gate also scans every ref.
  Swept clean over the tree, history, messages and refs.
  **Layman:** The check that stops the writer's identity leaking into this public project misses two ways of spelling it.
  Kind: security.
  Source: in-session-2026-09-11.

- ✅ [PRESS-0127] **Setup against a GitHub repository that has no commits yet.**
  publisher.root_entries first reads the repository's commits/HEAD.
  Four review lanes on 2026-09-17 believed GitHub answers that with
  409 on a repository holding no commits. publisher._failure maps 409
  to Conflict, so setup would show the branch-moved sentence and never
  finish. Not verified: it needs GitHub.

  Decided by the user 2026-09-17: test it later against a real empty
  repository, and make setup accept one if the belief holds. PRESS-0021
  is built as specified meanwhile.
  Verified 2026-09-18 against a throwaway empty private repository.
  The belief holds, and it reaches further than setup.
  - GET commits/HEAD answers 409, "Git Repository is empty."
  - publisher.root_entries raises Conflict: "the branch moved since it
    was read". Setup would show that sentence and never finish.
  - publisher.publish raises the same Conflict on commits/main, so the
    first publish fails the same way.
  - POST git/blobs and POST git/trees also answer 409 "Git Repository
    is empty." So the Git Data API ADR-0002 publishes through cannot
    write the first commit. Mapping the 409 alone cannot make publishing
    work; a first commit has to come from somewhere else.
  A route exists, verified the same day on the same repository: PUT
  contents/<path> (the Contents API) creates a first commit in an empty
  repository, and POST git/blobs then succeeds. So a fix can write one
  small first commit that way and carry on through the Git Data API.
  It adds a request shape ADR-0002 does not name, so it needs a design
  decision before code.
  Decided by the user 2026-09-18: Pressless starts an empty repository
  itself -- one small first commit through the Contents API, then setup
  and publishing carry on as normal, with nothing for the writer to do.
  Needs a spec: it adds a request shape ADR-0002 does not name, and
  touches the Publisher and setup.
  Spec accepted 2026-09-18: docs/specs/PRESS-0127-empty-repository.md.
  Gated for two loops, the spec cap; nine verified, nine fixed, empty tail.
  Owed before release: setup and a first publish against a new empty
  repository, by hand -- the publish read's answer was never measured.
  Built 2026-09-18, test-first (commit 1488df8): nine tests, each
  Breaks-when caught by one mutation. Stays in progress until the
  by-hand check in the spec's §7 passes: finish setup against a new,
  empty GitHub repository, then publish, and see the site arrive.
  That is the only check of the publish read's answer.
  By-hand check passed 2026-09-19, against a new empty private
  repository. GitHub answered GET commits/{branch} and commits/HEAD
  with 409 "Git Repository is empty." Setup's root_entries read
  returned nothing. Publish wrote the start commit, then the site
  commit on top; every file arrived. A second publish wrote nothing.
  Driven through publisher.py directly, not through the browser form.
  **Layman:** Check that someone with a brand-new, empty GitHub repository can finish setup.
  Kind: investigate.
  Source: user-decision-2026-09-17 PRESS-0021 amendment gate.
  Lanes: Publisher, Face.

- ✅ [PRESS-0129] **Three review residues nothing tracked: a garbled blob saved as an empty file, an untestable move branch, and a hand-rolled case probe.**
  Found 2026-09-18 by sweeping every "not fixed" note in shipped items
  and the PRESS-0075 test review's cross-references. Each was noted by a
  lane as "not mine" and never filed.

  1. publisher.py::_content_of decodes base64 without validation. A blob
     of non-alphabet junk strips to nothing and decodes to b"", so the
     fetch writes an empty file and reports success -- which the
     function's own docstring forbids. Executed: b64decode("!!!!") is b"".
     GitHub's content carries line breaks, so whitespace is dropped
     before a validating decode.
  2. store.py::_move_without_overwriting picks its Windows route on
     os.name, not the patchable _is_windows(), so the suite cannot force
     that route on Linux. Windows CI runs it; a Linux test cannot.
  3. test_store.py::test_a_stranded_file_is_reported writes its own
     case-folding check instead of calling _mode_support's
     _require_distinct_case, the second copy that file warns against.

  No spec changes: PRESS-0009 4.1 and PRESS-0005 already say what the
  code must do.
  Resolved (2026-09-18): all three fixed, test-first. The junk case
  and the Windows-route test were each seen red against the old code; a
  line-broken blob test guards the validating decode. The stranded-file
  test now calls _require_distinct_case. Local gate green.
  **Layman:** Three small leftovers from earlier reviews: a damaged download could be saved as an empty file without a warning, and two test gaps.
  Kind: review-fix.
  Source: roadmap residue sweep 2026-09-18; PRESS-0075 test review lanes 1 and 2; PRESS-0109.
  Lanes: Publisher, Store, tests.

- ✅ [PRESS-0130] **CI and the release job pinned different majors of the same two actions.**
  ci.yml pinned actions/checkout v5.1.0 and actions/setup-python v6.3.0
  while release.yml pinned v7.0.1 and v7.0.0 -- the same two actions at
  different majors in one repository. PRESS-0076 measured both as behind
  and recorded that nothing was bumped; only the EOL half (PRESS-0104)
  and the dev floors (PRESS-0105) were filed, so the bump itself was
  never routed anywhere.

  Resolved (2026-09-21): ci.yml now carries release.yml's pins. Both SHAs
  were resolved against GitHub's own tag refs before the edit, and both
  tags are the current latest release. The two workflows now name
  identical pins. actionlint and zizmor report no finding on the changed
  file.
  **Layman:** The two automated checks used different versions of the same tools; they now match.
  Kind: chore.
  Source: review residue 2026-09-21, from PRESS-0076's unbumped deltas.

- ✅ [PRESS-0131] **The whitespace rule inside a rainbow run has no test that can fail.**
  PRESS-0004 section 4.2 says a unit that is a single whitespace character
  is emitted bare and does not advance the index. marks.py::_rainbow
  implements it with the `if unit.isspace()` branch.

  PRESS-0075 recorded, from a mutation probe run while closing PRESS-0070,
  that the guard can be removed and the suite stays green. The five items
  that sweep filed (PRESS-0106 to PRESS-0110) each cover other clauses, so
  this one was never routed. The rainbow tests in tests/test_marks.py name
  character references, not the whitespace rule.

  Route: write-test, then a mutation probe that removes the branch and
  shows the new test red.
  Resolved (2026-09-21). One conformance test in tests/test_marks.py,
  test_rainbow_whitespace_unit_is_bare_and_does_not_advance_the_index,
  carrying two fixtures: a space and a tab between two letters. Each
  asserts both observables the rule states -- the whitespace unit is
  emitted bare, and the unit after it carries the index it would have
  carried had the whitespace not been counted.

  Route 4 of write-test: the guard has never been absent, so there was no
  broken state to revert to and the test was never seen red on the live
  tree. The mutation probe is the evidence instead, which is this
  project's own rule for exactly this case.

  Six mutations of marks.py::_rainbow, each against a green baseline,
  the file restored and verified byte-identical afterwards. All six
  killed: the guard removed; the continue deleted; an index advance added
  inside the whitespace branch; the whitespace unit wrapped in a span;
  the predicate narrowed to a plain space; the predicate widened to every
  unit.

  The narrowing survived the first probe and is why the tab fixture
  exists. The rule says "a single whitespace character", and isspace() is
  what makes that true of a tab as well as a space -- a test carrying only
  a space could not see a predicate that had stopped being true of
  anything else. Read as a false kill guard: the index-advance mutation
  was also applied by hand, and its failure is an assertion naming the
  index rule, not a syntax or name error.

  Gate green afterwards: 436 passed, 1 skipped.
  **Layman:** One rule about spaces in rainbow text is not checked by anything.
  Kind: test.
  Source: review residue 2026-09-21, from PRESS-0075's recorded probe.

- ✅ [PRESS-0137] **CLAUDE.md states what is true now; its history moves to its own file.**
  Every live rule keeps its wording. What moves is dated provenance,
  superseded wording and the argument that settled a rule. A pointer at
  the foot reaches the moved prose.
  Resolved (2026-09-21): CLAUDE.md 21385 -> 16451 bytes, a 23% cut to
  what loads every turn; docs/history/claude-md.md carries the moved
  prose. Commit 18d7f36.
  Gated (2026-09-21): `review-contract`, genre standard, two loops, three
  cold lanes each, rows 6 and 7 of `docs/claude-md-review-2026-08-27.md`.
  Five verified, five fixed. Three of the five were this item's own
  collateral: the streamline moved a rule's REASON to the history file and
  the rule went with it — the dependency sentence lost "not a cap", the
  `ants.gate.docsGlob` paragraph lost § 6.2's unset-is-the-breach rule,
  and the history file went on describing the old position block as
  current. The lesson is narrower than "instructions wearing a date": a
  rule stated together with its reason travels with the reason.
  **Layman:** The project's instruction file gets shorter, so a session reaches the instruction without reading how it came to say that. Nothing is thrown away — the dated corrections and the arguments move to a history file the instruction file points at.
  Kind: doc.
  Source: user-request-2026-09-21 (CFG-0492).

- ✅ [PRESS-0147] **An entry's unknown publish outcome says when its working copy was left.**
  The entry counterpart of PRESS-0144. publishing.publish runs step 5
  on OutcomeUnknown and drops finish()'s answer, so a working copy that
  could not be binned goes unmentioned. That matches PRESS-0013 as
  written: section 4.3 raises the OutcomeUnknown "whatever step 5 did",
  and section 4.2 gives the kept-copy note to success alone.

  So the fix changes PRESS-0013 and costs its review gate. Shape: the
  OutcomeUnknown carries whether the copy was kept, and the route adds
  a Notice with Site.UNKNOWN (PRESS-0145). Rare: it needs both an
  unknown outcome and a bin that cannot be written.
  Shipped 2026-09-26. PRESS-0013 amended and re-gated: loop 3 one
  finding fixed, loop 4 converged. publishing.publish adds
  Notice(_KEPT_COPY_UNKNOWN, Site.UNKNOWN) when finish() reports a
  copy left. Proof: test_an_unknown_outcome_says_the_copy_was_left
  failed on the old code with empty notices; a Site.UPDATED mutant
  is killed; tests/test_publishing.py green.
  **Layman:** If Pressless cannot tell whether an entry went live and also cannot tidy away its saved changes, it should say so, as the page editor now does.
  Kind: fix.
  Source: in-session-2026-09-25 while scoping PRESS-0145.
  Lanes: publishing.

- ✅ [PRESS-0148] **A category typed with a capital letter or a space stops every preview and publish.**
  Seen 2026-09-25 in a demo folder: an entry filed under "Poems" made
  the editor's preview fail with BuildStopped, "cannot be part of an
  address: one or more of a-z, 0-9 and '-'". The editor takes the
  category box as typed, and the Builder uses each category as an
  address segment. The imported archive's categories were already
  address-shaped, so the first writer never meets this; a fresh install
  does on its first category. Decide between turning a typed category
  into an address and refusing it at save with a hint. That choice
  likely touches PRESS-0012 and PRESS-0008.
  Decided by the user 2026-09-26: convert rather than refuse. The
  editor converts each typed category and tag at save, with the rule
  address_for applies to a title, and the box then shows the converted
  form. Tags are included: they become folder names too. A name that
  converts to nothing refuses the save with a message naming it. Only
  PRESS-0012 changes; the Builder and the file format stay as they are.
  Shipped 2026-09-26. PRESS-0012 amended and re-gated to the cap
  (loop 3 one fixed, loop 4 two fixed, tail empty). A save keeps a
  category or tag the Store accepts, converts any other with
  name_address, drops repeats, and leaves out one with nothing usable
  behind a LeftOut notice. The boxes keep what was typed, since a save
  runs while he types (user-approved change of plan). Proof:
  test_a_save_turns_names_into_addresses red on the old code; four
  hand mutations killed; full gate 496 passed, 1 skipped.
  **Layman:** Typing a category the way you would write it, such as "Poems", stops Pressless building your site; it should either accept it or say so when you type it.
  Kind: ux.
  Source: in-session-2026-09-25 making demo screenshots.
  Lanes: editor, builder.

- ✅ [PRESS-0149] **SECURITY.md misses two trust boundaries and calls the project unreleased.**
  Its Trust boundaries section names four crossings. It leaves out
  the Face's own server on 127.0.0.1 (face.serve), which the browser
  drives and every other page in that browser can reach. It also
  leaves out self-update (updater.py, PRESS-0023), which downloads a
  release and checks its signature before running it. Each entry
  names what crosses and what is checked there, per
  ~/.claude/standards/security.md section 1. "Supported versions"
  says no version is released; v0.1.0 to v0.1.2 are tagged.
  Shipped 2026-09-26. SECURITY.md walks every row of security.md
  section 1's table. Checked against code: the Face's checks against
  PRESS-0011 section 4.5, the size and SHA-256 check in
  updater._stream, and the installer's /bin/sh and PowerShell calls
  (paths as arguments). A first draft said no shell was involved;
  reading installer.py refuted it before commit. The draft also
  exposed that runtime libraries carry floors only, now stated.
  **Layman:** The security page leaves out two ways data comes into Pressless, and it wrongly says no version has been released.
  Kind: doc-fix.
  Source: in-session-2026-09-26, from a peer session's security.md question.
  Lanes: docs.

- ✅ [PRESS-0150] **A release bundles whatever library versions are newest, unpinned and unchecked.**
  pyproject.toml gives keyring, Pillow, cryptography and certifi a
  lowest version only, and the release workflow installs from that. So
  two builds can ship different code, and nothing checks a downloaded
  library's hash. Found walking SECURITY.md's Dependency row
  (PRESS-0149). Needs a decision: pin with hashes for release builds
  (a lock file the release job installs with --require-hashes), or
  keep floors and say why.
  Decided by the user 2026-09-27: pin and verify. A lock file of exact
  versions with hashes, installed by the release build with
  --require-hashes; refreshed when a library is updated.
  Plan, 2026-09-27 (not started): no spec governs the release installs.
  release.yml's Linux and Windows jobs both run pip install -e
  '.[dev,packaging]'. uv is on the maintainer's machine: `uv pip compile
  pyproject.toml --extra dev --extra packaging --universal
  --python-version 3.13 --generate-hashes`, committed as a lock file.
  Both jobs then install it with --require-hashes, then the project with
  --no-deps. dependencies.md § 2 and security.md § 8 say lockfiles are
  committed. Update SECURITY.md's Dependency row and name the lock
  refresh in the release steps.
  Resolved 2026-09-27: PRESS-0022 amended (section 4.4, INV-9,
  INV-10) and gated, loop 4, two lanes, three contradictions fixed. Both
  release jobs install packaging/release-requirements.txt with
  --require-hashes; tests/test_release_lock.py locks both invariants.
  Verified locally: fresh-venv install, gate green, a frozen self-check,
  a tampered hash refused. Not yet run: the release workflow itself,
  which runs only on a tag, so the next release is its first real run.
  **Layman:** The packaged app takes the newest version of each library it uses at build time, and nothing checks those downloads are genuine.
  Kind: security.
  Source: in-session-2026-09-26, PRESS-0149's boundary walk.
  Lanes: packaging.

- ✅ [PRESS-0151] **The Face can be framed by another local page, and its session cookie is the reusable link secret.**
  From the PRESS-0135 review-code sweep (lane Face, findings #17 and
  #20). Both change PRESS-0011, so they share one spec gate.

  #17: no Face answer carries frame-ancestors or X-Frame-Options.
  PRESS-0011 section 4.5 treats a page on another 127.0.0.1 port as
  hostile but same-site; such a page can frame a Face page, cookie and
  all, and trick a click on Publish, Undo or Update now, whose POSTs
  then carry the Face's own Origin. Fix: frame-ancestors 'self' in
  FILES_POLICY and the wrapped pages' policy (PRESS-0011, PRESS-0012
  section 4.3 quote both).

  #20: the link carrying the secret is passed to the browser launcher
  as an argument (visible in another account's process list on a
  shared Linux machine), and the cookie IS that secret, reusable for
  the whole run. Fix (spec): honour t once and issue a separate random
  cookie value.

  Not fixed in the sweep's code pass because each changes a contract
  value the specs quote.
  User 2026-09-26: one review-contract round each for the six owed
  amendments (0151, 0152, 0154, 0155, 0160, 0164); this one first.
  Shipped 2026-09-26. PRESS-0011 amended and gated (loop-log row 4,
  one round, two lanes, one Q2 fixed); PRESS-0012 took the write-back.
  face.py: a session cookie of its own, the link spent on first use under
  a lock, frame-ancestors 'self' on every answer. INV-5 widened, INV-10
  added; six mutations, one per route, each killed. Gate 542 passed, 1
  skipped. A real browser's refusal of the frame is unchecked (§ 10).
  **Layman:** Another program on the same computer could trick a click on Publish through a hidden frame, and the private link Pressless opens is also the key to the whole session.
  Kind: security.
  Source: review-code 2026-09-26 PRESS-0135 lane Face, #17 and #20.
  Lanes: face.

- ✅ [PRESS-0152] **Every user's listing pages describe the first writer's journal, and a single entry reads "1 entries".**
  builder.py's _JOURNAL_LEAD is fixed text ("poetry, lyrics, photographs
  and passing thoughts") written on every user's journal and listing
  pages, and the counts print "1 entries" at a count of one.
  PRESS-0008 section 4.3 mandates "the page itself is today's", so the
  fix is the spec's first: the lead from Settings or the Store, and
  pluralised counts as comments() already does. Queued, not fixed,
  because it changes PRESS-0008.
  Decided by the user 2026-09-27: drop the lead line entirely; the
  count and span stay, pluralised. No new setting.
  Resolved 2026-09-27: PRESS-0008 amended (§4.3, INV-17) and gated one
  loop, converged with no findings; builder.py drops the fixed phrase and
  pluralises every listing count; test_a_listing_lead_is_its_count_alone.
  **Layman:** The blog's index pages say it holds poetry, lyrics and photographs whatever the writer actually posts, and say "1 entries".
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Builder, #12.
  Lanes: builder.

- 🚫 [PRESS-0153] **Setup can succeed into an endless "enter your key again" where the keyring chain reads from a different member than it wrote to.**
  credentials.choose() names the store by walking the chain's members,
  but read() goes through the whole chain. A chain where an earlier
  member answers reads while a later one takes the write would make
  setup succeed and every later read raise NotStored. Unverified: does
  any real chain behave so? Measure on the development machine and
  the Windows box first; the fix, if real, is choose() reading its
  probe back through keyring.get_keyring().
  Measured 2026-09-26: no defect. keyring's ChainerBackend writes to the
  first member that does not raise NotImplementedError and reads from the
  first that returns non-None, so a read can miss a write only where a
  member ABOVE the write target refuses writes yet answers reads. On the
  development machine a probe written through the chain landed in kwallet
  DBusKeyring and read back through the chain; the packaged 0.1.2
  self-check also reports kwallet DBusKeyring. Windows has the single
  WinVaultKeyring (PRESS-0120). Side fact: openSUSE's keyring-keyutils
  OscKernelKeyringBackend answers a read for an absent key with a callable
  object, which _read_keyring already treats as NotStored.
  **Layman:** On some computers the saved publishing key might never be found again, and nothing tells setup so.
  Kind: investigate.
  Source: review-code 2026-09-26 PRESS-0135 lane Setup, #22.
  Lanes: credentials.

- ✅ [PRESS-0154] **Pressing Undo twice keeps a spurious "your own version" copy of every entry the first press demoted.**
  The second undo fetches a state publishing entry E while the Store
  holds E as the demoted draft. That draft differs only by its Undone
  header, so _restore_over_draft keeps it as his version under
  E-before-undo, still marked. PRESS-0015 section 4.4's wording is met
  literally; the design says the toggle's draft is published again
  rather than left beside a copy. Needs a decision in PRESS-0015:
  compare ignoring Undone, and bin rather than keep where that is the
  only difference (recommended).
  Decided by the user 2026-09-26: compare ignoring the Undone
  header, and bin rather than keep where that is the only difference.
  Resolved 2026-09-27: PRESS-0015 amended (4.4, INV-13) and gated one
  loop, two verified and fixed; undo.py bins a marked draft equal to the
  fetched entry; test_a_second_undo_keeps_no_copy_of_the_demoted_draft.
  **Layman:** Undoing, then undoing again, leaves extra draft copies the writer never made.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Undo, #25.
  Lanes: undo.

- ✅ [PRESS-0155] **Insights passes a country value that is not a two-letter code, such as GA4's (not set), through as a country.**
  insights.py filters only RESERVED_ values; anything else becomes a
  Country, whose code the flag lookup binds to as ISO 3166-1 alpha-2.
  GA4 documents (not set) for dimensions it cannot resolve. PRESS-0019
  never says what happens to one. Decide before PRESS-0020 draws
  flags: drop it, or keep it under a named unknown code.
  Decided by the user 2026-09-26: keep such a value under one named
  unknown entry with no flag, so the country figures still sum to the
  total. One review-contract round for the PRESS-0019 amendment.
  Resolved 2026-09-27: PRESS-0019 amended (4.3, INV-27) and gated one
  loop, three verified and fixed; insights.UNKNOWN_COUNTRY folds every
  non-ISO value on fetch and on cache read, then sorts;
  test_an_unknown_country_is_one_named_entry. PRESS-0020 binds to it.
  **Layman:** The visitor map could be handed a country called (not set) and show a broken flag.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Insights, #32.
  Lanes: insights.

- ✅ [PRESS-0159] **On Windows a renamed entry file can be overwritten by a new entry, and the Store's name rules differ between the two systems.**
  Confirmed on the Windows box 2026-09-26. Needs a PRESS-0005 amendment
  and its gate, then code; recommended next, since #1 loses his words.

  #1 (HIGH): exists() folds only the .txt suffix's case (PRESS-0005
  section 4.3 says so). A file renamed to Seaside.txt leaves seaside
  "free"; a new entry then replaces it, since NTFS matches names
  without case (measured: the renamed file's text was replaced). Fold
  the whole stem in exists(); the spec's "nothing writes over his
  file" is false on Windows today.
  #4: photograph_path_for uses the platform's basename, so on Windows
  photo.jpg:x writes a hidden stream (measured) and nul.jpg reaches a
  device (measured). Refuse :, a trailing dot or space and device
  stems on every system.
  #6: a UTF-8 byte-order mark (a Notepad option) turns the first
  header into an unknown field, so the title silently moves to extra.
  Drop one leading BOM on read; decide whether a write keeps it.
  Also: settings.py has its own os.replace with the same Windows
  refusal PRESS-0135 #2 fixed in the Store (error 5 while scanned).
  Decided by the user 2026-09-26: a write never emits a BOM,
  whatever the file held; a photograph name is refused for everything
  Windows forbids, on every system; settings.py's save takes the
  Store's Windows retry in this item.
  Narrowed 2026-09-26 by the user's choice: #4 moved to its own item,
  PRESS-0164. This item keeps #1, #6 and the settings retry.
  Measured on the Windows box the same day: only a-z fold with A-Z;
  a look-alike such as the Kelvin sign stays a separate file, so the
  fold in exists() is ASCII-only.
  Resolved 2026-09-26: PRESS-0005 amended and gated (loops 13-14,
  cap reached, five findings fixed). exists folds A-Z over the whole
  name; the twin notice uses the same fold; read drops one leading
  byte-order mark; settings save retries a Windows refusal as the
  Store does. #4 moved to PRESS-0164.
  **Layman:** On Windows, renaming an entry's file by hand and then starting a new entry can wipe out the renamed one; a few other file names behave differently on Windows too.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Store, #1 #4 #6.
  Lanes: store.

- ✅ [PRESS-0160] **A fetch whose repository paths clash by case or are invalid on Windows is told to free disk space.**
  publisher.fetch stages every repository path. Two differing only by
  case land on one staged file on Windows, and a path Windows cannot
  hold (: ? * a device name, a trailing dot) fails the write; both end
  as FetchNotWritten, whose Face sentence says to free space. Needs a
  type or sentence of its own in PRESS-0009, then a check of the
  listing before staging that names the path.
  Resolved 2026-09-27: PRESS-0009 amended (4.1, 4.5, 6, INV-11) and gated
  one loop, five verified and fixed; publisher.UnfetchablePath with its
  Face sentence; the check runs on Windows only, before any blob is read.
  PRESS-0015 6 took the row as a write-back.
  Correction to commit 06d7c56's message: its Q2 search over PRESS-0015
  also hits step 1, step 7, 4.4's intro and INV-1, all about emptying the
  fetch area after any failure; none needed a change. The failure table is
  the only passage naming failure types.
  **Layman:** Undo on Windows could fail with advice to free disk space when the real cause is two file names Windows cannot tell apart.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Publisher, #10.
  Lanes: publisher.

- ✅ [PRESS-0162] **The PRESS-0135 sweep's Low findings still need triage.**
  The sweep's High and Medium findings were closed on 2026-09-26: 25
  fixed, 15 queued as PRESS-0151 to PRESS-0161. The Low rung was not
  worked. Every lane's full return is kept verbatim, outside the
  repository because it quotes code, at
  /mnt/Games/Scripts/Linux/Pressless-reviews/2026-09-26-review-code-PRESS-0135.md.
  Three Lows were fixed in passing: the bracketed-path restart (lane
  Update), __main__.py's stale usage line (lane Import), and the
  release pin line lengths. Close the rest with close-findings, by
  subject, the way the Mediums went.
  Resolved 2026-09-27 with close-findings, one commit per review lane
  (f6574a7 to dd2bd72). Every Low and Info finding has a disposition; the
  ledger is Pressless-reviews/press-0162-ledger.md, outside the repository
  beside the review it closes. Queued: PRESS-0166, 0167, 0168, 0169, 0170,
  0171, 0172, 0173, 0174, 0175. Dismissed, with why: L1.3 comments format is
  PRESS-0006 6's choice; L1.4, L2.2, L5.4, L10.7 already fixed; L3.4 fixed by
  PRESS-0164; L4.4 the preview already says there is no entry to show; L7.4
  the type alone is logged so a quoted key cannot reach the log; L8.7 disk
  space only; L9.6 one Pressless per folder since PRESS-0023 4.11; L10.3
  rename replaces only an empty directory; L10.4 measured all 149 upload
  addresses on the site's host, and a host check drops CDN images; L10.6
  expat 2.8.4; the INFO notes, nothing to fix.
  Moved (2026-10-15): the review and its ledger are now in the
  repository's local-archive/reviews/, which git ignores.
  **Layman:** The code review also listed many small issues; they are written down and still need sorting into fix or leave.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135, Low and Info rungs.

- ✅ [PRESS-0163] **The Face's labels lean into the Pressless name, and every one stays obvious.**
  User request 2026-09-26: give the app some quirkiness through its
  name -- Publish could become "Press to site" or similar -- while each
  label still says plainly what it does. First step is a proposed label
  list for the user to approve; nothing on screen changes before that.
  A renamed label is also a docs change wherever the old one is quoted.
  Decided by the user 2026-09-26, a light touch: Publish becomes
  "Press to site", "Undo the last publish" becomes "Undo the last
  press", Preview becomes "Proof (preview)", and "Throw away changes"
  becomes "Bin this proof". Drafts, New entry, Archive and Settings
  stay plain.
  Ordered by the user 2026-09-27: after the review fixes, before the
  v0.6.0 items.
  Decided by the user 2026-09-27: no review-contract gate for the specs
  and design.md that quote the renamed labels; completeness is proved by
  search instead. Recorded as a user instruction naming the review.
  Shipped 2026-09-27: all four labels renamed in code, tests, by-hand
  scripts, design.md and five specs; sentences naming a button follow.
  Browser scripts pass in headless Chrome. The hub website's screenshots
  and wording will need the new names when it next updates.
  **Layman:** Buttons get playful, press-themed names that still say exactly what they do.
  Kind: ux.
  Source: user-request-2026-09-26.
  Lanes: face.

- ✅ [PRESS-0164] **A photograph's name is refused wherever Windows would not keep it, on every system, and Marks refuses the same names.**
  Split from PRESS-0159 #4 on 2026-09-26 to spend one spec gate at a
  time. The rule is PRESS-0006 INV-11's, and PRESS-0004 section 4.1
  promises Marks is at least as strict, so marks.py's _PHOTO_ARG must
  tighten with it. Amend PRESS-0006 and gate it; PRESS-0004 then takes
  the reviewed decision as a write-back.
  Decided by the user 2026-09-26: refuse everything Windows forbids --
  colon, a trailing dot or space, the characters < > " | ? * and
  control characters, and device names -- on every system.
  Measured on the Windows box 2026-09-26 with CreateFileW: devices are
  con, prn, aux, nul, com1-9, lpt1-9, conin$, conout$ and the
  superscript com and lpt 1-3; the test is the part before the first
  dot with trailing spaces removed, case ignored, so nul .jpg,
  nul.tar.gz and con .x.jpg reach a device. com0, lpt0 and clock$ are
  ordinary files. A trailing dot or space is dropped silently, so
  dot.jpg. is saved as dot.jpg.
  Resolved 2026-09-27: PRESS-0006 amended (decision 10, INV-11) and gated
  one loop, five verified and fixed; photograph_path_for refuses the names,
  list_photographs passes them over with a notice, and Marks' photo grammar
  refuses the same (PRESS-0004 write-back). The real archive still passes.
  **Layman:** Some picture names that work on Linux would hide or lose the picture on Windows; those names get refused everywhere.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Store, #4.
  Lanes: store, marks.

- ✅ [PRESS-0165] **The Windows CI leg is green again, and the workflow gains a time limit and PR-only cancelling.**
  Windows CI failed on every push from ea102f0 to 958bf81, while
  Linux passed. Three causes, all in how tests met Windows:
  _hold chose its lock from sys.platform, which test_paths'
  _frozen_linux sets to linux, so it imported fcntl on the Windows
  runner; it now uses whichever call the running system provides.
  test_a_garbled_file_is_a_credential_error's nested case generated a
  test id past Windows' environment-variable limit (named ids now),
  and its write half met the file store's Windows refusal, NoStore,
  which it now expects there.
  ci.yml gains timeout-minutes and a concurrency group that cancels a
  superseded pull-request run and never a run on main, after a survey
  of the other projects' workflows. Nothing a standard requires was
  missing.
  **Layman:** The automatic Windows checks were failing because of how the tests pretended to be Linux; they pass again.
  Kind: fix.
  Source: user-request-2026-09-26.
  Lanes: ci, main, credentials.

- ✅ [PRESS-0166] **A success GitHub answers to the site update in an unexpected shape is reported as a failure that left the site unchanged.**
  publisher._Session._call returns only on 200/201 and parses the body.
  On the reference update, a 2xx other than those, or a 200 whose body
  is not JSON, falls to PublishError, whose PRESS-0009 6 row says
  unchanged -- though the update was applied. Only GitHub itself can
  send it (TLS is verified), hence Low. Needs a PRESS-0009 6 row first:
  under outcome_unknown an unreadable or other 2xx is OutcomeUnknown or
  success. Queued rather than fixed because it changes PRESS-0009.
  Decided 2026-09-27 (user approved amending the specs): an unreadable
  body or a 2xx other than 200/201 on the reference update is
  OutcomeUnknown, never unchanged. PRESS-0009 6 gets the row first.
  Shipped 2026-09-27: PRESS-0009 amended and gated (loop 15, six
  verified, fixed); odd successes and sha-less start answers raise
  OutcomeUnknown. Five mutations caught across 0166/0167.
  **Layman:** If GitHub says yes to a publish in an unusual way, Pressless could wrongly say nothing changed.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Publisher, Low (PRESS-0162 L2.1).
  Lanes: publisher.

- ✅ [PRESS-0167] **After the writer renames the GitHub repository, every publish fails with a generic error instead of saying the repository moved.**
  GitHub redirects a write to a renamed repository with 307, and urllib
  raises rather than follow a 307 for POST or PATCH (read from
  urllib.request.HTTPRedirectHandler.redirect_request, 2026-09-27), so
  it returns as status 307 and _failure gives a generic PublishError.
  Reads still follow the redirect. Needs a PRESS-0009 decision: follow
  a same-origin 307/308 with the same method and body, or name it as
  RepositoryMissing with a sentence telling him to update Settings.
  The transport's comment now says writes are not followed.
  Decided by the user 2026-09-27: do not follow the redirect. A 307/308
  on a write is RepositoryMissing-style, with a sentence saying the
  repository seems to have moved or been renamed and to update Settings.
  Shipped 2026-09-27: a redirected write raises RepositoryMoved, with
  a Face sentence pointing at Settings; a loopback test shows the real
  client follows no redirected write.
  **Layman:** Renaming the site's repository on GitHub makes publishing fail with an unclear message.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Publisher, Low (PRESS-0162 L2.3).
  Lanes: publisher.

- ✅ [PRESS-0169] **The preview frame lets the site's own scripts act with the Face's authority.**
  editor.py and page_editor.py frame the preview with sandbox="allow-same-origin
  allow-scripts", which PRESS-0012 4.7 mandates. WHATWG warns the pair lets
  the framed document reach its parent and lift its own sandbox. The preview
  is same-origin with the Face, so any .js the site serves under
  /preview/assets/ runs with the Face's cookie and can POST /publish or /undo
  past the Origin check. FILES_POLICY's script-src 'self' keeps it to local
  files, so exposure is small. The fix is PRESS-0012's: drop allow-same-origin
  (does the site's own script still work?), or serve previews from a separate
  origin. Queued because the code conforms and the spec must move first.
  Decided by the user 2026-09-27: drop allow-same-origin from the preview
  frame (sandbox="allow-scripts"). Checked: nothing in src/ reaches into
  the frame. PRESS-0012 4.7 amended first.
  Superseded 2026-09-27, by the user: sandbox="allow-same-origin" instead,
  scripts off. Measured in headless Chrome with a SameSite=Strict cookie:
  without allow-same-origin the frame's stylesheet, image and script
  requests carry no cookie, and the Face refuses every cookieless request,
  so the preview would lose its styling and photographs. With
  allow-same-origin alone the cookie is sent and neither an inline nor a
  fetched script runs. The site's one script is the home-page Spotify
  player, which frame-src already blocks in a preview.
  Shipped 2026-09-27: PRESS-0012 amended and gated (loop 5, two
  verified, fixed -- one was that the page editor has its own frame);
  both preview frames carry sandbox="allow-same-origin". Tests red
  first. Hand check still owed on Edge (Windows box unreachable today).
  **Layman:** A script inside the writer's own site could, while previewed, press Publish or Undo on his behalf.
  Kind: security.
  Source: review-code 2026-09-26 PRESS-0135 lane Editors, Low (PRESS-0162 L4.6).
  Lanes: face, editor.

- ✅ [PRESS-0170] **Two copies of "open the browser, else print the link" have diverged, and one has no production caller.**
  face.serve(open_browser=True) opens / whatever setup needs and words its
  message differently from __main__._serve_held, which picks /setup and owns
  the real message. Nothing in src/ passes open_browser=True: every caller,
  tests and by-hand scripts included, passes False. PRESS-0011 4.1 declares
  the parameter, so removing the branch is a PRESS-0011 change. Queued, not
  fixed, because it moves a declared surface for code nobody calls.
  Decided 2026-09-27: remove the open_browser branch from face.serve;
  PRESS-0011 4.1 amended first.
  Shipped 2026-09-27: PRESS-0011 amended and gated (loop 5, two
  verified, fixed); face.serve lost open_browser; the launcher is the
  one owner. Written back into PRESS-0012/0013/0014/0021 (f497d5a).
  **Layman:** A leftover second copy of the start-up link code says things differently and would misbehave if anything used it.
  Kind: refactor.
  Source: review-code 2026-09-26 PRESS-0135 lane Face and launch, Low (PRESS-0162 L5.5).
  Lanes: face.

- ✅ [PRESS-0171] **A repository setting whose owner or name half is "." or ".." is accepted.**
  settings.py checks each half of owner/name against _NAME_CHARS, which
  includes the dot, so owner/.. and ../x pass. The value goes straight into
  /repos/{repository}/..., where a dot segment can resolve to a different
  path than the one typed -- the class PRESS-0066 closed for ?, # and %.
  PRESS-0001 4.3 allows exactly these characters, so the spec moves first:
  refuse a half equal to "." or "..". Queued rather than fixed because it
  changes PRESS-0001.
  Decided 2026-09-27: refuse an owner or name half equal to "." or
  ".."; PRESS-0001 4.3 amended first.
  Shipped 2026-09-27: PRESS-0001 amended and gated (loop 12, one
  verified, fixed); settings.check refuses "." and ".." halves, with a
  loading test for `.github`, `a..b` and `...`. Red first; three
  mutations caught.
  **Layman:** A mistyped repository name made only of dots is accepted and could point publishing at the wrong place on GitHub.
  Kind: security.
  Source: review-code 2026-09-26 PRESS-0135 lane Setup, Settings, Credentials, Low (PRESS-0162 L6.3).
  Lanes: settings.

- ✅ [PRESS-0172] **Any unforeseen failure during Undo says the site may have changed, even where it failed before anything reached GitHub.**
  undo._undo renders every failure with face.fail(publishing=True), which says
  "Pressless cannot tell whether your site changed". An OSError in the
  reconcile is reversed and left the site untouched. publishing.publish
  already turns an unforeseen upload failure into OutcomeUnknown, which is
  PRESS-0013 4.1's reason for publishing=False on its own route. But flipping
  the flag is wrong too: step 7 empties the fetch area AFTER a successful
  publish, and a failure there would then be reported as "unchanged".
  PRESS-0015 4.2 is silent on it; decide there how the route tells the
  steps apart (for example undo raising OutcomeUnknown itself only from
  step 6 on). Queued because the spec is silent and both flags are wrong.
  Decided 2026-09-27: Undo reports cannot-tell only for a failure from
  the upload step on; an earlier failure is unchanged. PRESS-0015 4.2
  amended first.
  Shipped 2026-09-27: PRESS-0015 amended and gated (loop 4, one
  verified, fixed: a Ctrl-C mid-upload reversed his files, now left
  undone like OutcomeUnknown). Route uses publishing=False; step 7
  never raises. Tests red first.
  **Layman:** If Undo trips over something unexpected early on, it says the site might have changed when it certainly did not.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Publish and Undo, Low (PRESS-0162 L7.2).
  Lanes: undo.

- ✅ [PRESS-0173] **On Windows, a batch file that cannot be read or replaced during an update stops the update script before it restarts Pressless.**
  installer.WINDOWS_SCRIPT runs under $ErrorActionPreference = 'Stop'. After
  the swap, Get-FileHash on the two batch files and the Move-Item replacing
  Start Pressless.bat are not retried or caught, so a failure there ends
  the script: no restart, no started line, and the .ps1 left behind. The
  Start-Process half of the finding is already fixed (ProcessStartInfo).
  The fix, drafted 2026-09-27 and reverted unverified: wrap the hash
  comparison in try { } catch { } with $same = $false first, and replace
  the Move-Item with Retry { ... } | Out-Null. Queued because no machine
  could parse or run PowerShell that day (the Windows box was off); land
  it only after a parse and one real update run there.
  Resolved 2026-09-27 (bb9cc3c): the drafted fix landed. Verified on
  the Windows box against a throwaway install, old script beside new:
  normal, a batch file locked against reading, and one locked against
  replacing. The old script stopped after "swapped" in both locked cases;
  the new one started Pressless in all three. The user accepted this
  throwaway run in place of a real update run; a real update is still
  among PRESS-0133's checks before tagging.
  **Layman:** A rare hiccup while updating on Windows could leave Pressless closed instead of reopening it.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Self-update, Low (PRESS-0162 L8.6).
  Lanes: updater.

- ✅ [PRESS-0174] **A full disk during an update download tells the writer to check his internet connection.**
  updater.download maps any error but UpdateError to DownloadFailed, whose
  sentence says "Check your internet connection and click Update now
  again" -- which cannot succeed on a full disk (ENOSPC, EDQUOT).
  PRESS-0023 4.6 itself says any other error is DownloadFailed, so a
  sentence of its own (a type, or the generic UpdateError's "try again
  later") needs 4.6 and 4.10 amended first. Queued for that.
  Decided 2026-09-27: a full disk (ENOSPC, EDQUOT) gets its own sentence
  saying to free space; PRESS-0023 4.6 and 4.10 amended first.
  Shipped 2026-09-27: PRESS-0023 amended and gated (loop 3, two
  verified, fixed); DiskFull covers create, write, close and unpack,
  by errno or winerror 39. Five mutations caught.
  **Layman:** If the computer's disk fills up while downloading an update, Pressless blames the internet instead.
  Kind: review-fix.
  Source: review-code 2026-09-26 PRESS-0135 lane Self-update, Low (PRESS-0162 L8.2).
  Lanes: updater.

- ✅ [PRESS-0176] **design.md § Errors names two routes to an unknown outcome; there are now more.**
  design.md § Errors says the one failure that cannot say what happened
  to the site is the reference update sent with no answer or a server
  error. PRESS-0166 added an odd success (a 2xx other than 200/201, an
  unreadable body, a start-write answer naming no commit), and PRESS-0127's
  start write reaches OutcomeUnknown the same ways. The Face's single
  OutcomeUnknown sentence says Pressless "lost touch with GitHub", which
  fits none of the odd-success cases. Found by PRESS-0009 review loop 15;
  filed because design.md has its own gate (ADR genre).
  Shipped 2026-09-27: design.md § Errors written back from PRESS-0009
  loop 15 (rule 14 write-back, no gate); the Face's unknown-outcome
  sentence reads "GitHub's answer did not say whether your site was
  updated."
  **Layman:** The design notes, and one error message, describe fewer ways a publish can end in "not sure" than there now are.
  Kind: doc-fix.
  Source: review-contract 2026-09-27 PRESS-0009 loop 15 open question.
  Lanes: docs, face.

- ✅ [PRESS-0177] **CLAUDE.md is read on every turn and by every review lane, and much of it is needed only for one task.**
  Measured 2026-09-28 with wc -c: CLAUDE.md is 17,507 bytes, loaded
  into every session turn and every dispatched lane. Candidates to move
  to a document read only when the task comes up: the archive-test key
  setup, the Windows box notes, and the mutation-probe notes. Which
  lines stay is the user's choice, so ask before cutting.
  Resolved (2026-09-29, 5fecc75): 17,507 -> 8,800 bytes. Task notes moved
  word for word to docs/working-here.md, each named in CLAUDE.md by the
  task that needs it; the user approved the split.
  **Layman:** The instruction file every Claude session here reads on every turn is long, so each session and each helper pays for it even when most of it is irrelevant.
  Kind: chore.
  Source: in-session-2026-09-28 rule 18a.

- ✅ [PRESS-0178] **The app's screens get a designed look, with a light and a dark theme.**
  Today the Face ships no stylesheet, so every screen is the browser's
  plain white default. The Hub screenshots show exactly that.

  - One designed look across every screen: editor, list, setup,
    published, errors.
  - A light and a dark theme. The default follows the system setting
    (prefers-color-scheme); Settings can pin either one.
  - Works in Chrome and Edge on Windows as well as on Linux.
  - Covers the app's own screens only. The published site's look is the
    writer's templates, not this item.

  Retake the Hub screenshots once it lands.
  Shipped (2026-09-28): the look follows the computer's light/dark
  setting; the Settings pin moved to PRESS-0180 by the user's choice.
  One stylesheet in the Face's page wrapper reaches every screen, every
  rule scoped under `.face` so his site's stylesheet cannot restyle
  the Face, and the box reached only through `:where()` so his site's
  font wins. Tests: test_face.py test_every_page_carries_a_light_and_a_dark_look
  and test_the_look_is_scoped_and_leaves_the_box_to_his_site, each seen
  red by a hand mutation. Checked in headless Chrome on Linux, both
  themes, every screen. Windows Chrome and Edge are owed by hand
  (PRESS-0133).
  **Layman:** The app stops looking like a bare white page, and you can choose a light or dark look.
  Kind: feature.
  Source: user-request-2026-09-28.
  Lanes: face.

- ✅ [PRESS-0181] **Take the CI speed-ups local-gate.md § 9 lists that apply here.**
  The suite waited on the Face's half-second stop check. Tests now
  shorten it: gate 87 s -> 44 s locally. Then: timeout-minutes on the
  release jobs, a pip cache in CI, and a concurrency group that stops a
  queued main run being replaced. Not taken: paths-ignore (it would drop
  GitHub's leak sweep on doc pushes) and parallel tests (RAM, small gain).
  Resolved (2026-09-29): 075b534, c10989e, 2e8456b. CI run 36551557325:
  gate step Linux ~70 s -> 15 s, Windows ~105 s -> 46 s. The pip cache
  was declined: install is 9 s / 20 s, mostly resolving and building.
  **Layman:** The checks that run before every upload finish in half the time.
  Kind: perf.
  Source: claude-config message 155, 2026-09-28.

- ✅ [PRESS-0184] **The release-signing scripts fail unclearly, and nothing caught an empty TRUSTED before tagging.**
  Found signing 0.6.0 on 2026-09-29:
  - sign-release.py with no ants.pressless.signingKey prints
    "refused: git -C failed:" with nothing after it. `git config
    --get-all` exits 1 silently, so _run refuses before load_keys can
    give its own "no ants.pressless.signingKey is configured".
  - make-signing-key.py into a folder that does not exist yet ends in a
    FileNotFoundError traceback rather than a refusal.
  - scripts/sign-release.py is not executable (mode 100644), so the
    command working-here.md gives is refused by the shell.
  - 0.6.0 was tagged with update_key.TRUSTED empty, and nothing before
    the tag said so; sign-release.py found it only after the build. A
    release recipe todo or a pre-tag check should refuse an empty
    TRUSTED.
  Decision (user, 2026-09-29): signing is Claude's to run, as FinBreak's is.
  The user made the key once; a session may run python3
  scripts/sign-release.py v<X.Y.Z> itself, since the script reads the key
  file and never prints it. It also PUBLISHES, so it runs after the by-hand
  checks. Add it to .claude/bump.json's todos as that step.
  Resolved (2026-09-30): all four, each with a test seen red first.
  An unset signing key now reaches load_keys' own sentence; a key path in
  a folder not yet made is refused in words; sign-release.py is
  executable; and the gate fails on an empty update_key.TRUSTED, so no
  tag can be cut that way again. The signing step is the last todo in
  .claude/bump.json, and working-here.md says a session may run it.
  No changelog entry: nothing here reaches a person using Pressless.
  **Layman:** The tools for signing a release gave confusing errors, and nothing warned that the signing key had never been set up until after a release was built.
  Kind: fix.
  Source: in-session-2026-09-29, signing 0.6.0.
  Lanes: release.

- ✅ [PRESS-0185] **After a first press the editor still says "A draft. It is not on your site." beside "Published."**
  Seen in Edge on the Windows box: pressing a draft to site shows
  "Published." and the throw-away button changes to "entry" (PRESS-0128),
  but the standing line above the form keeps the draft sentence. A reload
  removes it. The page script runs the same on every system; not yet
  confirmed on Linux.
  Resolved (2026-09-30): confirmed on Linux in headless Chrome, so it was
  never Windows-only. One cause, three symptoms: a pressed draft kept the
  draft line; its next save showed no proof line or Bin this proof and
  kept the address box; a pressed proof kept saying its changes were not
  on the site. Every editor page now carries both lines and the script
  shows the one that holds. Four rows in
  scripts/by-hand-browser-checks.py went red then green (43 of 43), and
  tests/test_editor.py pins the markup.
  Not done: a proof pressed from its own page offers no Change address
  until reloaded, and the fix has not been seen on the Windows box.
  **Layman:** Right after publishing a new entry, the page still says it is a draft that is not on the site, until the page is reloaded.
  Kind: fix.
  Source: in-session-2026-09-30, Windows hand checks on 0.6.1.
  Lanes: Face.

- ✅ [PRESS-0186] **A proof pressed from its own page offers no Change address until the page is reloaded.**
  A proof's page is served without the Address field, since a proof's
  address cannot change. A press turns it into a published entry's page
  without a reload (PRESS-0185), and PRESS-0182 says that page shows the
  field. Seen 2026-09-30 in headless Chrome, in the PRESS-0185 row of
  scripts/by-hand-browser-checks.py.
  Resolved (2026-09-30): a proof's page now carries the field hidden,
  holding the address of the entry it replaces, and a press shows it. The
  same press shows it again on a published entry's page whose save had
  hidden it. Two rows in scripts/by-hand-browser-checks.py red then green
  (45 of 45); tests/test_editor.py pins the markup. Not seen on Windows.
  **Layman:** After publishing changes to an entry, the box for changing its address is missing until the page is reloaded.
  Kind: fix.
  Source: in-session-2026-09-30, found while fixing PRESS-0185.
  Lanes: Face.

- ✅ [PRESS-0187] **In dark mode the editor's preview is a large bright white panel.**
  The preview shows the site's own colours, and `.face iframe` has a
  white background, so a dark editor surrounds a glaring white pane.
  Seen on the Windows box in Edge and Chrome. Filed as a low-vision
  item at the user's request; the fix is not chosen.
  Also (2026-10-01): /setup/google showed a white panel at the right
  of the page; the user confirmed it is Pressless's, not the browser's.
  Check it with the dark-mode glare.
  Correction (2026-10-01): the right-hand white panel is probably NOT
  Pressless's. A headless Chrome render of the Face shell in dark mode
  shows no panel, and in the user's screenshots the panel overlaps the
  Face's top bar, directly under the browser's add-on icons, on every
  page. Asked the user to check in a private window. The preview
  iframe's white background (the first half of this item) stands.
  Progress (2026-10-01): the panel is still there in a private window,
  in Firefox. A fresh instance of the Face rendered in headless Chrome
  AND in headless Firefox with an empty profile shows no panel, and the
  theme picker sits exactly where the panel covers it. In a private
  window the user's Firefox runs only Mozilla's built-in add-ons plus
  one that acts on YouTube alone. So the panel is drawn by the user's
  Firefox itself (a stuck popup or panel), not by Pressless. Nothing in
  Pressless to change for it.
  Correction (2026-10-01): the panel is the "Multi Find" Firefox
  add-on's, not Firefox's own. The user's inspector shows it as a
  fixed `div.multi-find-menu-container` the add-on injects into every
  page; Dark Reader recolours it, which a browser panel would not take.
  On a dark page Firefox paints the add-on's frame opaque white. Not
  Pressless's to fix; it also hid the theme picker beneath it.
  Fixed (2026-10-01), the right-hand panel: it WAS Pressless's after
  all. The rule `.face iframe` reached every iframe on the page, so the
  add-on's empty frame took the preview's white background, rounded
  corners and 70vh height. Now `.face iframe#preview`; test
  test_the_look_reaches_only_the_faces_own_frame. Reproduced and
  cleared in headless Firefox with a fake injected frame. The preview's
  own white background (this item's headline) is still open.
  Progress (2026-10-01): the user chose dimming with a switch (25%,
  not remembered). Built in 68b50dd: every dark look dims the preview
  to brightness .75; a "Show the preview in its true colours" tick box
  above it, shown only on a dark look, undims it. Checked in headless
  Chrome; waiting on the user's own look before closing.
  Resolved (2026-10-01): the user tried the dimmed preview in a throwaway
  instance and said "Nice, I like the live preview." Both halves are
  done: the add-on panel (a29e1ae) and the dimming (68b50dd, pushed;
  Linux 767 passed, Windows box 723 passed).
  **Layman:** In dark mode the preview is a bright white block that glares against the dark editor.
  Kind: accessibility.
  Source: user-decision-2026-10-01.
  Lanes: Face.

- ✅ [PRESS-0188] **Pressless's own headings and name use a plain sans font, not a Times-like one.**
  The user asked for Arial or Calibri. face.py's h1, h2 and the name in
  the bar now use Arial, Calibri, Liberation Sans, Helvetica, sans-serif;
  the body text was already sans. The preview keeps the site's own fonts.
  **Layman:** Pressless's headings are now in a plain font like Arial instead of one like Times New Roman.
  Kind: ux.
  Source: user-request-2026-10-01.
  Lanes: Face.

- ✅ [PRESS-0189] **Pressless's screens get a modern look: cards, softer shapes, roomier spacing.**
  User chose cards and softer shapes over flat or sidebar layouts.
  Scope is the Face only; the published site is untouched. Keep
  every rule under `.face`, as `_STYLE` already does.
  Shipped 2026-10-01: cards (`section.card`) on the list and
  templates, pill buttons, sticky bar. Seen in headless Chrome.
  User check (2026-10-01): seen in the real app in Brave; approved for
  the next release.
  **Layman:** Pressless's own pages look more modern, with each section in a rounded card.
  Kind: ux.
  Source: user-request-2026-10-01.
  Lanes: Face.

- ✅ [PRESS-0190] **A theme picker in the top bar that changes the look at once and is remembered.**
  Themes: Light, Dark, Follow computer, high contrast, and many
  themes inspired by games, films and TV under original names (the
  repo is public; no trademarked titles). Applied without a reload.
  Saved in settings, not localStorage: the Face's port changes each
  run, so a browser-stored choice would be lost. A test checks every
  theme's text contrast reaches WCAG AA, since the user is partially
  sighted.
  Shipped 2026-10-01: themes.py (27 themes plus Follow),
  theme.json, POST /theme, picker in the bar. tests/test_themes.py;
  two deliberate breaks each turned their test red.
  User check (2026-10-01): picker tried in the real app in Brave;
  approved for the next release. In Firefox an add-on's frame hid it
  until PRESS-0187's fix.
  **Layman:** Pick a colour theme from the top bar; it changes instantly and stays picked next time.
  Kind: feature.
  Source: user-request-2026-10-01.
  Lanes: Face.

- ✅ [PRESS-0191] **Windows CI: the secret writer waited for ever on NUL, and a refused POST reset its connection.**
  1. scripts/write_google_secret.py asked for the secret when stdin
  was NUL: on Windows isatty is true of NUL, and getpass then reads the
  console for ever. Now it asks only where GetConsoleMode succeeds;
  checked on the Windows box (NUL: False, CONIN$: True). Red on Windows
  CI 49819c1 and 7db51d3.
  2. The Face answered a refused POST without reading its body, so the
  socket was reset and the sender saw WinError 10053 (3e1e791) instead
  of 403. Now it drains the body first, for 403, 404 and the theme 400.
  A 16 MB body reproduces it on Linux: red without the fix.
  **Layman:** Two faults that only showed on Windows made the automatic checks fail; both are fixed.
  Kind: fix.
  Source: user-request-2026-10-01.
  Lanes: Face, release.

- ✅ [PRESS-0192] **The local gate runs the suite on the Windows box before a push.**
  scripts/windows-gate.sh sends HEAD as a git bundle plus the working
  tree's not-ignored files to the ssh host in ants.pressless.windowsHost,
  runs pytest with a portable Python (NuGet `python`, not on PATH), and
  deletes its copy. local-ci.sh calls it where the key is set; GitHub
  never does. The user chose this over a trial branch. Proved on
  7db51d3: fails the [None] secret test as Windows CI did; passes on
  2d9b950.
  **Layman:** Before code reaches GitHub, its tests now also run on the real Windows machine, so Windows-only faults are caught first.
  Kind: chore.
  Source: user-request-2026-10-01.
  Lanes: gate.

- ✅ [PRESS-0201] **Round buttons sit centred above their names, in a text-box frame.**
  Seen in Edge on the Windows box, on the 0.7.0 draft's zip: the
  Google step's site picker (/setup/google) shows each radio centred on
  a line of its own above the site name, and the focused one inside a
  wide padded frame. The markup is right -- `<label><input> name</label>`.
  The cause is face.py's stylesheet: every `.face label` is a column
  flex box, and every `.face input` gets a text box's padding, border
  and background, radios and checkboxes included. Only the true-colours
  checkbox overrides both. Fix: one rule for any label holding a radio
  or checkbox -- button left, name beside it -- and no text-box frame
  on those inputs. Ships in 0.7.1 (user, 2026-10-02).
  Fixed (2026-10-02): face.py's stylesheet gives a label holding a radio
  or checkbox a row layout (button, then words, in the body colour) and
  those inputs no text-box padding. The true-colours switch's own copy of
  the rule folded into it. Test: test_face.py
  test_a_round_button_or_tick_box_sits_left_of_its_words, red without the
  CSS. Seen before and after in headless Chrome, light and dark. Not yet
  seen on the Windows box; the 0.7.1 hand check covers that.
  **Layman:** When you pick your site for visitor numbers, each choice's round button sits on its own line above the name; it should sit to the left of it.
  Kind: fix.
  Source: user, 0.7.0 Windows hand check, 2026-10-02.
  Lanes: Face.

- ✅ [PRESS-0202] **A practice copy the local web-server manager can start and stop.**
  LWSM lists a project that has an executable run.sh, starts it with
  PORT set, and stops it with SIGTERM to its process group. It reads the
  default port from a `PORT=${PORT:-NNNN}` line in run.sh.

  Pressless cannot start from source today: run unpackaged, main()
  stops at paths.artefact_path() with NotPackaged, so there is no
  development run for run.sh to wrap. The user chose (2026-10-02) a
  practice copy: the current source, a practice folder outside the
  repository, made-up writing, and no way to publish or reach Google.

  PRESS-0011 decision 2 bound the Face to a port the system chooses; the
  practice copy takes PORT when set.

  Contract: no spec at this id. The one product change is serve's
  optional port, an amendment to docs/specs/PRESS-0011-face.md (decision
  2, section 4.5, INV-11), gated one round 2026-10-02. The practice
  script is developer tooling built under write-code: it wraps
  face.serve with PORT and runs the launcher's own start-up, so the
  launcher is unchanged (PRESS-0011 section 11).
  Progress (2026-10-02): PRESS-0011 amended and gated (loop 6,
  068bcac); serve(folder, port=0) shipped with INV-11's test (022125a).
  scripts/practice.py is WRITTEN BUT UNCOMMITTED AND NEVER RUN: it seeds
  a made-up site in $XDG_DATA_HOME/pressless-practice, replaces
  publisher._Urllib and insights._own_client with refusing transports,
  makes google_signin.available() false, wraps face.serve with PORT,
  turns SIGTERM into KeyboardInterrupt, then calls the launcher's
  _serve(folder). ruff flags its import order (I001). Still to do: fix
  that; add tests/test_practice.py (port_from's bounds, seed() makes a
  folder the launcher accepts, disarm() leaves no route to GitHub or
  Google); add an executable run.sh at the root with the line
  `PORT=${PORT:-8471}`, then `export PORT`, `cd "$(dirname "$0")"` and
  `exec python3 scripts/practice.py`; run it once and press Publish to
  see it refused; then message LWSM via session_message
  to:"localwebservermanager" (its question: TCP connect or HTTP GET for
  the running light; a GET without the secret gets 403).
  Resolved (2026-10-02, 020ceab): run.sh and scripts/practice.py
  committed with tests/test_practice.py. The refusing transports follow
  each seam's contract (OSError for no answer, plus wait/now), and the
  updater is disarmed too. Linux only: the made-up key lives in a file,
  which credentials refuses on Windows, so main() says so there and the
  tests skip. Run once on port 18471: 403 without the secret, Publish
  refused with "could not reach GitHub", SIGTERM exit 0.
  **Layman:** A test copy of Pressless with made-up writing that a developer can start from the source code, which never publishes anything or reaches Google.
  Kind: feature.
  Source: LocalWebServerManager session request 2026-10-02; user chose the practice copy the same day.
  Lanes: Launcher, Face.

- ✅ [PRESS-0206] **Choose a different Google site without signing in again.**
  Today, once visitor numbers are set up, google_setup._show offers only
  "Sign in again" and "Turn off visitor numbers", so changing site means
  a full Google sign-in. Every part needed already exists in
  src/pressless/google_setup.py: read the stored refresh token
  (credentials.read), get an access token (google_signin.access_token),
  list properties (google_signin.properties), and fill state.pending so
  the existing picker and _choose run unchanged. Ships in 0.7.1 with
  PRESS-0201, by the user's choice 2026-10-02. Check the picker on the
  Windows box in Edge, Chrome and Firefox before signing 0.7.1.
  Afterwards record the new route in the PRESS-0122 spec as code that
  already exists (rule 14's code-exists exception, no gate).
  Resolved (2026-10-02, 21f5497): POST /setup/google/sites fills the
  pending list from the stored sign-in; PRESS-0122 § 4.2 records it (no
  gate, code-exists). Windows box picker check in Edge, Chrome and
  Firefox is part of the 0.7.1 hand checks (PRESS-0133).
  **Layman:** A "Choose a different site" button in Settings, Visitor numbers, lists your sites again using the permission Pressless already keeps.
  Kind: feature.
  Source: user request 2026-10-02, after the 0.7.0 hand checks; user chose it for 0.7.1.
  Lanes: Face.

- ✅ [PRESS-0207] **Settings names visitor numbers once they are set up.**
  Settings ends with "Optional: see how many people read your site"
  whatever the state, so with visitor numbers set up the only way in to
  Choose a different site reads like an invitation. The user looked for
  a Visitor numbers entry and did not find it. Where google_account is
  set, word it as the current state (e.g. "Visitor numbers: change site
  or turn off").
  Resolved (2026-10-02): with google_account set, Settings and the
  done page link to /setup/google as "Visitor numbers are on: change
  the site or turn them off"; otherwise the optional offer is unchanged.
  PRESS-0122 § 4.5 still holds (same link target). Test in
  tests/test_google_setup.py.
  **Layman:** Once visitor numbers are on, Settings says so and links to changing or turning them off, instead of an invitation that reads like a first-time offer.
  Kind: ux.
  Source: user hand check 2026-10-02 (0.7.1, Firefox).
  Lanes: Face.

- ✅ [PRESS-0208] **The practice copy exits 0 on SIGTERM.**
  LWSM reports exit status -2 and a KeyboardInterrupt traceback ending
  in scripts/practice.py's _stop when it sends SIGTERM to the process
  group. A run by hand on 2026-10-02 exited 0, so the signal's timing
  matters: reproduce first. Not blocking; LWSM only logs the code.
  Resolved (2026-10-02): reproduced by signalling the process group
  twice: the second SIGTERM landed during shutdown and escaped as
  KeyboardInterrupt (exit -2). _stop now ignores further SIGTERMs, and
  main treats an interruption that reaches it as a clean stop. Tests in
  tests/test_practice.py. A SIGTERM in the first ~50 ms, before the
  script has loaded, still ends with the default -15.
  **Layman:** When the local web-server manager stops the test copy, it finishes tidily instead of reporting an interruption.
  Kind: fix.
  Source: LocalWebServerManager session message 401, 2026-10-02.
  Lanes: Launcher.

- ✅ [PRESS-0244] **Post an early-access trailer on YouTube, with a donation request.**
  User decision 2026-10-10: post the trailer now, labelled as an
  in-progress app (early access, alpha or beta: Claude's choice of
  term), and re-record it once the app is complete. Make it flashier,
  to today's trailer standards. Add a donation request, with its links
  on screen and in the YouTube description, plus the project page and
  source links.
  State: a first cut exists outside the repository, in the demoreel kit
  the session memory note "Pressless video kit" names (trailer.txt is its
  edit script). Open question for the user: no donation links exist
  anywhere in the repository yet (no FUNDING.yml, none in README), so
  which donation service and address to use. The channel is the user's
  call: the personal channel or a new project channel (YouTube refused
  "Ants Projects Hub" as a name on 2026-10-10).
  Answered (user, 2026-10-12): donations use every sponsor route in the
  FUNDING.yml the user's other projects share (GitHub Sponsors, Patreon,
  a custom tip link). The trailer goes on the user's existing channel for
  all their projects; the Hub website session holds its details.
  Progress (2026-10-12): five demo-data clips and notes.md delivered to
  /mnt/Games/Trailers/incoming/pressless/ for the Hub website session's
  trailer brief. That session builds the video, thumbnail and a
  title/description file in /mnt/Games/Trailers/; the user uploads it.
  Nothing here is owed until that session asks for changes.
  Resolved (2026-10-12): the user uploaded the trailer:
  https://www.youtube.com/watch?v=7rGs9YZk52M (public; oEmbed answers).
  Re-recording once the app is complete stays with the video-kit memory.
  **Layman:** A short video showing Pressless as it is today, labelled as early access, asking viewers to support the project.
  Kind: marketing.
  Source: user-decision-2026-10-10.

- ✅ [PRESS-0245] **Reopening Pressless's start link in the same browser shows a bare Forbidden.**
  Seen on the 0.8.0 Linux run: a GET carrying the spent link token is
  refused with 403 even from the browser already holding the session
  cookie. That is what PRESS-0011 § 4.5 says ("refused ... whatever
  cookie it carries"), so changing it amends that spec and needs its
  gate. Likely shape: a cookie-holding browser is redirected to the
  path; any other gets a short page saying to start Pressless again.
  Reload, Back and a session restore all land on the token URL.
  Decided (user, 2026-10-12): a browser holding the session cookie
  is redirected from the spent token URL to the list; any other
  gets a short page saying to start Pressless again. Amends
  PRESS-0011 section 4.5 through its gate.
  Resolved (2026-10-12, 1359ba8): a spent start link with the session
  cookie redirects to the page with no new cookie; without it, a 403
  saying to start Pressless again. PRESS-0011 amended and gated (loop 7,
  converged). Test: INV-5 in test_face.py, red first; mutation_probe
  3/3 killed. Not yet seen in a real browser.
  **Layman:** If you reload the first page Pressless opened, or go back to it, you get a blank page saying Forbidden instead of your list.
  Kind: ux.
  Source: in-session-2026-10-10 PRESS-0133 0.8.0 hand check.

- ✅ [PRESS-0246] **A carried-over press outcome outlives the change that answers it.**
  PRESS-0235 decision 6 keeps the last press's outcome until the next
  save, and PRESS-0236 opens a failure in a box with OK. Together, a
  refused press opens its box on every page opened afterwards. Seen on
  the 0.8.0 run: "Your journal is off" kept opening after the journal
  was switched on, and a missing-site-folder failure kept opening after
  Settings was saved, because neither is a save. Decide which changes
  forget the outcome (the journal switch, a Settings save at least),
  and whether a box shown once should open again at all. Amends
  PRESS-0235 § 4.4.
  Decided (user, 2026-10-12): the failure box is shown once.
  Pressing OK forgets the outcome, as do a save, switching the
  journal on and saving Settings. Done together with PRESS-0251 as
  one amendment to PRESS-0235 and one review gate.
  Resolved (2026-10-12, dcf7085): OK on the list's and both editors'
  failure boxes posts POST /press/forget; the journal switch and a
  Settings save forget the outcome too. PRESS-0235 amended and gated
  (loop 2, one fixed). Test:
  test_pressing.py::test_ok_and_other_changes_forget_the_outcome, red
  first; mutation_probe 5/5 killed. That a browser posts on OK is not
  yet seen by hand.
  **Layman:** After a publish fails, the same message box pops up on every page, even after you fix what it asked you to fix.
  Kind: ux.
  Source: in-session-2026-10-10 PRESS-0133 0.8.0 hand check.

- ✅ [PRESS-0249] **Drafts can list two entries with the same title and no hint which is which.**
  Seen 2026-10-10 on the 0.8.1 Windows build: publish an entry, edit
  it (a -changes draft that Replaces it), then Undo the press. Drafts
  lists "Windows test entry" twice: the changes copy, and the entry
  the undo took off the site (marked Undone). Both files are right
  and nothing is lost; only the list cannot tell them apart.
  Decided (user, 2026-10-12): reverse PRESS-0015 section 3 decision 9
  (2026-09-21, "neither page says anything about demoted entries").
  Each line says what it is: the later changes, or the entry Undo took
  off the site. Amends PRESS-0015 through its gate before the code.
  Resolved (2026-10-12, 460ffb6): Drafts labels the draft Undo took off
  ("taken off your site by Undo") and the draft whose Replaces names it
  ("your later changes"); a draft a second undo keeps aside drops the
  mark. PRESS-0015 amended and gated (loop 5, two fixed). Tests:
  test_editor.py::test_the_list_says_which_draft_undo_took_off and
  INV-13's new assertion, red first; mutation_probe 3/3 killed. Not yet
  seen in a real browser.
  **Layman:** After an undo, Drafts can show the same entry name twice; each line should say whether it is your later changes or the version taken off your site.
  Kind: ux.
  Source: in-session-2026-10-10 PRESS-0133 Windows round.

- ✅ [PRESS-0251] **After a failed press, its failure box reopens on every page until the next save.**
  Seen 2026-10-10 on the 0.8.1 Windows build, and the same on Linux by
  the code: PRESS-0235 4.5 shows a press outcome's failure on every
  page until forget, which a save calls. PRESS-0236 made that failure a
  box with OK, and OK only closes it in the page, so the list, the
  editors and Settings each reopen it. Nothing is lost on disk.
  Deciding whether OK should forget the outcome amends PRESS-0235 4.5.
  Decided (user, 2026-10-12): OK forgets the outcome, so the box
  is shown once. Done together with PRESS-0246.
  Resolved (2026-10-12, dcf7085) with PRESS-0246: OK now forgets the
  outcome, so the box does not come back.
  **Layman:** When publishing fails, the message box keeps coming back on every page, even after you press OK, until you save something.
  Kind: ux.
  Source: in-session-2026-10-10 PRESS-0133 Windows round.

- ✅ [PRESS-0271] **The browser-check script leaves its temp folder in /tmp after every run.**
  scripts/by-hand-browser-checks.py makes its folder with
  tempfile.mkdtemp() and never removes it; 25 had built up on
  2026-10-14 (deleted by hand). /tmp is RAM on the maintainer's
  machine. Remove the folder in main()'s finally, or make it on a disk.
  Fixed 2026-10-15: main() makes the folder with
  tempfile.TemporaryDirectory, so it is removed on the way out, a failed
  run included. Red: one run of the old script left one folder. Green:
  86 passed, none left.
  **Layman:** A test tool leaves a small folder behind each time it runs, in memory-backed storage on this machine.
  Kind: fix.
  Source: in-session-2026-10-14.
  Lanes: scripts.

- ✅ [PRESS-0272] **After "Replace the site on GitHub" is confirmed, the refusal box still reopens and asks for it again.**
  Seen on the 0.9.0 draft. A press over a repository holding a site
  refuses with WouldReplaceASite and offers the replace link. Following
  it and typing the repository's name ends on "Ready to replace your
  site. Now publish again from where you were." Back on the page, the
  same refusal box opens again, still saying "choose Replace the site on
  GitHub below", so it reads as if the confirmation did not take. OK
  closes it and the next press replaces the site as it should.
  Cause: pressing.forget() runs on a save, OK on the box, the journal
  switch and a Settings save (PRESS-0235 decision 6). The replace
  confirmation is not one of them, though it answers this outcome.
  Present since PRESS-0235 (0.8.0), so 0.8.3 has it too.
  Fix: the replace confirmation forgets the carried outcome, as a
  Settings save does; a test presses into WouldReplaceASite, confirms,
  and reads /press back empty.
  Resolved (2026-10-15): the replace confirmation calls
  pressing.forget() once it has saved.
  test_confirming_the_replace_forgets_the_refusal presses into
  WouldReplaceASite, confirms, and reads the record back empty; red
  before the fix on its own assertion. Ships in 0.9.1.
  **Layman:** After you agree to replace the old site, Pressless still shows the warning telling you to replace it.
  Kind: fix.
  Source: hand-check-2026-10-15 0.9.0 draft, Windows box.
  Lanes: Face, Publishing.

- ✅ [PRESS-0277] **The leak sweep can check a named file outside the tree, such as a review packet.**
  scripts/local-ci.sh --docs sweeps the tree, commits and refs. A
  review packet sits outside the tree, so on 2026-10-16 it was swept by
  hand with the machine-local leakPatterns key alone, missing the
  script's own pattern. A --sweep FILE option would run the script's
  whole pattern over named files, so the pattern stays in one place.
  2026-10-22: ./scripts/local-ci.sh --sweep FILE... runs the whole
  pattern over named files; tests/test_local_ci.py locks it, and
  docs/working-here.md says to use it for a review packet.
  **Layman:** Before a review, Claude can check that nothing in the reviewers' notes names the writer, in one step.
  Kind: chore.
  Source: in-session-2026-10-16 PRESS-0197 review.

- ✅ [PRESS-0291] **A site can be removed from the Sites screen.**
  Left out of PRESS-0223 (docs/specs/PRESS-0223-several-sites.md section
  9). Today a site made by mistake stays in the list. Removing one should
  keep a copy first, as the bin does for an entry, and never remove the
  site that is open.
  2026-11-01: no spec, one subsystem. The copy is a site file, not a
  folder in a bin, because the Sites screen can already open one. A
  keyring entry for the removed site stays, as the file cannot hold it;
  a later site given the same number writes over it at setup. 5 hand
  mutations caught.
  **Layman:** A website you no longer want can be taken off the list of sites.
  Kind: feature.
  Source: PRESS-0223-spec-section-9-2026-10-16.

- ✅ [PRESS-0293] **switch_in_place's frame row failed once in Edge on the box, then passed.**
  2026-10-19, on the 0.10.0 release commit (bdb0476), Edge 155 on the
  box: "PRESS-0285 INV-2: code typed in the box shows in the frame at
  once" failed with back=True, and INV-3 failed after it. The saved copy
  held "Added in code too", so the save landed. The frame did not show
  it within the row's 50 x 100 ms wait. A rerun of Edge alone gave
  120/120. The app saves before it sets frame.src (page_editor.py, the
  switch handler), so the likely cause is a slow frame load. Fix: wait
  for the frame's load after the switch, not a fixed count.
  2026-10-22, 4ef2a26: the check now waits up to 15 s for the
  paragraph itself. With every preview load held 7 s, the old check
  failed INV-2 and INV-3 as on the box, and the new one passes.
  **Layman:** One browser check sometimes fails on the Windows box by chance, though nothing is wrong with Pressless.
  Kind: test.
  Source: found-while-releasing-0.10.0-2026-10-19.

- ✅ [PRESS-0294] **Import's Report in words anyone can read.**
  Found in PRESS-0125's hand run, 2026-10-22. The Report shows lines
  such as "harbour-at-dawn: the class attribute of <img>." and "a <li>,
  its words kept." A general user cannot act on either. Decide which
  dropped details are worth a line at all (a class attribute changes
  nothing they see), and say the rest in plain words: "a heading", "a
  list", "a picture's description". The Report's lines come from
  PRESS-0007's Dropped rows, which the maintainer's run shares, so the
  wording change reaches both. Decided by the user 2026-10-22: after
  PRESS-0125's release, not before.
  2026-10-22, from the 0.10.1 box round: Import's step 2 says "1 pages"
  (words.py import.media.counts has no singular). Fix it with this
  item's wording pass.
  Shipped 2026-10-23 in dc836c7. Every Report line reworded; an entry's
  unread attributes and styles are one line each, every one still named
  (PRESS-0007 §4.3); counts take the singular for one, the "1 pages" on
  step 2 included. Archive tests ran against the real export.
  **Layman:** After bringing a WordPress site in, the list of what changed should make sense to someone who has never seen web code.
  Kind: ux.
  Source: user-decision-2026-10-22 PRESS-0125 hand run.
  Lanes: Import.

- ✅ [PRESS-0295] **Import's two runs share their write steps, and bring_in reads as named steps.**
  The Import anyone runs (bring_in) and the maintainer's run (run)
  each held their own copy of the code that writes entries and comments,
  turns a failed write into a message naming what failed, and counts the
  Report's entries. Each is now one helper both call. bring_in's file
  sorting, menu targets, dropped list and other-types count are named
  helpers too. Three tests now pin the stop messages and the rollback of
  moved files, green on the code before and after.
  **Layman:** Behind the scenes tidy-up of the WordPress import, so it is easier to change safely; nothing a user sees changes.
  Kind: refactor.
  Source: session-2026-10-23 readability pass.
  Lanes: Import.

- ✅ [PRESS-0334] **Signing in again at /setup/github checks no account name.**
  Found by both cold lanes of PRESS-0231's second review round
  (2026-10-23), outside the change that round gated, so filed here
  rather than fixed.

  PRESS-0231 § 4.4 says `/setup/github` "runs the *signin* step's
  sequence on its own, with the saved store". That sequence holds step 0
  (the `account` box) and step 3's check that `login` matches it, and
  § 3 decision 7 says a sign-in to any other account is refused and
  nothing is stored. INV-14 scopes the check to first run. The page has
  no `account` field, so the spec does not say what it compares against.

  The code: `github_setup._page` stores the refresh token without
  calling `github_signin.login`, so a sign-in to another account
  replaces a working secret with one that cannot reach the repository.

  Recommended fix: compare `login` with the owner in Settings'
  `repository`, refuse a mismatch with a `Hint` naming both, store
  nothing; amend § 4.4 and § 3 decision 7 to say so, and add a test.
  The alternative is to scope decision 7 to first run and record the
  code as it is. The direction is the user's.
  2026-11-01: fixed by asking whether the sign-in can write
  (`publisher.can_push`), not by the recommended owner comparison, which
  would refuse an organisation's repository. PRESS-0231 §§ 3 and 4.4
  amended. The user may overturn it; not run against real GitHub.
  **Layman:** If someone signs in again from Settings while their browser is signed in to a different GitHub account, Pressless keeps that sign-in, and publishing then fails.
  Kind: review-fix.
  Source: review-contract PRESS-0231 row 2, 2026-10-23.
  Lanes: Setup, Publisher.

- ✅ [PRESS-0348] **Tune the gate's speed, here and on GitHub, by local-gate.md § 9.**
  ci_report (2026-11-06) found no problems. It found a slowing gate, still
  far inside its 20-minute limit, and *-latest runners. Fixed: two
  editor race tests waited on real one-second timers; their harness now
  runs timers fifty times faster. Next: pip's download cache on GitHub.
  The *-latest advice binds only a warm-container parity leg (§ 9,
  condition 1), and this project has none.
  2026-11-06: the race tests' first speed-up flaked on GitHub's Windows
  runner (run 42177006063); a703604 keeps the harness's pauses on real
  time, and CI is green. pip cache, Install step: before, Linux 6-12 s
  and Windows 19-41 s over eight runs. With a cache hit, Linux 5 s and 7
  s; Windows one hit, 48 s. Left open: judge Windows after a few more
  hits, and drop the cache there if it stays slower.
  2026-11-06: seven more Windows runs (42182354478 to 42193560037),
  each a pip cache hit by its log: Install 13-22 s, against 19-41 s
  before the cache. The 48 s run was an outlier. The cache stays on
  both runners.
  **Layman:** The automatic checks before each push take less time.
  Kind: perf.
  Source: claude-config-request-2026-11-05.

## Milestones

A version number here says WHICH SIGNS OF SUCCESS HOLD, not how many items
are done. `docs/discovery.md` § Signs it is working owns the signs. Each
version heading's intro names its signs, and its own items are its list;
none is kept here.

Up to 0.7.0, Pressless did what the first writer needed: write, publish,
undo, edit the existing pages, photographs and visitor numbers. From 0.8.0
it becomes a full website creator and editor for anyone: start from
nothing (0.8.0), build every page and the menu (0.9.0), change the look and
add any file (0.10.0), bring an existing site in (0.11.0), widen the
visitor figures and add likes (0.12.0), find their way around without
being technical (0.13.0), bring in more kinds of site (0.14.0), and let
an AI helper drive it (0.15.0). 1.0.0 freezes the format; the writer's
language and a tray icon follow in 1.1.0, and music figures in 1.4.0. Every open item sits in a version (user, 2026-11-03).
