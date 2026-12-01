"""The Builder -- the Store and Settings become the site folder (PRESS-0008).

One call turns every published entry, fixed page and furniture file into the
finished site: every page today's generator wrote, at the address it wrote it,
plus `content/`, the sitemap and `robots.txt`. It is the only part that can keep
a draft off the site (S7), which is why it never lists the drafts folder.

It renders writing only through Marks (rule 2), reaches no network (rule 4),
and writes into a new folder beside `into` that replaces it only once every
file is there (§4.8), so a failure leaves the site folder as it was.

The page shells are ported from today's generator in the sibling workspace,
never copied: that code names the writer, and this repository must not.

The contract is `docs/specs/PRESS-0008-builder.md`; the section and INV-N
references below are to it.
"""
from __future__ import annotations

import contextlib
import fnmatch
import html
import io
import os
import re
import shutil
import sys
import tempfile
import threading
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urljoin, urlsplit

from PIL import Image, ImageCms, ImageOps, ImageSequence

from pressless import blocks, jpegxl, marks, os_reason, progress, store, votes, words
from pressless.safe_write import patiently
from pressless.settings import Settings

# Every top-level name a build writes must be here, or the next build refuses
# the site folder as holding something Pressless does not make (PRESS-0008
# § 4.1). Written as PRESS-0008 quotes it; "site-icon.png" is SITE_ICON.
ROOT_OUTPUT = ("index.html", "pages", "blog", "photographs", "content",
               "sitemap.xml", "robots.txt", "look", "files", "site-icon.png")
SOURCE_COPY = "content/"   # §4.7: the Store's own bytes, published beside the pages
PER_PAGE = 20
STYLESHEETS = ("assets/site.css", "assets/blog.css")   # every page links these, from the root
STYLE_CODE = "look/style.css"   # PRESS-0126: where the Store's style code is published
EXTRA_CSS = "look/extra.css"    # PRESS-0276 § 4.1: CSS on top of a site's own stylesheets
SITE_SHEETS = (*STYLESHEETS, STYLE_CODE, EXTRA_CSS)   # the links a build may rewrite
PIECES_SCRIPT = "look/pieces.js"   # PRESS-0217 § 4.3; never under assets/ (decision 3)
BODY_CLASS = "post-body prose"                         # the class an entry's body is written in
LONGEST_SIDE = 1600
# Most web copies made at once (§ 4.6): Pillow lets go of the interpreter
# while it decodes, shrinks and encodes, so a press uses this many cores.
PHOTOGRAPH_WORKERS = min(4, os.cpu_count() or 1)
# Free memory one web copy may need (§ 13): two full-size bitmaps (PRESS-0460)
# of four bytes a pixel, at Pillow's pixel limit.
WORKER_MEMORY = 2 * 4 * Image.MAX_IMAGE_PIXELS
_MEMINFO = "/proc/meminfo"
# The JPEG XL decoder runs once at a time: it uses every core itself, and its
# memory limit is per run (PRESS-0275 § 4.4).
_DECODING = threading.Lock()
SITE_ICON = "site-icon.png"   # PRESS-0227 § 4.3: the chosen icon, at the root
ICON_SIDE = 180
JOURNAL = "Journal"   # PRESS-0008 § 4.4: the data-nav every generated page marks
# The home page's mark, and its menu link's data-nav, as the starter writes them.
HOME_NAV = "Home"
JOURNAL_ADDRESS = "{{UP}}blog/index.html"   # the menu's link to the journal


@dataclass(frozen=True)
class Built:
    files: tuple[str, ...]      # every file written, relative to `into`, "/"-separated, sorted
    filtered: tuple[str, ...]   # published slugs the Daily Prompt filter kept off every page
    named: tuple[str, ...] = ()  # of `files`, those recorded and not written (PRESS-0345)


@dataclass(frozen=True)
class Html:
    kind: str                   # store.PAGES_FOLDER or store.FURNITURE_FOLDER
    name: str
    html: str


@dataclass(frozen=True)
class WaitingLook:
    """A change that is the look waiting to be published: the build reads its
    files in place of the live look's (PRESS-0196 § 4.4)."""


WAITING_LOOK = WaitingLook()


class BuildStopped(Exception):
    """The Store holds something that cannot be built; `into` is unchanged."""


class SiteFolderUnusable(Exception):
    """`into` could not be replaced; it is as it was."""


# §4.4, matched as Import matches them.
_START = re.compile(r"<!--\s*(HEADER|FOOTER):START(?P<attrs>[^>]*?)-->")
_ANY_END = re.compile(r"<!--\s*(?:HEADER|FOOTER):END\s*-->")
_PAGE_ATTR = re.compile(r'page="([^"]*)"')
_LEADING_COMMENT = re.compile(r"^\s*<!--.*?-->[ \t]*\n", re.S)
_ANIMATION = (" reveal-load d1", " reveal-load d2", " reveal-load d3")
_PLACEHOLDER = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
_START_TAG = re.compile(r"<a\b[^>]*>", re.IGNORECASE)
_DATA_NAV = re.compile(r"\bdata-nav\s*=", re.IGNORECASE)
_JOURNAL_HREF = re.compile(rf"""\bhref\s*=\s*["']{re.escape(JOURNAL_ADDRESS)}["']""",
                           re.IGNORECASE)

# §4.6: re-encoded in their own format, JPEG XL as WebP (PRESS-0275 § 4.5).
# GIF is published too, every frame kept, so it is not re-encoded as one still
# picture: web_copy's own branch. Anything else Pillow opens is refused.
_REENCODED = {"JPEG": "JPEG", "MPO": "JPEG", "PNG": "PNG", "WEBP": "WEBP", "AVIF": "AVIF",
              "JXL": "WEBP"}
# What a photograph may be. photographs.SUFFIXES gives each one its endings and
# photographs.ACCEPT offers each in the upload boxes; a test holds the first equal.
PUBLISHED_FORMATS = frozenset({*_REENCODED, "GIF"})
# What Pillow raises for a picture it cannot read, or cannot write as asked.
_PICTURE_ERRORS = (OSError, SyntaxError, ValueError, Image.DecompressionBombError)
_JXL_SUFFIX = ".jxl"


def _entries_text(count: int, code: str) -> str:
    """§4.3's count, `1 entry` or `2 entries`, in the site's language. Its
    digits stay unmarked in every language (PRESS-0241 § 4.2)."""
    return words.say_count(count, "site.entries.one", "site.entries.many", code=code,
                           count=str(count))


# PRESS-0199 § 4.2: where Google's tag goes in a page, and how a page that
# already carries one is told: by a script tag loading it, so an entry's words
# naming its address do not count. Words a page shows hold no tag, as Marks
# escapes every `<`.
_TAGGED = re.compile(r"""<script\b[^>]*\bsrc\s*=\s*["']?[^"'>\s]*googletagmanager\.com/gtag/js""",
                     re.IGNORECASE)
_HEAD_END = re.compile(r"</head\s*>", re.IGNORECASE)
_BODY_START = re.compile(r"<body\b[^>]*>", re.IGNORECASE)
# PRESS-0227 § 4.3: a page's own icon link, `shortcut icon` and
# `apple-touch-icon` included, and its own sharing picture: each a tag, as
# `_TAGGED` is, so a description naming og:image is not one. `rel` and
# `property` stand alone, so `data-rel` is not `rel`.
_OWN_ICON = re.compile(r"""<link\b[^>]*(?<![\w-])rel\s*=\s*["']?[^"'>]*\bicon\b""",
                       re.IGNORECASE)
_OWN_PICTURE = re.compile(r"""<meta\b[^>]*(?<![\w-])property\s*=\s*["']?og:image\b""",
                          re.IGNORECASE)


def counting_code(measurement_id: str) -> str:
    """Google's tag for `measurement_id`, which Settings' check has already
    held to G- and capitals and digits, so it needs no escaping."""
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={measurement_id}">'
            "</script>\n"
            "<script>window.dataLayer=window.dataLayer||[];"
            "function gtag(){dataLayer.push(arguments);}gtag('js',new Date());"
            f"gtag('config','{measurement_id}');</script>\n")


def _inserted(text: str, code: str) -> str:
    """`code` at the end of the page's head, else after its body's start tag,
    else at its end (PRESS-0199 § 4.2). No code leaves `text` as it is."""
    if not code:
        return text
    if found := _HEAD_END.search(text):
        return text[:found.start()] + code + text[found.start():]
    if found := _BODY_START.search(text):
        return text[:found.end()] + code + text[found.end():]
    return text + code


def _has_piece(text: str) -> bool:
    """PRESS-0217 § 4.3: whether the file's sections hold a ready-made piece,
    at any depth. The writer's own script is not one."""
    page = blocks.read("", text)

    def found(sections) -> bool:
        return any(section.kind in blocks.PIECES or any(found(part) for part in section.parts)
                   for section in sections)

    return page is not None and found(page.sections)


def stylesheets(folder: Path, *, waiting: bool = False) -> tuple[str, ...]:
    """The stylesheets a page links, from the root (PRESS-0126 § 4.6): the
    Store's style code where it holds one, else the live site's assets/ pair,
    and after it the CSS on top where there is any (PRESS-0276 § 4.1). With
    `waiting`, as the look waiting to be published has them."""
    if store.style_code_path(folder, waiting=waiting).is_file():
        return (STYLE_CODE,)
    return STYLESHEETS + ((EXTRA_CSS,) if _extra_css(folder, waiting=waiting) else ())


def _extra_css(folder: Path, *, waiting: bool = False) -> str | None:
    """The CSS on top of a site's own stylesheets: look/extra.css where the
    Store holds no style code and it holds more than white space."""
    if store.style_code_path(folder, waiting=waiting).is_file():
        return None
    text = store.read_look_file(folder, store.EXTRA_CSS_NAME, waiting=waiting)
    return text if text and text.strip() else None


def own_stylesheets(folder: Path) -> bool:
    """Whether any page, published or waiting, links the live site's assets/
    pair (PRESS-0276 § 4.1)."""
    for waiting in (False, True):
        for name in store.list_html(folder, store.PAGES_FOLDER, waiting=waiting):
            text = store.read_html(store.html_path_for(folder, store.PAGES_FOLDER, name,
                                                       waiting=waiting))
            if any(sheet in STYLESHEETS for _, sheet in _site_sheet_links(text)):
                return True
    return False


