# INV-1 to INV-4 and INV-6 to INV-12 for PRESS-0004 (Marks) -- every
# invariant but INV-5. Pure, no fixtures on disk, runs in
# CI. INV-5 is the archive conformance run and lives in test_marks_archive.py
# instead, because it needs a WordPress export that cannot ship in a public
# repository (docs/specs/PRESS-0004-marks.md §7).
#
# Why this exists: docs/specs/PRESS-0004-marks.md is the contract. Each test
# below is named for the invariant it locks, per that spec's §5 and §10.
from __future__ import annotations

import ast
import html.parser
import inspect
import time
from datetime import date

import pytest

import pressless.marks as marks_module
from pressless.marks import (
    MARKS,
    Line,
    Paragraph,
    Photo,
    Quote,
    Span,
    Text,
    Value,
    parse,
    render,
    to_html,
    value_text,
)


def _no_photos(name: str) -> str:
    """A photo_src that fails loudly if a test triggers it unexpectedly.

    Every test below except the photo-specific ones passes bodies with no
    {photo: ...} mark in them, so this proves photo_src was never called.
    """
    raise AssertionError(f"photo_src should not have been called for {name!r}")


def _iter_nodes(obj):
    """Yield every Node reachable from a Document, a Block, or a Node,
    however deeply nested — the shared walk every structural test below
    needs, since Document/Block/Node are unions rather than one tree type
    (spec §4.3)."""
    if isinstance(obj, tuple):
        for item in obj:
            yield from _iter_nodes(item)
    elif isinstance(obj, Quote):
        yield obj
        yield from _iter_nodes(obj.paragraphs)
    elif isinstance(obj, Paragraph):
        for line in obj.lines:
            yield from _iter_nodes(line)
    elif isinstance(obj, Line):
        yield from _iter_nodes(obj.children)
    elif isinstance(obj, Span):
        yield obj
        yield from _iter_nodes(obj.children)
    elif isinstance(obj, (Text, Photo, Value)):
        yield obj


class _AttrCapture(html.parser.HTMLParser):
    """Collects every `src`, `style` and `alt` attribute value a real HTML
    parser sees, so escaping is checked by round-tripping through a parser
    rather than by pinning one entity spelling (§4.6 names no particular
    spelling, only the property that the value cannot break out of its
    attribute)."""

    def __init__(self):
        super().__init__()
        self.srcs: list[str] = []
        self.styles: list[str] = []
        self.alts: list[str] = []
        self.hrefs: list[str] = []

    def handle_starttag(self, tag, attrs):
        attrs_by_name = dict(attrs)
        if "href" in attrs_by_name:
            self.hrefs.append(attrs_by_name["href"])
        if "src" in attrs_by_name:
            self.srcs.append(attrs_by_name["src"])
        if "style" in attrs_by_name:
            self.styles.append(attrs_by_name["style"])
        if "alt" in attrs_by_name:
            self.alts.append(attrs_by_name["alt"])


def _parsed_attrs(html_text: str) -> _AttrCapture:
    parser = _AttrCapture()
    parser.feed(html_text)
    return parser


# --------------------------------------------------------------- INV-1 ----


def test_every_newline_survives():
    """INV-1: every single newline in a paragraph produces exactly one
    <br>; no input collapses two lines into one.

    Breaks when a paragraph rule joins lines, or Line is flattened out of
    the structure (spec §5)."""
    body = "first light over the water\nstill air, no bird sings\nand the tide does not answer"
    doc = parse(body)
    assert len(doc) == 1, f"expected one paragraph block, got {len(doc)}: {doc!r}"
    (para,) = doc
    assert isinstance(para, Paragraph), f"expected a Paragraph, got {para!r}"
    assert len(para.lines) == 3, (
        f"expected 3 Line nodes for 3 newline-separated lines, "
        f"got {len(para.lines)}: {para.lines!r}"
    )

    out = render(body, _no_photos)
    assert out.count("<br>") == 2, (
        f"expected 2 <br> for 3 lines, got {out.count('<br>')} in: {out!r}"
    )
    for line in ("first light over the water", "still air, no bird sings",
                 "and the tide does not answer"):
        assert line in out, f"line {line!r} is missing from the rendered output: {out!r}"


# --------------------------------------------------------------- INV-2 ----


def test_censored_words_and_divider_are_literal():
    """INV-2: a delimiter that does not form a complete mark on its own
    line is rendered as literal text, byte for byte.

    Fixtures are the archive's own censored words and its 35-asterisk
    divider line (spec §5) — not invented prettier ones, because the point
    is that real writing already contains exactly these. Breaks when the
    opener test drops its "not followed by whitespace or its own delimiter"
    clause, or the closer is allowed to be missing.

    The archive's three fixtures alone measure NEITHER adjacency clause —
    measured by mutation 2026-08-25, delete either one and all three still
    render literally, because each is carried by the other clause or by
    having no partner at all. Each clause has two independent halves, a
    space half and an asterisk half, so there are four routes and one
    fixture apiece: '* a*' and '*a *' for the space halves, '*x **' and
    '**x*' for the asterisk ones. The spec's INV-2 names all four."""
    divider = "*" * 35
    for body in ("b**bs", "f*cking", divider, "*x **", "* a*", "*a *"):
        out = render(body, _no_photos)
        assert body in out, f"expected {body!r} preserved literally, got: {out!r}"
        assert "<strong>" not in out and "<em>" not in out, (
            f"unmatched asterisks in {body!r} were turned into a mark: {out!r}"
        )

    # The opener clause decides WHERE the boundary falls rather than whether a
    # mark forms, so its fixture is not a literal one and cannot join the loop
    # above. '**x*' must open at the second asterisk, leaving the first as
    # text; drop the clause and it opens at the first instead, rendering
    # '<p><em>*x</em></p>' — the same tags around different text, which is
    # exactly why an assertion on the tags alone cannot see it (spec §4.5).
    assert render("**x*", _no_photos) == "<p>*<em>x</em></p>", (
        f"the opener adjacency clause did not hold: an asterisk run must not "
        f"open a mark at its first asterisk, got: {render('**x*', _no_photos)!r}"
    )


# --------------------------------------------------------------- INV-3 ----


