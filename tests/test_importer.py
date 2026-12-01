# INV-1 to INV-4 and INV-6 to INV-12 for PRESS-0007 (Import), and INV-5's
# test of `visible_lines`. Pure: every export and every original is built in
# the test, so this runs in CI. The archive halves of INV-2, INV-3, INV-5,
# INV-6 and INV-7 live in test_importer_archive.py instead, because the export
# is personal data that cannot ship in a public repository.
#
# Why this exists: docs/specs/PRESS-0007-import.md is the contract, and Import
# runs once -- anything it gets wrong is outside Pressless for good (§2). Each
# test below is named for the invariant it locks, per that spec's §5 and §10.
#
# Every address here is example.org or a documentation range, and every
# contact value is .invalid: nothing names a real person or site.
from __future__ import annotations

import ast
import importlib.util
import re
import shutil
from pathlib import Path

import pytest

import pressless_import
from pressless import store
from pressless.marks import render
from pressless_import import (
    ImportStopped,
    convert,
    is_markup,
    main,
    resolve_slug,
    run,
    visible_lines,
)

SITE_HOST = "old.example.org"      # the WordPress site the export came from
SITE = f"https://{SITE_HOST}"
UPLOADS = f"{SITE}/wp-content/uploads"


# ------------------------------------------------------------- the export ----


def _comment(identifier, *, parent="0", approved="1", kind="", email="", ip="",
             content="Lovely.", date="2012-05-02 11:00:00"):
    return (
        "<wp:comment>"
        f"<wp:comment_id>{identifier}</wp:comment_id>"
        "<wp:comment_author><![CDATA[A reader]]></wp:comment_author>"
        f"<wp:comment_author_email><![CDATA[{email}]]></wp:comment_author_email>"
        "<wp:comment_author_url>https://reader.example.org</wp:comment_author_url>"
        f"<wp:comment_author_IP><![CDATA[{ip}]]></wp:comment_author_IP>"
        f"<wp:comment_date><![CDATA[{date}]]></wp:comment_date>"
        f"<wp:comment_content><![CDATA[{content}]]></wp:comment_content>"
        f"<wp:comment_approved><![CDATA[{approved}]]></wp:comment_approved>"
        f"<wp:comment_type><![CDATA[{kind}]]></wp:comment_type>"
        f"<wp:comment_parent>{parent}</wp:comment_parent>"
        "</wp:comment>"
    )


def _item(post_id, *, kind="post", status="publish", slug="", title="A title",
          date="2012-05-01 10:00:00", body="", categories=(), tags=(),
          comments=(), attachment="", menu_order=0, extra=""):
    terms = "".join(
        f'<category domain="category" nicename="{name}"><![CDATA[{name}]]></category>'
        for name in categories
    ) + "".join(
        f'<category domain="post_tag" nicename="{name}"><![CDATA[{name}]]></category>'
        for name in tags
    )
    return (
        "<item>"
        f"<title>{title}</title>"
        f"<content:encoded><![CDATA[{body}]]></content:encoded>"
        f"<wp:post_id>{post_id}</wp:post_id>"
        f"<wp:post_date><![CDATA[{date}]]></wp:post_date>"
        f"<wp:post_name><![CDATA[{slug}]]></wp:post_name>"
        f"<wp:status><![CDATA[{status}]]></wp:status>"
        f"<wp:post_type><![CDATA[{kind}]]></wp:post_type>"
        f"<wp:menu_order>{menu_order}</wp:menu_order>"
        + extra
        + (f"<wp:attachment_url><![CDATA[{UPLOADS}/{attachment}]]></wp:attachment_url>"
           if attachment else "")
        + terms
        + "".join(comments)
        + "</item>"
    )


def _export(*items: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"'
        ' xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"'
        ' xmlns:content="http://purl.org/rss/1.0/modules/content/"'
        ' xmlns:dc="http://purl.org/dc/elements/1.1/"'
        ' xmlns:wp="http://wordpress.org/export/1.2/">\n'
        f"<channel><title>A site</title><link>{SITE}</link>"
        f"<wp:base_site_url>{SITE}</wp:base_site_url>"
        f"<wp:base_blog_url>{SITE}</wp:base_blog_url>"
        + "".join(items)
        + "</channel></rss>\n"
    )


_HEADER = (
    "<!-- A note for whoever edits this template. -->\n"
    '  <header class="site">\n'
    '    <h1><a href="{{UP}}index.html">A site</a></h1>\n'
    '    <nav class="primary{{ANIM3}}" aria-label="Primary">\n'
    '      <a href="{{UP}}index.html" data-nav="Home">Home</a>\n'
    "    </nav>\n"
    '    <hr class="rule">\n'
    "  </header>\n"
)
_FOOTER = "<!-- Another note. -->\n  <footer>{{YEAR}}</footer>\n"


def _files(root: Path, files: dict[str, str | bytes]):
    root.mkdir(parents=True, exist_ok=True)
    for relative, data in files.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            target.write_bytes(data)
        else:
            target.write_text(data, encoding="utf-8", newline="")


def _world(tmp_path: Path, export_text: str, originals: dict[str, bytes] | None = None, *,
           live_site: dict[str, str | bytes] | None = None,
           templates: dict[str, str] | None = None):
    """The export file, an originals folder holding `originals`, a live site
    and a templates folder beside them (§4.9's smallest usable ones unless
    given), and an INTO that does not exist yet."""
    export = tmp_path / "export.xml"
    export.write_text(export_text, encoding="utf-8")
    folder = tmp_path / "originals"
    _files(folder, originals or {})
    _files(tmp_path / "live-site", live_site if live_site is not None else {
        "index.html": "<p>home</p>\n", "assets/site.css": "body {}\n"})
    _files(tmp_path / "templates", templates if templates is not None else {
        "header.html": _HEADER, "footer.html": _FOOTER})
    return export, folder, tmp_path / "pressless-data"


def _run(export: Path, originals: Path, into: Path):
    """run(), handed the live site and templates _world put beside INTO."""
    return run(export, originals, into.parent / "live-site", into.parent / "templates", into)


def _whats(report, slug):
    return [d.what for d in report.dropped if d.slug == slug]


# ------------------------------------------------------------ INV-1 -------


def test_every_carried_item_lands_once(tmp_path):
    """INV-1: every carried item is written exactly once -- a published post
    into the published folder, a draft, private post or WordPress page into
    drafts, and a trashed post nowhere.

    Breaks when a private post is left out, a page is skipped, or a trashed
    post is carried (spec §5)."""
    export, originals, into = _world(tmp_path, _export(
        _item(1, slug="published-one"),
        _item(2, status="draft", slug="a-draft"),
        _item(3, status="private", slug="a-private"),
        _item(4, status="trash", slug="binned"),
        _item(8, status="pending", slug="for-review"),
        _item(9, status="future", slug="scheduled"),
        _item(5, kind="page", slug="about"),
        _item(6, kind="attachment", status="inherit", slug="a-picture",
              attachment="2012/05/a.jpg"),
        _item(7, kind="nav_menu_item", slug="menu"),
    ), {"2012/05/a.jpg": b"a"})

    report = _run(export, originals, into)

    assert store.list_slugs(into, draft=False) == ("published-one",), (
        f"only the published post belongs in published: "
        f"{store.list_slugs(into, draft=False)!r}"
    )
    drafts = store.list_slugs(into, draft=True)
    assert sorted(drafts) == ["a-draft", "a-private", "about", "for-review", "scheduled"], (
        f"the draft, the private, pending and scheduled posts and the page arrive as "
        f"drafts, once each: {drafts!r}"
    )
    assert (report.published, report.drafts) == (1, 5), f"the report's counts: {report!r}"


# ------------------------------------------------------------ INV-2 -------


def test_a_contested_slug_goes_to_the_live_address(tmp_path):
    """INV-2: a slug follows PRESS-0005 §3 decision 4's rule; a contested one
    goes to decision 5's winner and each loser takes `<slug>-<post id>`, and
    nothing written is ever written over.

    Breaks when the draft keeps the slug and the published address moves, or
    the second write replaces the first (spec §5)."""
    assert resolve_slug("2001%ef%bb%bf", "9") == "2001", "percent-decoded, the BOM dropped"
    assert resolve_slug("Café Olé!", "9") == "cafe-ole", "folded to ASCII, joined by hyphens"
    assert resolve_slug("", "42") == "42", "the post id where nothing survives"
    assert resolve_slug("%%%", "7") == "7", "the post id where nothing survives"
    assert resolve_slug("%d0%bf%d1%80%d0%b8", "9") == "при", "another alphabet kept (PRESS-0175)"

    # The page comes first in the export, so document order cannot be what
    # decides: the live address has to win on rank.
    export, originals, into = _world(tmp_path, _export(
        _item(10, kind="page", slug="same", title="the page"),
        _item(11, status="draft", slug="same", title="the draft"),
        _item(12, slug="same", title="the live one"),
        _item(13, slug="con", title="a device name"),
    ))

    report = _run(export, originals, into)

    live = store.read(store.path_for(into, "same", draft=False))
    assert live.title == "the live one", f"the published post keeps the live address: {live!r}"
    for slug, title in (("same-11", "the draft"), ("same-10", "the page")):
        loser = store.read(store.path_for(into, slug, draft=True))
        assert loser.title == title, f"{slug!r} must hold {title!r}, not be written over: {loser!r}"
    device = store.read(store.path_for(into, "con-13", draft=False))
    assert device.title == "a device name", "a slug the Store refuses is treated as lost"
    assert set(report.renamed_slugs) == {("same", "same-10"), ("same", "same-11"),
                                         ("con", "con-13")}, (
        f"every renamed slug is in the report: {report.renamed_slugs!r}"
    )


# ------------------------------------------------------------ INV-3 -------


def test_a_plain_body_is_written_as_it_is(tmp_path):
    """INV-3: a plain body is written byte for byte, and a markup body is
    never written as it came.

    Breaks when a plain body is run through the converter, or `is_markup`
    departs from today's generator's test (spec §5)."""
    for markup in ("<p>x", "<P>x", "<!-- wp:paragraph -->", "<h6>x", "<iframe src=x>",
                   "<em>x", "<strong>x", '<a href="x">', "<blockquote>", "<figure>",
                   "<ul>", "<ol>", "<div>", "<img src=x>"):
        assert is_markup(markup), f"{markup!r} is markup by today's generator's test"
    for plain in ("<pre>x", "<span>x", "<emx>", "<pb>", "a < p", "<table>", "plain"):
        assert not is_markup(plain), f"{plain!r} is plain by today's generator's test"

    plain_body = 'a&nbsp;b\nthe lone * here\na stray <span id="x">tag\n[gallery ids="1"]'
    export, originals, into = _world(tmp_path, _export(
        _item(1, slug="plain", body=plain_body),
        _item(2, slug="marked", body="<p>converted</p>"),
    ))

    report = _run(export, originals, into)

    written = store.read(store.path_for(into, "plain", draft=False)).body
    assert written == plain_body, f"a plain body is written byte for byte: {written!r}"
    assert any("gallery" in what for what in _whats(report, "plain")), (
        f"a shortcode in a plain body is listed: {report.dropped!r}"
    )
    converted = store.read(store.path_for(into, "marked", draft=False)).body
    assert converted == "converted", f"a markup body is never written as it came: {converted!r}"


# ------------------------------------------------------------ INV-4 -------

_ATTACHMENTS = {
    "2012/05/a.jpg": "a.jpg",
    "2012/05/b.jpg": "b.jpg",
    "2012/05/song.mp3": "song.mp3",
    "2012/05/clip.mp4": "clip.mp4",
}


def _by_address(address):
    """The lookup §4.1 describes, over _ATTACHMENTS: every attachment answers,
    traced by its decoded upload path, a resized copy's suffix tried away."""
    marker = "/wp-content/uploads/"
    if marker not in address:
        return None
    upload_path = address.split(marker, 1)[1].split("?", 1)[0]
    if upload_path in _ATTACHMENTS:
        return _ATTACHMENTS[upload_path]
    return _ATTACHMENTS.get(re.sub(r"-\d+x\d+(?=\.\w+$)", "", upload_path))


def _by_id(attachment_id):
    return {"1": "a.jpg", "2": "b.jpg"}.get(attachment_id)