_LINK = re.compile(r"<link\b[^>]*>", re.IGNORECASE)
_LINK_ATTRIBUTE = re.compile(r"""(?<![\w-])(rel|href)\s*=\s*("[^"]*"|'[^']*'|[^\s>"']+)""",
                             re.IGNORECASE)
_UP_PREFIX = re.compile(r"^(?:\{\{UP\}\}|\.\./)*")


def _site_sheet_links(text: str) -> list[tuple[re.Match, str]]:
    """Each <link rel="stylesheet"> whose address, less any leading ../ and
    {{UP}}, is one of SITE_SHEETS, with that address (PRESS-0276 § 4.1). An
    address with a query or a fragment is not one."""
    found = []
    for link in _LINK.finditer(text):
        attributes = {name.lower(): value.strip("\"'")
                      for name, value in _LINK_ATTRIBUTE.findall(link.group())}
        if "stylesheet" not in attributes.get("rel", "").lower().split():
            continue
        sheet = _UP_PREFIX.sub("", attributes.get("href", ""))
        if sheet in SITE_SHEETS:
            found.append((link, sheet))
    return found


def _relinked(text: str, depth: int, style_code: bool, extra: bool) -> str:
    """PRESS-0276 § 4.2: `text` linking the site's current stylesheets in place
    of its site-sheet links. A page keeps those of the assets/ pair it links,
    or gains the pair where it links neither, unless the site has style code.
    A page already linking what it should, or no site sheet at all, is
    returned as it is."""
    links = _site_sheet_links(text)
    if not links:
        return text
    linked = [sheet for _, sheet in links]
    if style_code:
        wanted: tuple[str, ...] = (STYLE_CODE,)
    else:
        wanted = (tuple(dict.fromkeys(s for s in linked if s in STYLESHEETS)) or STYLESHEETS)
        wanted += (EXTRA_CSS,) if extra else ()
    if tuple(linked) == wanted:
        return text
    up = "../" * depth
    first = "\n".join(f'<link rel="stylesheet" href="{up}{sheet}">' for sheet in wanted)
    out, at = [], 0
    for index, (link, _) in enumerate(links):
        start, end = link.start(), link.end()
        if index:
            # A later link goes with the line it stood alone on.
            line_start = text.rfind("\n", 0, start) + 1
            if not text[line_start:start].strip() and text[end:end + 1] == "\n":
                start, end = line_start, end + 1
        out.append(text[at:start])
        if not index:
            out.append(first)
        at = end
    out.append(text[at:])
    return "".join(out)


def free_memory() -> int:
    """Bytes the computer can hand out without swapping, or 0 where it cannot
    say: MemAvailable on Linux, GlobalMemoryStatusEx on Windows."""
    if sys.platform == "win32":
        return _free_memory_windows()
    try:
        with open(_MEMINFO, encoding="ascii") as info:
            for line in info:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        pass
    return 0


def _free_memory_windows() -> int:
    import ctypes

    class Status(ctypes.Structure):   # MEMORYSTATUSEX
        _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32),
                    ("total", ctypes.c_uint64), ("available", ctypes.c_uint64),
                    ("total_page_file", ctypes.c_uint64), ("page_file", ctypes.c_uint64),
                    ("total_virtual", ctypes.c_uint64), ("virtual", ctypes.c_uint64),
                    ("extended_virtual", ctypes.c_uint64)]

    status = Status(length=ctypes.sizeof(Status))
    try:
        if ctypes.WinDLL("kernel32").GlobalMemoryStatusEx(ctypes.byref(status)):
            return status.available
    except OSError:
        pass
    return 0