def test_no_mark_spans_a_newline():
    """INV-3: no mark spans a newline — no Text inside a Span contains
    '\\n', and a mark's opener and closer come from the same Line.

    Not restated as "a Span never contains a Line": Node excludes Line, so
    that form is unconstructible and would pass on any input (spec §5).
    Breaks when scanning runs over the whole body instead of per line —
    which is how a lone asterisk pairs with one three lines down."""
    # A lone opener on the first line of a paragraph and a lone,
    # unrelated-looking closer two lines further down, with ordinary text
    # between them. Both asterisks sit hard against a word (no surrounding
    # space) so each is individually a valid opener/closer attempt by
    # §4.5's adjacency rule -- the only thing standing between them and a
    # wrongly-formed span is the per-line boundary. Whole-body scanning
    # would pair them into one italic span running through the middle
    # line; per-line scanning must not.
    body = (
        "the first line opens a *mark right here\n"
        "the middle line has no asterisk in it at all\n"
        "and this closing line ends with a stray* of its own"
    )
    doc = parse(body)
    nodes = list(_iter_nodes(doc))
    spans = [n for n in nodes if isinstance(n, Span)]
    assert not spans, (
        f"a lone '*' paired across separate lines into a Span: {spans!r}"
    )

    # Positive control: legitimate same-line marks on different lines of
    # one paragraph must still hold — no Text inside either Span carries a
    # newline, and each span's own text is exactly what it wrapped.
    body_with_marks = "**bold on the first line**\n*italic on the second line*"
    doc_with_marks = parse(body_with_marks)
    marked_nodes = list(_iter_nodes(doc_with_marks))
    marked_spans = [n for n in marked_nodes if isinstance(n, Span)]
    assert marked_spans, f"expected same-line marks to parse as Spans: {doc_with_marks!r}"
    for span in marked_spans:
        for inner in _iter_nodes(span.children):
            if isinstance(inner, Text):
                assert "\n" not in inner.value, (
                    f"Text {inner.value!r} inside Span(mark={span.mark!r}) "
                    f"contains a newline"
                )


# --------------------------------------------------------------- INV-4 ----


def test_escaping_text_and_attributes():
    """INV-4: in text, < and > are always escaped and & is escaped only
    where it does not already begin a character reference; in an
    attribute value, & < > " ' are all escaped, an `&` beginning a reference
    in a caption or address excepted (§4.6).

    Breaks when one escape helper is used for both contexts (spec §5)."""
    # Text context, first half: < and > are always escaped, even where
    # they came from stray editor markup rather than deliberate HTML.
    stray_tag = render('a stray <span id="selectionBoundary_42"> tag', _no_photos)
    assert "<span" not in stray_tag, f"a literal '<' reached the output unescaped: {stray_tag!r}"
    assert "&lt;span" in stray_tag, f"expected '<' escaped to '&lt;': {stray_tag!r}"
    assert "&gt;" in stray_tag, f"expected '>' escaped to '&gt;': {stray_tag!r}"

    # Text context, second half: & is left alone where it already begins a
    # character reference (the archive's own entities), and escaped where
    # it does not (a bare &).
    for entity in ("&nbsp;", "&apos;", "&amp;"):
        out = render(f"an existing {entity} entity", _no_photos)
        assert entity in out, (
            f"an existing character reference {entity!r} was altered: {out!r}"
        )
        assert f"&amp;{entity[1:]}" not in out, (
            f"an existing character reference {entity!r} was re-escaped: {out!r}"
        )

    bare_amp = render("salt & light", _no_photos)
    assert "salt &amp; light" in bare_amp, (
        f"a bare '&' that does not begin a character reference must be "
        f"escaped to '&amp;': {bare_amp!r}"
    )

    # Attribute-value context: strict, unconditional escaping of & < > " '.
    # Round-tripped through a real HTML parser rather than pinned to one
    # entity spelling, so the check is "cannot break out of the attribute
    # and decodes back to the original value" rather than "produces this
    # exact string".
    malicious = 'x.jpg"><script>alert(1)</script><img src=x'
    photo_html = render("{photo: whatever.jpg}", lambda name: malicious)
    assert "<script>" not in photo_html, (
        f"an unescaped attribute value broke out of its tag: {photo_html!r}"
    )
    parsed = _parsed_attrs(photo_html)
    assert parsed.srcs == [malicious], (
        f"expected the img src to decode back to {malicious!r} once escaped "
        f"and reparsed, got {parsed.srcs!r} from: {photo_html!r}"
    )

    # Three of the five are all the fixture above carries, and the other
    # two need their own observers because a parser cannot see either.
    # A bare '&' followed by a space is not a character reference, so
    # escaped and unescaped output decode to the same string; and both
    # attribute writers emit double quotes, so a raw "'" inside one is
    # well formed and decodes back to itself.

    # '&': the fixture has to carry something a parser would decode. 'a&copy b'
    # begins no reference, as it lacks the ';', so the '&' is escaped and it
    # reaches alt as typed; unescaped, a parser decodes it to 'a\u00a9 b'.
    entity_caption = render("{photo: a.jpg | a&copy b}", lambda n: n)
    assert _parsed_attrs(entity_caption).alts == ["a&copy b"], (
        f"a bare '&' in a caption must be escaped in alt; unescaped, the "
        f"parser decodes it: {entity_caption!r}"
    )

    # "'": unobservable through a parser for good, so this asserts on the
    # bytes. photo_src alone feeds src, and this photo has no caption, so
    # there is no figcaption where the text rule — which does not escape
    # an apostrophe — could account for a raw one.
    apostrophe = render("{photo: whatever.jpg}", lambda name: "it's.jpg")
    assert "&#39;" in apostrophe, (
        f"an apostrophe in an attribute value must be escaped: {apostrophe!r}"
    )
    assert "it's" not in apostrophe, (
        f"a raw apostrophe reached an attribute value unescaped: {apostrophe!r}"
    )


# --------------------------------------------------------------- INV-6 ----


def test_every_table_row_parses():
    """INV-6, first half: every row in MARKS parses — its example yields
    a structure whose mark field is that row's name.

    Breaks when a mark is added to the scanner without a row, which is
    exactly what would leave the cheat sheet teaching something that does
    not work (spec §5)."""
    assert MARKS, "MARKS is empty — nothing for this test, or the cheat sheet, to show"
    for row in MARKS:
        doc = parse(row.example)
        found = [
            n for n in _iter_nodes(doc)
            if isinstance(n, (Span, Photo, Quote, Value)) and n.mark == row.name
        ]
        assert found, (
            f"row {row.name!r}'s own example {row.example!r} did not parse "
            f"to a node carrying mark={row.name!r}; parsed as: {doc!r}"
        )