# (WordPress, the marks it becomes, a word the report's entry must carry or None)
_ROWS = [
    ("<!-- wp:paragraph --><p>a</p><!-- /wp:paragraph -->", "a", None),
    ('<!-- wp:social-link {"url":"https://social.example.org/me","service":"x"} /-->',
     "", "https://social.example.org/me"),
    ("<p>a</p><p>b</p>", "a\n\nb", None),
    ("<p>a<br>b</p>", "a\nb", None),
    ("<p><strong>x</strong> and <b>y</b></p>", "**x** and **y**", None),
    ("<p><em>x</em> and <i>y</i></p>", "*x* and *y*", None),
    ('<p><span style="color:#c0453a">red</span></p>', "{#c0453a}red{/}", None),
    ('<p style="color:#c0453a">a<br>b</p>', "{#c0453a}a{/}\n{#c0453a}b{/}", None),
    ('<p style="color:#c0453a;font-size:16px">x</p>', "{#c0453a}x{/}", "font-size"),
    ('<h2 style="color:#123456">loud</h2>', "{#123456}loud{/}", "heading"),
    ('<p><a style="color:#123456" href="https://example.org">x</a></p>',
     "{link: https://example.org}{#123456}x{/}{/}", None),
    ('<p><a href="https://example.org/a?b=1&amp;c=2">x</a></p>',
     "{link: https://example.org/a?b=1&c=2}x{/}", None),
    (f'<p><a href="{SITE}/2012/05/another-post/">see</a></p>', "see", "link"),
    (f'<a href="{UPLOADS}/2012/05/a.jpg"><img src="{UPLOADS}/2012/05/a-300x200.jpg"></a>',
     "{photo: a.jpg}", None),
    (f'<a href="https://elsewhere.example.org/"><img src="{UPLOADS}/2012/05/a.jpg"></a>',
     "{photo: a.jpg}", "elsewhere.example.org"),
    (f'<figure><img src="{UPLOADS}/2012/05/a.jpg"><figcaption>Late light</figcaption></figure>',
     "{photo: a.jpg | Late light}", None),
    # Markup in a caption is flattened, and said so (PRESS-0162).
    (f'<figure><img src="{UPLOADS}/2012/05/a.jpg"><figcaption>'
     '<a href="https://example.org">Late</a> light</figcaption></figure>',
     "{photo: a.jpg | Late light}", "caption"),
    ('[gallery ids="1,2"]', "{photo: a.jpg}\n{photo: b.jpg}", None),
    # WordPress reads a shortcode's value in single quotes or none too.
    ("[gallery ids='1,2']", "{photo: a.jpg}\n{photo: b.jpg}", None),
    ('[gallery link="file" ids=1,2 columns="3"]', "{photo: a.jpg}\n{photo: b.jpg}", None),
    ("<blockquote><p>a<br>b</p><p>c</p></blockquote>", "> a\n> b\n>\n> c", None),
    ('<figure class="wp-block-pullquote"><blockquote><p>x</p></blockquote></figure>', "> x", None),
    ('<iframe src="https://video.example.org/v/1"></iframe>',
     "{link: https://video.example.org/v/1}https://video.example.org/v/1{/}", None),
    ('<img src="https://elsewhere.example.org/p.jpg">',
     "{link: https://elsewhere.example.org/p.jpg}https://elsewhere.example.org/p.jpg{/}",
     "missing from the export"),
    # PRESS-0483: the lookup answers for a picture too, so the report names
    # neither kind; it once called a held picture "not a picture".
    (f'<p><a href="{UPLOADS}/2012/05/song.mp3">my song</a></p>', "my song",
     "a link to one of the site's own pictures or files"),
    (f'<p><a href="{UPLOADS}/2012/05/a.jpg">the photo</a></p>', "the photo",
     "a link to one of the site's own pictures or files"),
    (f'<video src="{UPLOADS}/2012/05/clip.mp4"></video>', "",
     "a video from one of the site's own pictures or files"),
    (f'<video src="{UPLOADS}/2012/05/a.jpg"></video>', "",
     "a video from one of the site's own pictures or files"),
    ("<div>a</div><div>b</div>", "a\n\nb", None),
    ("<h2>A heading</h2><p>x</p>", "A heading\n\nx", "heading"),
    ("<figure><p>x</p></figure>", "x", None),
    ("<p>a&nbsp;b</p>", "a&nbsp;b", None),
    # The wrap-mark rules: whitespace moves outside, a run never crosses a
    # line, bold and italic together are bold, and a newline is a space.
    ("<p><strong> word</strong></p>", "**word**", None),
    # A literal no-break space is whitespace to Marks too (PRESS-0162).
    ("<p><strong>\u00a0word</strong></p>", "\u00a0**word**", None),
    ('<p><a href="https://example.org"> x</a></p>', "{link: https://example.org}x{/}", None),
    ("<p><strong>a<br>b</strong></p>", "**a**\n**b**", None),
    ("<p><strong><em>x</em></strong></p>", "**x**", "italic"),
    ("<p>a\nb</p>", "a b", None),
    # A brace in the post's own words stays words, as a leading > does: a
    # mark the converter did not write never forms.
    ("<p>{photo: a.jpg}</p>", "&#123;photo: a.jpg}", None),
    ("<p>a {b} c</p>", "a &#123;b} c", None),
]


@pytest.mark.parametrize(("html", "marks", "reported"), _ROWS)
def test_each_construct_becomes_its_mark(html, marks, reported):
    """INV-4: each row of §4.3's table produces its mark; a newline in a
    markup body produces none; and no wrap mark begins or ends with
    whitespace or crosses a line.

    Breaks when a row is converted to something else, whitespace is left
    inside a mark or a mark crosses a line -- each puts literal characters on
    the page -- or a source newline becomes a line break (spec §5)."""
    text, dropped = convert(html, _by_address, _by_id, old_site=SITE_HOST)
    assert text == marks, f"{html!r} must become {marks!r}, got {text!r}"
    if reported is not None:
        assert any(reported in what for what in dropped), (
            f"{html!r} must be listed with {reported!r} in the report: {dropped!r}"
        )
    else:
        # Decision 9's report is read before the folder is handed over, so a
        # line in it that records nothing lost buries the lines that do.
        assert dropped == (), f"{html!r} lost nothing, so nothing is listed: {dropped!r}"
    rendered = render(text, lambda name: name)
    assert "**" not in rendered and "{" not in rendered, (
        f"a mark that did not form reaches the page as literal characters: {rendered!r}"
    )


# ------------------------------------------------------------ INV-5 -------


def test_visible_lines_breaks_where_a_reader_sees_one():
    """INV-5's instrument: `visible_lines` splits where a reader sees a new
    line, and nowhere else -- at <br>, <img>, <div>, <h1> to <h6>, and each
    paragraph, quotation and figure -- decoding character references,
    removing block comments and collapsing whitespace inside a line.

    Breaks when a split point is missed, so a merged line on both sides of
    the comparison passes as unchanged (spec §4.3, §5)."""
    cases = [
        ("<p>a<br>b</p>", ("a", "b")),
        ("a<img src=x>b", ("a", "b")),
        ("<div>a</div>b", ("a", "b")),
        *[(f"a<h{n}>b</h{n}>c", ("a", "b", "c")) for n in range(1, 7)],
        ("<p>a</p><p>b</p>", ("a", "b")),
        ("a<blockquote>b</blockquote>c", ("a", "b", "c")),
        ("a<figure>b</figure>c", ("a", "b", "c")),
        ("<p>x &amp; y&nbsp;z</p>", ("x & y z",)),
        ("<p>a<!-- wp:paragraph -->b</p>", ("ab",)),
        ("<p>a \n\t b</p>", ("a b",)),
        ("<p>a <strong>b</strong> <em>c</em></p>", ("a b c",)),
        # PRESS-0125 § 4.5's splits (INV-11 there): each list item, row, cell,
        # rule and preformatted line is a line of its own.
        ("<ul><li>one</li><li>two</li></ul>", ("one", "two")),
        ("<table><tr><td>a</td><td>b</td></tr><tr><th>c</th></tr></table>",
         ("a", "b", "c")),
        ("a<hr>b", ("a", "b")),
        ("<pre>one\ntwo</pre>", ("one", "two")),
        ("a<script>var shown = 1;</script>b<style>p {}</style>", ("ab",)),
    ]
    for markup, lines in cases:
        assert visible_lines(markup) == lines, (
            f"{markup!r} shows a reader {lines!r}, got {visible_lines(markup)!r}"
        )


# ------------------------------------------------------------ INV-6 -------


def test_a_header_saved_with_crlf_keeps_its_navigation(tmp_path):
    """PRESS-0162 (review-code L10.9): the navigation had to end in a bare
    newline, so a header saved with CRLF was refused as holding none. Its
    own line ending is kept on both halves."""
    crlf = _HEADER.replace("\n", "\r\n").encode("utf-8")
    export, originals, into = _world(tmp_path, _export(_item(1, slug="words")),
                                     templates={"header.html": crlf, "footer.html": _FOOTER})
    _run(export, originals, into)
    header = store.read_html(store.html_path_for(into, store.FURNITURE_FOLDER, "header"))
    navigation = store.read_html(store.html_path_for(into, store.FURNITURE_FOLDER, "navigation"))
    assert "{{NAVIGATION}}\r\n" in header
    assert navigation.rstrip().endswith("</nav>") and "\r\n" in navigation


def test_renamed_photographs_that_differ_only_in_case_stop_the_import(tmp_path):
    """Decision 6 compares names as Windows compares them, and the upload-month
    names were never compared (PRESS-0162, review-code L10.2): 2019/05/IMG.jpg
    and 2019/05/img.jpg became 2019-05-IMG.jpg and 2019-05-img.jpg, one file
    in a Windows folder."""
    originals_bytes = {"2019/05/IMG.jpg": b"one", "2019/05/img.jpg": b"two"}
    export, originals, into = _world(tmp_path, _export(
        _item(20, kind="attachment", status="inherit", attachment="2019/05/IMG.jpg"),
        _item(21, kind="attachment", status="inherit", attachment="2019/05/img.jpg"),
        _item(1, slug="words"),
    ), originals_bytes)

    with pytest.raises(ImportStopped, match="differ only in case"):
        _run(export, originals, into)


def test_names_that_differ_only_in_case_are_listed_where_anyone_imports(tmp_path):
    """PRESS-0125 INV-5: in the Import anyone runs, the second of two names
    one Windows folder cannot hold is listed, and the rest comes across.

    Breaks when the clash stops bring_in as it stops the maintainer's run."""
    site, report = _bring(tmp_path, _export(
        _item(20, kind="attachment", status="inherit", attachment="2019/05/IMG.jpg"),
        _item(21, kind="attachment", status="inherit", attachment="2019/05/img.jpg"),
        _item(1, slug="words")), {"2019/05/IMG.jpg": _jpeg(), "2019/05/img.jpg": _jpeg()})

    assert store.list_slugs(site, draft=False) == ("words",)
    assert store.list_photographs(site) == ("2019-05-IMG.jpg",)
    assert "differ only in case" in dict(report.unfetched)["2019/05/img.jpg"], report.unfetched


def test_names_are_compared_as_windows_compares_them(tmp_path):
    """Decision 6: a name with a sharp s and one with "ss" are two names in a
    Windows folder, so each keeps its own.

    Breaks when names are compared by Python's casefold, which folds ß to ss."""
    site, report = _bring(tmp_path, _export(
        _item(20, kind="attachment", status="inherit", attachment="2019/05/straße.jpg"),
        _item(21, kind="attachment", status="inherit", attachment="2019/05/strasse.jpg"),
        _item(1, slug="words")), {"2019/05/straße.jpg": _jpeg(), "2019/05/strasse.jpg": _jpeg()})

    assert report.renamed_photographs == (), report.renamed_photographs
    assert sorted(store.list_photographs(site)) == ["strasse.jpg", "straße.jpg"]


def test_photographs_arrive_under_their_names(tmp_path):
    """INV-6: every original is copied byte for byte under decision 6's name,
    and every picture mark names a file in the photographs folder.

    Breaks when two same-named originals are written to one file, or a body
    keeps the WordPress address (spec §5)."""
    originals_bytes = {
        "2012/05/a.jpg": b"the first a",
        "2013/06/A.JPG": b"the second a, differing only in case",
        "2013/06/b.jpg": b"the only b",
    }
    body = (
        "<p>x</p>"
        f'<img src="{UPLOADS}/2012/05/a-300x200.jpg">'
        f'<img src="{UPLOADS}/2013/06/A.JPG">'
        f'<img src="{UPLOADS}/2013/06/b.jpg">'
    )
    export, originals, into = _world(tmp_path, _export(
        _item(20, kind="attachment", status="inherit", attachment="2012/05/a.jpg"),
        _item(21, kind="attachment", status="inherit", attachment="2013/06/A.JPG"),
        _item(22, kind="attachment", status="inherit", attachment="2013/06/b.jpg"),
        _item(1, slug="pictures", body=body),
    ), originals_bytes)

    report = _run(export, originals, into)

    expected = {"2012-05-a.jpg": "2012/05/a.jpg", "2013-06-A.JPG": "2013/06/A.JPG",
                "b.jpg": "2013/06/b.jpg"}
    assert sorted(store.list_photographs(into)) == sorted(expected), (
        f"names shared regardless of case take their upload month: "
        f"{store.list_photographs(into)!r}"
    )
    for name, upload_path in expected.items():
        copied = store.photograph_path_for(into, name).read_bytes()
        assert copied == originals_bytes[upload_path], (
            f"{name} must be {upload_path}, byte for byte"
        )
    written = store.read(store.path_for(into, "pictures", draft=False)).body
    for name in expected:
        assert f"{{photo: {name}}}" in written, f"the body must name {name}: {written!r}"
    assert "wp-content" not in written, f"no body keeps a WordPress address: {written!r}"
    assert set(report.renamed_photographs) == {("2012/05/a.jpg", "2012-05-a.jpg"),
                                               ("2013/06/A.JPG", "2013-06-A.JPG")}, (
        f"every renamed photograph is in the report: {report.renamed_photographs!r}"
    )
    assert report.photographs == 3, f"the report's count: {report!r}"