def photograph_workers() -> int:
    """Web copies made at once (§ 13): as many as free memory holds, at least
    one and at most PHOTOGRAPH_WORKERS."""
    return max(1, min(PHOTOGRAPH_WORKERS, free_memory() // WORKER_MEMORY))


def web_name(name: str) -> str:
    """The name the photograph `name`'s web copy is published under: a JPEG
    XL's is WebP, so `.webp` is added (PRESS-0275 § 4.5)."""
    return name + ".webp" if name.lower().endswith(_JXL_SUFFIX) else name


def web_photograph(name: str) -> str:
    """The address of a picture's web copy, from the site's root (§4.1). The
    file itself is `photographs/<web_name(name)>`; only the address is encoded."""
    return f"{store.PHOTOGRAPHS_FOLDER}/{quote(web_name(name), safe='')}"


@contextlib.contextmanager
def open_original(path: Path):
    """The one place the Builder opens an original (PRESS-0275 § 4.5). A
    JPEG XL file is decoded by the extra into a work directory, and the
    picture it gives is yielded with `format` "JXL"; anything else is
    Image.open's.
    Raises jpegxl.NotInstalled where the extra is missing."""
    with open(path, "rb") as source:
        head = source.read(16)
    if not jpegxl.is_jpeg_xl(head):
        with Image.open(path) as picture:
            yield picture
        return
    program = jpegxl.find_program()
    if program is None:
        raise jpegxl.NotInstalled("JPEG XL support is not added")
    work = Path(tempfile.mkdtemp(prefix="pressless-jxl-"))
    try:
        with _DECODING:
            decoded = jpegxl.decode(program, Path(path), work)
        with _from_pam(decoded, work / jpegxl.PROFILE) as picture:
            picture.format = "JXL"
            yield picture
    finally:
        shutil.rmtree(work, ignore_errors=True)


# The PAM tuple types jpegxl.COMMAND writes. It writes the original's own bit
# depth, so MAXVAL is anything from 1 to 65535.
_PAM_MODES = {(b"1", b"GRAYSCALE"): "L", (b"2", b"GRAYSCALE_ALPHA"): "LA",
              (b"3", b"RGB"): "RGB", (b"4", b"RGB_ALPHA"): "RGBA"}
# How the decoder describes the sRGB profile it writes for a picture with
# none of its own: dropped, as a web copy with no profile already means sRGB.
_DECODER_SRGB = re.compile(r"sRGB|RGB_D65_SRG_(Per|Rel|Sat|Abs)_SRG")


def _from_pam(decoded: Path, profile: Path) -> Image.Image:
    """The decoder's PAM as an eight-bit picture, with its colour profile
    (PRESS-0275 § 4.4 step 5). The file is deleted once read, so the picture
    is not held twice. ValueError where it is not a PAM jpegxl.COMMAND
    writes; DecompressionBombError past Pillow's limit."""
    data = decoded.read_bytes()
    decoded.unlink()
    header, ended, pixels = data.partition(b"\nENDHDR\n")
    lines = header.split(b"\n")
    fields = dict(line.split(b" ", 1) for line in lines[1:] if b" " in line)
    mode = _PAM_MODES.get((fields.get(b"DEPTH"), fields.get(b"TUPLTYPE")))
    if lines[0] != b"P7" or not ended or mode is None:
        raise ValueError("the JPEG XL decoder gave no picture Pressless reads")
    size = (int(fields[b"WIDTH"]), int(fields[b"HEIGHT"]))
    top = int(fields[b"MAXVAL"])
    if not 0 < top < 65536:
        raise ValueError("the JPEG XL decoder gave no picture Pressless reads")
    Image._decompression_bomb_check(size)  # as Image.open applies it
    if top == 255:
        picture = Image.frombytes(mode, size, pixels)
    elif top == 65535:   # each sample's high byte, as Pillow reads a 16-bit PNG
        picture = Image.frombytes(mode, size, pixels, "raw", mode + ";16B")
    else:                # another depth: every sample scaled to 0-255
        samples = (size[0] * len(mode), size[1])
        if top > 255:    # point() truncates on "I", so a half is added
            wide = Image.frombytes("I;16B", samples, pixels).convert("I")
            scaled = wide.point(lambda value: value * (255 / top) + 0.5).convert("L")
        else:            # and rounds on "L"
            scaled = Image.frombytes("L", samples, pixels).point(lambda value: value * (255 / top))
        picture = Image.frombytes(mode, size, scaled.tobytes())
    if profile.is_file():
        icc = profile.read_bytes()
        described = ImageCms.ImageCmsProfile(io.BytesIO(icc))
        # A grey profile cannot describe the RGB a WebP holds.
        if (described.profile.xcolor_space.strip() == "RGB" and not _DECODER_SRGB.fullmatch(
                ImageCms.getProfileDescription(described).strip())):
            picture.info["icc_profile"] = icc
    return picture


def webp_copy(original: Path, target: Path) -> None:
    """`original` as a WebP at `target`, made as a JPEG XL's web copy is: the
    editor's view copy (PRESS-0275 § 4.7). Raises what open_original raises,
    and OSError where `target` cannot be written."""
    with open_original(original) as picture:
        copy, options = _reencoded(picture, "WEBP")
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, staged = tempfile.mkstemp(dir=target.parent, prefix=".view-")
    os.close(handle)
    try:
        copy.save(staged, "WEBP", **options)
        os.replace(staged, target)
    finally:
        Path(staged).unlink(missing_ok=True)


def photograph_format(path: Path) -> str | None:
    """The picture format of the file at `path`, where `web_copy` publishes
    that format; None for anything else, so a photograph is refused when it is
    added rather than at the press (PRESS-0016). A JPEG XL file without the
    extra raises jpegxl.NotInstalled, never None."""
    try:
        with open_original(path) as picture:
            fmt = picture.format
            # Every frame decoded, as web_copy will: a file cut short opens.
            for frame in ImageSequence.Iterator(picture):
                frame.load()
    except _PICTURE_ERRORS:
        return None
    return fmt if fmt in PUBLISHED_FORMATS else None


def is_photograph(path: Path) -> bool:
    """Import's test of a site's file: one photograph_format reads, or a JPEG
    XL file without the extra, so its originals are kept and a publish stops
    until the extra is added (PRESS-0275 § 4.5)."""
    try:
        return photograph_format(path) is not None
    except jpegxl.NotInstalled:
        return True


def _depth(relative: str) -> int:
    """How many folders down the page written at `relative`/index.html sits:
    the `../` its links to the site's root need."""
    return relative.count("/") + 1


def page_file(name: str) -> str:
    """Where the fixed page `name` is written, from the site's root."""
    return "index.html" if name == "index" else f"pages/{name}{store.HTML_SUFFIX}"


def web_file(name: str) -> str:
    """The address of a kept file, from the site's root (PRESS-0197 § 4.6)."""
    return f"{store.FILES_FOLDER}/{quote(name, safe='')}"


# PRESS-0197 § 3 decision 2: git warns above 50 MiB.
FILE_LARGEST = 50 * 1024 * 1024


def largest_slots() -> dict[str, str]:
    """FILE_LARGEST for the words that state it: whole MiB, and MB rounded."""
    return {"mib": str(FILE_LARGEST // (1024 * 1024)), "mb": str(round(FILE_LARGEST / 10**6))}


def _utf8_text(data: bytes) -> bool:
    try:
        return "\0" not in data.decode("utf-8")
    except UnicodeDecodeError:
        return False


# PRESS-0197 § 4.1: each kept suffix, and how its bytes begin.
_FILE_KINDS = {
    ".mp3": lambda d: d[:3] == b"ID3" or (d[:1] == b"\xff" and d[1:2] >= b"\xe0"),
    ".ogg": lambda d: d[:4] == b"OggS",
    ".wav": lambda d: d[:4] == b"RIFF" and d[8:12] == b"WAVE",
    ".m4a": lambda d: d[4:8] == b"ftyp",
    ".mp4": lambda d: d[4:8] == b"ftyp",
    ".webm": lambda d: d[:4] == b"\x1a\x45\xdf\xa3",
    ".pdf": lambda d: d[:5] == b"%PDF-",
    ".zip": lambda d: d[:4] in (b"PK\x03\x04", b"PK\x05\x06"),
    ".txt": _utf8_text,
    # PRESS-0210 § 3 decision 10: a brought-in site's fonts and icon.
    ".woff": lambda d: d[:4] == b"wOFF",
    ".woff2": lambda d: d[:4] == b"wOF2",
    ".ttf": lambda d: d[:4] in (b"\x00\x01\x00\x00", b"true"),
    ".otf": lambda d: d[:4] == b"OTTO",
    ".ico": lambda d: d[:4] == b"\x00\x00\x01\x00",
}


def file_allowed(name: str, data: bytes) -> bool:
    """Whether `data` is the § 4.1 kind `name`'s suffix says, so a file is
    refused when it is added and re-checked when it is published."""
    _, dot, suffix = name.rpartition(".")
    test = _FILE_KINDS.get("." + suffix.lower()) if dot else None
    return test is not None and test(data)


def build(folder: Path, settings: Settings, into: Path, *,
          photo_src: marks.PhotoSrc | None = None,
          change: store.Entry | Html | WaitingLook | None = None,
          today: date | None = None, photographs: bool = True) -> Built:
    """§4.8, in order: settle what an interrupted build left, refuse a folder
    the Builder did not make, build everything into `<into>.pressless-new`, and
    swap it in only once it is whole. `today` is what value marks and the
    footer's year are worked out against; None is the local date, read once
    (PRESS-0123 §4.2). `photographs` False records each photograph and the
    icon in `files` and `named` without writing it, for a list of what a
    publish would change (PRESS-0345 § 4.2)."""
    folder = Path(folder)
    today = today or date.today()

    def write(new: Path) -> Built:
        built = _Build(folder, settings, new, photo_src, change, today)
        built.writes_photographs = photographs
        return built.run()

    return _replace(Path(into), folder, publishing=photo_src is None, write=write)


def preview(folder: Path, settings: Settings, into: Path, entry: store.Entry, *,
            photo_src: marks.PhotoSrc, today: date | None = None) -> str:
    """PRESS-0012 §4.2: the one page `build` would write for `entry` published,
    into `into` by §4.8's order. Returns its path relative to `into`."""
    folder = Path(folder)

    def write(new: Path) -> str:
        page = _Build(folder, settings, new, photo_src, entry, today or date.today())
        page.read_furniture()
        page.refuse_an_unusable_name(entry)
        page.entry_page(entry)
        return page.files[0]

    return _replace(Path(into), folder, False, write)


def preview_html(folder: Path, settings: Settings, into: Path, change: Html, *,
                 show: str | None, photo_src: marks.PhotoSrc,
                 today: date | None = None, marks: bool = False) -> str:
    """PRESS-0014 § 4.1: the one page `build` would write for `show` with
    `change` in place, into `into` by §4.8's order. `show` names a fixed page;
    None names his newest entry the Daily Prompt filter keeps. Returns its path
    relative to `into`. `marks` keeps the shown page's section marks, for the
    visual editor alone (PRESS-0260 § 4.2); it is that flag, not the module,
    inside this body."""
    folder = Path(folder)

    def write(new: Path) -> str:
        page = _Build(folder, settings, new, photo_src, change, today or date.today())
        # PRESS-0216 § 4.3: a furniture file's own preview keeps its marks,
        # and the shown page's go.
        if marks and change.kind == store.FURNITURE_FOLDER:
            page.marked = change.name
        pages = page.read_html()
        if show is None:
            shown = page.shown(page.read_entries())
            if not shown:
                raise BuildStopped("there is no published entry to show the change on")
            page.refuse_an_unusable_name(shown[0])
            page.entry_page(shown[0])
        elif show in pages:
            page.fixed_page(show, pages[show], keep_marks=marks and not page.marked)
        else:
            raise BuildStopped(f"there is no page {show} to show the change on")
        return page.files[0]

    return _replace(Path(into), folder, False, write)


def roots_produced(folder: Path) -> tuple[str, ...]:
    """What a build of the Store at `folder` may put at the site's root:
    ROOT_OUTPUT, and the first segment of each old address it forwards
    (PRESS-0210 § 4.10)."""
    forwarded = {path.split("/")[0] for path in _address_forwards(folder)}
    return (*ROOT_OUTPUT, *sorted(forwarded - set(ROOT_OUTPUT)))


# The folders a build fills from the Store alone, which no old address may enter
# (INV-7 for content/).
_STORE_COPIES = frozenset({SOURCE_COPY.rstrip("/"), store.LOOK_FOLDER,
                           store.PHOTOGRAPHS_FOLDER, store.FILES_FOLDER})


def _address_forwards(folder: Path) -> dict[str, str]:
    """The Store's old addresses a build may write a forward at: none with a
    segment beginning with a dot, and none inside a folder in _STORE_COPIES
    (§ 4.10, PRESS-0210 § 4.10)."""
    return {old: name for old, name in store.read_address_forwards(folder).items()
            if not any(part.startswith(".") for part in old.split("/"))
            and old.split("/")[0].casefold() not in _STORE_COPIES}


_MOVED = {"entry": "site.moved.entry", "page": "site.moved.page"}


def _forward_page(what: str, title: str, canonical: str, link: str, code: str) -> str:
    """A page sending readers on to `link`, saying the `what` ("entry" or
    "page") has moved (PRESS-0182 § 4.3, PRESS-0195 § 4.5, PRESS-0210 § 4.10),
    in the site's language `code`."""
    title = html.escape(title)
    moved = words.say_in(code, _MOVED[what], link=link, title=title)
    return f"""<!doctype html>
<html {words.html_lang(code)}>
<head>
<meta charset="utf-8">
<title>{title}</title>
<link rel="canonical" href="{html.escape(canonical)}">
<meta http-equiv="refresh" content="0; url={link}">
</head>
<body>
<p>{moved}</p>
</body>
</html>
"""


def _replace(into: Path, folder: Path, publishing: bool, write):
    """§4.8's order around `write`, which fills the new folder and returns what
    the caller hands back. `folder` is the Store, which says what a build makes."""
    shown = "the site folder" if publishing else "the preview folder"
    if into.is_symlink():
        # The real folder is what is replaced; renaming the link itself away
        # left a leftover no later build could remove (PRESS-0135).
        into = Path(os.path.realpath(into))
    new = into.with_name(f"{into.name}.pressless-new")
    old = into.with_name(f"{into.name}.pressless-old")

    if not into.parent.is_dir():
        raise SiteFolderUnusable(f"the folder {shown} sits in does not exist")
    try:
        if not into.exists() and old.is_dir():
            os.rename(old, into)
        _refuse_a_folder_it_did_not_make(into, shown, roots_produced(folder))
        if new.exists() or new.is_symlink():
            _remove(new)
        if into.exists() and (old.exists() or old.is_symlink()):
            _remove(old)
        new.mkdir()
    except OSError as exc:
        raise SiteFolderUnusable(f"{shown} could not be prepared: {os_reason.of(exc)}") from None

    try:
        result = write(new)
    except BaseException as exc:
        shutil.rmtree(new, ignore_errors=True)
        if isinstance(exc, OSError):
            raise SiteFolderUnusable(f"{shown} could not be written: {os_reason.of(exc)}") from None
        raise

    # On the Windows box these renames were refused for a moment ("Access is
    # denied"), as a file another program holds open is (PRESS-0365).
    try:
        if into.exists():
            patiently(lambda: os.rename(into, old))
        patiently(lambda: os.rename(new, into))
    except OSError as exc:
        if old.exists() and not into.exists():
            try:
                patiently(lambda: os.rename(old, into))
            except OSError:
                pass  # the next build renames it back (§4.8)
        shutil.rmtree(new, ignore_errors=True)
        raise SiteFolderUnusable(f"{shown} could not be replaced: {os_reason.of(exc)}") from None
    # Not a failed build if this fails: the next one removes it (§4.8).
    shutil.rmtree(old, ignore_errors=True)
    return result


def _remove(path: Path) -> None:
    """A leftover of an interrupted run, whatever it turned out to be: rmtree
    refuses a link or a file (PRESS-0135)."""
    if path.is_symlink() or not path.is_dir():
        path.unlink()
    else:
        shutil.rmtree(path)


def _refuse_a_folder_it_did_not_make(into: Path, shown: str, produced: tuple[str, ...]) -> None:
    """§4.8: a folder Settings was pointed at by mistake is not one the Builder
    made, and replacing it would delete what he keeps there."""
    if not into.exists():
        return
    if not into.is_dir():
        raise SiteFolderUnusable(f"{shown} is a file, not a folder")
    for child in sorted(into.iterdir()):
        if child.name not in produced:
            raise SiteFolderUnusable(
                f"{shown} holds {child.name}, which Pressless does not make, "
                f"so the folder was left as it is")


# ------------------------------------------------------------ dates (§4.3) --
# A date reads the same on every system: its names come from the site's
# language (words' date functions), never the platform's (INV-12).


def _iso_day(when: datetime) -> str:
    return f"{when.year:04d}-{when.month:02d}-{when.day:02d}"


# ------------------------------------------------------ the text of a body --


def _as_text_html(text: str) -> str:
    """Decoded text as HTML, escaped by Marks rather than here (rule 2): one
    `Text` in one line of one paragraph, with the paragraph's tags removed so
    it can sit inside the shell's own element. Each `&` is written `&amp;`
    first, as the text is already decoded: Marks would keep a `&lt;` in it as
    a reference, and a card would show `<` where the page shows `&lt;`."""
    rendered = marks.to_html(
        (marks.Paragraph((marks.Line((marks.Text(text.replace("&", "&amp;")),)),)),),
        _no_photographs)
    return rendered.removeprefix("<p>").removesuffix("</p>")


def _no_photographs(name: str) -> str:
    raise AssertionError(f"plain text holds no picture, yet one was named: {name}")


def _entry_text(doc: marks.Document, today: date) -> str:
    """§4.3, an entry's text: the body's Text nodes, lines joined by a space --
    or, where those hold nothing but whitespace, its top-level pictures'
    captions, so a picture-only entry reads as it does today (INV-16)."""
    lines: list[str] = []

    def text_of(nodes) -> str:
        return "".join(
            node.value if isinstance(node, marks.Text)
            else text_of(node.children) if isinstance(node, marks.Span)
            else marks.value_text(node, today) if isinstance(node, marks.Value)
            else ""
            for node in nodes)

    for block in doc:
        if isinstance(block, marks.Paragraph):
            paragraphs: tuple[marks.Paragraph, ...] = (block,)
        elif isinstance(block, marks.Quote):
            paragraphs = block.paragraphs
        else:
            continue
        lines.extend(text_of(line.children) for paragraph in paragraphs
                     for line in paragraph.lines)
    words = " ".join(lines)
    # Judged after decoding, as the cut is: an imported `&nbsp;` is no words.
    if html.unescape(words).strip():
        return words
    return " ".join(block.caption for block in doc
                    if isinstance(block, marks.Photo) and block.caption)


def _excerpt(text: str, limit: int) -> str:
    """Cut as today: character references decoded, whitespace collapsed, and an
    ellipsis where anything was cut."""
    text = re.sub(r"\s+", " ", html.unescape(text)).strip()
    return text[:limit].rstrip() + "…" if len(text) > limit else text


# -------------------------------------------------------- furniture (§4.4) --


# PRESS-0423: the header of a site that holds none, so its menu still shows.
_MENU_ONLY_HEADER = '<header class="site">\n{{NAVIGATION}}\n</header>'


@dataclass(frozen=True)
class _Furniture:
    header: str | None            # None where the Store holds no header
    navigation: str
    footer: str
    year: int
    identity: store.Identity      # PRESS-0213 § 4.4: blank where the Store holds none

    def fill(self, kind: str, depth: int, *, page: str = "", animate: bool = False,
             nav: bool = True) -> str:
        if kind == "HEADER":
            navigation = ""
            if nav:
                navigation = self.navigation
                if page:
                    navigation = _current(navigation, page)
            header = self.header
            if header is None:
                header = _MENU_ONLY_HEADER if navigation.strip() else ""
            text = _LEADING_COMMENT.sub("", header, count=1).rstrip("\n")
            text = text.replace("{{NAVIGATION}}", navigation)
        else:
            text = _LEADING_COMMENT.sub("", self.footer, count=1).rstrip("\n")
        filled = {"UP": "../" * depth,
                  "SITE_NAME": html.escape(self.identity.name, quote=True),
                  "SITE_DESCRIPTION": html.escape(self.identity.description, quote=True),
                  "YEAR": str(self.year),
                  **{f"ANIM{number}": animation if animate else ""
                     for number, animation in enumerate(_ANIMATION, start=1)}}
        # One pass, so a site name holding `{{YEAR}}` is shown as typed.
        return _PLACEHOLDER.sub(lambda found: filled.get(found.group(1), found.group(0)), text)


def _current(navigation: str, page: str) -> str:
    """§4.4: the navigation with its link for `page` marked current. For the
    journal, a link saved before Pressless wrote its data-nav is found by
    its address (PRESS-0298)."""
    marked, found = re.subn(rf'(<a\b[^>]*\bdata-nav="{re.escape(page)}")',
                            r'\1 aria-current="page"', navigation, count=1)
    if found or page != JOURNAL:
        return marked
    for tag in _START_TAG.finditer(navigation):
        if not _DATA_NAV.search(tag.group(0)) and _JOURNAL_HREF.search(tag.group(0)):
            at = tag.end() - 1
            return f'{navigation[:at]} aria-current="page"{navigation[at:]}'
    return navigation


def furniture_spans(name: str, text: str) -> tuple[tuple[int, int], ...]:
    """PRESS-0014 § 4.1: the offsets of the text inside each marker block, from
    the end of a START marker to the start of the next END marker of its kind.
    The Builder fills these and the page editor reads around them, so both find
    them here (§ 3 decision 8)."""
    spans, pos = [], 0
    while True:
        start = _START.search(text, pos)
        before = start.start() if start else len(text)
        if _ANY_END.search(text, pos, before):
            raise BuildStopped(f"the page {name} has a marker END with no START before it")
        if start is None:
            return tuple(spans)
        kind = start.group(1)
        end = re.compile(rf"<!--\s*{kind}:END\s*-->").search(text, start.end())
        if end is None:
            raise BuildStopped(f"the page {name} has a {kind}:START with no {kind}:END after it")
        if (_START.search(text, start.end(), end.start())
                or _ANY_END.search(text, start.end(), end.start())):
            # A pair inside a pair would be swallowed into the outer span and
            # replaced in silence -- markers that do not pair (§6, PRESS-0162).
            raise BuildStopped(f"the page {name} has a marker inside its {kind} pair")
        spans.append((start.end(), end.start()))
        pos = end.end()


def _fill_fixed_page(name: str, text: str, depth: int, furniture: _Furniture) -> str:
    """Byte for byte, except between each marker pair, which gets the filled
    furniture on lines of its own. The markers stay."""
    out, pos = [], 0
    for inside, closing in furniture_spans(name, text):
        start = _START.search(text, pos)
        end = _ANY_END.match(text, closing)
        attrs = start.group("attrs").split()
        page = next((found.group(1) for attr in attrs
                     if (found := _PAGE_ATTR.fullmatch(attr))), "")
        block = furniture.fill(start.group(1), depth, page=page, animate="animate" in attrs,
                               nav="nonav" not in attrs)
        indent = re.search(r"[ \t]*\Z", text[inside:closing]).group(0)
        out.append(text[pos:inside] + "\n" + block + "\n" + indent + end.group(0))
        pos = end.end()
    out.append(text[pos:])
    return "".join(out)


# --------------------------------------------------------------- the build --


def _site_place(relative: str, address: str) -> str | None:
    """`address` as written on the page at `relative`, read as the path from
    the site's root, unquoted; None where it leaves the site or carries a
    query (PRESS-0260 § 4.6)."""
    # A made-up host, since urljoin resolves only the schemes it knows.
    parts = urlsplit(urljoin(f"http://pages.invalid/{relative}", address))
    if (parts.scheme, parts.netloc) != ("http", "pages.invalid") or parts.query:
        return None
    return unquote(parts.path)


# PRESS-0210 § 4.13: every place HTML or CSS names a file by address.
_ADDRESS_ATTR = re.compile(r"""\b(?:href|src|poster)\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)
_SRCSET_ATTR = re.compile(r"""\bsrcset\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)
_CSS_URL = re.compile(r"""\burl\(\s*(?:"([^"]*)"|'([^']*)'|([^)\s]*))\s*\)""", re.I)


def _named_by_any_address(relative: str, text: str, prefix: str, held: set[str]) -> list[str]:
    """The names in `held` that any address in `text`, read from `relative`,
    reaches under `prefix`, a code section's among them. A query or fragment
    is no part of the file named, and the address is decoded as a browser
    decodes it."""
    written = [next(filter(None, found.groups()), "")
               for pattern in (_ADDRESS_ATTR, _CSS_URL) for found in pattern.finditer(text)]
    for found in _SRCSET_ATTR.finditer(text):
        for candidate in (found.group(1) or found.group(2) or "").split(","):
            written.extend(candidate.split()[:1])
    names = []
    for address in written:
        place = _site_place(relative, html.unescape(address).split("#")[0].split("?")[0])
        if place and place.startswith(prefix) and place[len(prefix):] in held:
            names.append(place[len(prefix):])
    return list(dict.fromkeys(names))


def _named(relative: str, text: str, subfolder: str, held: set[str],
           kinds: tuple[str, ...] | None, fields: tuple[str, ...]) -> list[str]:
    """The names in `held` that the page's sections of `kinds` (None: every
    kind) address under `subfolder` by one of `fields`."""
    prefix = f"/{subfolder}/"
    found = _named_by_any_address(relative, text, prefix, held)
    page = blocks.read(relative, text)
    if page is None:
        return found

    def walk(sections) -> None:
        for section in sections:
            for part in section.parts:
                walk(part)
            if kinds is not None and section.kind not in kinds:
                continue
            for field in fields:
                place = (_site_place(relative, section.fields[field])
                         if field in section.fields else None)
                if place and place.startswith(prefix) and place[len(prefix):] in held:
                    found.append(place[len(prefix):])

    walk(page.sections)
    return found


def _held_pictures(folder: Path, relative: str, text: str,
                   held: frozenset[str] | None = None) -> list[str]:
    """PRESS-0260 § 4.6: the photographs the Store holds that the page's
    picture sections name, by `src` read from the page's place. `held` is
    the folder's listing where the caller already has it."""
    held = held if held is not None else frozenset(store.list_photographs(folder))
    # PRESS-0275 § 4.5: a page names a JPEG XL's web copy, `<n>.jxl.webp`,
    # which is read as the original `<n>.jxl`.
    by_web_name = {web_name(name): name for name in held
                   if web_name(name) != name and web_name(name) not in held}
    found = _named(relative, text, store.PHOTOGRAPHS_FOLDER, set(held) | set(by_web_name),
                   (blocks.PICTURE, blocks.ENLARGE), ("src",))
    return list(dict.fromkeys(by_web_name.get(name, name) for name in found))


def _held_files(folder: Path, relative: str, text: str,
                held: frozenset[str] | None = None) -> list[str]:
    """PRESS-0197 § 4.6: the kept files any section names, by `src` or `href`."""
    return _named(relative, text, store.FILES_FOLDER,
                  held if held is not None else set(store.list_files(folder)),
                  None, ("src", "href"))


@dataclass(frozen=True)
class FileUser:
    """What names a kept file: a fixed page, a part of every page, the look or
    an entry, by its Store folder, so a fixed page called `footer` is not the
    footer."""
    # store.PAGES_FOLDER, FURNITURE_FOLDER, LOOK_FOLDER, PUBLISHED_FOLDER or
    # DRAFTS_FOLDER
    kind: str
    name: str   # the page's or part's name, or an entry's slug; the look's is LOOK_FOLDER


def files_named(folder: Path) -> dict[str, tuple[FileUser, ...]]:
    """Each kept file a page names, and what names it (PRESS-0197 § 4.6): the
    header, the footer, the menu, every fixed page, published and waiting, so
    a page still being edited keeps its files, the look, live and waiting,
    and every entry, published and draft (PRESS-0483 § 4.5)."""
    folder = Path(folder)
    named: dict[str, list[FileUser]] = {}
    texts: list[tuple[FileUser, str, str]] = []
    for waiting in (False, True):
        for name in store.FURNITURE_NAMES:
            path = store.html_path_for(folder, store.FURNITURE_FOLDER, name, waiting=waiting)
            if path.is_file():
                texts.append((FileUser(store.FURNITURE_FOLDER, name), "index.html",
                              store.read_html(path).replace("{{UP}}", "")))
        for name in store.list_html(folder, store.PAGES_FOLDER, waiting=waiting):
            path = store.html_path_for(folder, store.PAGES_FOLDER, name, waiting=waiting)
            texts.append((FileUser(store.PAGES_FOLDER, name), page_file(name),
                          store.read_html(path)))
    look = FileUser(store.LOOK_FOLDER, store.LOOK_FOLDER)
    for waiting in (False, True):
        style_code = store.read_style_code(folder, waiting=waiting)
        if style_code is not None:
            texts.append((look, STYLE_CODE, style_code))    # PRESS-0210 § 4.13
        extra = _extra_css(folder, waiting=waiting)
        if extra is not None:
            texts.append((look, EXTRA_CSS, extra))          # PRESS-0276 § 4.2
    found = [(user, held) for user, relative, text in texts
             for held in _held_files(folder, relative, text)]
    found += _entries_naming(folder, frozenset(store.list_files(folder)))
    for user, held in found:
        users = named.setdefault(held, [])
        if user not in users:
            users.append(user)
    return {held: tuple(users) for held, users in named.items()}


def _entries_naming(folder: Path, held: frozenset[str]) -> list[tuple[FileUser, str]]:
    """Each entry, published and draft, with each held file its file marks
    name (PRESS-0483 § 4.5). A body without a file mark's opener is not
    parsed."""
    opens = tuple(row.opens for row in marks.MARKS if row.needs_file_src)
    found = []
    for draft, kind in ((False, store.PUBLISHED_FOLDER), (True, store.DRAFTS_FOLDER)):
        for slug in store.list_slugs(folder, draft=draft):
            body = store.read(store.path_for(folder, slug, draft=draft)).body
            if not any(opener in body for opener in opens):
                continue
            found += [(FileUser(kind, slug), name)
                      for name in marks.file_names(marks.parse(body)) if name in held]
    return found


class _Build:
    def __init__(self, folder: Path, settings: Settings, root: Path,
                 photo_src: marks.PhotoSrc | None,
                 change: store.Entry | Html | WaitingLook | None, today: date):
        self._listed_photographs: frozenset[str] | None = None
        self._listed_files: frozenset[str] | None = None
        self.folder = folder
        self.settings = settings
        self.root = root
        self.photo_src = photo_src
        self.change = change
        self.look_waiting = isinstance(change, WaitingLook)   # PRESS-0196 § 4.4
        self.today = today
        self.writes_photographs = True   # False: named, not written (PRESS-0345)
        self.named: list[str] = []
        self.files: list[str] = []
        self.photographs_done: set[str] = set()   # written, or named alone
        self.copied_files: set[str] = set()
        # While run() runs: web copies being made, in the order named.
        self.making: ThreadPoolExecutor | None = None
        self.made: list[Future] = []
        self.marked = ""  # the furniture file whose marks stay, for its preview alone
        self.furniture_pieces = False  # whether the header or footer holds a piece
        self.pieces_linked = False     # whether any page written links pieces.js
        # PRESS-0462: each body's plain text, worked out by its page and read
        # again by its cards. One string per entry, held for this build alone.
        self.texts: dict[str, str] = {}
        # Set by read_furniture or read_html, before any page is written.
        self.furniture: _Furniture

    @property
    def address(self) -> str:
        """The site's address with no trailing `/`, for an absolute link."""
        return self.settings.site_address.rstrip("/")

    @property
    def publishing(self) -> bool:
        """A publishing build rather than a preview: no `photo_src` is given
        (PRESS-0227 § 4.3)."""
        return self.photo_src is None

    # -- writing --

    def write_text(self, relative: str, text: str) -> None:
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as out:
            out.write(text)
        self.files.append(relative)

    def write_bytes(self, relative: str, data: bytes) -> None:
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        self.files.append(relative)

    # -- the whole --

    def read_furniture(self) -> None:
        """Sets the furniture from the three files as the Store holds them,
        for a preview (PRESS-0012 §4.2)."""
        self.set_furniture(self.stored_furniture())

    def stored_furniture(self, *, but: str = "") -> dict[str, str | None]:
        """Each furniture file as the Store holds it, `but` the one named;
        None for one it does not hold, as a blank site holds none (PRESS-0423)."""
        paths = {name: store.html_path_for(self.folder, store.FURNITURE_FOLDER, name)
                 for name in store.FURNITURE_NAMES if name != but}
        return {name: store.read_html(path) if path.is_file() else None
                for name, path in paths.items()}

    # Listed once a build rather than once a page; a _Build lives for one.
    @property
    def held_photographs(self) -> frozenset[str]:
        if self._listed_photographs is None:
            self._listed_photographs = frozenset(store.list_photographs(self.folder))
        return self._listed_photographs

    @property
    def held_files(self) -> frozenset[str]:
        if self._listed_files is None:
            self._listed_files = frozenset(store.list_files(self.folder))
        return self._listed_files

    def set_furniture(self, furniture: dict[str, str | None]) -> None:
        """A part the Store does not hold builds as nothing, but for the
        header, which _Furniture.fill makes hold the menu (PRESS-0423)."""
        identity = store.read_identity(self.folder) or store.Identity("")
        absent_header = furniture["header"] is None
        texts = {name: text or "" for name, text in furniture.items()}
        # PRESS-0216 § 4.2: furniture's held photographs are published as a
        # page's are, {{UP}} being the site's root; PRESS-0210 § 4.13 adds the menu's.
        if self.publishing:
            for text in texts.values():
                self.copy_what_is_named("index.html", text.replace("{{UP}}", ""))
        held = {name: texts[name] if self.marked == name
                else blocks.unmarked(name, texts[name]) for name in ("header", "footer")}
        self.furniture_pieces = any(_has_piece(texts[name]) for name in ("header", "footer"))
        self.furniture = _Furniture(None if absent_header else held["header"],
                                    texts["navigation"], held["footer"], self.today.year,
                                    identity)

    def read_entries(self) -> dict[str, store.Entry]:
        entries = {slug: store.read(store.path_for(self.folder, slug, draft=False))
                   for slug in store.list_slugs(self.folder, draft=False)}
        if isinstance(self.change, store.Entry):
            entries[self.change.slug] = self.change
        return entries

    def read_html(self) -> dict[str, str]:
        """The fixed pages and the furniture as the Store holds them, with
        `change` in place of the one it names. Sets the furniture; returns the
        pages."""
        pages = {name: store.read_html(store.html_path_for(self.folder, store.PAGES_FOLDER, name))
                 for name in store.list_html(self.folder, store.PAGES_FOLDER)}
        changed = (isinstance(self.change, Html)
                   and self.change.kind == store.FURNITURE_FOLDER)
        furniture = self.stored_furniture(but=self.change.name if changed else "")
        if isinstance(self.change, Html):
            # The Store's own refusal of a kind or name it does not hold (§6).
            store.html_path_for(self.folder, self.change.kind, self.change.name)
            (pages if self.change.kind == store.PAGES_FOLDER else furniture)[
                self.change.name] = self.change.html
        self.set_furniture(furniture)
        return pages

    def filtered(self, entries: dict[str, store.Entry]) -> list[str]:
        """The slugs the Daily Prompt filter keeps off the site."""
        pattern = self.settings.daily_prompt_filter
        return sorted(slug for slug, entry in entries.items()
                      if any(fnmatch.fnmatchcase(tag, pattern) for tag in entry.tags))

    def shown(self, entries: dict[str, store.Entry]) -> list[store.Entry]:
        """What the Daily Prompt filter keeps, newest first, by date then address."""
        filtered = self.filtered(entries)
        return sorted(
            sorted((entry for slug, entry in entries.items() if slug not in filtered),
                   key=lambda entry: entry.slug),
            key=lambda entry: entry.date, reverse=True)

    def run(self) -> Built:
        with self.web_copies_made():
            return self.run_pages()

    @contextlib.contextmanager
    def web_copies_made(self):
        """Makes web copies on photograph_workers() threads, and waits for
        them all before the build is whole. A failure is the one a serial
        build would meet first: the earliest-named web copy's, else the pages'."""
        self.making = ThreadPoolExecutor(photograph_workers(), thread_name_prefix="web-copy")
        try:
            try:
                yield
            finally:
                for done, made in enumerate(self.made, start=1):
                    try:
                        made.result()
                        progress.count("progress.photographs", done, len(self.made))
                    except BaseException:
                        for later in self.made:
                            later.cancel()
                        raise
        finally:
            self.making.shutdown(wait=True, cancel_futures=True)
            self.making = None

    def run_pages(self) -> Built:
        # PRESS-0214 § 4.2: with the journal off the entries are read as none,
        # so no entry page or forward is written, and nothing under blog/.
        journal = store.journal_on(self.folder)
        entries = self.read_entries() if journal else {}
        pages = self.read_html()
        identity = self.furniture.identity
        if self.publishing:      # PRESS-0227 § 4.3
            if identity.icon:
                self.icon_copy(identity.icon)
            if identity.picture:
                self.web_copy(identity.picture)
        filtered = self.filtered(entries)
        shown = self.shown(entries)
        for entry in shown:
            self.refuse_an_unusable_name(entry)

        # PRESS-0464: the pages, then the photographs' web copies, count.
        written, total = 0, len(shown) + len(pages)
        progress.count("progress.building", written, total)
        for entry in shown:
            self.entry_page(entry)
            written += 1
            progress.count("progress.building", written, total)
        self.forwards(entries, filtered)
        if journal:
            self.listings(shown)
            self.archive(shown)
        for name, text in pages.items():
            self.fixed_page(name, text)
            written += 1
            progress.count("progress.building", written, total)
        self.page_forwards(pages)
        self.content()
        self.sitemap(sorted(pages), shown, journal)
        style_code = store.read_style_code(self.folder, waiting=self.look_waiting)
        if style_code is not None:
            if self.publishing:
                self.copy_what_is_named(STYLE_CODE, style_code)
            self.write_bytes(STYLE_CODE, style_code.encode("utf-8"))
        extra = _extra_css(self.folder, waiting=self.look_waiting)
        if extra is not None:     # PRESS-0276 § 4.2
            if self.publishing:
                self.copy_what_is_named(EXTRA_CSS, extra)
            self.write_bytes(EXTRA_CSS, extra.encode("utf-8"))
        if self.pieces_linked:
            self.write_text(PIECES_SCRIPT, blocks.PIECES_SCRIPT)
        self.address_forwards(pages)
        return Built(files=tuple(sorted(self.files)), filtered=tuple(filtered),
                     named=tuple(sorted(self.named)))

    def copy_what_is_named(self, relative: str, text: str) -> None:
        """Publish each held photograph and file `text`, read from `relative`,
        names (PRESS-0260 § 4.6, PRESS-0197 § 4.6, PRESS-0210 § 4.13)."""
        for held in _held_pictures(self.folder, relative, text, self.held_photographs):
            self.web_copy(held)
        for held in _held_files(self.folder, relative, text, self.held_files):
            self.file_copy(held)

    def fixed_page(self, name: str, text: str, *, keep_marks: bool = False) -> None:
        """Published without its section marks (PRESS-0215 § 4.7), for the
        site folder and a preview alike; `keep_marks` keeps them, for the
        visual editor's preview alone (PRESS-0260 § 4.2)."""
        relative = page_file(name)
        depth = relative.count("/")
        if self.publishing:
            self.copy_what_is_named(relative, text)
        shown = _relinked(text if keep_marks else blocks.unmarked(name, text), depth,
                          store.style_code_path(self.folder, waiting=self.look_waiting).is_file(),
                          _extra_css(self.folder, waiting=self.look_waiting) is not None)
        filled = _fill_fixed_page(name, shown, depth, self.furniture)
        self.write_text(relative, self.counted(self.identified(self.enhanced(
            filled, depth, self.furniture_pieces or _has_piece(text)), depth)))

    def refuse_an_unusable_name(self, entry: store.Entry) -> None:
        """§4.3: each of the entry's categories and tags becomes a folder name,
        so the Store's slug test decides it."""
        for name in (*entry.categories, *entry.tags):
            try:
                store.path_for(self.folder, name, draft=False)
            except store.StoreError as refused:
                raise BuildStopped(
                    f"the entry {entry.slug} is filed under {name!r}, which cannot be "
                    f"part of an address: {refused}") from None

    # -- a page's shell (§4.3) --

    def titled(self, title: str) -> str:
        """PRESS-0213 § 4.4: the page's title, then the site's name where it has one."""
        name = self.furniture.identity.name
        return f"{title} — {name}" if name else title

    @property
    def language(self) -> str:
        """The site's language for what the Builder writes; "en" where the
        identity records none (PRESS-0241 decision 7)."""
        return self.furniture.identity.language or "en"

    def say(self, key: str, **slots: str) -> str:
        """`key`'s words in the site's language, never the screens'."""
        return words.say_in(self.language, key, **slots)

    def page(self, relative: str, depth: int, title: str, description: str,
             body: str, *, code: str = "") -> None:
        """`code` is what only an entry page may carry (PRESS-0211 § 4.3)."""
        up = "../" * depth
        links = "\n".join(f'<link rel="stylesheet" href="{up}{sheet}">'
                          for sheet in stylesheets(self.folder, waiting=self.look_waiting))
        shell = self.enhanced(
            f"""<!doctype html>
<html {words.html_lang(self.language)}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(self.titled(title))}</title>
<meta name="description" content="{html.escape(description)}">
{links}
</head>
<body>

{self.furniture.fill("HEADER", depth, page=JOURNAL)}

  <main class="wrap">
{body}
  </main>

{self.furniture.fill("FOOTER", depth)}

</body>
</html>
""", depth, self.furniture_pieces)
        self.write_text(f"{relative}/index.html",
                        _inserted(self.counted(self.identified(shell, depth)), code))

    def counted(self, text: str) -> str:
        """PRESS-0199 § 4.2: `text` with Google's tag, on a publishing build
        where Settings holds an id. Not where the finished text already holds
        one -- its own, or a header or footer filled into it."""
        measurement_id = self.settings.measurement_id
        if not self.publishing or measurement_id is None or _TAGGED.search(text):
            return text
        return _inserted(text, counting_code(measurement_id))

    def identified(self, text: str, depth: int) -> str:
        """PRESS-0227 § 4.3: `text` with the chosen icon's links and the
        sharing picture's tags, on a publishing build. Not where the page
        already holds its own of either."""
        identity = self.furniture.identity
        if not self.publishing:
            return text
        lines = ""
        if identity.icon and not _OWN_ICON.search(text):
            up = "../" * depth
            lines += (f'<link rel="icon" type="image/png" href="{up}{SITE_ICON}">\n'
                      f'<link rel="apple-touch-icon" href="{up}{SITE_ICON}">\n')
        if identity.picture and not _OWN_PICTURE.search(text):
            # A social site reads the picture from another site, so the
            # address is absolute.
            address = html.escape(self.address, quote=True)
            lines += (f'<meta property="og:image" '
                      f'content="{address}/{web_photograph(identity.picture)}">\n'
                      '<meta name="twitter:card" content="summary_large_image">\n')
        return _inserted(text, lines) if lines else text

    def enhanced(self, text: str, depth: int, piece: bool) -> str:
        """PRESS-0217 § 4.3: `text` linking pieces.js, on a publishing build of
        a page that carries a piece; never a preview's (INV-2)."""
        if not self.publishing or not piece:
            return text
        self.pieces_linked = True
        return _inserted(text, f'<script src="{"../" * depth}{PIECES_SCRIPT}" defer></script>\n')

    def meta(self, entry: store.Entry, up: str) -> str:
        """The date line: the entry's own date, then a chip per category."""
        chips = " ".join(
            f'<a class="chip" href="{up}blog/category/{category}/index.html">'
            f"{html.escape(label(category))}</a>"
            for category in entry.categories)
        when = entry.date
        return (f'<time datetime="{_iso_day(when)}">{words.long_date(when, self.language)}'
                f"</time> {chips}")

    # -- an entry --

    def entry_page(self, entry: store.Entry) -> None:
        relative = entry_path(entry)
        depth = _depth(relative)
        up = "../" * depth
        doc = marks.parse(entry.body)
        if self.publishing:
            for block in doc:
                if isinstance(block, marks.Photo):
                    self.web_copy(block.name)
            for name in marks.file_names(doc):   # PRESS-0483 § 4.3
                self.file_copy(name)

            def src(name: str) -> str:
                return up + web_photograph(name)
        else:
            src = self.photo_src

        heading = entry.title or words.long_date(entry.date, self.language)
        tags = " ".join(
            f'<a class="chip chip--tag" href="{up}blog/tag/{tag}/index.html">'
            f"#{html.escape(tag)}</a>"
            for tag in entry.tags)
        comments = self.comments(entry)
        # PRESS-0211 § 4.3: the buttons on a preview and a publish alike, and
        # their code on a publish alone, so the frame stays free of script.
        voting = self.settings.votes
        key = None if voting is None else store.vote_key(entry)
        buttons = "" if key is None else "\n" + votes.buttons(key, words.direction(self.language))
        code = votes.page_code(voting) if key is not None and self.publishing else ""
        body = f"""
    <article class="post">
      <p class="post-meta">{self.meta(entry, up)}</p>
      <h1>{html.escape(heading)}</h1>
      <div class="{BODY_CLASS}">
{marks.render(entry.body, src, self.today, file_src=lambda name: up + web_file(name))}
      </div>
      <p class="post-tags">{tags}</p>{buttons}
    </article>
{comments}
    <p class="back"><a href="{up}blog/index.html">{self.say("site.all_entries")}</a></p>"""
        description = _excerpt(self.entry_text(entry.body, doc), 150) or heading
        self.page(relative, depth, heading, description, body, code=code)

    def comments(self, entry: store.Entry) -> str:
        """§4.3: flat, in file order (decision 6); a body through Marks' own
        escaping as plain Text, so a reader's asterisks stay asterisks."""
        found = store.read_comments(store.comments_path_for(self.folder, entry.slug))
        if not found:
            return ""
        anonymous = self.say("site.anonymous")
        items = "\n".join(_comment_item(comment, anonymous) for comment in found)
        count = len(found)
        counted = words.say_count(count, "site.comments.one", "site.comments.many",
                                  code=self.language, count=str(count))
        return f"""
    <section class="comments" aria-label="{self.say("site.comments")}">
      <h2>{counted}</h2>
      <p class="comments-note">{self.say("site.comments.kept")}
        {self.say("site.comments.closed")}</p>
      <ul class="comment-list">
{items}
      </ul>
    </section>"""

    # -- photographs (§4.6) --

    def web_copy(self, name: str) -> None:
        if name in self.photographs_done:
            return
        if name.startswith("."):
            raise BuildStopped(
                f"the photograph {name} begins with a dot, and a publish refuses such a name")
        original = self.original(name)
        published = web_name(name)
        if published != name and published in self.held_photographs:
            raise BuildStopped(f"the photograph {name} would be published as {published}, "
                               "which is another photograph's name")
        relative = f"{store.PHOTOGRAPHS_FOLDER}/{published}"
        self.photographs_done.add(name)
        if not self.writes_photographs:
            self._name(relative)
            return
        self.files.append(relative)
        if self.making is None:
            _write_web_copy(original, name, published, self.root / relative)
        else:
            self.made.append(self.making.submit(
                _write_web_copy, original, name, published, self.root / relative))

    def original(self, name: str) -> Path:
        """The Store's photograph `name`, or BuildStopped: web_copy's and
        icon_copy's one sentence for a missing one (PRESS-0227 § 4.3)."""
        original = store.photograph_path_for(self.folder, name)
        if not original.is_file():
            raise BuildStopped(f"the photograph {name} is not in the photographs folder")
        return original

    def _name(self, relative: str) -> None:
        """Record `relative` as built without writing it (PRESS-0345 § 4.2)."""
        self.files.append(relative)
        self.named.append(relative)

    def icon_copy(self, name: str) -> None:
        """PRESS-0227 § 4.3: the photograph `name` as the site's icon, square
        and centred. Missing or unreadable, it stops the build with web_copy's
        sentences; any picture Pillow reads becomes a PNG. A dot-name never
        arrives: read_identity refuses it."""
        original = self.original(name)
        if not self.writes_photographs:
            self._name(SITE_ICON)
            return
        with _opened(original, name) as picture:
            # The first frame. RGBA before the fit: PNG cannot hold a
            # CMYK JPEG's mode, and a palette would be resized coarsely.
            upright = ImageOps.exif_transpose(picture).convert("RGBA")
            icon = _bare(ImageOps.fit(upright, (ICON_SIDE, ICON_SIDE)))
        self.write_bytes(SITE_ICON, _encoded(icon, "PNG", name))

    # -- kept files (PRESS-0197 § 4.6) --

    def file_copy(self, name: str) -> None:
        """Copied byte for byte, once, after the checks `files.add` made."""
        if name in self.copied_files:
            return
        if name.startswith("."):
            raise BuildStopped(
                f"the file {name} begins with a dot, and a publish refuses such a name")
        original = store.file_path_for(self.folder, name)
        # An entry names a file by hand, so it may be missing (PRESS-0483 § 4.3).
        if not original.is_file():
            raise BuildStopped(f"the file {name} is not in the files folder")
        try:
            if original.stat().st_size > FILE_LARGEST:
                raise BuildStopped(f"the file {name} is larger than "
                                  f"{largest_slots()['mib']} MiB")
            data = original.read_bytes()
        except OSError as exc:
            raise BuildStopped(f"the file {name} could not be read: {os_reason.of(exc)}") from None
        if not file_allowed(name, data):
            raise BuildStopped(f"the file {name} is not the kind of file its name says")
        self.write_bytes(f"{store.FILES_FOLDER}/{name}", data)
        self.copied_files.add(name)

    def entry_text(self, body: str, doc: marks.Document | None = None) -> str:
        """`_entry_text` of `body`, parsed only where this build has not yet
        worked it out (PRESS-0462). `doc` is the body already parsed."""
        if body not in self.texts:
            self.texts[body] = _entry_text(doc if doc is not None else marks.parse(body),
                                           self.today)
        return self.texts[body]

    # -- listings --

    def card(self, entry: store.Entry, depth: int) -> str:
        up = "../" * depth
        if entry.title:
            heading = html.escape(entry.title)
            excerpt = _excerpt(self.entry_text(entry.body), 180)
            excerpt_row = f'\n        <p class="post-excerpt">{_as_text_html(excerpt)}</p>'
            untitled = ""
        else:
            teaser = _excerpt(self.entry_text(entry.body), 48) \
                or words.long_date(entry.date, self.language)
            heading, excerpt_row, untitled = _as_text_html(teaser), "", " untitled"
        return f"""      <article class="post-card{untitled}">
        <p class="post-meta">{self.meta(entry, up)}</p>
        <h2><a href="{up}{entry_path(entry)}/index.html">{heading}</a></h2>{excerpt_row}
      </article>"""

    def listing(self, relative: str, heading: str, intro: str,
                entries: list[store.Entry]) -> None:
        chunks = [entries[at:at + PER_PAGE] for at in range(0, len(entries), PER_PAGE)] or [[]]
        for number, chunk in enumerate(chunks, start=1):
            here = relative if number == 1 else f"{relative}/page/{number}"
            here_depth = _depth(here)
            cards = "\n".join(self.card(entry, here_depth) for entry in chunk)
            pager = ""
            if len(chunks) > 1:
                up = "../" * here_depth
                newer = (f"{up}{relative}/index.html" if number == 2
                         else f"{up}{relative}/page/{number - 1}/index.html")
                links = []
                if number > 1:
                    links.append(f'<a class="pg" href="{newer}">{self.say("site.newer")}</a>')
                counted = self.say("site.page_of", number=str(number), pages=str(len(chunks)))
                links.append(f'<span class="pg-count">{counted}</span>')
                if number < len(chunks):
                    links.append(
                        f'<a class="pg" href="{up}{relative}/page/{number + 1}/index.html">'
                        f'{self.say("site.older")}</a>')
                pager = (f'\n    <nav class="pager" aria-label="{self.say("site.pagination")}">'
                         f'{" ".join(links)}</nav>')
            # Where the heading already says "journal", the eyebrow would say it
            # a third time on one screen.
            journal = self.say("site.eyebrow")
            eyebrow = ("" if journal.lower() in heading.lower()
                       else f'\n      <p class="eyebrow">{journal}</p>')
            body = f"""
    <div class="page-intro">{eyebrow}
      <h1>{html.escape(heading)}</h1>
      <p class="lead">{html.escape(intro, quote=False)}</p>
    </div>

    <div class="post-list">
{cards}
    </div>{pager}"""
            self.page(here, here_depth, heading, intro, body)

    def listings(self, shown: list[store.Entry]) -> None:
        code = self.language
        counted = _entries_text(len(shown), code)
        intro = (self.say("site.journal.span", entries=counted,
                          first=words.month_year(shown[-1].date, code),
                          last=words.month_year(shown[0].date, code))
                 if shown else self.say("site.journal.none", entries=counted))
        self.listing("blog", self.say("site.journal"), intro, shown)
        by_category: dict[str, list[store.Entry]] = {}
        by_tag: dict[str, list[store.Entry]] = {}
        for entry in shown:
            for category in entry.categories:
                by_category.setdefault(category, []).append(entry)
            for tag in entry.tags:
                by_tag.setdefault(tag, []).append(entry)
        for category, entries in sorted(by_category.items()):
            heading = label(category)
            self.listing(f"blog/category/{category}", heading,
                         self.say("site.category", entries=_entries_text(len(entries), code),
                                  category=heading.lower()), entries)
        for tag, entries in sorted(by_tag.items()):
            self.listing(f"blog/tag/{tag}", f"#{tag}",
                         self.say("site.tag", entries=_entries_text(len(entries), code),
                                  tag=tag), entries)

    def archive(self, shown: list[store.Entry]) -> None:
        relative = "blog/archive"
        depth = _depth(relative)
        years: dict[int, list[store.Entry]] = {}
        for entry in shown:
            years.setdefault(entry.date.year, []).append(entry)
        sections = []
        for year in sorted(years, reverse=True):
            rows = "\n".join(
                f"          <li><time>{words.short_date(entry.date, self.language)}</time> "
                f'<a href="{"../" * depth}{entry_path(entry)}/index.html">'
                f"{html.escape(entry.title or words.long_date(entry.date, self.language))}"
                "</a></li>"
                for entry in years[year])
            sections.append(
                f'      <section class="arch-year">\n        <h2>{year} '
                f'<span class="arch-count">{len(years[year])}</span></h2>\n'
                f'        <ul class="arch-index">\n{rows}\n        </ul>\n      </section>')
        count = _entries_text(len(shown), self.language)
        joined = "\n".join(sections)
        archive = self.say("site.archive")
        self.page(relative, depth, archive, self.say("site.archive.description", entries=count),
                  f"""
    <div class="page-intro">
      <p class="eyebrow">{self.say("site.eyebrow")}</p>
      <h1>{archive}</h1>
      <p class="lead">{self.say("site.archive.lead", entries=count)}</p>
    </div>

    <div class="archive">
{joined}
    </div>""")

    # -- forwarding pages (PRESS-0182 § 4.3) --

    def forwards(self, entries: dict[str, store.Entry], filtered: list[str]) -> None:
        """A page at each old address, sending readers to where the entry is
        now. None where the target has no page, or where an entry holds the
        old address itself: its own page wins."""
        address = self.address
        for old, new in sorted(store.read_forwards(self.folder).items()):
            if new not in entries or new in filtered or old in entries:
                continue
            target = entries[new]
            relative = entry_path(target)
            self.write_text(f"{relative.rsplit('/', 1)[0]}/{old}/index.html", _forward_page(
                "entry", target.title or words.long_date(target.date, self.language),
                f"{address}/{relative}/index.html", f"../{new}/index.html", self.language))

    def page_forwards(self, pages: dict[str, str]) -> None:
        """PRESS-0195 § 4.5: a page at each renamed page's old address,
        sending readers on. None where the new name has no page, or where a
        page holds the old name itself: its own page wins."""
        address = self.address
        for old, new in sorted(store.read_page_forwards(self.folder).items()):
            if new not in pages or old in pages:
                continue
            place, there = page_file(new), page_file(old)
            folder = there.rpartition("/")[0] + "/"
            link = (place.removeprefix(folder) if place.startswith(folder)
                    else "../" * there.count("/") + place)
            self.write_text(there, _forward_page(
                "page", label(new), f"{address}/{place}", link, self.language))

    def address_forwards(self, pages: dict[str, str]) -> None:
        """PRESS-0210 § 4.10: a page at each brought-in page's old path, sending
        readers on from its own depth. None where the page has gone, or where a
        file the build wrote holds that path: the site's own file wins. Runs
        last of the pages, so every file it could meet is written."""
        address = self.address
        renamed = store.read_page_forwards(self.folder)
        written = {name.casefold() for name in self.files}
        for old, name in sorted(_address_forwards(self.folder).items()):
            target = renamed.get(name, name)
            if target not in pages or old.casefold() in written:
                continue
            place = page_file(target)
            self.write_text(old, _forward_page("page", label(target), f"{address}/{place}",
                                               "../" * old.count("/") + place, self.language))

    # -- content/ (§4.7) --

    def content(self) -> None:
        """The Store's own bytes, from the Store alone -- never `change`."""
        paths = []
        for slug in store.list_slugs(self.folder, draft=False):
            paths.append(store.path_for(self.folder, slug, draft=False))
            comments = store.comments_path_for(self.folder, slug)
            if comments.is_file():
                paths.append(comments)
        for kind in (store.PAGES_FOLDER, store.FURNITURE_FOLDER):
            paths.extend(store.html_path_for(self.folder, kind, name)
                         for name in store.list_html(self.folder, kind))
        paths.extend(store.template_path_for(self.folder, name)
                     for name in store.list_templates(self.folder))
        if store.forwards_path_for(self.folder).is_file():
            paths.append(store.forwards_path_for(self.folder))   # PRESS-0182, for undo
        if store.page_forwards_path_for(self.folder).is_file():
            paths.append(store.page_forwards_path_for(self.folder))  # PRESS-0195, for undo
        if store.address_forwards_path_for(self.folder).is_file():
            paths.append(store.address_forwards_path_for(self.folder))  # PRESS-0210, for undo
        if store.options_path_for(self.folder).is_file():
            paths.append(store.options_path_for(self.folder))    # PRESS-0214, for undo
        if store.identity_path_for(self.folder).is_file():
            paths.append(store.identity_path_for(self.folder))   # PRESS-0213, for undo
        for name in store.LOOK_FILES:
            if store.look_path_for(self.folder, name).is_file():   # PRESS-0196 § 4.7
                paths.append(store.look_path_for(self.folder, name))
        for path in paths:
            relative = path.relative_to(self.folder).as_posix()
            # Read here rather than through store.read*, so a file that cannot
            # be read is named as the Store's -- not left to the handler that
            # calls every OSError the site folder's (PRESS-0162).
            try:
                data = path.read_bytes()
            except OSError as exc:
                raise store.StoreError(
                    f"{relative} could not be read: {os_reason.of(exc)}") from None
            self.write_bytes(SOURCE_COPY + relative, data)

    # -- sitemap.xml and robots.txt (§4.9) --

    def sitemap(self, pages: list[str], shown: list[store.Entry], journal: bool) -> None:
        address = self.address
        urls: list[tuple[str, str | None]] = []
        if "index" in pages:
            urls.append((f"{address}/", None))
        urls += [(f"{address}/pages/{name}{store.HTML_SUFFIX}", None)
                 for name in pages if name != "index"]
        if journal:
            urls += [(f"{address}/blog/index.html", None),
                     (f"{address}/blog/archive/index.html", None)]
        urls += [(f"{address}/{entry_path(entry)}/index.html", _iso_day(entry.date))
                 for entry in shown]
        lines = "\n".join(
            # A URI: an address in another alphabet is percent-encoded (PRESS-0175).
            f"  <url><loc>{html.escape(quote(loc, safe=':/%'), quote=False)}</loc>"
            + (f"<lastmod>{lastmod}</lastmod>" if lastmod else "")
            + "</url>"
            for loc, lastmod in urls)
        self.write_text("sitemap.xml",
                        '<?xml version="1.0" encoding="UTF-8"?>\n'
                        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                        f"{lines}\n</urlset>\n")
        self.write_text("robots.txt",
                        "# Everything here is meant to be found.\n"
                        "User-agent: *\n"
                        "Allow: /\n"
                        "\n"
                        f"Sitemap: {address}/sitemap.xml\n")


def entry_path(entry: store.Entry) -> str:
    """§4.3: an entry's address from the site's root, without its
    `/index.html`, dated by the entry's own date, never the build's. Public
    because Import links a menu to an entry by it (PRESS-0125 § 4.6)."""
    when = entry.date
    return f"blog/{when.year:04d}/{when.month:02d}/{when.day:02d}/{entry.slug}"


# Where an entry page or forward sits: an `entry_path` and its `index.html`.
ENTRY_PAGES = "blog/[0-9][0-9][0-9][0-9]/[0-9][0-9]/[0-9][0-9]/*/index.html"


def built_into(site: Path) -> bool:
    """Whether a build has written `site`: the sitemap every build writes."""
    return (Path(site) / "sitemap.xml").is_file()


def built_without_entries(site: Path) -> bool:
    """Whether `site` holds a built site with no entry page or forward. False
    for a folder never built into, which shows nothing either way (PRESS-0358)."""
    return built_into(site) and not any(Path(site).glob(ENTRY_PAGES))


def is_entry_page(path: str) -> bool:
    """Whether `path`, from a site's root, is where an entry page or forward
    sits (PRESS-0446)."""
    return PurePosixPath(path).full_match(ENTRY_PAGES)


def label(category: str) -> str:
    """Decision 7: each hyphen a space, the first letter upper case."""
    text = category.replace("-", " ")
    return text[:1].upper() + text[1:]


def _comment_item(comment: store.Comment, anonymous: str) -> str:
    author = html.escape(comment.author) if comment.author else anonymous
    return f"""        <li class="comment">
          <p class="comment-meta"><strong>{author}</strong> · {_iso_day(comment.date)}</p>
          {_comment_html(comment.body)}
        </li>"""


def _comment_html(body: str) -> str:
    """§4.3: split at blank lines into Paragraphs and at newlines into Lines of
    one Text each, then Marks writes it."""
    text = marks.unix_line_ends(body).strip()
    parts = (part.strip() for part in re.split(r"\n\s*\n", text))
    paragraphs = tuple(
        marks.Paragraph(tuple(marks.Line((marks.Text(line),)) for line in part.split("\n")))
        for part in parts if part)
    return marks.to_html(paragraphs, _no_photographs)


@contextlib.contextmanager
def _opened(original: Path, name: str):
    """open_original for web_copy and icon_copy, whose sentences PRESS-0227
    § 4.3 wants alike: BuildStopped where the picture cannot be read, or is
    a JPEG XL one without the extra."""
    try:
        with open_original(original) as picture:
            yield picture
    except jpegxl.NotInstalled:
        raise BuildStopped(_no_jpeg_xl(name)) from None
    except _PICTURE_ERRORS:
        raise BuildStopped(f"the photograph {name} could not be read as a picture") from None


def _encoded(picture: Image.Image, fmt: str, name: str, **options) -> bytes:
    """`picture` written as `fmt`, in memory: so an encoder's failure is told
    apart from a site folder that cannot be written."""
    out = io.BytesIO()
    try:
        picture.save(out, fmt, **options)
    except _PICTURE_ERRORS:
        raise BuildStopped(
            f"the photograph {name} could not be made into a {fmt} picture") from None
    return out.getvalue()


def _write_web_copy(original: Path, name: str, published: str, target: Path) -> None:
    """§ 4.6: the photograph `name`'s web copy, written at `target`. Run on a
    web-copy thread, so it touches nothing a _Build holds."""
    # Decoded and encoded in memory first, so a picture Pillow cannot read
    # is told apart from a site folder that cannot be written.
    with _opened(original, name) as picture:
        # A web copy's suffix must say what it holds (§ 4.5).
        if (picture.format == "JXL") != (published != name):
            raise BuildStopped(
                f"the photograph {name} is a {picture.format} picture, and only "
                "a JPEG XL picture's name ends in .jxl")
        fmt = _REENCODED.get(picture.format, picture.format)
        if fmt == "GIF":
            # Encoded while the original is open: its frames are read as
            # the saver takes them.
            data = _gif_copy(picture, name)
        elif picture.format in _REENCODED:
            copy, options = _reencoded(picture, fmt)
            data = None
        else:
            raise BuildStopped(
                f"the photograph {name} is a {fmt} picture, which Pressless does not publish")
    if data is None:
        data = _encoded(copy, fmt, name, **options)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def _no_jpeg_xl(name: str) -> str:
    return (f"the photograph {name} is a JPEG XL picture, and JPEG XL support is not "
            "added: add it from the list page")


def _reencoded(picture: Image.Image, fmt: str) -> tuple[Image.Image, dict]:
    """§4.6: a still picture upright, shrunk and bare, with the options it is
    saved in `fmt` with; its colour profile kept."""
    options = ({"quality": 82, "progressive": True, "optimize": True}
               if fmt == "JPEG" else {})
    if "icc_profile" in picture.info:
        options["icc_profile"] = picture.info["icc_profile"]
    # A JPEG is decoded at the smallest scale still covering LONGEST_SIDE
    # (½, ¼ or ⅛), never the whole of a camera's picture; a no-op otherwise.
    picture.draft(None, (LONGEST_SIDE, LONGEST_SIDE))
    return _bare(_shrunk(ImageOps.exif_transpose(picture))), options


def _shrunk(picture: Image.Image) -> Image.Image:
    """Fitted inside LONGEST_SIDE on each side, never enlarged."""
    picture.thumbnail((LONGEST_SIDE, LONGEST_SIDE))
    return picture


def _bare(picture: Image.Image) -> Image.Image:
    """Nothing a saver would carry from the original: Pillow's JPEG saver takes
    a comment from `info`, so `info` keeps only what draws the picture."""
    picture.info = {key: value for key, value in picture.info.items()
                    if key == "transparency"}
    return picture


def _gif_copy(picture: Image.Image, name: str) -> bytes:
    """§4.6 step 4: every frame, each shrunk, its timing kept, as a GIF. A
    frame is shrunk as the saver takes it, so one full-colour frame is held at
    a time rather than all of them; the timings are read first, as the saver
    asks for each before taking its frame."""
    loop = picture.info.get("loop")
    durations = [frame.info.get("duration", 0) for frame in ImageSequence.Iterator(picture)]
    frames = (_bare(_shrunk(frame.convert("RGBA"))) for frame in ImageSequence.Iterator(picture))
    options = {"save_all": True, "append_images": frames, "duration": durations}
    if loop is not None:
        options["loop"] = loop
    return _encoded(next(frames), "GIF", name, **options)