def test_no_mark_outside_the_table():
    """INV-6, second half: to_html compares against no mark name at all —
    walking the module's AST, it holds no delimiter literal and no branch
    on a mark name, because it calls row.render.

    This is the falsifiable half: carrying the HTML as a template string
    instead of a callable would force to_html to special-case rows a
    template cannot express, which is the hidden second table this
    design exists to prevent (spec §4.2, §5)."""
    source = inspect.getsource(marks_module)
    tree = ast.parse(source)
    to_html_node = next(
        (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "to_html"),
        None,
    )
    assert to_html_node is not None, "marks.py defines no to_html function"

    literals = {
        n.value for n in ast.walk(to_html_node)
        if isinstance(n, ast.Constant) and isinstance(n.value, str)
    }
    mark_names = {row.name for row in MARKS}
    delimiters = {row.opens for row in MARKS} | {row.closes for row in MARKS if row.closes}

    hit_names = literals & mark_names
    assert not hit_names, (
        f"to_html contains the literal mark name(s) {hit_names!r} — it must "
        f"dispatch through row.render rather than branch on a name"
    )
    hit_delims = literals & delimiters
    assert not hit_delims, (
        f"to_html contains the literal delimiter(s) {hit_delims!r} — "
        f"delimiters belong only to MARKS[*].opens / .closes"
    )

    calls_a_render_attr = any(
        isinstance(n, ast.Attribute) and n.attr == "render"
        for n in ast.walk(to_html_node)
    )
    assert calls_a_render_attr, (
        "to_html never references a row's .render — INV-6 requires "
        "dispatch through MARKS, not a hidden second table"
    )


# --------------------------------------------------------------- INV-7 ----


# INV-7 is an ALLOWLIST, and that is the whole of it. A denylist of seven
# names let `http`, `ssl`, `ftplib`, `smtplib`, `httpx`, `xmlrpc`,
# `webbrowser`, `shutil`, `tempfile`, `glob` and `zipfile` all through -- so
# `import http.client` FAILED in settings.py, which is allowed `os`, and
# PASSED in the module INV-7 exists to keep off the network (PRESS-0110). A
# list of what may not be imported can only ever be as long as the last
# person's imagination; a list of what may is closed by construction.
#
# Add a name here only for a module that cannot reach a disk or a network,
# and say which computation needs it. Everything here is pure: text, types
# and data structures.
_ALLOWED_TOP_LEVEL_IMPORTS = {
    "__future__",   # the annotations import every module in this project has
    "re",           # the scanner
    "collections",  # collections.abc.Callable, for the row's render
    "dataclasses",  # the MARKS row type
    "typing",       # annotations the row type needs at runtime
    "enum",         # a closed set of mark kinds, if one is ever wanted
    "functools",    # caching a compiled pattern
    "itertools",    # pure iteration
    "string",       # character classes
    "textwrap",     # pure text shaping
    "unicodedata",  # character properties, for the rainbow row
    "html",         # html.escape -- §4.6's escaping rule
    "math",         # pure arithmetic
    "datetime",     # the date type and date.fromisoformat, for a value row's sum
}

# `open` needs no import, so the import rule alone cannot catch INV-7's own
# stated breach. Nor can a walk that matches a bare name: `builtins.open(...)`
# is an Attribute and `__import__("pathlib")` is a different name entirely,
# and both passed the old walk (PRESS-0110). Spelling is what is matched, so
# an attribute reaches this by its final component.
# By ANY spelling: these do the same thing however they are reached, and
# `builtins.open(...)` is the case the old bare-name walk let through.
_FORBIDDEN_BY_ANY_SPELLING = {"open", "__import__", "import_module",
                              # PRESS-0123 INV-3: Marks reads no clock; the
                              # Builder hands `today` in. By any spelling,
                              # so `date.today()` is caught.
                              "today", "now", "utcnow"}

# By bare name ONLY. These are builtins, and the same word is a perfectly
# innocent method elsewhere -- `re.compile` is the reason this split exists,
# and matching it by spelling failed marks.py on its own scanner.
_FORBIDDEN_BUILTIN_NAMES = {"eval", "exec", "compile"}

# The back door round the split above: reached through `builtins`, a bare
# name becomes an attribute and stops matching. Neither name is importable
# under the allowlist, so a mention of either is already a breach.
_FORBIDDEN_IDENTIFIERS = {"builtins", "__builtins__"}


def _called_spelling(node: ast.Call) -> str:
    """How this call names the thing it calls, as one word.

    `open(...)` and `builtins.open(...)` both answer "open"; the module a
    call is reached through does not change what it does.
    """
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def test_marks_is_pure():
    """INV-7: marks.py reaches no disk and no network. It imports only
    modules that can do neither, no other pressless module, and calls no
    builtin that opens a file or loads code -- `open` needs no import, so
    the import walk alone cannot catch the breach INV-7 names.

    Walks the module's AST rather than grepping its text (spec §5). Reads
    the module's *source* via inspect.getsource — that read is done here,
    by the test, not by marks.py itself, which is exactly what rule 3
    (docs/design.md § What may depend on what) requires: it takes text and
    returns a structure, and nothing about proving that may itself touch a
    disk from inside marks.py.

    Breaks when marks.py imports anything outside the allowlist above, or
    calls open, __import__ or import_module by any spelling, the builtins
    eval, exec or compile by name, or reaches builtins as an attribute."""
    source = inspect.getsource(marks_module)
    tree = ast.parse(source)

    imported_top_level = set()
    relative_imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported_top_level.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                relative_imports.append(node)
            elif node.module:
                imported_top_level.add(node.module.split(".")[0])

    forbidden = imported_top_level - _ALLOWED_TOP_LEVEL_IMPORTS
    assert not forbidden, (
        f"marks.py imports {sorted(forbidden)!r}, which is not on INV-7's "
        f"allowlist. Rule 3 lets it reach neither a disk, a network nor "
        f"another pressless module — add the name to "
        f"_ALLOWED_TOP_LEVEL_IMPORTS only if it can do none of those"
    )
    assert not relative_imports, (
        f"marks.py has {len(relative_imports)} relative import(s), which "
        f"can only name a sibling pressless module — rule 3 forbids depending "
        f"on one"
    )

    forbidden_calls = sorted({
        f"{_called_spelling(node)} (line {node.lineno})"
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and (
            _called_spelling(node) in _FORBIDDEN_BY_ANY_SPELLING
            or (
                isinstance(node.func, ast.Name)
                and node.func.id in _FORBIDDEN_BUILTIN_NAMES
            )
        )
    })
    assert not forbidden_calls, (
        f"marks.py calls {forbidden_calls!r} — it must never open a file or "
        f"load code, and neither needs an import to reach"
    )

    reached_builtins = sorted({
        f"{node.id} (line {node.lineno})"
        for node in ast.walk(tree)
        if isinstance(node, ast.Name) and node.id in _FORBIDDEN_IDENTIFIERS
    })
    assert not reached_builtins, (
        f"marks.py names {reached_builtins!r}, which reaches every builtin "
        f"as an attribute and so walks round the rule above"
    )