def test_an_absent_original_is_listed_and_its_picture_kept_as_a_link(tmp_path):
    """INV-6, as PRESS-0125 amended it (PRESS-0158): an attachment whose
    original is absent is listed, and its picture keeps its address as a link.

    Breaks when a missing original stops Import or gets a picture mark."""
    address = f"{UPLOADS}/2012/05/gone.jpg"
    export, originals, into = _world(tmp_path, _export(
        _item(20, kind="attachment", status="inherit", attachment="2012/05/gone.jpg"),
        _item(1, slug="pictures", body=f'<p>x</p><img src="{address}">'),
    ))

    report = _run(export, originals, into)

    written = store.read(store.path_for(into, "pictures", draft=False)).body
    assert "{photo:" not in written, f"no mark names a file that is not there: {written!r}"
    assert f"{{link: {address}}}" in written, f"the picture keeps its address: {written!r}"
    assert [place for place, _why in report.unfetched] == ["2012/05/gone.jpg"], (
        f"the missing original is listed by its upload path: {report.unfetched!r}"
    )
    assert report.photographs == 0 and not store.list_photographs(into)


# ------------------------------------------------------------ INV-7 -------


def test_comments_follow_their_entry(tmp_path):
    """INV-7: every comment §4.6 carries is in its entry's comments file, with
    `0` read as top level, and no value from a commenter's email or IP field
    reaches any file Import writes.

    Breaks when the parent `0` is carried through and the set is refused, or
    a comment follows the WordPress id rather than the Store slug (spec §5)."""
    def contact(n):
        return {"email": f"reader-{n}@contact.invalid", "ip": f"203.0.113.{n}"}

    export, originals, into = _world(tmp_path, _export(
        _item(30, slug="same", comments=[_comment(501, **contact(5))]),
        # The draft loses "same" to the published post, so its comments must
        # follow the slug the Store gives it, not the one it asked for.
        _item(31, status="draft", slug="same", comments=[
            _comment(101, **contact(1)),
            _comment(102, parent="101", **contact(2)),
            _comment(103, kind="pingback", **contact(3)),
            _comment(104, approved="0", **contact(4)),
            # PRESS-0158: its parent is the unapproved one, which is not carried.
            _comment(105, parent="104", **contact(6)),
        ]),
    ))

    report = _run(export, originals, into)

    draft_comments = store.read_comments(store.comments_path_for(into, "same-31"))
    assert [(c.identifier, c.parent) for c in draft_comments] == [
        ("101", ""), ("102", "101"), ("105", "")], (
        f"the approved comment and its reply, 0 read as top level, a reply whose parent "
        f"is not carried at the top, and neither the pingback nor the unapproved one: "
        f"{draft_comments!r}"
    )
    live_comments = store.read_comments(store.comments_path_for(into, "same"))
    assert [c.identifier for c in live_comments] == ["501"], f"{live_comments!r}"
    assert report.comments == 4, f"the report's count: {report!r}"
    assert any("105" in what for what in _whats(report, "same-31")), (
        f"the reply carried at the top is listed: {report.dropped!r}"
    )

    written = b"".join(path.read_bytes() for path in into.rglob("*") if path.is_file())
    for n in range(1, 7):
        for value in contact(n).values():
            assert value.encode() not in written, (
                f"a commenter's contact value reached a file Import wrote (fixture {n})"
            )


# ------------------------------------------------------------ INV-8 -------


def _stops(tmp_path, export, originals, into):
    before = sorted(p.name for p in tmp_path.iterdir())
    with pytest.raises(ImportStopped):
        _run(export, originals, into)
    after = sorted(p.name for p in tmp_path.iterdir())
    assert after == before, f"a stopped import leaves nothing behind: {before!r} -> {after!r}"


def test_nothing_is_made_when_it_stops(tmp_path, capsys):
    """INV-8: INTO appears whole or not at all.

    Breaks when entries are written into INTO directly, or the folder of
    step 5 survives a failure (spec §5)."""
    # An INTO that already exists is refused, and not touched.
    existing = tmp_path / "existing"
    existing.mkdir()
    export, originals, into = _world(existing, _export(_item(1, slug="one")))
    into.mkdir()
    (into / "keep.txt").write_text("his", encoding="utf-8")
    _stops(existing, export, originals, into)
    assert [p.name for p in into.iterdir()] == ["keep.txt"], "an existing INTO is not changed"

    # main says why it stopped, exits 1, and names no full path.
    assert main([str(export), str(originals), str(existing / "live-site"),
                 str(existing / "templates"), str(into)]) == 1
    said = capsys.readouterr()
    assert str(tmp_path) not in said.out + said.err, (
        f"main's words never name a full filesystem path: {said!r}"
    )

    # An export that cannot be read stops it before anything is made.
    unreadable = tmp_path / "unreadable"
    unreadable.mkdir()
    export, originals, into = _world(unreadable, "<rss><channel>")
    _stops(unreadable, export, originals, into)
    assert not into.exists()

    # A refusal the Store raises while writing -- a category holding the
    # list's own separator -- stops it and removes the folder of step 5.
    refused = tmp_path / "refused"
    refused.mkdir()
    export, originals, into = _world(refused, _export(
        _item(1, slug="one"), _item(2, slug="two", categories=("a,b",)),
    ))
    _stops(refused, export, originals, into)
    assert not into.exists()


# ------------------------------------------------------------ INV-9 -------


def test_what_is_dropped_is_reported(tmp_path):
    """INV-9: what Import could not convert is in Report.dropped, by entry.

    Breaks when an unknown tag is removed without a record, or an `alt` is
    listed without its text or its picture (spec §5)."""
    body = (
        "<table><tr><td>cell</td></tr></table>"
        '<p class="lead" style="font-size:2em">big</p>'
        '<!-- wp:social-link {"url":"https://social.example.org/me","service":"x"} /-->'
        # Resized addresses, so a line naming the address cannot pass for one
        # naming the Store name.
        f'<img alt="a harbour at dusk" src="{UPLOADS}/2012/05/a-300x200.jpg">'
        f'<img alt="the rehearsal room" src="{UPLOADS}/2012/05/b-1024x768.jpg">'
    )
    export, originals, into = _world(tmp_path, _export(
        _item(41, kind="attachment", status="inherit", attachment="2012/05/a.jpg"),
        _item(42, kind="attachment", status="inherit", attachment="2012/05/b.jpg"),
        _item(40, slug="tabled", body=body),
    ), {"2012/05/a.jpg": b"a", "2012/05/b.jpg": b"b"})

    report = _run(export, originals, into)

    written = store.read(store.path_for(into, "tabled", draft=False)).body
    assert "cell" in written and "big" in written, f"the words are kept: {written!r}"
    whats = _whats(report, "tabled")
    # One word per kind §4.3 names: an unknown tag, a style that is not a hex
    # colour, an attribute the table does not use, and a social link.
    for word in ("table", "font-size", "class", "https://social.example.org/me"):
        assert any(word in what for what in whats), (
            f"{word!r} must be listed against its entry: {report.dropped!r}"
        )
    # Decision 13: each alt is listed with its text and its picture's Store
    # name, one line per picture, so the maintainer can caption it by hand.
    for alt, name in (("a harbour at dusk", "a.jpg"), ("the rehearsal room", "b.jpg")):
        assert any(alt in what and name in what for what in whats), (
            f"the alt {alt!r} must be listed with {name}: {report.dropped!r}"
        )
    settings = [name for what in whats if what.startswith("settings")
                for name in what.split(": ", 1)[1].split(", ")]
    assert sum("description of the picture" in what for what in whats) == 2, whats
    assert "alt" not in settings, f"the attribute is not listed a second time: {whats!r}"


def test_settings_and_formatting_are_one_line_each():
    """PRESS-0294: an entry's unread attributes and styles are each said in
    one line, naming every one, rather than a line per tag.

    Breaks when each is listed on its own line again, or one is left out of
    the line (PRESS-0007 §4.3 still has every one listed)."""
    _text, dropped = convert(
        '<p class="lead" id="top" style="font-size:2em">a</p>'
        '<p class="lead" style="text-align:center">b</p>', _by_address, _by_id)
    settings = [what for what in dropped if what.startswith("settings")]
    formatting = [what for what in dropped if what.startswith("formatting")]
    assert len(settings) == 1 and settings[0].endswith(": class, id"), dropped
    assert len(formatting) == 1 and formatting[0].endswith(
        ": font-size 2em, text-align center"), dropped


# ----------------------------------------------------------- INV-11 -------

_INDEX = (
    "<!doctype html>\n"
    '<link rel="stylesheet" href="assets/site.css?v=0123abcd">\n'
    '<link rel="alternate" href="https://elsewhere.example.org/feed?v=12ab">\n'
    "<body>\n"
    '  <!-- HEADER:START page="Home" animate nonav -->\n'
    "  <header>yesterday's header</header>\n"
    "  <!-- HEADER:END -->\n"
    "<main>his words, and a ?v=1234 in them</main>\n"
    "\t<!-- FOOTER:START -->\n"
    "\t<footer>yesterday's footer</footer>\n"
    "\t<!-- FOOTER:END -->\n"
    "<script src='assets/site.js?v=89ef'></script>\n"
)
_INDEX_CARRIED = (
    "<!doctype html>\n"
    '<link rel="stylesheet" href="assets/site.css">\n'
    '<link rel="alternate" href="https://elsewhere.example.org/feed?v=12ab">\n'
    "<body>\n"
    '  <!-- HEADER:START page="Home" animate nonav -->\n'
    "  <!-- HEADER:END -->\n"
    "<main>his words, and a ?v=1234 in them</main>\n"
    "\t<!-- FOOTER:START -->\n"
    "\t<!-- FOOTER:END -->\n"
    "<script src='assets/site.js'></script>\n"
)
_ABOUT = (
    '<link rel="stylesheet" href="../assets/site.css?v=0123abcd">\r\n'
    '<!-- HEADER:START page="About" --><nav>old</nav>\r\n'
    '    <!--HEADER:END-->\r\n'
    "<p>about him</p>\r\n"
)
_ABOUT_CARRIED = (
    '<link rel="stylesheet" href="../assets/site.css">\r\n'
    '<!-- HEADER:START page="About" -->\n'
    '    <!--HEADER:END-->\r\n'
    "<p>about him</p>\r\n"
)


def test_fixed_pages_and_furniture_come_across(tmp_path):
    """INV-11: each fixed page is the live page with its marker pairs emptied
    and its stamps removed, and nothing else changed; and `header` with
    `navigation` put back in place of {{NAVIGATION}} equals today's header
    template.

    Breaks when text between the markers survives, a stamp is left, a byte
    outside the markers changes, or the navigation is cut short (spec §5)."""
    site = {"index.html": _INDEX, "pages/about.html": _ABOUT, "other.html": "<p>not a page</p>",
            "assets/site.css": "body {}\n"}
    export, originals, into = _world(tmp_path, _export(_item(1, slug="one")), live_site=site)

    report = _run(export, originals, into)

    assert report.pages == ("about", "index"), f"the pages carried, sorted: {report.pages!r}"
    assert store.list_html(into, store.PAGES_FOLDER) == ("about", "index"), (
        "only index.html and pages/<name>.html are fixed pages"
    )
    for name, expected in (("index", _INDEX_CARRIED), ("about", _ABOUT_CARRIED)):
        carried = store.read_html(store.html_path_for(into, store.PAGES_FOLDER, name))
        assert carried == expected, f"{name}: markers emptied, stamps removed, nothing else"

    furniture = {name: store.read_html(store.html_path_for(into, store.FURNITURE_FOLDER, name))
                 for name in store.FURNITURE_NAMES}
    assert furniture["footer"] == _FOOTER, "the footer template, as it is"
    assert "<nav" not in furniture["header"], "the navigation is cut out of the header"
    assert "\n{{NAVIGATION}}\n" in furniture["header"], "and a line of its own stands in for it"
    assert furniture["navigation"].startswith("    <nav class=") and \
        furniture["navigation"].endswith("</nav>"), (
        f"the navigation is the element, indentation and all: {furniture['navigation']!r}"
    )
    rebuilt = furniture["header"].replace("{{NAVIGATION}}", furniture["navigation"])
    assert rebuilt == _HEADER, "putting the navigation back gives the template byte for byte"


@pytest.mark.parametrize("site, templates, why", [
    ({"pages/x.html": '<!-- HEADER:START page="X" -->\n<p>x</p>\n'}, None, "a START with no END"),
    ({"pages/x.html": "<p>x</p>\n<!-- FOOTER:END -->\n"}, None, "an END with no START"),
    ({"pages/x.html": "<!-- HEADER:START -->\n<!-- FOOTER:END -->\n"}, None,
     "an END of the other kind"),
    ({"pages/index.html": "<p>again</p>\n"}, None, "the name index taken twice"),
    ({"pages/sub/deep.html": "<p>deep</p>\n"}, None, "a file under pages/ that is no page"),
    ({"pages/notes.txt": "a note\n"}, None, "a file under pages/ that is no page"),
    ({}, {"header.html": "<header></header>\n", "footer.html": _FOOTER}, "a header with no nav"),
    ({}, {"header.html": _HEADER + _HEADER, "footer.html": _FOOTER}, "a header with two navs"),
    ({"index.html": None}, None, "a live site with no index.html"),
    ({"assets/site.css": None}, None, "a live site with no assets/"),
])
def test_a_site_that_cannot_be_carried_stops_import(tmp_path, site, templates, why):
    """INV-11, §4.9 and §6: each of these stops Import, and nothing is made."""
    live = {"index.html": "<p>home</p>\n", "assets/site.css": "body {}\n"}
    live.update(site)
    live = {path: data for path, data in live.items() if data is not None}
    export, originals, into = _world(tmp_path, _export(_item(1, slug="one")),
                                     live_site=live, templates=templates)
    before = sorted(p.name for p in tmp_path.iterdir())
    with pytest.raises(ImportStopped) as stopped:
        _run(export, originals, into)
    assert sorted(p.name for p in tmp_path.iterdir()) == before, f"{why}: nothing is made"
    assert str(tmp_path) not in str(stopped.value), f"{why}: the message names no full path"


