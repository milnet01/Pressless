# Pressless

> Write, preview and publish your own website from your own computer —
> without needing anyone technical, and without a company owning your
> words.

## What it is

Pressless is a program for writers who keep a website on GitHub Pages
(GitHub's free web hosting). It runs on your own computer and opens in
your normal web browser.

You write an entry, see exactly how it will look, and click once to put
it on your site.

Two things it is deliberately **not**:

- **Not a website host.** It never talks to the people reading your site.
  It has no accounts and cannot be reached from the internet.
- **Not the owner of your writing.** Every entry is a plain text file in
  an ordinary folder. You can open it in any text editor, even with
  Pressless closed or uninstalled.

## Where it stands

**An early version you can use day to day, on Linux and Windows.** It
does:

- write an entry on the page as it will look, or in a few simple marks
  with a cheat sheet below the box;
- show the real finished page beside the words as you type;
- save as you go, keeping changes to a live entry apart until you
  publish them;
- publish with one button, and put your files back if that fails;
- undo the last publish in one step;
- edit your other pages, and the header, footer and navigation;
- add photographs to your entries;
- start a new entry from a template;
- let you pick how Pressless itself looks: light, dark, high contrast,
  and more;
- build your whole site: your own homepage, pages added and removed,
  the menu, and the site's colours, fonts and layout;
- put music, video, downloads and documents on it;
- bring an existing site in: a WordPress site, a folder of web pages, or
  a site already on GitHub;
- show how many people read your site, and where they are, when you
  connect Google Analytics;
- keep more than one site, back a site up to one file, and move
  everything to a new computer;
- open a manual from inside Pressless, under Help (from 0.15.0);
- show its screens and manual in Spanish, Afrikaans, French, German
  (from 1.1.0), Portuguese, Italian, Dutch, Russian, Polish, Ukrainian,
  Chinese (Simplified or Traditional), Japanese, Korean, Arabic or
  Hebrew (from 1.3.0), following your computer's language;
- keep an icon by the clock to open, restart or stop it once the
  browser is closed (from 1.1.0);
- update itself when a new version is out.

Still to come:

- **figures for your music** on Spotify, Apple Music and Amazon Music;
- **publishing to a free host other than GitHub**.

[ROADMAP.md](ROADMAP.md) has the detail. [CHANGELOG.md](CHANGELOG.md)
lists what each release added.

## Before you start

You need an email address. Your site lives on GitHub, which hosts it for
free. The first time you start Pressless, it walks you through getting
a GitHub account if you have none, signing in to GitHub, and installing
Pressless's own app there. Pressless then makes a repository for your
site (GitHub's name for a project folder) and switches the site on. You
make no key by hand. It keeps your sign-in where only your computer
account can read it.

## Getting started

Download from the [latest release](https://github.com/milnet01/Pressless/releases/latest).

### Where your writing will live

Pressless keeps everything in a folder called `Pressless-data`, right
beside the program. **So put the program where you want your writing to
live** before you first start it.

### Linux

1. Download `Pressless-<version>-x86_64.AppImage`.
2. Save it in the folder where you want your writing kept.
3. Allow it to run as a program. In most file managers that is
   right-click → **Properties** → **Permissions**.
4. Double-click it. Pressless opens in your web browser.

### Windows

1. Download `Pressless-<version>-windows.zip`.
2. Extract it into the folder where you want your writing kept. You get a
   `Pressless` folder and a file called `Start Pressless.bat`.
3. Double-click `Start Pressless.bat`. Pressless opens in your web
   browser, with a plain text window beside it. Leave that window open
   while you work: closing it stops Pressless.

### The first time

Pressless takes you through setup one screen at a time, with **Back** and
**Next**. Some steps happen on GitHub's own pages, and each screen says
exactly what to click there. If you close Pressless partway, it starts
again where you left off. When it is done, it shows **Your site**, with a
tile for each part of your site: pages, journal, look, files and visitors.

When setup is done, Pressless offers to put itself in the Start Menu (on
Linux, your app menu) and on the desktop, so you need not find the
downloaded file again. Settings can take either away later.

It also offers one optional step: signing in with Google, so it can show
who reads your site once the dashboard arrives. You can skip it and lose
nothing else.

### While it runs

Its icon sits by the clock. Click it to open Pressless again after closing
the browser; right-click it to restart or stop Pressless. Some Linux
desktops show no icons there.

### Upgrading without losing anything

**From 0.5.0 on, Pressless updates itself.** When a new version is out,
**Your site** says so. **Update now** installs it in place and
opens Pressless again; **Later** and **Skip this version** leave it. It
installs only a version signed by its maintainer. A line in **Settings**
turns this checking off.

**Coming from an older version, put the new one in the same place.**

- On Linux, save the new AppImage in the same folder.
- On Windows, extract the new zip over the old copy.

Put it anywhere else and it starts with an empty `Pressless-data`
folder. Your sites stay beside the old copy, and that folder is the
only place it is kept.

**From 0.10.0, `Pressless-data` keeps each site in its own folder**,
under `sites`. Its first start moves the one site an older version kept
into `sites/site-1`. An older version run afterwards finds no site and
offers setup. Moving everything in `sites/site-1` back up into
`Pressless-data` gives that version its site again.

**To keep a copy of a site, or move it to another computer, save it to
one file.** On the Sites screen, **Save this site to a file** saves its
writing, photographs and settings. **Open a site file** in Pressless on
the other computer opens it as a site. The publishing key is never in
the file, so Settings asks for it once. **Move Pressless to a new
computer**, on the same screen, walks through it a step at a time.

**Pressless also makes a backup of every site by itself each day**, and
keeps the last seven. They go to a `Pressless-backups` folder beside
the program. Choose another folder on the Sites screen, on a USB stick
or in a cloud folder, so a lost computer does not take them too.

## Letting an AI app help

**From 0.15.0, an AI app on your computer can write and edit your site
through Pressless.** Claude Desktop and Claude Code are the ones
Pressless gives steps for. You ask the app in your own words,
and it makes the change in Pressless.

**Nothing goes live or is thrown away until you say yes in Pressless.**
When the app asks to publish, undo a publish or put something in the
bin, Pressless shows a box listing what would change, with **Yes, do
it** and **Not yet**. The app cannot reach your keys, your settings, or
any page's code.

It is off until you switch it on:

1. In Pressless, click **AI helper**, on **Your site**.
2. Click **Switch on**.
3. The same screen shows what to give your AI app, with a **Copy**
   button, and the steps for each app.

Pressless must be open while the app works. A chat that runs only in a
web browser cannot connect.

## Moving an existing site in

**When you set up a new, empty site, Pressless offers to bring an old one
in.** It takes:

- **a WordPress site**: its posts, pages, menu, comments, photographs and
  files. Pressless shows how to make WordPress's export file, then
  fetches the pictures and files from the old site while it is still
  online;
- **a folder of web pages**, handed over as a folder or a ZIP, or held in
  a GitHub repository;
- **a site Pressless already published to GitHub**, on another computer
  or after a reinstall.

You are told what will come across before anything is written, and a
report afterwards lists anything that did not.

## Getting help

**Pressless has a manual inside it.** Click **Help** in the bar at the top
of any screen. It shows each task with steps, pictures and short videos,
has a search box, and needs no internet.

If something goes wrong or does not make sense, open an issue on
[GitHub Issues](https://github.com/milnet01/Pressless/issues). Say what
you pressed, what you expected, and what Pressless showed you. A security
problem is different: report it privately, as [SECURITY.md](SECURITY.md)
explains.

Pressless also asks once whether it may send anonymous usage reports:
which screens are used, where setup stops, and what goes wrong. Nothing is
sent unless you say yes, never your writing, names, addresses or files,
and the Usage reports screen shows every report sent and turns them off.

## For the curious

| Document | What it tells you |
|---|---|
| [ROADMAP.md](ROADMAP.md) | What is planned, being built, and done |
| [CHANGELOG.md](CHANGELOG.md) | What each release added |
| [docs/discovery.md](docs/discovery.md) | What Pressless is for, and how we would know it works |
| [docs/design.md](docs/design.md) | How it is put together |
| [docs/decisions/](docs/decisions/) | Why the close calls went the way they did |
| [docs/specs/](docs/specs/) | The detailed plan for one feature, where one was needed |
| [SECURITY.md](SECURITY.md) | How to report a security problem, and what is protected |

## Changing Pressless itself

Run `./scripts/setup-hooks.sh` once in your copy of the code. It turns on
the checks that run before every push. Without it nothing is checked, and
nothing says so.

## Licence

Free to use, change and share, under the [MIT licence](LICENSE).

## Who is behind it

Pressless is an independent project. It is not made by, affiliated with or
endorsed by GitHub, Google or WordPress. You are responsible for what you
publish, and for following the terms of use of GitHub Pages, which hosts your
site.

Pressless shows its version on its About page, linked from the top of every
screen.