# --------------------------------------------------------------- INV-8 ----


def test_colour_argument_cannot_carry_css():
    """INV-8: a colour argument reaches the style attribute only after
    matching ^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$ in full; a named colour
    reaches it only as one of the two fixed var(--…) strings.

    The FULL MATCH is the invariant, not the anchors. The comparison is
    re.fullmatch, so stripping ^ and $ from the pattern still refuses
    '#c0453a;background:url(…)' -- measured by mutation probe, which
    survived. What would admit the payload is comparing with re.search
    against a pattern that is not anchored, and the refuting case below
    executes that difference (spec §5, INV-8)."""
    valid3 = _parsed_attrs(render("{#c0a}word{/}", _no_photos))
    assert valid3.styles == ["color:#c0a"], (
        f"a valid 3-digit hex colour did not render as expected: {valid3.styles!r}"
    )

    valid6 = _parsed_attrs(render("{#c0453a}word{/}", _no_photos))
    assert valid6.styles == ["color:#c0453a"], (
        f"a valid 6-digit hex colour did not render as expected: {valid6.styles!r}"
    )

    # The refuting case: a colour-shaped prefix followed by CSS that has no
    # business being there. If the argument were compared with anything less
    # than a full-string match, this reaches style= carrying the payload.
    payload = "{#c0453a;background:url(javascript:alert(1))}word{/}"
    attacked = _parsed_attrs(render(payload, _no_photos))
    assert not attacked.styles, (
        f"an unanchored colour argument let a CSS payload reach style=: "
        f"{attacked.styles!r} from input {payload!r}"
    )

    accent = _parsed_attrs(render("{accent}word{/}", _no_photos))
    assert accent.styles == ["color:var(--accent)"], (
        f"a named colour must render only as the fixed var(--accent) "
        f"string, got: {accent.styles!r}"
    )

    muted = _parsed_attrs(render("{muted}word{/}", _no_photos))
    assert muted.styles == ["color:var(--muted)"], (
        f"a named colour must render only as the fixed var(--muted) "
        f"string, got: {muted.styles!r}"
    )


# ------------------------------------------------------------ PRESS-0054 ----


def _html(text: str) -> str:
    return marks_module.to_html(parse(text), _no_photos)


def test_an_ordinary_brace_does_not_kill_a_colour_mark():
    """PRESS-0054: depth was counted on the closer's FIRST CHARACTER, which
    is '{'. So any brace in the writer's own words incremented the depth,
    the real {/} was consumed as a decrement, and the whole line fell out as
    literal -- the colour silently gone from the published page.

    §4.5 says a nested {...} OPENER increments the counter, which is what it
    does now.

    Breaks when an implementer counts the character rather than the opener.
    Nothing raises and nothing looks wrong; the writer just loses a colour
    for typing a brace.
    """
    out = _html("{accent}the set {x} of things{/}")

    assert "<span" in out, (
        f"a brace inside the mark killed it and the line came out literal: "
        f"{out!r}"
    )
    assert "{x}" in out, (
        f"the writer's own brace did not survive into the output: {out!r}"
    )
    assert "{accent}" not in out and "{/}" not in out, (
        f"the mark's own delimiters leaked into the output: {out!r}"
    )


def test_brace_marks_still_nest_inside_one_another():
    """PRESS-0054's counter-case. The scanning section names
    '{accent}{muted}x{/}{/}' as nesting it must accept, so the depth counter
    has to fire on EVERY brace mark's opener and not only the row being
    closed.

    Breaks when an implementer narrows the count to this row's own opener:
    the inner mark's {/} is then taken as the outer one's closer, and the
    outer span ends early.
    """
    nested = _html("{accent}{muted}x{/}{/}")
    assert nested.count("<span") == 2, (
        f"two nested colour marks did not both survive: {nested!r}"
    )

    # The same, with the argument-bearing colour row as the inner mark.
    mixed = _html("{accent}a {#ff0000}red{/} b{/}")
    assert mixed.count("<span") == 2 and "#ff0000" in mixed, (
        f"a hex colour nested inside accent did not survive: {mixed!r}"
    )


def test_a_deeply_nested_line_degrades_to_literal_rather_than_raising():
    """PRESS-0054: _scan recursed once per nesting level with no bound, so a
    few kilobytes of openers on one line raised an uncaught RecursionError.

    §6 promises literal text for malformed input and names photo_src as the
    only thing that raises, so a crash breaks the contract twice over. Past
    the bound the rest of the line is literal, which is the degradation the
    module already documents.

    Measured before the fix: 700 levels raised. Breaks when an implementer
    removes the bound, which no ordinary input reaches.
    """
    deep = "{accent}" * 700 + "x" + "{/}" * 700

    out = _html(deep)  # the assertion is that this returns at all

    assert "x" in out, f"the line's own text was lost entirely: {out[:120]!r}"


def test_an_unclosable_line_does_not_take_quadratic_time():
    """PRESS-0054: _closes_at scanned to end of line at every position where
    an opener matched and no closer existed. The asterisk family is
    short-circuited by its adjacency guards; the brace marks had none.

    Measured before the fix: 4000 openers took 8.2s and the cost quadrupled
    each time the input doubled. It is now checked once whether the closer
    occurs at all.

    The bound is deliberately loose -- this ran in well under a tenth of a
    second here, so it catches the defect returning without failing on a
    slow or loaded machine.
    """
    line = "{accent}a" * 4000

    started = time.monotonic()
    _html(line)
    elapsed = time.monotonic() - started

    assert elapsed < 3.0, (
        f"an unclosable line of {len(line)} characters took {elapsed:.1f}s; "
        f"before this fix it was 8.2s and quadratic in the line's length"
    )


def test_a_line_whose_closer_cannot_close_does_not_take_quadratic_time():
    """PRESS-0162 (review-code L3.2): PRESS-0054's short-circuit fires only
    where no closer occurs at all. One closer that can close nothing -- here
    preceded by a space -- let every opener walk the rest of the line.

    Measured before the fix: 18 KB took 9.7s and quadrupled as the line
    doubled; after it, 0.03s. The bound is as loose as PRESS-0054's.
    """
    line = "{accent}x" * 2000 + " {/}"

    started = time.monotonic()
    _html(line)
    elapsed = time.monotonic() - started

    assert elapsed < 3.0, (
        f"a line of {len(line)} characters whose one closer cannot close took "
        f"{elapsed:.1f}s; before this fix it was 9.7s and quadratic"
    )