# ----------------------------------------------------------- INV-12 -------


def test_the_site_assets_are_copied_for_previews(tmp_path):
    """INV-12: INTO/<PREVIEW_ASSETS>/ holds every file of the live assets/
    folder byte for byte, and nothing from outside it; and PREVIEW_ASSETS is
    preview-assets.

    Breaks when a file is left out, or the name changes after a folder has
    been handed over, so the Face finds no copy and every preview loses its
    look (spec §5)."""
    # The name is written out here, never imported from paths: shared, the test
    # would compare paths against itself (the project CLAUDE.md, INV-5 there).
    from pressless import paths
    assert paths.PREVIEW_ASSETS == "preview-assets", "every handed folder binds to this name"

    assets = {"assets/site.css": "body {}\n", "assets/img/deep/logo.png": b"\x89PNG\x00\xff",
              "assets/fonts/a.woff2": b"\x00\x01"}
    site = {"index.html": "<p>home</p>\n", "robots.txt": "User-agent: *\n", **assets}
    export, originals, into = _world(tmp_path, _export(_item(1, slug="one")), live_site=site)

    _run(export, originals, into)

    copy = into / "preview-assets"
    held = sorted(path.relative_to(copy).as_posix() for path in copy.rglob("*") if path.is_file())
    assert held == sorted(path.removeprefix("assets/") for path in assets), (
        f"the copy holds what assets/ holds and nothing else: {held!r}"
    )
    for path in assets:
        assert (copy / path.removeprefix("assets/")).read_bytes() == \
            (tmp_path / "live-site" / path).read_bytes(), f"{path} byte for byte"


# ----------------------------------------------------------- INV-10 -------

# The whole of what Import may import, by full dotted name. An ALLOWLIST, as
# PRESS-0004 INV-7's test is: a denylist is only ever as long as the last
# person's imagination (PRESS-0110). Add a name only for a module that reaches
# no network, and say what needs it.
_ALLOWED_IMPORTS = {
    "__future__",
    "collections", "collections.abc",   # Lookup's Callable
    "contextlib",                       # _writing, naming what a failed write was
    "dataclasses",                      # Dropped and Report
    "datetime",                         # an entry's and a comment's date
    "email", "email.utils",             # a post's RSS pubDate (PRESS-0392)
    "difflib",                          # the self-check's line comparison
    "html", "html.parser",              # reading a markup body
    "json",                             # a social-link block's attributes
    "os", "pathlib", "shutil", "tempfile",  # the folder of step 5 and the copies
    "re", "sys", "unicodedata",
    "urllib", "urllib.parse",           # decoding a slug and an address -- never fetching
    "xml", "xml.etree", "xml.etree.ElementTree",  # the export
    "pressless", "pressless.marks", "pressless.paths", "pressless.store",
    # PRESS-0125: the Import anyone runs writes a whole site through the
    # parts that own each piece, and unpacks a media download.
    "pressless.blocks", "pressless.builder", "pressless.look", "pressless.menu",
    "pressless.sitefile", "pressless.starter", "pressless.templates", "zipfile",
    # PRESS-0210: a folder of pages: an SVG as a data: address, a page's old
    # path, a damaged ZIP, the record of what came in, and the Report's words.
    "base64", "posixpath", "zlib", "pressless.safe_write", "pressless.words",
    # PRESS-0385: a page's charset label read as a browser reads it, and a
    # damaged LZMA member named as a damaged ZIP.
    "codecs", "lzma",
    # PRESS-0401: an error's reason without its path; imports nothing.
    "pressless.os_reason",
    # PRESS-0409: whether a ZIP member stays inside; imports nothing.
    "pressless.zip_member",
    # PRESS-0464: how far a bring-in has got; imports nothing.
    "pressless.progress",
}


