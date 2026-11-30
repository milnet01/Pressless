"""The menu is the user's own HTML, the navigation furniture file; these edit
one page's link in it and keep every other byte (PRESS-0195 § 4.2), or move
its links' own bytes for the menu view (PRESS-0216 § 4.4).

Pure text in and out: the page editor reads and writes the file. Nothing here
parses the menu to write it back, which PRESS-0014 § 4.9 forbids, so a
writer's spacing and comments survive every edit.
"""

from __future__ import annotations

import html
import re

from pressless import blocks, builder

_LINK = re.compile(r"<a\b[^>]*>(.*?)</a\s*>", re.IGNORECASE | re.DOTALL)
# One attribute of a start tag: its name, then a value quoted either way,
# unquoted, or none. Read one after another, so neither data-href nor an
# href= inside another attribute's value is taken for the href.
_ATTRIBUTE = re.compile(
    r"""\s+([^\s"'=<>/]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?""")
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_TAG = re.compile(r"</?([a-zA-Z][a-zA-Z0-9-]*)\b[^>]*>")
_PAGES = "{{UP}}pages/"
_SPACE = " \t\r\n"


class Unusual(Exception):
    """The menu is laid out in a way Pressless does not edit (§ 4.2)."""


def _under_pages(name: str) -> str:
    """The address of the fixed page `name` under pages/: never Home's,
    which `address` gives."""
    return f"{_PAGES}{name}.html"


def _written(words: str) -> str:
    """A link's words as every edit here writes them: escaped, quotes too
    (PRESS-0195 § 4.2)."""
    return html.escape(words)


def _words(text: str, link: re.Match) -> str:
    """A link's visible words, as the menu view shows them: its inside with
    the tags removed, unescaped and trimmed."""
    return html.unescape(_TAG.sub("", text[link.start(1):link.end(1)])).strip()


def _reworded(text: str, link: re.Match, words: str) -> str:
    """The link's inside as `words`, written, keeping the whitespace around
    the old inside; any tags in it go with the old words."""
    inside = text[link.start(1):link.end(1)]
    lead = inside[:len(inside) - len(inside.lstrip())]
    trail = inside[len(inside.rstrip()):]
    return lead + _written(words) + trail


def _links(text: str) -> list[re.Match]:
    """Every link, read with the comments blanked out so a commented-out link
    is not one; the blanking keeps every offset."""
    masked = _COMMENT.sub(lambda found: " " * len(found.group(0)), text)
    return list(_LINK.finditer(masked))


def _href_in(text: str, start: int, end: int) -> re.Match | None:
    """The quoted href attribute of the start tag text[start:end], read past
    the tag's name attribute by attribute; None where it has none."""
    at = re.match(r"<[a-zA-Z][^\s/>]*", text[start:end])
    at = start + (at.end() if at else 0)
    while (found := _ATTRIBUTE.match(text, at, end)) is not None:
        if found.group(1).lower() == "href":
            return found if found.group(2) is not None or found.group(3) is not None else None
        at = found.end()
    return None


def _quoted(found: re.Match) -> int:
    """Which group of an `_ATTRIBUTE` match holds its quoted value."""
    return 2 if found.group(2) is not None else 3


def _href(link: re.Match) -> re.Match | None:
    """The href in the link's start tag, not in its words."""
    return _href_in(link.string, link.start(), link.start(1))


def _href_value(link: re.Match) -> str | None:
    found = _href(link)
    return None if found is None else found.group(_quoted(found))


def _before(text: str, at: int) -> int:
    """Where the run of whitespace ending at `at` starts."""
    while at > 0 and text[at - 1] in _SPACE:
        at -= 1
    return at


def links_to(text: str, name: str) -> tuple[tuple[int, int], ...]:
    """The offsets of each link whose href is exactly {{UP}}pages/<name>.html."""
    return tuple((link.start(), link.end()) for link in _links(text)
                 if _href_value(link) == _under_pages(name))


def _plain(text: str) -> list[re.Match]:
    """The links of a plain menu: one <nav> holding links and nothing else but
    comments and text. Raises Unusual on any other menu."""
    links = _links(text)
    rest = _LINK.sub("", _COMMENT.sub(lambda found: " " * len(found.group(0)), text))
    tags = [(found.group(0).startswith("</"), found.group(1).lower())
            for found in _TAG.finditer(rest)]
    if not links or tags != [(False, "nav"), (True, "nav")]:
        raise Unusual("the menu is not one <nav> holding links")
    return links


def add(text: str, name: str, words: str) -> str:
    """A link to the page after the last link to a page, else after the last
    link, preceded by the whitespace that precedes the link it follows. Home
    goes before the first link instead, followed by that whitespace, unless
    the menu already links it (PRESS-0423)."""
    links = _plain(text)
    if name == "index":
        if any(_href_value(link) == _HOME for link in links):
            return text
        first = links[0].start()
        space = text[_before(text, first):first]
        return (text[:first] + f'<a href="{_HOME}" data-nav="{html.escape(builder.HOME_NAV)}">'
                + f"{_written(words)}</a>" + space + text[first:])
    pages = [link for link in links if (_href_value(link) or "").startswith(_PAGES)]
    after = (pages or links)[-1]
    space = text[_before(text, after.start()):after.start()]
    link = (f'<a href="{_under_pages(name)}" data-nav="{html.escape(name)}">'
            f"{_written(words)}</a>")
    return text[:after.end()] + space + link + text[after.end():]


def remove(text: str, name: str) -> str:
    """Each link to the page taken out, with the whitespace before it."""
    _plain(text)
    for start, end in reversed(links_to(text, name)):
        text = text[:_before(text, start)] + text[end:]
    return text