# ------------------------------------------------------------ PRESS-0070 ----


def test_rainbow_leaves_a_character_reference_intact():
    """PRESS-0070 item 1: _rainbow calls _escape_text one character at a
    time, so the multi-character lookahead _CHAR_REF_OR_AMP needs in order
    to recognise an existing reference never gets to run --
    {rainbow}A&nbsp;B{/} escapes the '&' on its own and lets 'nbsp;' through
    as separate literal characters, so the browser shows a literal
    '&nbsp;' instead of a non-breaking space. INV-4 and spec §4.6 say an
    existing character reference is left alone, unconditionally; that rule
    names no carve-out for {rainbow}.

    Breaks when a per-character escape or wrap replaces the walk that
    treats a character reference as one unit. The failure raises nothing
    and produces no malformed HTML -- only the entity's own meaning is
    lost, which is why the archive conformance run (INV-5) cannot see it:
    {rainbow} is not in the raw-text archive at all.
    """
    entity_run = render("{rainbow}A&nbsp;B{/}", _no_photos)
    assert "&nbsp;" in entity_run, (
        f"an existing character reference inside {{rainbow}} must survive "
        f"as one unbroken unit so the browser renders it as an entity "
        f"rather than as separated literal characters; expected the "
        f"substring '&nbsp;' somewhere in the output, got: {entity_run!r}"
    )
    assert "&amp;nbsp;" not in entity_run, (
        f"the reference was re-escaped rather than dropped mid-entity, "
        f"which is the other way this same rule breaks: {entity_run!r}"
    )

    # A NUMERIC reference exercises §4.6's grammar rather than one known
    # entity name: a walk that recognises only '&nbsp;' passes every
    # assertion above, measured by mutation probe 2026-09-04.
    numeric_run = render("{rainbow}A&#8217;B{/}", _no_photos)
    assert "&#8217;" in numeric_run, (
        f"a numeric character reference must survive as one unit too, or "
        f"the walk is pinned to a list of entity names rather than to "
        f"§4.6's grammar; got: {numeric_run!r}"
    )

    # A bare '&' inside {rainbow} is not a character reference and must
    # still be escaped -- the fix must stop treating every '&' alike, not
    # stop escaping altogether.
    bare_amp = render("{rainbow}A & B{/}", _no_photos)
    assert "&amp;" in bare_amp, (
        f"a bare '&' inside {{rainbow}} (not part of a character "
        f"reference) must still be escaped per INV-4; expected '&amp;' "
        f"in the output, got: {bare_amp!r}"
    )


# ------------------------------------------------------------ PRESS-0131 ----


def test_rainbow_whitespace_unit_is_bare_and_does_not_advance_the_index():
    """PRESS-0131: spec §4.2 -- a rainbow unit that is a single whitespace
    character is emitted bare, with no span wrapper, and does not advance
    `N`, the per-unit index that numbers every OTHER unit in the run.

    Both halves have to be checked, and a fix for one can leave the other
    broken: an implementation that stops wrapping whitespace but still
    increments `index` for it satisfies "bare" while every unit after the
    whitespace carries an index one higher than it should.

    '{rainbow}A B{/}' holds three units: 'A', a single space, and 'B'.
    'A' takes index 0. The space must reach the output as a literal
    character with no span around it. 'B' must then carry index 1 -- the
    index it would have carried had the space never been counted -- not 2.

    Breaks when the `unit.isspace()` branch either wraps its unit in a
    span (breaking "bare") or still runs `index += 1` before continuing
    (breaking "does not advance").
    """
    out = render("{rainbow}A B{/}", _no_photos)

    first_span = '<span class="mk-rainbow" style="--mk-i:0">A</span>'
    assert first_span in out, (
        f"expected the run's first unit 'A' to carry index 0, "
        f"got: {out!r}"
    )

    # (a) the whitespace unit is emitted bare -- a literal space sitting
    # directly between the two spans, with no span wrapper of its own.
    assert f"{first_span} <span" in out, (
        f"a single whitespace unit inside a rainbow run must be emitted "
        f"bare, with no span wrapper around it -- expected {first_span!r} "
        f"followed by a literal space and the next span, got: {out!r}"
    )

    # (b) the whitespace unit does not advance the index -- 'B' is the
    # second NON-whitespace unit, so it carries index 1, not 2.
    second_span = '<span class="mk-rainbow" style="--mk-i:1">B</span>'
    assert second_span in out, (
        f"the unit after a bare whitespace unit must carry the index it "
        f"would have carried had the whitespace not been counted (1, not "
        f"2 -- 'B' is only the second non-whitespace unit) -- expected "
        f"{second_span!r} in the output, got: {out!r}"
    )
    assert "--mk-i:2" not in out, (
        f"this fixture holds only two non-whitespace units ('A' and 'B'), "
        f"so no index above 1 may appear; an index of 2 means the "
        f"whitespace unit consumed an index slot of its own: {out!r}"
    )

    # The rule names "a single whitespace character", not "a single space" --
    # it is `unit.isspace()` that makes that true of a tab as well as a
    # space. A predicate narrowed to `unit == " "` passes every assertion
    # above and still sends a tab down the wrap-and-advance path: measured
    # by mutation probe 2026-09-21, which killed every other route into
    # this rule and survived exactly this one.
    tab_run = render("{rainbow}A\tB{/}", _no_photos)
    assert f"{first_span}\t<span" in tab_run, (
        f"a single TAB unit inside a rainbow run must be emitted bare too "
        f"-- the rule is 'a single whitespace character', not 'a single "
        f"space' -- expected {first_span!r} followed by a literal tab and "
        f"the next span, got: {tab_run!r}"
    )
    assert second_span in tab_run, (
        f"the unit after a bare tab must carry the index it would have "
        f"carried had the tab not been counted (1, not 2 -- 'B' is only "
        f"the second non-whitespace unit) -- expected {second_span!r} in "
        f"the output, got: {tab_run!r}"
    )
    assert "--mk-i:2" not in tab_run, (
        f"this fixture holds only two non-whitespace units ('A' and 'B'), "
        f"so no index above 1 may appear; an index of 2 means the tab "
        f"consumed an index slot of its own: {tab_run!r}"
    )


# --------------------------------------------------------------- INV-9 ----