def _is_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def test_import_reaches_no_network():
    """INV-10: Import reaches no network -- every module of pressless_import
    but `fetch`, which PRESS-0125 § 4.4 owns, imports only what the allowlist
    names, compared by full dotted name, so `urllib.parse` is admitted and
    `urllib.request` is not.

    Breaks when a module other than `fetch` gains a network import (spec §5)."""
    package = Path(pressless_import.__file__).parent
    modules = sorted(path for path in package.glob("*.py") if path.name != "fetch.py")
    assert (package / "fetch.py").is_file(), "the one exempt module is where it is named"
    seen = set()
    for module in modules:
        tree = ast.parse(module.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    seen.add(alias.name)
                    assert alias.name in _ALLOWED_IMPORTS, (
                        f"{module.name} imports {alias.name}, which the allowlist does not admit"
                    )
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                seen.add(node.module)
                assert node.module in _ALLOWED_IMPORTS, (
                    f"{module.name} imports from {node.module}, which the allowlist does not admit"
                )
                for alias in node.names:
                    dotted = f"{node.module}.{alias.name}"
                    if _is_module(dotted):
                        seen.add(dotted)
                        assert dotted in _ALLOWED_IMPORTS, (
                            f"{module.name} imports {dotted}, which the allowlist does not admit"
                        )
    assert "xml.etree.ElementTree" in seen, (
        f"the walk saw no import of the export's parser, so it is not reading "
        f"pressless_import at all: {sorted(seen)!r}"
    )


def test_run_reaches_no_network(tmp_path, monkeypatch):
    """INV-10: the maintainer's run completes with every socket refused, a
    picture whose original is missing included -- it is listed, never fetched.

    Breaks when a picture is fetched from the old site by the maintainer's run."""
    import socket

    def refused(*args, **kwargs):
        raise AssertionError("the maintainer's run opened a socket")

    monkeypatch.setattr(socket, "socket", refused)
    monkeypatch.setattr(socket, "create_connection", refused)
    monkeypatch.setattr(socket, "getaddrinfo", refused)
    export, originals, into = _world(tmp_path, _export(
        _item(20, kind="attachment", status="inherit", attachment="2012/05/gone.jpg"),
        _item(1, slug="one", body=f'<p>x</p><img src="{UPLOADS}/2012/05/gone.jpg">'),
    ))
    report = _run(export, originals, into)
    assert report.unfetched and store.list_slugs(into, draft=False) == ("one",)


@pytest.mark.parametrize("attachment",
                         ["{outside}", "../outside.jpg", "2012/05/../../../outside.jpg"])
def test_an_attachment_address_leaving_the_uploads_folder_stops_it(tmp_path, attachment):
    """PRESS-0135 #33: an attachment's upload path is joined onto ORIGINALS and
    the file copied into INTO, which is handed on. A path that is absolute, or
    climbs out with `..`, reached any file the maintainer can read: pathlib
    drops the left side for an absolute right side. It stops the run and copies
    nothing.

    Breaks when the upload path is joined without checking it stays inside.
    """
    outside = tmp_path / "outside.jpg"
    outside.write_bytes(b"not an upload")
    address = attachment.format(outside="/" + str(outside).lstrip("/"))
    export, originals, into = _world(tmp_path, _export(
        _item("1", slug="seaside", body="Words."),
        _item("9", kind="attachment", attachment=address)),
        {"2012/05/real.jpg": b"an upload"})
    _stops(tmp_path, export, originals, into)


def test_markup_nested_too_deeply_stops_it_by_name(tmp_path):
    """PRESS-0135 #37: the converter walks the tree recursively, and every
    unclosed tag nests the next, so a few hundred unclosed ones raised a raw
    RecursionError -- a traceback, not the ImportStopped decision 9's run
    ends on. Marks caps its own nesting for the same reason (PRESS-0054).

    Breaks when the conversion's RecursionError escapes untyped.
    """
    export, originals, into = _world(tmp_path, _export(
        _item("1", slug="seaside", body="<p>" + "<b>" * 5000 + "deep</p>")))
    _stops(tmp_path, export, originals, into)


def test_a_report_prints_no_control_characters(tmp_path, monkeypatch, capsys):
    """PRESS-0135 #38: the report and a stop's message print alt text,
    addresses and upload paths from the export as they came, and decision 9
    makes the maintainer read that report. A character reference to ESC in an
    attribute, or %1b in an address, printed raw lets a crafted export rewrite
    the lines on his terminal. Control and format characters print escaped.

    Breaks when anything from the export reaches the terminal unescaped.
    """
    import pressless_import as imp

    hostile = "\x1b[2Jwiped‮"
    report = imp.Report(1, 0, 0, 0, ((hostile, "seaside"),), (), ("about",),
                        (imp.Dropped("seaside", hostile),))
    monkeypatch.setattr(imp, "run", lambda *args: report)
    assert imp.main(["a", "b", "c", "d", "into"]) == 0

    def stopped(*args):
        raise imp.ImportStopped(f"attachment {hostile} is missing")

    monkeypatch.setattr(imp, "run", stopped)
    assert imp.main(["a", "b", "c", "d", "into"]) == 1
    printed = capsys.readouterr()
    for stream in (printed.out, printed.err):
        assert "\x1b" not in stream and "‮" not in stream, repr(stream)
        assert "\\x1b" in stream, repr(stream)


# ------------------------------------- PRESS-0125: what both runs share ----
#
# docs/specs/PRESS-0125-wordpress-import.md § 5. These hold for the
# maintainer's run as for the Import anyone runs, since the code is shared
# (§ 3 decision 8).


def test_an_export_declaring_entities_is_refused(tmp_path, monkeypatch):
    """PRESS-0125 INV-2: an export declaring a DOCTYPE or an entity is
    refused before parsing, wherever in the prolog the declaration sits.

    Breaks when the check reads only the first line, and the declaration
    follows a comment."""
    import xml.etree.ElementTree as ET

    def parsed(*args, **kwargs):
        raise AssertionError("the export reached xml.etree")

    monkeypatch.setattr(ET, "fromstring", parsed)
    monkeypatch.setattr(ET, "parse", parsed)
    monkeypatch.setattr(ET, "XMLPullParser", parsed)
    valid = _export(_item(1, slug="one"))
    head, rest = valid.split("\n", 1)
    nested = ('<!DOCTYPE rss [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;&a;">]>\n')
    for text in (head + "\n<!-- a comment first -->\n" + nested + rest,
                 head + "\n" + '<!DOCTYPE rss SYSTEM "x.dtd">\n' + rest,
                 head + "\n<!-- one -->\n<!ENTITY lone 'x'>\n" + rest):
        export = tmp_path / "export.xml"
        export.write_text(text, encoding="utf-8")
        with pytest.raises(ImportStopped, match="not a WordPress export Pressless can read"):
            pressless_import.read(export)


def test_an_export_of_tiny_elements_is_refused_as_it_is_read(tmp_path, monkeypatch):
    """PRESS-0125 § 4.3: an export far denser in elements than WordPress
    writes is refused as it is read, before its tree outgrows the memory a
    real export of its size takes.

    Breaks when the size limit is the only one, so a file of empty elements
    builds a tree many times its own size."""
    valid = _export(_item(1, slug="one"))
    dense = valid.replace("</channel>", "<x/>" * 300_000 + "</channel>", 1)
    export = tmp_path / "export.xml"
    export.write_text(dense, encoding="utf-8")
    # Read in small pieces, so the count must span them.
    monkeypatch.setattr(pressless_import, "_PIECE", 4096)

    with pytest.raises(ImportStopped, match="not a WordPress export Pressless can read"):
        pressless_import.read(export)


def test_an_export_dense_in_attributes_is_refused_as_it_is_read(tmp_path):
    """PRESS-0125 § 4.3: each attribute counts against the bound as an
    element does, since each costs the tree an entry of its own.

    Breaks when only elements are counted, so one element holding a great
    many attributes builds a tree many times the file's size."""
    valid = _export(_item(1, slug="one"))
    attributes = " ".join(f'a{n}=""' for n in range(200_000))
    export = tmp_path / "export.xml"
    export.write_text(valid.replace("</channel>", f"<x {attributes}/></channel>", 1),
                      encoding="utf-8")

    with pytest.raises(ImportStopped, match="not a WordPress export Pressless can read"):
        pressless_import.read(export)


@pytest.mark.parametrize("encoding", ["Shift_JIS", "no-such-encoding"])
def test_an_export_in_an_encoding_the_reader_lacks_is_refused(tmp_path, encoding):
    """PRESS-0125 § 4.3: an export declaring an encoding the XML reader
    cannot read, a multi-byte one or an unknown name, is refused with the
    sentence every unreadable export gets.

    Breaks when `read` catches only ParseError, so the reader's ValueError or
    LookupError escapes every caller as an unexplained failure."""
    rest = _export(_item(1, slug="one")).split("\n", 1)[1]
    export = tmp_path / "export.xml"
    export.write_text(f'<?xml version="1.0" encoding="{encoding}"?>\n' + rest,
                      encoding="utf-8")

    with pytest.raises(ImportStopped, match="not a WordPress export Pressless can read"):
        pressless_import.read(export)


def test_reading_an_export_never_holds_the_whole_file(tmp_path):
    """PRESS-0125 § 4.3: the export is fed to the parser a piece at a time
    from the file, so reading it takes its tree and one piece, not its tree
    and the whole file besides.

    Breaks when `read` reads the file whole before parsing it."""
    import tracemalloc

    body = "<p>" + "word " * (4 * 1024 * 1024) + "</p>"
    export = tmp_path / "export.xml"
    export.write_text(_export(_item(1, slug="one", body=body)), encoding="utf-8")
    size = export.stat().st_size

    tracemalloc.start()
    try:
        pressless_import.read(export)
        _now, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    # The body's text is in the tree once; the whole file again would double it.
    assert peak < size * 1.5, f"reading a {size}-byte export peaked at {peak} bytes"


def test_a_post_body_naming_a_doctype_is_still_read(tmp_path):
    """The refusal reads the prolog, not the body: a post quoting an HTML
    page's `<!DOCTYPE html>` inside its CDATA is still an export."""
    export = tmp_path / "export.xml"
    export.write_text(_export(_item(1, slug="one", body="<p>&lt;!DOCTYPE html&gt;</p>"
                                    "<!DOCTYPE html>")), encoding="utf-8")
    assert pressless_import.read(export).channel.find("item") is not None


def test_waiting_posts_arrive_as_drafts(tmp_path):
    """PRESS-0125 INV-9: pending and scheduled posts arrive as drafts, each
    listed with how it was waiting.

    Breaks when _items keeps its three statuses."""
    export, originals, into = _world(tmp_path, _export(
        _item(1, status="pending", slug="for-review"),
        _item(2, status="future", slug="scheduled", date="2031-02-03 04:05:00"),
        _item(3, status="draft", slug="plain-draft"),
    ))

    report = _run(export, originals, into)

    assert sorted(store.list_slugs(into, draft=True)) == ["for-review", "plain-draft",
                                                          "scheduled"]
    assert sorted(report.waiting) == [("for-review", ""),
                                      ("scheduled", "2031-02-03 04:05")], (
        f"each waiting post is listed with what it waited for: {report.waiting!r}"
    )


def test_a_dangling_reply_is_carried(tmp_path):
    """PRESS-0125 INV-10: a reply whose parent is not among the comments
    carried is written at the top level and listed.

    Breaks when the reply is dropped, or written as is and refused."""
    export, originals, into = _world(tmp_path, _export(
        _item(1, slug="one", comments=[_comment(101), _comment(102, parent="999")]),
    ))

    report = _run(export, originals, into)

    comments = store.read_comments(store.comments_path_for(into, "one"))
    assert [(c.identifier, c.parent) for c in comments] == [("101", ""), ("102", "")]
    assert any("102" in what for what in _whats(report, "one")), report.dropped


def test_a_comment_that_cannot_be_held_is_listed_and_skipped(tmp_path):
    """PRESS-0125 § 4.3: a comment whose date cannot be read, or whose
    identifier is empty or repeated, is listed and skipped; Import carries on."""
    export, originals, into = _world(tmp_path, _export(
        _item(1, slug="one", comments=[
            _comment(101), _comment(102, date="not a date"), _comment(""),
            _comment(101, content="the same identifier again")]),
    ))

    report = _run(export, originals, into)

    comments = store.read_comments(store.comments_path_for(into, "one"))
    assert [c.identifier for c in comments] == ["101"]
    assert comments[0].body == "Lovely.", "the first of a repeated identifier is kept"
    assert len([w for w in _whats(report, "one") if "comment" in w]) == 3, report.dropped


def test_a_brace_in_the_words_never_forms_a_mark():
    """PRESS-0007 § 4.3: Marks syntax written as text in a post reaches the
    page as the same text, and the self-check finds nothing changed.

    Breaks when a `{photo:` in the words becomes a live mark, which stops
    every publish where it names no held photograph."""
    body = "<p>{photo: gone.jpg}</p><p>see {link: https://example.org}here{/}</p>"
    text, _dropped = convert(body, _by_address, _by_id)
    assert "{photo:" not in text and "{link:" not in text, text
    assert visible_lines(render(text, lambda name: name)) == visible_lines(body), text
    assert pressless_import._differences(body, text) == []


def test_script_and_style_are_dropped_and_listed():
    """PRESS-0125 INV-11: script and style contents never reach a body, and
    each is listed; list items, cells, rules and preformatted lines each keep
    their own line in the conversion, as `visible_lines` sees them.

    Breaks when only one of the two functions gains the splits."""
    text, dropped = convert("<p>a</p><script>var shown = 1;</script><style>p {}</style>"
                            "<p>b</p>", _by_address, _by_id)
    assert "shown" not in text and "{}" not in text, text
    assert any(what.startswith("code the old site ran") for what in dropped), dropped
    assert any(what.startswith("styling code") for what in dropped), dropped

    for markup in ("<ul><li>one</li><li>two</li></ul>",
                   "<table><tr><td>one</td><td>two</td></tr></table>",
                   "<p>one</p><hr><p>two</p>",
                   "<pre>one\ntwo</pre>"):
        text, _dropped = convert(markup, _by_address, _by_id)
        shown = visible_lines(render(text, lambda name: name))
        assert shown == ("one", "two") == visible_lines(markup), (markup, text, shown)


def test_a_classic_post_keeps_its_paragraphs():
    """PRESS-0125 INV-8: a classic body keeps its paragraphs; block content
    converts as it is.

    Breaks when `is_markup` decides, so the `em` makes it one paragraph."""
    from pressless_import import autop, wordpress_markup

    classic = "One <em>word</em>.\n\nTwo."
    text, _dropped = convert(classic, _by_address, _by_id, markup=wordpress_markup)
    assert text == "One *word*.\n\nTwo.", text
    assert visible_lines(autop(classic)) == ("One word.", "Two.")

    blocks = ("<!-- wp:paragraph --><p>One <em>word</em>.\n\nTwo.</p><!-- /wp:paragraph -->")
    text, _dropped = convert(blocks, _by_address, _by_id, markup=wordpress_markup)
    assert text == "One *word*. Two.", f"block content converts as it is: {text!r}"

    assert autop("a\nb") == "<p>a<br>\nb</p>", "a lone newline is a line break"
    assert autop("<pre>a\n\nb</pre>") == "<pre>a\n\nb</pre>", "pre is left alone"
    assert autop("<ul>\n<li>a</li>\n</ul>\n\nNext") == "<ul>\n<li>a</li>\n</ul>\n<p>Next</p>"


def test_autop_breaks_lines_beside_block_tags_and_never_inside_a_tag():
    """PRESS-0125 § 4.5: a lone newline between words is a line break in a
    run that also holds a block tag, and a newline inside a tag or a comment
    is left as it is.

    Breaks when a run holding a block tag is passed through whole, or a
    <br> is written inside a tag that spans two lines."""
    from pressless_import import autop

    poem = "Line one\nLine two\n<blockquote>Quoted\nback</blockquote>\nAfter"
    assert visible_lines(autop(poem)) == ("Line one", "Line two", "Quoted", "back", "After")
    assert autop('<img src="x"\nalt="y">') == '<p><img src="x"\nalt="y"></p>'
    assert visible_lines(autop('Seen\n<img src="x"\nalt="y">')) == ("Seen",)
    assert autop("a<!-- x\n\ny -->b") == "<p>a<!-- x\n\ny -->b</p>"
    assert autop("<div>\nx\n</div>") == "<div>\nx\n</div>", "beside a block tag is no break"


# ------------------------------------ PRESS-0125: the Import anyone runs ----


def _bring(tmp_path: Path, export_text: str, media: dict[str, bytes] | None = None, *,
           unfetched: dict[str, str] | None = None, look: str = "meadow"):
    """bring_in over a site folder holding the export and `media` in its own
    import folder, as the wizard leaves them."""
    from pressless_import import bring_in

    site = tmp_path / "site"
    held = site / "import"
    _files(held / "media", media or {})
    (held / "export.xml").write_text(export_text, encoding="utf-8")
    report = bring_in(held / "export.xml", held / "media", site, look,
                      unfetched=unfetched or {})
    return site, report


def _jpeg() -> bytes:
    import io

    from PIL import Image
    out = io.BytesIO()
    Image.new("RGB", (4, 3), "teal").save(out, "JPEG")
    return out.getvalue()


def _meta(key, value):
    return (f"<wp:postmeta><wp:meta_key><![CDATA[{key}]]></wp:meta_key>"
            f"<wp:meta_value><![CDATA[{value}]]></wp:meta_value></wp:postmeta>")


def test_a_missing_original_is_listed_and_the_entry_carried(tmp_path):
    """PRESS-0125 INV-5: a file that cannot be had never stops Import -- one
    attachment answering 404 is listed, its entry is written with no
    `{photo:` mark, and the site builds.

    Breaks when the mark is written, so every publish stops on it."""
    from test_builder import _settings
    from test_importer_fetch import GLOBAL, _Answer, _Network

    from pressless import builder
    from pressless_import import fetch, read

    export_text = _export(
        _item(20, kind="attachment", status="inherit", attachment="2012/05/gone.jpg"),
        _item(21, kind="attachment", status="inherit", attachment="2012/05/here.jpg"),
        _item(1, slug="pictures", body=f'<p>x</p><img src="{UPLOADS}/2012/05/gone.jpg">'
                                       f'<img src="{UPLOADS}/2012/05/here.jpg">'),
    )
    export = tmp_path / "export.xml"
    export.write_text(export_text, encoding="utf-8")
    base = f"{SITE_HOST}/wp-content/uploads/2012/05"
    network = _Network({SITE_HOST: [GLOBAL]}, {f"{base}/gone.jpg": _Answer(404),
                                               f"{base}/here.jpg": _Answer(200, _jpeg())})
    fetched = tmp_path / "fetched"
    missing = fetch.fetch_all(read(export), fetched, lambda: 10**12,
                              resolve=network.resolve, connect=network.connect)

    site, report = _bring(tmp_path, export_text,
                          {path.relative_to(fetched).as_posix(): path.read_bytes()
                           for path in fetched.rglob("*") if path.is_file()},
                          unfetched=missing)

    body = store.read(store.path_for(site, "pictures", draft=False)).body
    assert "{photo: here.jpg}" in body and "{photo: gone" not in body, body
    assert dict(report.unfetched)["2012/05/gone.jpg"] == "the old site answered 404", (
        report.unfetched)
    builder.build(site, _settings(site_folder=site), tmp_path / "built")
    assert (tmp_path / "built" / "photographs").is_dir()


def test_a_media_zip_fills_gaps_only(tmp_path):
    """PRESS-0125 INV-6: a media download fills only missing places, matched
    by place; a member that would leave import/media/ refuses the download.

    Breaks when members are matched by bare name."""
    import zipfile

    from pressless_import import unpack_media

    media = tmp_path / "media"
    _files(media, {"2012/05/fetched.jpg": b"fetched"})
    missing = ("2012/05/fetched.jpg", "2013/06/gap.jpg", "2014/07/other.jpg")

    def download(*members) -> Path:
        made = tmp_path / f"media-{len(list(tmp_path.glob('media-*')))}.zip"
        with zipfile.ZipFile(made, "w") as out:
            for member in members:
                if isinstance(member, zipfile.ZipInfo):
                    out.writestr(member, "x")
                else:
                    out.writestr(member, f"from the download: {member}")
        return made

    link = zipfile.ZipInfo("uploads/2013/06/gap.jpg")
    link.external_attr = 0o120777 << 16
    for refused in (download("../x.jpg"), download("/abs.jpg"), download(link),
                    download("a\\..\\b.jpg")):
        with pytest.raises(ImportStopped):
            unpack_media(refused, media, missing, lambda: 10**9)
        assert not (media / "2013").exists(), "a refused download writes nothing"

    filled = unpack_media(download("wp-content/uploads/2012/05/fetched.jpg",
                                   "elsewhere/gap.jpg", "uploads/2013/06/gap.jpg",
                                   "2014/07/other.jpg.bak"),
                          media, missing, lambda: 10**9)

    assert filled == ("2013/06/gap.jpg",), filled
    assert (media / "2012/05/fetched.jpg").read_bytes() == b"fetched"
    assert (media / "2013/06/gap.jpg").read_text() == "from the download: uploads/2013/06/gap.jpg"
    assert not (media / "2014").exists()
    with pytest.raises(ImportStopped):
        unpack_media(download("uploads/2014/07/other.jpg"), media, missing, lambda: 3)


# 2013/06/CON.jpg holds no `:`, so on every system only the place check
# refuses it.
@pytest.mark.parametrize("place", ["ABSOLUTE", "C:/Users/u/Startup/x.bat",
                                   "http://old.example.org/x.jpg", "2013/06/CON.jpg"])
def test_a_media_zip_fills_only_places_import_may_use(tmp_path, place):
    """PRESS-0125 INV-6: a missing place keyed by an attachment's raw address,
    as fetch_all keys one with no usable place, is never filled, so no member
    lands outside import/media/ or under a name the Store never reads.

    A member whose name holds a `:` is refused with the whole download
    (zip_member.stays_inside, PRESS-0383), which writes nothing either.

    Breaks when unpack_media joins a place onto media/ without checking it."""
    import zipfile

    from pressless_import import ImportStopped, unpack_media

    outside = tmp_path / "outside" / "x.desktop"
    place = outside.as_posix() if place == "ABSOLUTE" else place
    media = tmp_path / "media"
    media.mkdir()
    made = tmp_path / "media.zip"
    with zipfile.ZipFile(made, "w") as out:
        out.writestr(f"a/{place}", "planted")

    if ":" in place:
        with pytest.raises(ImportStopped):
            unpack_media(made, media, (place,), lambda: 10**9)
    else:
        assert unpack_media(made, media, (place,), lambda: 10**9) == ()
    assert not outside.exists(), "a member was written outside import/media/"
    assert not list(media.rglob("*")), "a member was written under a raw address"


def test_a_media_zip_member_larger_than_a_file_may_be_is_not_taken(tmp_path, monkeypatch):
    """PRESS-0125 § 4.4: a member over builder.FILE_LARGEST fills nothing, as
    a fetch of it would stop there.

    Breaks when a member of any size is carried into photographs/ or files/."""
    import zipfile

    from pressless import builder
    from pressless_import import unpack_media

    monkeypatch.setattr(builder, "FILE_LARGEST", 4)
    media = tmp_path / "media"
    made = tmp_path / "media.zip"
    with zipfile.ZipFile(made, "w") as out:
        out.writestr("2013/06/big.jpg", "12345")
        out.writestr("2013/06/small.jpg", "1234")

    filled = unpack_media(made, media, ("2013/06/big.jpg", "2013/06/small.jpg"),
                          lambda: 10**9)

    assert filled == ("2013/06/small.jpg",), filled
    assert not (media / "2013/06/big.jpg").exists()


def test_a_media_zip_takes_the_first_member_naming_a_place(tmp_path, monkeypatch):
    """PRESS-0125 § 4.4: where several members end in a place, the first in
    the download's order fills it, and a first one too large fills nothing
    rather than giving way to a later one.

    Breaks when a later member wins, as an index keeping the last would."""
    import zipfile

    from pressless import builder
    from pressless_import import unpack_media

    monkeypatch.setattr(builder, "FILE_LARGEST", 4)
    media = tmp_path / "media"
    made = tmp_path / "media.zip"
    with zipfile.ZipFile(made, "w") as out:
        out.writestr("a/2013/06/x.jpg", "one")
        out.writestr("b/2013/06/x.jpg", "two")
        out.writestr("a/2013/06/y.jpg", "12345")
        out.writestr("b/2013/06/y.jpg", "1234")

    filled = unpack_media(made, media, ("2013/06/x.jpg", "2013/06/y.jpg"), lambda: 10**9)

    assert filled == ("2013/06/x.jpg",), filled
    assert (media / "2013/06/x.jpg").read_text() == "one"


def test_a_media_zip_matches_names_as_their_maker_wrote_them(tmp_path):
    """PRESS-0125 § 4.4: a member named in UTF-8 without the ZIP's UTF-8
    flag, or with its accents decomposed as macOS writes them, still fills
    its place.

    Breaks when members are matched by the name zipfile decodes as cp437."""
    import unicodedata
    import zipfile

    from pressless_import import unpack_media

    media = tmp_path / "media"
    made = tmp_path / "media.zip"
    with zipfile.ZipFile(made, "w") as out:
        out.writestr("2013/06/café.jpg", "flagless")
        out.writestr(unicodedata.normalize("NFD", "2013/06/crème.jpg"), "decomposed")
    # Clear the UTF-8 flag on the first member only, as many tools write it.
    data = bytearray(made.read_bytes())
    for signature, at in ((b"PK\x03\x04", 7), (b"PK\x01\x02", 9)):
        start = data.find(signature)
        data[start + at] &= ~0x08
    made.write_bytes(bytes(data))
    with zipfile.ZipFile(made) as check:
        assert check.infolist()[0].filename != "2013/06/café.jpg", "the flag is still set"

    filled = unpack_media(made, media, ("2013/06/café.jpg", "2013/06/crème.jpg"),
                          lambda: 10**9)

    assert filled == ("2013/06/café.jpg", "2013/06/crème.jpg"), filled
    assert (media / "2013/06/café.jpg").read_text() == "flagless"


def test_a_media_zip_follows_no_link_out_of_media(tmp_path):
    """PRESS-0125 INV-6: a place whose folder in import/media/ is a link
    elsewhere is not filled, so the write stays inside media/.

    Breaks when unpack_media checks the place's spelling but not where it
    lands."""
    import zipfile

    from pressless_import import unpack_media

    media, outside = tmp_path / "media", tmp_path / "outside"
    media.mkdir()
    outside.mkdir()
    try:
        (media / "2013").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("this system makes a link only with a privilege the suite lacks")
    made = tmp_path / "media.zip"
    with zipfile.ZipFile(made, "w") as out:
        out.writestr("2013/06/x.jpg", "planted")

    assert unpack_media(made, media, ("2013/06/x.jpg",), lambda: 10**9) == ()
    assert not list(outside.rglob("*"))


def test_a_media_zip_that_cannot_be_written_keeps_what_it_filled(tmp_path, monkeypatch):
    """PRESS-0125 § 4.4: a write on this computer that fails stops the
    unpacking with a stop saying so, not that the download is unreadable,
    and names the places already filled.

    Breaks when a failed write is reported as an unreadable download, and
    the places it filled are lost."""
    import zipfile

    from pressless_import import MediaNotWritten, unpack_media

    media = tmp_path / "media"
    made = tmp_path / "media.zip"
    with zipfile.ZipFile(made, "w") as out:
        out.writestr("2013/06/a.jpg", "a")
        out.writestr("2013/06/b.jpg", "b")
    real = shutil.copyfileobj

    def full(source, target, *args, **kwargs):
        if Path(target.name).name == ".b.jpg.part":
            raise OSError(28, "No space left on device")
        return real(source, target, *args, **kwargs)

    monkeypatch.setattr(shutil, "copyfileobj", full)
    with pytest.raises(MediaNotWritten) as stopped:
        unpack_media(made, media, ("2013/06/a.jpg", "2013/06/b.jpg"), lambda: 10**9)

    assert stopped.value.filled == ("2013/06/a.jpg",), stopped.value.filled
    assert "could not be read" not in str(stopped.value), stopped.value
    assert (media / "2013/06/a.jpg").read_text() == "a"
    assert not (media / "2013/06/b.jpg").exists()
    assert not list(media.rglob(".*.part"))


def _cut_partway(files: dict[str, bytes], *, blanked: bool = False) -> bytes:
    """A ZIP of `files`, compressed, whose last member's data stops halfway,
    as a download that lost part of itself does. Its directory still follows,
    so the members before the cut read whole. `blanked` keeps the member's
    length and blanks its second half instead, so the damage shows only as
    it is read."""
    import io
    import struct
    import zipfile

    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as made:
        for name, content in files.items():
            made.writestr(name, content)
    whole = out.getvalue()
    last = zipfile.ZipFile(io.BytesIO(whole)).infolist()[-1]
    at = last.header_offset
    name_size, extra_size = struct.unpack("<HH", whole[at + 26:at + 30])
    start = at + 30 + name_size + extra_size
    cut = start + last.compress_size // 2
    if blanked:
        end = start + last.compress_size
        return whole[:cut] + bytes(end - cut) + whole[end:]
    # The directory's place is in the last 22 bytes, at their 16th; it moves
    # back to just after the cut.
    end = len(whole) - 22
    directory = struct.unpack("<I", whole[end + 16:end + 20])[0]
    moved = whole[:cut] + whole[directory:]
    end = len(moved) - 22
    return moved[:end + 16] + struct.pack("<I", cut) + moved[end + 20:]


# Data that does not compress away, so half of it is a real cut.
_UNEVEN = bytes((i * 7919 + i // 13) % 256 for i in range(40_000))


@pytest.mark.parametrize("blanked", [False, True], ids=["cut short", "blanked"])
def test_a_media_zip_cut_partway_keeps_what_it_filled(tmp_path, blanked):
    """PRESS-0125 § 4.4 (PRESS-0484): a media download whose data stops
    partway, or is blanked from there, stops the unpacking as damaged, and
    names the places filled before the damage, which stay filled.

    Breaks when the damage escapes as an unexpected error, or reads as a
    download that filled nothing, and the places it filled are lost."""
    from pressless_import import MediaDamaged, unpack_media

    media = tmp_path / "media"
    made = tmp_path / "media.zip"
    made.write_bytes(_cut_partway({"2013/06/a.jpg": b"a", "2013/06/b.jpg": _UNEVEN},
                                 blanked=blanked))

    with pytest.raises(MediaDamaged) as stopped:
        unpack_media(made, media, ("2013/06/a.jpg", "2013/06/b.jpg"), lambda: 10**9)

    assert stopped.value.filled == ("2013/06/a.jpg",), stopped.value.filled
    assert (media / "2013/06/a.jpg").read_bytes() == b"a"
    assert not (media / "2013/06/b.jpg").exists()
    assert not list(media.rglob(".*.part"))


def test_a_stop_leaves_the_store_empty(tmp_path):
    """PRESS-0125 INV-7: a Store refusal while writing leaves the Store
    holding no site, and the fetched files where they were.

    Breaks when files are written straight into the site's folder, or the
    stop does not name the entry it was writing."""
    with pytest.raises(ImportStopped, match="^the Store refused the entry two: "):
        _bring(tmp_path, _export(
            _item(20, kind="attachment", status="inherit", attachment="2012/05/a.jpg"),
            _item(1, slug="one"), _item(2, slug="two", categories=("a,b",))),
            {"2012/05/a.jpg": _jpeg()})
    site = tmp_path / "site"
    assert not store.holds_a_site(site)
    assert not (site / "import" / "work").exists()
    assert (site / "import" / "media" / "2012" / "05" / "a.jpg").is_file(), (
        "a fetched file is never lost to a stop")


def test_a_failed_file_move_puts_every_moved_file_back(tmp_path, monkeypatch):
    """PRESS-0125 INV-7: a drive failure moving the second held file into
    import/work/ moves the first back to import/media/, and the stop names the
    file it was moving.

    Breaks when a moved file is left inside the deleted work folder, or the
    stop loses the name of what failed."""
    import os

    real = os.rename
    moved = []

    def flaky(source, target):
        if "work" in Path(target).parts:
            moved.append(target)
            if len(moved) == 2:
                raise OSError(5, "the drive went away")
        return real(source, target)

    monkeypatch.setattr(os, "rename", flaky)
    with pytest.raises(ImportStopped,
                       match="^the file 2012/05/b.jpg could not be written: the drive went away$"):
        _bring(tmp_path, _export(
            _item(20, kind="attachment", status="inherit", attachment="2012/05/a.jpg"),
            _item(21, kind="attachment", status="inherit", attachment="2012/05/b.jpg"),
            _item(1, slug="one")), {"2012/05/a.jpg": _jpeg(), "2012/05/b.jpg": _jpeg()})
    held = tmp_path / "site" / "import"
    assert not (held / "work").exists()
    for name in ("a.jpg", "b.jpg"):
        assert (held / "media" / "2012" / "05" / name).is_file(), name


def test_run_names_what_it_could_not_write(tmp_path, monkeypatch):
    """INV-7: a write that fails in the maintainer's run stops it with a
    message naming what was being written, and INTO is never made.

    Breaks when the OSError escapes raw, or a part-written INTO is left."""
    export, originals, into = _world(tmp_path, _export(_item(1, slug="one")))

    def full(*args, **kwargs):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(shutil, "copytree", full)
    with pytest.raises(ImportStopped, match="^the preview copy of assets could not be "
                                            "written: No space left on device$"):
        _run(export, originals, into)
    assert not into.exists()
    assert not list(into.parent.glob(f".{into.name}-*")), "the work folder is removed"


_TWO_FILES = (_item(20, kind="attachment", status="inherit", attachment="2012/05/a.jpg"),
              _item(21, kind="attachment", status="inherit", attachment="2012/05/b.jpg"),
              _item(1, slug="one"))


def _again(tmp_path: Path):
    """bring_in once more over what the last one left, writing nothing first."""
    from pressless_import import bring_in

    held = tmp_path / "site" / "import"
    return bring_in(held / "export.xml", held / "media", tmp_path / "site", "meadow")


def test_a_second_bring_in_after_a_stop_in_the_moves_loses_no_held_file(tmp_path, monkeypatch):
    """PRESS-0125 § 4.7: where the first move into the site's folder fails, the
    Store still holds no site, and a second Bring it in finishes the moves
    rather than deleting import/work/ and the held files in it.

    Breaks when bring_in deletes import/work/ without asking import/moving."""
    import os

    real = os.rename
    moving = tmp_path / "site" / "import" / "moving"

    def first_move_fails(source, target):
        if moving.exists():
            monkeypatch.setattr(os, "rename", real)
            raise OSError(13, "the file is in use")
        return real(source, target)

    monkeypatch.setattr(os, "rename", first_move_fails)
    with pytest.raises(ImportStopped, match="Nothing was lost"):
        _bring(tmp_path, _export(*_TWO_FILES), {"2012/05/a.jpg": _jpeg(), "2012/05/b.jpg": _jpeg()})
    site = tmp_path / "site"
    assert not store.holds_a_site(site)

    with pytest.raises(ImportStopped, match="already holds a site"):
        _again(tmp_path)

    assert store.list_photographs(site) == ("a.jpg", "b.jpg")
    assert store.list_slugs(site, draft=False) == ("one",)


def test_a_note_that_cannot_be_written_puts_every_held_file_back(tmp_path, monkeypatch):
    """PRESS-0125 INV-7: where import/moving cannot be written, the held files
    go back to import/media/ and the stop names what failed.

    Breaks when the note is written outside the stop's putting back."""
    real = Path.write_bytes

    def no_note(self, data):
        if self.name == "moving":
            raise OSError(28, "No space left on device")
        return real(self, data)

    monkeypatch.setattr(Path, "write_bytes", no_note)
    with pytest.raises(ImportStopped, match="moves have begun could not be written"):
        _bring(tmp_path, _export(*_TWO_FILES), {"2012/05/a.jpg": _jpeg(), "2012/05/b.jpg": _jpeg()})
    held = tmp_path / "site" / "import"
    for name in ("a.jpg", "b.jpg"):
        assert (held / "media" / "2012" / "05" / name).is_file(), name
    assert not (held / "work").exists() and not (held / "moving").exists()


def test_a_file_that_would_not_go_back_goes_back_at_the_next_try(tmp_path, monkeypatch):
    """PRESS-0125 INV-7: where a held file cannot be moved back after a stop,
    import/work/ keeps it, and the next Bring it in puts it back first and
    carries it.

    Breaks when the stop deletes import/work/ after a failed move back."""
    import os

    real = os.rename
    into_work = []

    def flaky(source, target):
        if "work" in Path(target).parts:
            into_work.append(target)
            if len(into_work) == 2:
                raise OSError(5, "the drive went away")
        elif "work" in Path(source).parts:
            raise OSError(13, "the file is in use")
        return real(source, target)

    monkeypatch.setattr(os, "rename", flaky)
    with pytest.raises(ImportStopped, match="^the file 2012/05/b.jpg could not be written"):
        _bring(tmp_path, _export(*_TWO_FILES), {"2012/05/a.jpg": _jpeg(), "2012/05/b.jpg": _jpeg()})
    monkeypatch.setattr(os, "rename", real)
    site = tmp_path / "site"
    assert not (site / "import" / "media" / "2012" / "05" / "a.jpg").exists()

    report = _again(tmp_path)

    assert report.photographs == 2, report
    assert store.list_photographs(site) == ("a.jpg", "b.jpg")


def test_each_held_file_is_listed_on_the_drive_before_it_moves(tmp_path, monkeypatch):
    """PRESS-0125 § 4.7: each held file's line in import/moved.jsonl is
    forced to the drive before the file moves, so after a power cut the move
    can never survive without its line, and `staged` never deletes a held
    file it cannot put back.

    Breaks when the line is only flushed to the system before the move."""
    import os

    events = []
    real_fsync, real_rename = os.fsync, os.rename

    def fsync(descriptor):
        events.append("fsync")
        return real_fsync(descriptor)

    def rename(source, target):
        if "work" in Path(target).parts:
            events.append("rename")
        return real_rename(source, target)

    monkeypatch.setattr(os, "fsync", fsync)
    monkeypatch.setattr(os, "rename", rename)
    _bring(tmp_path, _export(*_TWO_FILES), {"2012/05/a.jpg": _jpeg(), "2012/05/b.jpg": _jpeg()})

    moves = [at for at, event in enumerate(events) if event == "rename"]
    assert len(moves) == 2, events
    assert all(events[at - 1] == "fsync" for at in moves), events


def _journal(tmp_path: Path, text: str | bytes) -> Path:
    """A site whose import/work/ holds a.jpg, moved there from import/media/
    as import/moved.jsonl says, with `text` after that line."""
    import json

    held = tmp_path / "site" / "import"
    _files(held, {"work/photographs/a.jpg": b"a"})
    line = json.dumps(["import/media/2012/05/a.jpg", "import/work/photographs/a.jpg"]) + "\n"
    (held / "moved.jsonl").write_bytes(
        line.encode("utf-8") + (text if isinstance(text, bytes) else text.encode("utf-8")))
    return held


def test_a_journal_line_cut_short_is_skipped_and_the_rest_go_back(tmp_path):
    """PRESS-0125 § 4.7: a last line a stop cut short names no move that
    began, so it is skipped, every whole line's file goes back, and the list
    is deleted.

    Breaks when a part-written line stops the putting back."""
    from pressless_import import _bring

    held = _journal(tmp_path, '["import/media/2012/05/b.jp')

    assert _bring._put_back(held) is True
    assert (held / "media/2012/05/a.jpg").read_bytes() == b"a"
    assert not (held / "moved.jsonl").exists()


def test_an_unreadable_journal_stops_the_next_bring_and_deletes_nothing(tmp_path):
    """PRESS-0125 § 4.7: a list of moved files that cannot be read says
    nothing was put back, so the next bring stops rather than deleting
    import/work/ and the held file in it.

    Breaks when an unreadable list counts as one with nothing to put back."""
    held = _journal(tmp_path, b"\xff\xfe not words\n")

    with pytest.raises(ImportStopped, match="could not be put back"):
        pressless_import.recover(tmp_path / "site")
    assert (held / "work/photographs/a.jpg").read_bytes() == b"a"


def test_a_journal_that_cannot_be_deleted_counts_as_not_put_back(tmp_path, monkeypatch):
    """PRESS-0125 § 4.7: where the list cannot be deleted once its files are
    back, `_put_back` says so, as a list left behind would move them again.

    Breaks when a failed delete of the list is taken as success."""
    from pressless_import import _bring

    held = _journal(tmp_path, "")
    real = Path.unlink

    def unlink(self, *args, **kwargs):
        if self.name == "moved.jsonl":
            raise OSError(13, "the file is in use")
        return real(self, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", unlink)
    assert _bring._put_back(held) is False
    assert (held / "media/2012/05/a.jpg").read_bytes() == b"a"


def test_the_report_is_given_before_the_moves(tmp_path, monkeypatch):
    """PRESS-0125 § 4.8: bring_in hands its Report to `keep` before the first
    move, so a stop during the moves still leaves it to write.

    Breaks when the Report is made only after the moves end."""
    import os

    from pressless_import import bring_in

    real = os.rename
    held = tmp_path / "site" / "import"
    order = []

    def watched(source, target):
        if (held / "moving").exists():
            order.append("move")
        return real(source, target)

    monkeypatch.setattr(os, "rename", watched)
    _files(held / "media", {})
    (held / "export.xml").write_text(_export(_item(1, slug="one")), encoding="utf-8")
    report = bring_in(held / "export.xml", held / "media", tmp_path / "site", "meadow",
                      keep=lambda kept: order.append(kept))

    assert order[0] is report and "move" in order[1:], order


def test_a_site_written_while_bringing_in_stops_it_before_the_moves(tmp_path, monkeypatch):
    """PRESS-0125 INV-1: where another window writes a site while bring_in
    converts, the moves never begin, and the held files go back.

    Breaks when the Store is asked only at the start, so the two sites merge."""
    real = store.holds_a_site
    asked = []

    def written_meanwhile(folder):
        asked.append(folder)
        return len(asked) > 1 or real(folder)

    monkeypatch.setattr(store, "holds_a_site", written_meanwhile)
    with pytest.raises(ImportStopped, match="already holds a site"):
        _bring(tmp_path, _export(*_TWO_FILES), {"2012/05/a.jpg": _jpeg(), "2012/05/b.jpg": _jpeg()})
    held = tmp_path / "site" / "import"
    assert not (held / "moving").exists() and not (held / "work").exists()
    assert (held / "media" / "2012" / "05" / "a.jpg").is_file()


def test_a_store_that_cannot_be_read_stops_import_in_its_own_words(tmp_path, monkeypatch):
    """PRESS-0125 § 4.7: a Store whose folders cannot be read stops Import
    with ImportStopped, which the wizard shows, never a raw StoreError.

    Breaks when holds_a_site's refusal escapes bring_in."""
    def unreadable(folder):
        raise store.StoreError("the Store's folders could not be read: in use")

    monkeypatch.setattr(store, "holds_a_site", unreadable)
    with pytest.raises(ImportStopped, match="could not be read: in use"):
        _bring(tmp_path, _export(_item(1, slug="one")))


def test_a_held_file_that_cannot_be_read_is_listed(tmp_path, monkeypatch):
    """PRESS-0125 INV-5: a held file the drive will not read is listed with
    why, and Import carries on.

    Breaks when its OSError escapes bring_in."""
    real = Path.read_bytes

    def unreadable(self):
        if self.name == "notes.pdf":
            raise OSError(5, "Input/output error")
        return real(self)

    monkeypatch.setattr(Path, "read_bytes", unreadable)
    site, report = _bring(tmp_path, _export(
        _item(21, kind="attachment", status="inherit", attachment="2012/05/notes.pdf"),
        _item(1, slug="one")), {"2012/05/notes.pdf": b"%PDF- notes"})

    assert dict(report.unfetched)["2012/05/notes.pdf"] == (
        "it could not be read: Input/output error"), report.unfetched
    assert store.list_slugs(site, draft=False) == ("one",)


def test_a_stop_during_the_moves_finishes_next_start(tmp_path, monkeypatch):
    """PRESS-0125 INV-7: a stop part way through the moves leaves
    import/moving, and finishing them later gives the whole site."""
    import os

    import pressless_import

    real = os.rename
    calls = []

    def flaky(source, target):
        if (tmp_path / "site" / "import" / "moving").exists():
            calls.append(target)
            if len(calls) == 2:
                raise OSError(5, "the drive went away")
        return real(source, target)

    monkeypatch.setattr(os, "rename", flaky)
    export_text = _export(
        _item(20, kind="attachment", status="inherit", attachment="2012/05/a.jpg"),
        _item(1, slug="one", comments=[_comment(101)]),
        _item(5, kind="page", slug="about", title="About"))
    with pytest.raises(ImportStopped):
        _bring(tmp_path, export_text, {"2012/05/a.jpg": _jpeg()})
    site = tmp_path / "site"
    assert (site / "import" / "moving").is_file()
    monkeypatch.setattr(os, "rename", real)

    assert pressless_import.finish(site) is None

    assert store.list_slugs(site, draft=False) == ("one",)
    assert store.list_photographs(site) == ("a.jpg",)
    assert store.list_html(site, store.PAGES_FOLDER) == ("index",), "the one page is the front"
    assert store.read_comments(store.comments_path_for(site, "one"))
    for gone in ("moving", "work", "media"):
        assert not (site / "import" / gone).exists(), gone
    assert (site / "import" / "export.xml").is_file()


_PAGES_EXPORT = (
    _item(10, kind="page", slug="welcome", title="A site", menu_order=2,
          body=f'<p>Hello.</p><img src="{UPLOADS}/2012/05/a-300x200.jpg" alt="">'
               f'<a href="{UPLOADS}/2012/05/notes.pdf">notes</a>'),
    _item(11, kind="page", slug="about", title="About", menu_order=1,
          body=f'<!-- wp:paragraph --><p>Us.</p><!-- /wp:paragraph -->'
               f'<img src="{UPLOADS}/2012/05/gone.jpg">'),
    _item(12, kind="page", status="trash", slug="binned", title="Binned"),
    _item(20, kind="attachment", status="inherit", attachment="2012/05/a.jpg"),
    _item(21, kind="attachment", status="inherit", attachment="2012/05/notes.pdf"),
    _item(1, slug="one", body="Words.\n\nMore."),
    _item(30, kind="wp_block", slug="reused"), _item(31, kind="wp_block", slug="again"),
)


def test_pages_come_across_in_the_starter_shape(tmp_path):
    """PRESS-0125 § 4.6 and § 4.7: each page in new_page's shape with the
    look's stylesheet; the page titled as the site sits at the root; an
    uploads address Import holds points at the Store's copy, and one it does
    not hold stays and is listed; the furniture, templates, look and journal
    are written."""
    from pressless import blocks, look

    site, report = _bring(tmp_path, _export(*_PAGES_EXPORT),
                          {"2012/05/a.jpg": _jpeg(), "2012/05/notes.pdf": b"%PDF- notes"})

    assert sorted(store.list_html(site, store.PAGES_FOLDER)) == ["about", "index"]
    index = store.read_html(store.html_path_for(site, store.PAGES_FOLDER, "index"))
    about = store.read_html(store.html_path_for(site, store.PAGES_FOLDER, "about"))
    assert 'href="look/style.css"' in index and 'href="../look/style.css"' in about
    assert 'src="photographs/a.jpg"' in index and 'href="files/notes.pdf"' in index, index
    assert f"{UPLOADS}/2012/05/gone.jpg" in about
    assert any("gone.jpg" in what for d in report.dropped for what in [d.what]
               if d.slug == "pages/about"), report.dropped
    assert blocks.read("index", index) is not None, "Blocks reads the page's area"
    assert store.list_photographs(site) == ("a.jpg",) and store.list_files(site) == ("notes.pdf",)
    for name in ("header", "footer", "navigation"):
        assert store.html_path_for(site, store.FURNITURE_FOLDER, name).is_file(), name
    assert store.list_templates(site), "the starter's templates"
    assert look.read(site) == look.defaults("meadow")
    assert store.journal_on(site)
    entry = store.read(store.path_for(site, "one", draft=False))
    assert entry.body == "Words.\n\nMore.", "a classic post keeps its paragraphs"
    assert dict(report.other_types) == {"wp_block": 2}, report.other_types
    assert report.pages == ("about", "index")


def test_code_a_page_carries_is_listed(tmp_path):
    """PRESS-0125 § 4.6: a page's body comes across as written, so each kind
    of code in it that runs in a browser is listed: a script, an embedded
    frame, an attribute that runs a script, and a javascript: address.

    Breaks when a page carries code from the export and nothing says so."""
    site, report = _bring(tmp_path, _export(
        _item(10, kind="page", slug="welcome", title="A site", body="<p>Hello.</p>"),
        _item(11, kind="page", slug="about", title="About",
              body='<p>Us.</p><script>steal()</script>'
                   '<iframe src="https://video.example.org/v/1"></iframe>'
                   '<img src="x.png" onerror="steal()"><a href="javascript:steal()">go</a>')))

    about = [dropped.what for dropped in report.dropped if dropped.slug == "pages/about"]
    for named in ("a script,", "an embedded frame", "an attribute that runs a script",
                  "a javascript: address"):
        assert any(what.startswith(named) for what in about), (named, about)
    assert not any(dropped.slug == "pages/index" for dropped in report.dropped), report.dropped


def test_an_export_with_no_pages_or_posts_takes_the_starter_home(tmp_path):
    """§ 4.6: where the export holds no page, the starter's index is written;
    with no post, the journal is off (§ 6)."""
    site, _report = _bring(tmp_path, _export(_item(5, kind="page", status="trash",
                                                   slug="binned")))
    assert store.list_html(site, store.PAGES_FOLDER) == ("index",)
    assert not store.journal_on(site)


@pytest.mark.parametrize(("extra", "taken", "said"), [
    ("<wp:post_date_gmt><![CDATA[2012-05-01 09:00:00]]></wp:post_date_gmt>",
     "2012-05-01 09:00", "its GMT date"),
    ("<wp:post_date_gmt><![CDATA[0000-00-00 00:00:00]]></wp:post_date_gmt>"
     "<pubDate>Tue, 01 May 2012 09:30:00 +0200</pubDate>", "2012-05-01 07:30", "its feed date"),
    ("<pubDate>not a date either</pubDate>"
     "<wp:post_modified><![CDATA[2012-05-03 10:00:00]]></wp:post_modified>",
     "2012-05-03 10:00", "the date it was last changed"),
])
def test_a_post_whose_date_will_not_read_takes_the_next_one(tmp_path, extra, taken, said):
    """PRESS-0392 and PRESS-0125 § 4.5: post_date_gmt, then pubDate, then
    post_modified, and the Report lists the post with the date it took.

    Breaks when one badly dated post stops the whole import."""
    site, report = _bring(tmp_path, _export(
        _item(1, slug="one", date="2012-13-45 99:00:00", extra=extra),
        _item(2, slug="two")))
    entry = store.read(store.path_for(site, "one", draft=False))
    assert entry.date.strftime("%Y-%m-%d %H:%M") == taken
    assert any(said in what and taken in what for what in _whats(report, "one")), report.dropped
    assert store.list_slugs(site, draft=False) == ("one", "two")


def test_a_post_with_no_date_that_reads_stops_bring_in_naming_it(tmp_path):
    with pytest.raises(ImportStopped, match="post 7"):
        _bring(tmp_path, _export(_item(7, slug="seven", date="")))


def test_the_maintainers_run_still_stops_on_a_post_date_it_cannot_read(tmp_path):
    """PRESS-0007's run reproduces today's site, so it takes no other date."""
    export, originals, into = _world(tmp_path, _export(_item(
        1, slug="one", date="not a date",
        extra="<wp:post_date_gmt><![CDATA[2012-05-01 09:00:00]]></wp:post_date_gmt>")))
    with pytest.raises(ImportStopped, match="post 1"):
        _run(export, originals, into)


def test_bring_in_refuses_a_store_holding_a_site(tmp_path):
    """PRESS-0125 INV-1, its Import half: nothing is written over a site."""
    site = tmp_path / "site"
    site.mkdir()
    store.write(site, store.Entry(slug="his", title="", date=__import__("datetime").datetime(
        2020, 1, 2), categories=(), tags=(), body="Words.", extra=()), draft=False)
    with pytest.raises(ImportStopped):
        _bring(tmp_path, _export(_item(1, slug="one")))
    assert store.list_slugs(site, draft=False) == ("his",)


def _nav_item(post_id, order, *, title="", kind="post_type", object_id="", url="",
              parent="0", menu="main"):
    return _item(post_id, kind="nav_menu_item", title=title, menu_order=order,
                 extra=(f'<category domain="nav_menu" nicename="{menu}">'
                        f"<![CDATA[{menu.title()}]]></category>"
                        + _meta("_menu_item_type", kind)
                        + _meta("_menu_item_object_id", object_id)
                        + _meta("_menu_item_url", url)
                        + _meta("_menu_item_menu_item_parent", parent)))


def test_the_menu_points_at_carried_pages(tmp_path):
    """PRESS-0125 INV-13: the menu's links reach carried pages and entries,
    read by menu.links, from either source.

    Breaks when links keep the old site's addresses."""
    from pressless import menu

    pages_and_post = (
        _item(10, kind="page", slug="home", title="Home"),
        _item(11, kind="page", slug="about", title="About"),
        _item(1, slug="one", title="A post", date="2012-05-01 10:00:00"),
    )
    expected = [("Home", "{{UP}}index.html"), ("About", "{{UP}}pages/about.html"),
                ("A post", "{{UP}}blog/2012/05/01/one/index.html"),
                ("Elsewhere", "https://elsewhere.example.org/")]
    links = (
        '<!-- wp:navigation-link {"label":"Home","type":"page","id":10,'
        f'"url":"{SITE}/","kind":"post-type"}} /-->'
        '<!-- wp:navigation-link {"label":"About","type":"page","id":11,'
        f'"url":"{SITE}/about/","kind":"post-type"}} /-->'
        '<!-- wp:navigation-link {"label":"A post","type":"post","id":1,'
        f'"url":"{SITE}/one/","kind":"post-type"}} /-->'
        '<!-- wp:navigation-link {"label":"Elsewhere",'
        '"url":"https://elsewhere.example.org/","kind":"custom"} /-->')
    sources = {
        "wp_navigation": (_item(40, kind="wp_navigation", title="Header", body=links),),
        "nav_menu_item": (
            _nav_item(50, 1, object_id="10"), _nav_item(51, 2, object_id="11"),
            _nav_item(52, 3, object_id="1"),
            _nav_item(53, 4, title="Elsewhere", kind="custom",
                      url="https://elsewhere.example.org/"),
            _nav_item(54, 5, title="Under about", object_id="11", parent="51"),
            _nav_item(60, 1, object_id="10", menu="footer")),
    }
    for name, items in sources.items():
        site, report = _bring(tmp_path / name, _export(*pages_and_post, *items))
        navigation = store.read_html(store.html_path_for(site, store.FURNITURE_FOLDER,
                                                         "navigation"))
        read = menu.links(navigation)
        assert [link for link in read if link[0] != "Under about"] == expected, (name, read)
        assert report.menus, (name, report)
    assert report.menus == ("Main", "Footer"), report.menus
    assert read[2] == ("Under about", "{{UP}}pages/about.html"), "a child follows its parent"
    assert any("Under about" in d.what for d in report.dropped), report.dropped


@pytest.mark.parametrize("status", ["draft", "private", "pending", "future"])
def test_an_unpublished_page_arrives_as_a_draft(tmp_path, status):
    """PRESS-0125 INV-15: a page WordPress had not published becomes a draft
    entry, listed, beside a published page that becomes a Pressless page;
    with no post carried, the journal stays off (§ 4.7).

    Breaks when § 4.6 takes every page status, so the page is published at
    the next publish."""
    site, report = _bring(tmp_path, _export(
        _item(1, kind="page", slug="about", title="About", body="<p>Hello.</p>"),
        _item(2, kind="page", status=status, slug="secret", title="Secret",
              body="<p>Only for me.</p>")))

    assert store.list_html(site, store.PAGES_FOLDER) == ("index",)
    assert store.list_slugs(site, draft=True) == ("secret",)
    assert store.read(store.path_for(site, "secret", draft=True)).body == "Only for me."
    assert report.pages == ("index",) and report.drafts == 1
    assert any(d.slug == "secret" and "page" in d.what for d in report.dropped), report.dropped
    assert not store.journal_on(site)


def test_a_draft_with_no_slug_takes_its_title(tmp_path):
    """PRESS-0125 INV-16 (§ 4.5): an item arriving as a draft, an unpublished
    page included, with an empty post_name takes its title's slug; a
    published post with an empty post_name keeps PRESS-0007's post id.

    Breaks when the post id is the fallback for both, or the title for both."""
    site, _report = _bring(tmp_path, _export(
        _item(7, status="draft", title="Half written"),
        _item(8, kind="page", status="private", title="Private notes"),
        _item(9, title="Live one")))

    assert store.list_slugs(site, draft=True) == ("half-written", "private-notes")
    assert store.list_slugs(site, draft=False) == ("9",)


def test_a_featured_image_opens_the_body(tmp_path):
    """PRESS-0125 INV-17 (§ 4.5): a post's featured image is its body's first
    line; one the body already shows, captioned, is not added again; one not
    brought in is listed.

    Breaks when _thumbnail_id is not read, the mark is written twice, or the
    missing image is not listed."""
    site, report = _bring(tmp_path, _export(
        _item(20, kind="attachment", status="inherit", attachment="2012/05/a.jpg"),
        _item(21, kind="attachment", status="inherit", attachment="2012/05/b.jpg"),
        _item(22, kind="attachment", status="inherit", attachment="2012/05/gone.jpg"),
        _item(1, slug="one", body="<p>Words.</p>", extra=_meta("_thumbnail_id", "20")),
        _item(2, slug="two", extra=_meta("_thumbnail_id", "21"),
              body=f'<figure><img src="{UPLOADS}/2012/05/b.jpg">'
                   "<figcaption>Late light</figcaption></figure><p>More.</p>"),
        _item(3, slug="three", body="<p>Plain.</p>", extra=_meta("_thumbnail_id", "22"))),
        {"2012/05/a.jpg": _jpeg(), "2012/05/b.jpg": _jpeg()})

    def body(slug):
        return store.read(store.path_for(site, slug, draft=False)).body

    assert body("one") == "{photo: a.jpg}\n\nWords.", body("one")
    assert body("two").count("{photo: b.jpg") == 1, body("two")
    assert body("three") == "Plain.", body("three")
    assert any(d.slug == "three" and "featured image" in d.what for d in report.dropped), (
        report.dropped)


# ------------------------------------- PRESS-0483: links to kept files ----


def test_a_link_to_a_kept_file_becomes_a_file_mark(tmp_path):
    """PRESS-0483 INV-7: a post's link to a held non-picture file Import kept
    becomes a file mark naming its Store name, and is no longer listed. The
    same upload path on another host is not the site's file.

    Breaks when the lookup ignores the host, or answers for pictures."""
    elsewhere = "https://elsewhere.example/wp-content/uploads/2019/05/notes.pdf"
    site, report = _bring(tmp_path, _export(
        _item(21, kind="attachment", status="inherit", attachment="2019/05/notes.pdf"),
        _item(1, slug="one", body=(
            f'<p><a href="{UPLOADS}/2019/05/notes.pdf">the notes</a> and '
            '<a href="/wp-content/uploads/2019/05/notes.pdf">again</a> and '
            f'<a href="{elsewhere}">elsewhere</a></p>'))),
        {"2019/05/notes.pdf": b"%PDF- notes"})

    body = store.read(store.path_for(site, "one", draft=False)).body
    assert body == ("{file: notes.pdf}the notes{/} and {file: notes.pdf}again{/} and "
                    f"{{link: {elsewhere}}}elsewhere{{/}}"), body
    assert store.list_files(site) == ("notes.pdf",)
    assert not [what for what in _whats(report, "one") if "notes.pdf" in what
                and elsewhere not in what], _whats(report, "one")


def test_a_file_name_marks_cannot_hold_stays_words(tmp_path):
    """PRESS-0483 INV-8: Import writes a file mark only where it reads back as
    that name; otherwise the words stay plain and are listed. Breaks when the
    mark is written by string formatting alone, so `{file: a}b.pdf}` names a
    file Pressless does not hold."""
    address = f"{UPLOADS}/2019/05/a}}b.pdf"
    site, report = _bring(tmp_path, _export(
        _item(21, kind="attachment", status="inherit", attachment="2019/05/a}b.pdf"),
        _item(1, slug="one", body=f'<p>See <a href="{address}">the notes</a>.</p>')),
        {"2019/05/a}b.pdf": b"%PDF- notes"})

    assert store.list_files(site) == ("a}b.pdf",)
    body = store.read(store.path_for(site, "one", draft=False)).body
    assert body == "See the notes.", body
    assert ("a link to one of the site's own files, kept as plain words: "
            f"{address}") in _whats(report, "one"), _whats(report, "one")