def rename(text: str, old: str, new: str, old_words: tuple[str, ...],
           new_words: str) -> str:
    """Each link to `old` pointed at `new`, its words changed where its
    visible words are one of `old_words`. Any menu: only an attribute and a
    link's words move."""
    for link in reversed([link for link in _links(text)
                          if _href_value(link) == _under_pages(old)]):
        if _words(text, link) in old_words:
            text = (text[:link.start(1)] + _reworded(text, link, new_words)
                    + text[link.end(1):])
        found = _href(link)
        value = _quoted(found)
        text = text[:found.start(value)] + _under_pages(new) + text[found.end(value):]
    return text


# ------------------------------------------------- the menu view (PRESS-0216) --

_HOME = "{{UP}}index.html"
# Any name the Store may hold, another alphabet's included (PRESS-0175).
_PAGE = re.compile(r"\{\{UP\}\}pages/([^/\"'<>\s.]+)\.html")
_NAV = re.compile(r"""\s+data-nav\s*=\s*(?:"[^"]*"|'[^']*')""", re.IGNORECASE)


def address(page: str) -> str:
    """The address a menu link to the fixed page `page` holds: the homepage's
    at the site's root, any other under pages/. `_nav` reads it back."""
    return _HOME if page == "index" else _under_pages(page)


class Refused(ValueError):
    """A menu save names a link the menu does not hold, or one it may not write."""


def links(text: str) -> list[tuple[str, str]]:
    """Each link of a plain menu as its words, decoded and trimmed, and its
    address, decoded, in order. Raises Unusual on any other menu (§ 4.4)."""
    return [(_words(text, link), html.unescape(_href_value(link) or ""))
            for link in _plain(text)]


def _nav(address: str) -> str | None:
    """The data-nav the Builder marks the current page by, for an address
    naming a fixed page or the journal; None for any other. The starter writes
    the home page's."""
    if address == _HOME:
        return builder.HOME_NAV
    if address == builder.JOURNAL_ADDRESS:
        return builder.JOURNAL
    page = _PAGE.fullmatch(address)
    return page.group(1) if page else None


def _changed(text: str, link: re.Match, words: str, address: str) -> str:
    """The link's own bytes with only its words or its address changed."""
    own = text[link.start():link.end()]
    at = link.start()
    if words != _words(text, link):
        own = (own[:link.start(1) - at] + _reworded(text, link, words)
               + own[link.end(1) - at:])
    if address != html.unescape(_href_value(link) or ""):
        tag_end = link.start(1) - at
        start_tag = own[:tag_end]
        found = _href_in(start_tag, 0, len(start_tag))
        if found is None:
            raise Refused("a menu link with no address cannot be given one")
        value = _quoted(found)
        start_tag = (start_tag[:found.start(value)] + html.escape(address)
                     + start_tag[found.end(value):])
        start_tag = _NAV.sub("", start_tag)
        nav = _nav(address)
        if nav is not None:
            close = start_tag.rindex(">")
            start_tag = f'{start_tag[:close]} data-nav="{html.escape(nav)}"{start_tag[close:]}'
        own = start_tag + own[tag_end:]
    return own


def arranged(text: str, posted: object) -> str:
    """The menu with its links as `posted` lists them (§ 4.4). Each kept link
    keeps its bytes and the whitespace before it; the text outside the links
    stays where it is. Raises Refused on a post it cannot write, and Unusual
    on a menu that is not plain."""
    held = _plain(text)
    read = links(text)
    starts = [_before(text, link.start()) for link in held]
    gaps = [text[held[at].end():starts[at + 1]] for at in range(len(held) - 1)]
    space = text[starts[0]:held[0].start()]
    # A menu with no links is not plain, so the menu view could not open it.
    if not isinstance(posted, list) or not posted:
        raise Refused("the menu save does not list its links")
    pieces, seen = [], set()
    for entry in posted:
        if not isinstance(entry, dict):
            raise Refused(f"a posted {type(entry).__name__} is not a menu link")
        at, words, address = entry.get("at"), entry.get("words"), entry.get("href")
        if not isinstance(words, str) or not isinstance(address, str):
            raise Refused("a menu link needs words and an address")
        words = words.strip()
        if at is not None and (not isinstance(at, int) or isinstance(at, bool)
                               or not 0 <= at < len(held) or at in seen):
            raise Refused("the menu save names a link wrongly")
        # Only what the save changes is checked: a kept link, such as a logo
        # with no words, passes as it was given.
        given = read[at] if at is not None else None
        if not words and (given is None or words != given[0]):
            raise Refused("a menu link needs words")
        if ((given is None or address != given[1])
                and not blocks.address_allowed(address, mailto=True)):
            raise Refused(f"a menu link may not go to {address!r}")
        if at is None:
            nav = _nav(address)
            marked = f' data-nav="{html.escape(nav)}"' if nav is not None else ""
            pieces.append(f'{space}<a href="{html.escape(address)}"{marked}>'
                          f"{_written(words)}</a>")
            continue
        seen.add(at)
        link = held[at]
        own = text[starts[at]:link.start()]
        if (words, address) == given:
            own += text[link.start():link.end()]
        else:
            own += _changed(text, link, words, address)
        pieces.append(own)
    out = [text[:starts[0]]]
    for number, piece in enumerate(pieces):
        out.append(piece)
        if number < len(gaps):
            out.append(gaps[number])
    out.extend(gaps[len(pieces):])
    out.append(text[held[-1].end():])
    return "".join(out)