def test_photo_name_cannot_escape_its_folder():
    """INV-9: a photograph's name reaches photo_src only after matching
    §4.2's grammar in full — one plain file name, with no separator, no
    colon, no control character, not `.` or `..`, and not empty.

    Breaks when the argument split is taken for the whole grammar, which
    is how `../../etc/passwd` reaches the caller's file world. The name is
    handed to photo_src BEFORE any escaping, so INV-4 cannot defend this
    boundary and the grammar is what does (spec §5, trust boundary).

    The grammar is at least as strict as PRESS-0006's INV-11, which
    governs where the original is kept: a name Marks accepts must be one
    photograph_path_for accepts, or a mark could be written that no Store
    call could ever resolve.
    """
    handed: list[str] = []

    def record(name: str) -> str:
        handed.append(name)
        return name

    refused = (
        "../../etc/passwd",
        "..\\..\\windows",
        "/etc/passwd",
        "sub/dir.jpg",
        "back\\slash.jpg",
        "C:photo.jpg",
        "http://example.invalid/x.jpg",
        "..",
        ".",
        "   ",
        "null\x00byte.jpg",
        # PRESS-0006 decision 10's names, which the Store refuses (PRESS-0164).
        "a?.jpg",
        "a*.jpg",
        "dot.jpg.",
        "dot.jpg. ",
        "a. | a caption",
        "nul .jpg",
        "nul.tar.gz",
        "COM1.jpg",
        "com\u00b9.jpg",
        "conin$.jpg",
    )
    for name in refused:
        out = render(f"{{photo: {name}}}", record)
        assert "<figure" not in out, (
            f"{name!r} formed a photograph mark; §4.2's grammar refuses it, "
            f"so the line must stay literal text: {out!r}"
        )
    assert handed == [], (
        f"photo_src was called with {handed!r} — a name outside the grammar "
        f"must never reach the caller's file world, which is the whole of "
        f"INV-9"
    )

    # The counter-case: the grammar must still accept what the writer
    # actually types, or it has closed the mark rather than the hole.
    for name in ("seaside.jpg", "a-b_c.2019.jpeg", "Photo 1.png", "com0.jpg"):
        accepted = render(f"{{photo: {name}}}", record)
        assert "<figure" in accepted, (
            f"{name!r} is an ordinary photograph name and must still form a "
            f"mark: {accepted!r}"
        )
    assert handed == ["seaside.jpg", "a-b_c.2019.jpeg", "Photo 1.png", "com0.jpg"], (
        f"the name handed to photo_src must be the stripped file name "
        f"§4.2 describes, got {handed!r}"
    )


# -------------------------------------------------------------- INV-10 ----


def test_a_caption_becomes_the_photograph_description():
    """INV-10: a photograph's alt is its caption where one was written,
    and empty where none was.

    Breaks when alt is a fixed empty string, which declares every
    photograph decorative whatever the writer captioned it — a
    screen-reader user then gets nothing where the writer had already said
    what the picture is.

    The caption reaches two places under two different rules (§4.6): the
    text rule inside <figcaption>, and the attribute rule inside alt. The
    second assertion is what fails when one helper is used for both.
    """
    captioned = render("{photo: seaside.jpg | Late light}", lambda n: n)
    assert _parsed_attrs(captioned).alts == ["Late light"], (
        f"a written caption must become the img's alt: {captioned!r}"
    )
    assert "<figcaption>Late light</figcaption>" in captioned, (
        f"the caption must still appear as the figure's caption: {captioned!r}"
    )

    bare = render("{photo: seaside.jpg}", lambda n: n)
    assert _parsed_attrs(bare).alts == [""], (
        f"with no caption written, alt must be empty — which is what "
        f"declares the picture decorative: {bare!r}"
    )

    # The attribute rule, not the text rule. A caption carrying a quote
    # must not break out of alt, and a caption carrying an entity must
    # reach a screen reader as its character rather than as its source.
    quoted = render('{photo: a.jpg | he said "hi" & waved}', lambda n: n)
    assert "<script" not in quoted and 'alt="he said "' not in quoted, (
        f"a caption broke out of its attribute: {quoted!r}"
    )
    assert _parsed_attrs(quoted).alts == ['he said "hi" & waved'], (
        f"the alt must decode back to the caption the writer typed, which "
        f"is what the attribute rule buys: {quoted!r}"
    )


# -------------------------------------------------------------- INV-11 ----


def test_a_link_address_cannot_carry_a_script():
    """INV-11: a link's address reaches href only after matching §4.2's
    address grammar in full, and only escaped by §4.6's attribute rule.

    Breaks when the grammar is searched rather than matched in full, it
    admits any scheme, or the address is inserted unescaped (spec §5)."""
    good = render("{link: https://example.org/a?b=1&c=2}a page{/}", _no_photos)
    assert _parsed_attrs(good).hrefs == ["https://example.org/a?b=1&c=2"], (
        f"the link must carry the address the writer typed: {good!r}"
    )
    assert 'href="https://example.org/a?b=1&amp;c=2"' in good, (
        f"the address's & must reach the attribute as &amp; (§4.6): {good!r}"
    )
    assert ">a page</a>" in good, f"the link's words must be its text: {good!r}"

    nested = render("{link: https://example.org}**read** this{/}", _no_photos)
    assert "<strong>read</strong> this</a>" in nested, (
        f"a link's words keep their own marks: {nested!r}"
    )

    for body in (
        "{link: javascript:alert(1)}x{/}",  # not http or https
        '{link: https://example.org/"onmouseover=x}x{/}',  # a quote in it
        "{link: ftp://example.org}x{/}",  # another scheme
        "{link: https://example.org x}x{/}",  # whitespace inside
        "{link: see https://example.org}x{/}",  # matched in part only
    ):
        out = render(body, _no_photos)
        assert "<a" not in out, (
            f"{body!r} is outside the address grammar and must stay literal: {out!r}"
        )


# -------------------------------------------------------------- INV-12 ----


def test_a_quote_keeps_its_lines():
    """INV-12: a quotation keeps its lines -- consecutive `>` lines are one
    <blockquote>, every newline inside one of its paragraphs produces one
    <br> as INV-1 requires, the prefix never reaches the page, and a blank
    line ends it.

    Breaks when a quotation's lines are joined, the `>` is left in the
    text, or the quotation runs on past a blank line (spec §5)."""
    body = (
        "before\n"
        "> first line\n"
        "> second **line**\n"
        ">\n"
        "   >another paragraph\n"
        "after a > sign\n"
        "\n"
        "> a new quote"
    )
    doc = parse(body)
    kinds = [type(block).__name__ for block in doc]
    assert kinds == ["Paragraph", "Quote", "Paragraph", "Quote"], (
        f"a run of > lines is one quotation between the paragraphs around it, "
        f"and a blank line ends it: {doc!r}"
    )
    quote = doc[1]
    assert quote.mark == "quote", f"a Quote says which row made it: {quote!r}"
    assert [len(p.lines) for p in quote.paragraphs] == [2, 1], (
        f"a line holding only > separates the quotation's paragraphs: {quote!r}"
    )

    out = render(body, _no_photos)
    assert out.count("<blockquote>") == 2, f"two quotations expected: {out!r}"
    assert "first line<br>\nsecond <strong>line</strong></p>" in out, (
        f"a quotation's lines keep their break and their marks: {out!r}"
    )
    assert "another paragraph" in out and "&gt;another" not in out, (
        f"the > and the whitespace before it never reach the page: {out!r}"
    )
    assert "<p>after a &gt; sign</p>" in out, (
        f"a > inside a line is text, and the line after a quotation is a "
        f"paragraph of its own: {out!r}"
    )
    assert out.count("&gt;") == 1, f"only the mid-line > is literal: {out!r}"

    # The blank line in `body` follows a plain line, so a quotation that ran
    # on past blank lines would still pass there. This one sits directly
    # between two runs of > lines.
    split = render("> one\n\n> two", _no_photos)
    assert split.count("<blockquote>") == 2, (
        f"a blank line ends a quotation, even with > lines after it: {split!r}"
    )

    photo_in_quote = render("> {photo: a.jpg}", _no_photos)
    assert "<figure" not in photo_in_quote and "{photo: a.jpg}" in photo_in_quote, (
        f"a block mark inside a quotation stays literal: {photo_in_quote!r}"
    )


# -------------------------------------------------- PRESS-0123 INV-1, INV-2 --


def _years_since(written: str, today: date | None) -> str:
    return to_html(parse(f"x {{years_since: {written}}} y"), _no_photos, today)


def test_years_since_counts_whole_years():
    """PRESS-0123 INV-1: whole years from the mark's date to `today`.

    Breaks when the sum subtracts years alone, which shows 16 the day
    before the anniversary."""
    for written, today, expected in (
            ("2010-06-15", date(2026, 6, 14), "15"),
            ("2010-06-15", date(2026, 6, 15), "16"),
            ("2020-02-29", date(2021, 2, 28), "0"),
            ("2020-02-29", date(2021, 3, 1), "1")):
        out = _years_since(written, today)
        assert out == f"<p>x {expected} y</p>", (
            f"{written} on {today}: expected {expected}, got {out!r}")
    [value] = [n for n in _iter_nodes(parse("{years_since:  2010-06-15 }"))
               if isinstance(n, Value)]
    assert value_text(value, date(2026, 6, 15)) == "16", (
        "value_text gives the same text, for the Builder's excerpts")


def test_a_value_that_cannot_be_worked_out_stays_as_written():
    """PRESS-0123 INV-2: a value mark that cannot be worked out renders
    exactly as written, escaped -- not a calendar date, a date after
    `today`, or no `today` at all."""
    today = date(2026, 9, 29)
    for written, when in (("2023-02-30", today), ("2026-09-30", today),
                          ("2010-01-01", None)):
        out = _years_since(written, when)
        assert out == f"<p>x {{years_since: {written}}} y</p>", (
            f"{written} with today={when} should stay as written: {out!r}")
    [value] = [n for n in _iter_nodes(parse("{years_since: 2023-02-30}"))
               if isinstance(n, Value)]
    assert value_text(value, today) == "{years_since: 2023-02-30}"
    # Only ASCII digits: \d would also take another script's digits.
    arabic = "{years_since: \u0662\u0660\u0661\u0660-01-01}"
    assert not [n for n in _iter_nodes(parse(arabic)) if isinstance(n, Value)], (
        "a date written in another script's digits forms no mark")
    # A value mark inside a colour keeps the colour's closer.
    coloured = to_html(parse("{accent}since {years_since: 2010-01-01}{/}"), _no_photos,
                       date(2026, 1, 1))
    assert coloured == '<p><span style="color:var(--accent)">since 16</span></p>', coloured


# ---- PRESS-0346 § 4.5: writing a block back as marks ----------------------

from pressless.marks import Unwritable, from_inline, normal, sources, write  # noqa: E402


def _reads_back(block) -> bool:
    return tuple(normal(read) for read in parse(write(block))) == (normal(block),)


def test_typed_words_are_not_read_as_marks():
    """PRESS-0346 INV-3, typed half: words that look like marks are written
    so that they read back as those words, not as marks."""
    for typed, shown in [
        ("*really*", "*really*"),
        ("{photo: a.jpg}", "{photo: a.jpg}"),
        ("&gt; not a quotation", "> not a quotation"),
        ("&amp;amp;", "&amp;"),
        ("AT&amp;T", "AT&T"),
        ("{accent}x{/}", "{accent}x{/}"),
    ]:
        paragraph = from_inline(typed)
        written = write(paragraph)
        assert parse(written) and isinstance(parse(written)[0], Paragraph), (typed, written)
        assert len(parse(written)) == 1, (typed, written)
        rendered = render(written, _no_photos)
        assert html.unescape(rendered) == f"<p>{shown}</p>", (typed, written, rendered)
        assert _reads_back(paragraph), (typed, written)


def test_words_typed_with_marks_are_written_as_marks():
    """PRESS-0346 § 4.5: Bold, Italic, Link and the colours are written as
    their marks, a line break as a line, and Bold around Italic with a word
    joiner between the asterisks."""
    cases = {
        "<strong>loud</strong> and <em>soft</em>": "**loud** and *soft*",
        '<a href="https://example.org/?a=1&amp;b=2">here</a>':
            "{link: https://example.org/?a=1&b=2}here{/}",
        '<span style="color:var(--accent)">hi</span>': "{accent}hi{/}",
        '<span style="color:var(--muted)">aside</span>': "{muted}aside{/}",
        '<span style="color:#c0453a">red</span>': "{#c0453a}red{/}",
        "one<br>two": "one\ntwo",
        "<strong><em>both</em></strong>": "**&#8288;*both*&#8288;**",
        "<strong> spaced </strong>word": "**spaced** word",
    }
    for typed, wanted in cases.items():
        paragraph = from_inline(typed)
        assert write(paragraph) == wanted, typed
        assert _reads_back(paragraph), typed
    assert render(write(from_inline("<strong><em>both</em></strong>")), _no_photos) == (
        "<p><strong>&#8288;<em>both</em>&#8288;</strong></p>")


def test_words_no_mark_can_hold_are_refused():
    """PRESS-0346 § 4.5: an element, link or colour no mark can hold."""
    for typed in ['<a href="mailto:x@example.org">x</a>', "<b>x</b>", "<u>x</u>",
                  '<span style="color:red">x</span>']:
        assert from_inline(typed) is None, typed


def test_a_mark_crossing_a_line_break_is_closed_and_opened_again():
    """No mark spans a line (PRESS-0004 INV-3), so bold across a break is
    bold on each line."""
    assert write(from_inline("<strong>one<br>two</strong>")) == "**one**\n**two**"


def test_empty_lines_and_paragraphs_are_dropped():
    assert from_inline("one<br><br>two").lines == from_inline("one<br>two").lines
    assert from_inline("  <br> ").lines == ()


def test_a_written_block_that_would_not_read_back_is_refused():
    """write raises rather than return a spelling that reads as something
    else: a caption holding the brace that ends the photograph's mark."""
    try:
        write(Photo("photo", "a.jpg", "a } brace"))
    except Unwritable:
        pass
    else:
        raise AssertionError("a caption holding '}' was written")
    assert write(Photo("photo", "a.jpg", "Late light")) == "{photo: a.jpg | Late light}"
    quote = parse("> one\n> two\n>\n> three")[0]
    assert write(quote) == "> one\n> two\n>\n> three"


def test_a_body_joins_back_from_its_sources():
    """PRESS-0346 INV-1's marks half: the gaps and the blocks' texts join to
    the body, and each text reads as its block."""
    body = ("\r\n\r\n  a paragraph  \r\n second line\n{photo: x.jpg}\n> q1\n>\n> q2\n"
            ">\n\n\n>\n\nlast  \n\n")
    gaps, texts = sources(body)
    assert len(gaps) == len(texts) + 1
    assert "".join(g + t for g, t in zip(gaps, texts, strict=False)) + gaps[-1] == body
    assert tuple(parse(text)[0] for text in texts) == parse(body)
    assert all(len(parse(text)) == 1 for text in texts)
    assert sources("") == (("",), ())


def test_every_kind_of_line_end_is_kept_as_lf():
    """The one line-end rule every posted text goes through. Breaks when a
    Windows (CRLF) end becomes two, or an old Mac (CR) end survives."""
    assert marks_module.unix_line_ends("a\r\nb\rc\nd\r\n\r") == "a\nb\nc\nd\n\n"


# ------------------------------------------------- review 2026-11-23 -------


def test_a_reference_reads_the_same_in_alt_and_href_as_in_the_words():
    """INV-10 with §4.6: a caption carrying a character reference, as an
    archive's do, reads the same in alt as in its figcaption, and a link's
    `&amp;` is one `&` in the address.

    Breaks when alt or href escapes an `&` that begins a reference: alt then
    reads `&amp;` aloud and the address carries `&amp;amp;`."""
    pictured = render("{photo: a.jpg | Tom &amp; Jerry&#8217;s}", lambda n: n)
    assert _parsed_attrs(pictured).alts == ["Tom & Jerry’s"], pictured
    assert "<figcaption>Tom &amp; Jerry&#8217;s</figcaption>" in pictured, pictured

    linked = render("{link: https://example.org/?a=1&amp;b=2}there{/}", _no_photos)
    assert _parsed_attrs(linked).hrefs == ["https://example.org/?a=1&b=2"], linked


def test_an_opener_followed_by_a_space_does_not_count_toward_nesting():
    """§4.5: an opener that whitespace follows forms no mark, so it raises
    no depth either, and the first `{/}` closes the outer mark.

    Breaks when the depth counter counts what the scanner refuses to open."""
    out = _html("{accent}a {accent} b{/} c{/}")
    assert out == '<p><span style="color:var(--accent)">a {accent} b</span> c{/}</p>', out


def test_a_long_run_of_spaces_in_a_caption_parses_in_linear_time():
    """review 2026-11-23: a caption written `.+?` before `\\s*$` backtracked
    over a run of spaces inside it. Measured before the fix: 16,000 spaces
    took 1.6 s and the cost quadrupled as the run doubled; after it, well
    under a tenth of a second. The bound is as loose as PRESS-0054's."""
    line = "{photo: a.jpg | x" + " " * 50_000 + "y}"

    started = time.monotonic()
    doc = parse(line)
    elapsed = time.monotonic() - started

    assert elapsed < 3.0, f"a caption of 50,000 spaces took {elapsed:.1f}s"
    assert doc[0].caption == "x" + " " * 50_000 + "y"


# ------------------------------------------- PRESS-0483: the file mark ------
# docs/specs/PRESS-0483-entries-link-kept-files.md § 5, INV-1 to INV-3.


def _no_files(name: str) -> str:
    raise AssertionError(f"file_src should not have been called for {name!r}")


def test_a_file_name_cannot_escape_its_folder():
    """PRESS-0483 INV-1: a name reaches file_src only after matching the
    photo row's name grammar in full. The scanner forms the mark for each
    refused fixture, so only the argument rule keeps them literal.

    Breaks when the link grammar is reused, or the argument is searched
    rather than matched in full."""
    for body in ("{file: ../x.pdf}y{/}", "{file: a/b.pdf}y{/}", "{file: a\\b.pdf}y{/}",
                 "{file: con.pdf}y{/}", "{file: https://e.org/a.pdf}y{/}"):
        out = render(body, _no_photos, file_src=_no_files)
        assert out == f"<p>{body}</p>", (body, out)

    asked: list[str] = []

    def file_src(name: str) -> str:
        asked.append(name)
        return "files/" + name

    out = render("{file: report.pdf}y{/}", _no_photos, file_src=file_src)
    assert asked == ["report.pdf"], asked
    assert out == '<p><a href="files/report.pdf">y</a></p>', out


def test_a_file_address_is_escaped():
    """PRESS-0483 INV-2: the href is what file_src returned, escaped by the
    address rule, and nothing else. Breaks when it is inserted unescaped, or
    the name is written in place of the address."""
    out = render("{file: a.pdf}y{/}", _no_photos, file_src=lambda name: 'a"b&c')
    assert out == '<p><a href="a&quot;b&amp;c">y</a></p>', out


def test_a_file_mark_needs_a_file_src():
    """PRESS-0483 INV-3: with no file_src a file mark raises ValueError naming
    the file. Breaks when the renderer falls back to the words alone, or to
    a guessed files/ address."""
    with pytest.raises(ValueError, match="report.pdf"):
        render("see {file: report.pdf}the report{/}", _no_photos)
