# Changelog

All notable changes to Pressless are documented in this file.

The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this
project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). The format
contract is `~/.claude/standards/changelog-format.md` § 4.

The `[Unreleased]` block stays at the top, always, even when empty.

## [Unreleased]

## [1.3.0] - 2026-12-14

**Theme:** A home other than GitHub

### Added

- **Publish your site to Netlify** (PRESS-0354)
  Netlify is a second free host, beside GitHub. Setup asks where your
  site lives, and a site already on GitHub can move to Netlify from
  Settings; its GitHub copy stays online until you remove it. Undo
  and your own domain name work on Netlify too. Netlify's free plan
  allows about 20 publishes a month, so before each publish Pressless
  says how many you have made in the last 30 days. A site Pressless
  makes on Netlify is open to everyone, and the preview tells you if
  Netlify is keeping one private.

- **Entries link the files Pressless keeps** (PRESS-0483)
  A new mark, `{file: song.mp3}listen here{/}`, links an entry to a
  file in your Files. Publishing sends the file with the entry, and
  the Files screen will not remove a file an entry links to. Bringing
  in a WordPress blog now points each post's links to its PDFs, songs
  and other files at the copies Pressless kept, not the old site.
  Text in an existing entry that already reads `{file: …}…{/}` now
  shows as a link.

- **The editor warns about a linked file it does not have** (PRESS-0502)
  While you write, the line that names a missing photograph also names
  any file an entry links to that is not in your Files, so you can
  upload it or fix its name before you publish.

- **Pressless in Arabic and Hebrew, laid out right to left** (PRESS-0500)
  The screens, the manual and its video captions, in Arabic and Hebrew.
  Every screen mirrors, reading from the right, and a site written in
  either language is published right to left too. Pressless uses them
  on a computer set to one of these languages, and each can be chosen
  under More.

- **Web addresses in your own alphabet** (PRESS-0175)
  A new entry titled "Привет мир" gets the address `привет-мир`, where
  it used to get "untitled". Bringing in a blog written in Cyrillic,
  Greek, Chinese, Arabic or Hebrew keeps each post's address, so links
  to it keep working. Addresses in the Latin alphabet are unchanged.

- **Pressless in Chinese, Japanese and Korean** (PRESS-0499)
  The screens, the manual and its video captions, in Simplified
  Chinese, Traditional Chinese, Japanese and Korean, with dates as each
  writes them ("2026年3月5日"). Pressless uses them on a computer set to
  one of these languages, telling Traditional Chinese (Taiwan, Hong
  Kong, Macau) from Simplified, and each can be chosen under More.

- **Pressless in Russian, Polish and Ukrainian** (PRESS-0498)
  The screens, the manual and its video captions, in Russian, Polish
  and Ukrainian, counting things as each language does ("1 файл,
  2 файла, 5 файлов") and writing dates as it does ("5 марта 2026 г.").
  Pressless uses them on a computer set to one of these languages, and
  each can be chosen under More.

- **Pressless in Portuguese, Italian and Dutch** (PRESS-0497)
  The screens, the manual and its video captions, in Brazilian
  Portuguese, Italian and Dutch. Pressless uses them on a computer set
  to one of these languages, and each can be chosen under More.

### Changed

- **Every release is checked on the exact versions its build installs, before it is tagged** (PRESS-0495)
  `./scripts/local-ci.sh --release` runs the whole gate from a fresh
  environment built from `packaging/release-requirements.txt` alone. The
  release recipe runs it before each tag, so a test that passes on the
  newest versions but fails on the locked ones stops the release here,
  as v1.2.1's did not.
- **Send my log sends the logs compressed** (PRESS-0494)
  Each log is gzipped before it leaves the app, so a big log uploads a
  fraction of the bytes, and the log relay files it as sent, as
  `pressless.log.gz` and `pressless.log.1.gz`. The relay still takes a
  send from Pressless 1.2.

### Fixed

- **Stop works however Pressless was started** (PRESS-0501)
  Started in the background by a script, Pressless ignored the tray
  icon's Stop and, on Windows, its console window being closed. Both
  now stop it, with its tidy-up steps as usual.

- **The local web-server manager's Open button opens Pressless** (PRESS-0496)
  When the manager starts Pressless, no page pops up; its Open button
  gets in instead. Pressless leaves the manager a one-use link in a
  file only this user can read, and a new one each time it is used.

## [1.2.2] - 2026-11-24

**Theme:** the 2026-11-23 review's fixes

### Added

- **A saved look waits until you publish it** (PRESS-0482)
  Saving a new look no longer goes out with the next entry you publish.
  It waits until you press Press to site on the Look screen, which shows
  what will change first. Bin this look throws a saved look away, and a
  line says whether the look you see is waiting or live.

- **An AI app is told when a publish left a copy behind** (PRESS-0488)
  After an AI app publishes a site, an entry or a page, its answer says
  when a working copy was kept, in the words the Publish button uses.

- **An embedded video has a title in your site's language** (PRESS-0481)
  A screen reader announces a YouTube video on your site in the site's
  language. The page editor has a title field for new videos.

### Changed

- **Send my log's relay does less than half the work on a very large log** (PRESS-0493)
  The service that files your log now builds each upload in one pass,
  so a very large log is filed with less risk of being refused.

- **Taking in your site downloads it once, not twice** (PRESS-0489)
  Setup keeps the copy it read to show you your site, and Finish
  writes from it instead of downloading the site again.

- **Publishing many photographs is about four times faster** (PRESS-0460, PRESS-0485)
  A press of 24 camera photographs and 4 large PNGs went from 16.3 s to
  about 4.1 s; five JPEG XL photographs went from 20 s to about 4.4 s.
  The first publish after this sends large JPEGs again, because their
  bytes change.

- **Photographs fit the memory your computer has free** (PRESS-0491)
  Pressless uses up to four photograph helpers, and fewer when little
  memory is free, so a small laptop no longer risks running out.

- **GitHub's hourly allowance is waited out, not a failure** (PRESS-0471, PRESS-0490)
  A publish too big for the allowance pauses, counts down in the working
  note, and finishes as one commit. Taking a site in, Undo and the
  takeover page wait the same way.

- **Talking to GitHub is several times faster** (PRESS-0461, PRESS-0472)
  Pressless reuses its connections and fetches several things at once.
  Against a stand-in, setup's reads went from 26.9 s to 4.2 s and a take-in
  from 80.5 s to 12.7 s.

- **Every long job shows how far it has got** (PRESS-0464)
  Publishing counts files checked, pages built and photographs readied;
  bringing a site in counts files written; an update counts what it has
  downloaded. Save site shows its working note at once.

- **Screens, saves and builds answer faster** (PRESS-0462, PRESS-0463)
  A build of 300 entries went from 12.5 s to 3.3 s. One slow job, such as
  a publish, no longer holds up the other screens.

- **A large page opens in the editor twice as fast or more** (PRESS-0492, PRESS-0478, PRESS-0479)
  The code view stays smooth in a very big page, and saving in the visual
  view no longer downloads every full-size photograph again.

- **Saving a site file or a backup no longer makes other work wait** (PRESS-0452)
  A save that would leave under 1 GiB free stops and writes nothing. A
  damaged settings file is left out of a saved site, and a removed site's
  number is never reused.

- **The screens and manuals are up to date in every language** (PRESS-0456)
  Afrikaans, German, Spanish and French have every new message, and their
  manuals describe the new way a look is published.

### Fixed

- **A page never mixes two languages** (PRESS-0469)
  Changing the language while a page is being drawn no longer swaps some
  of its words; the new language shows from the next page on.

- **A page written over a Pressless screen keeps its buttons** (PRESS-0440)
  A choice saved over an unreadable file keeps your other choices.

- **A site started blank can publish its first page** (PRESS-0446)
  A lost takeover build is asked for again, and a stuck marker shows as a
  notice.

- **The editors keep saving, and say when they cannot** (PRESS-0441, PRESS-0442, PRESS-0480)
  The visual view keeps saving after a removal or a failed preview. A
  refused Remove or Rename keeps its message on screen, and a removed or
  renamed page that is gone says so.

- **Layouts, countdowns and decimal marks** (PRESS-0443)
  Columns sit side by side on a wide screen and a button looks like one.
  A countdown set in a far or mistyped year saves as typed. Sizes and
  ratios use your language's decimal mark.

- **Archived captions and links, and long animated GIFs, work** (PRESS-0444)
  Captions and links containing & come through, and long GIFs are made
  smaller frame by frame.

- **Undo and the bin are more reliable** (PRESS-0445)
  A move cut short is finished or settled by the next write or Undo.

- **Settings keep what other screens saved meanwhile** (PRESS-0447)
  A settings file from somewhere else opens setup from any section. On
  Windows, a folder where the settings file belongs is now called "not an
  ordinary file", not "Permission denied".

- **Signing in to GitHub and Google, and the domain wizard** (PRESS-0448)
  A Google return address with non-English letters works, and a failed
  Settings save puts the old sign-in back. GitHub accounts with over 100
  installations work. The domain wizard accepts other alphabets' full
  stops.

- **Visitor figures are fetched less often and say how old they are** (PRESS-0449)
  Pressless does not ask Google again while its numbers are under an hour
  old, and the Your site tile says when its figure was fetched.

- **Restart and Update now are safer** (PRESS-0450)
  A restart or a site switch waits for an update under way. A folder
  Pressless may not change gets its own message. On Windows, updates
  unpack through long paths.

- **The AI helper is steadier and safer** (PRESS-0451)
  Long plans no longer drop the connection, a malformed call is refused
  in your language, and the helper sends nothing until the program on the
  other end proves it is the right one.

- **Importing is more robust** (PRESS-0453, PRESS-0454, PRESS-0484; part of PRESS-0483)
  A hostile or huge WordPress export can no longer use too much memory. A
  media ZIP damaged partway says so and keeps what was taken. A slow
  download is cut at 30 minutes, and why a file was not fetched is said in
  your language. The list of what was lost no longer calls a kept picture
  "a file that is not a picture".

- **Like buttons and JPEG XL photographs** (PRESS-0455)
  The votes check tells Google's limit apart. 16-bit grey JPEG XL
  photographs keep their real tones instead of coming out almost white, and
  an animation with very many frames is refused instead of using all your
  memory.

- **Counting words in French and other languages** (PRESS-0456)
  French no longer says "1 brouillon" for no drafts, and every language's
  cheat sheet is checked.

- **Send my log removes key and token shapes first** (PRESS-0459)
  The tray icon also survives odd messages and outside close requests.

- **Opening the takeover page during an Undo or take-in keeps their files** (PRESS-0474)

## [1.2.1] - 2026-11-24

Tagged but never released: its release build failed on Linux and
Windows. Everything meant for it is in 1.2.2.

## [1.2.0] - 2026-11-23

**Theme:** It carries on where you were

### Added

- **Pressless can start on a port you choose** (PRESS-0431)
  Set `PRESSLESS_PORT` and Pressless serves on that port, restarts
  included. Where another program already holds it, Pressless says so
  plainly.

### Changed

- **A restart or an update carries on in the same tab** (PRESS-0428)
  After Restart, or after Update now, the Pressless tabs you have open keep
  working, and the tab you pressed it in goes to the Your site screen by
  itself. A new tab opens only where none of them comes back. Opening
  another site still opens a new tab.

- **Send my log says a log can hold Google's error message** (PRESS-0438)
  If Google refused a request, the log keeps Google's own short error
  message, which can name your Analytics property or YouTube channel. The
  box that asks before sending now says so, in every language.

## [1.1.1] - 2026-11-21

**Theme:** Pressless shows it is working, and can send its log

### Added

- **Send my log** (PRESS-0436)
  When something goes wrong, a failure page and Report a problem carry a
  Send my log button. It says what goes and where, and sends nothing until
  you press Send. Pressless's two log files then go privately to the
  developer, and you get a short reference to quote.

### Changed

- **Long jobs show how far they have got** (PRESS-0435, PRESS-0433)
  While Pressless downloads your site, sends it to GitHub, builds your pages
  or packs and unpacks a site file, its note shows a bar and a running count,
  such as "120 of 480 files, 3.2 MB of 14.0 MB". Setup's step 5 shows it
  while it reads a site you already have, instead of looking frozen.

- **Every button that does something says so at once** (PRESS-0434)
  Press a button that sends something and a note says straight away that
  Pressless is working, and the button turns off until it is done.

- **Setup cannot be left half-done from the top bar** (PRESS-0429)
  While a site is being set up, the top bar's buttons are greyed out, and
  Help opens in a new tab. Step 5 says that a site already on the web stays
  as it is.

## [1.1.0] - 2026-11-21

**Theme:** A tray icon, and Pressless in your language

### Added

- **Pressless in Spanish, Afrikaans, French and German** (PRESS-0241)
  Pressless shows its screens, its manual and its video captions in your
  computer's language when it has that language, and in English otherwise.
  Choose another under More, Language. Each site has a Site language in
  Settings, which its dates and words such as "Older →" follow. A site
  made before this keeps building in English.

- **A Pressless icon by the clock** (PRESS-0204)
  While Pressless runs, its icon sits in the notification area on Windows
  and the system tray on Linux. Click it to open Pressless again, even after
  closing the browser; right-click it to restart or stop Pressless.

- **No second icon when your web-server manager runs Pressless** (PRESS-0205)
  On Linux, where the local web-server manager starts Pressless, the manager
  already opens, restarts and stops it, so Pressless leaves its own icon out.

- **A site started blank can add a Home page and a menu** (PRESS-0423)
  The Pages screen now has an Add a Home page button while your site has no Home
  page, and an Add a menu button while it has no menu. The menu links the pages
  already on your site.

### Fixed

- **A section with a coded character opens as itself, not as code** (PRESS-0426)
  A picture, text, heading or button whose words held a character typed
  as a code, such as `&#8217;` for a curly apostrophe, opened in the page
  editor as a code section. It now opens as what it is, and the code is
  kept as typed.

- **Stopping Pressless as it restarts still tidies up** (PRESS-0427)
  A stop that arrived while a restart waited for a save left files
  behind, such as the one an AI app uses to find Pressless. Pressless
  now stops at once and tidies up.

- **A site started blank can publish its pages** (PRESS-0423)
  A site set up without the starter had no header, menu or footer, and every
  preview and publish stopped with "Pressless could not use one of your files".
  Pages now build without them.

## [1.0.2] - 2026-11-17

**Theme:** Every sign holds, and the format is frozen

### Changed

- **After updating on Linux, Pressless comes back in the same window** (PRESS-0408)
  Pressless now restarts itself in the terminal window you started it from, so
  Ctrl+C, closing the window and starting it again keep working after an update.

- **Undo takes a newly added page off your site again** (PRESS-0399)
  If the press you undo put a new page on your site, Undo now takes it off and keeps
  it waiting in Pressless, as it already did for journal entries. Nothing is deleted.

- **The privacy policy describes the opt-in usage reports** (PRESS-0380)
  PRIVACY.md now says what a usage report holds, where it goes, how to see the ones
  sent, and how to turn them off. It used to say the makers receive nothing.

- **Your site says where waiting changes go out** (PRESS-0366)
  The line counting changes not on your site yet now says each goes out from its
  own Press to site. Where Publish has nothing of its own to send, it names the
  waiting changes as links.

### Fixed

- **On Windows, one file with an impossibly long path no longer stops a bring-in** (PRESS-0385)
  Bringing in a ZIP, a live site or a WordPress export's media sets that file
  aside with the reason, and brings in the rest.

- **After Undo, Pressless tells you if a page went back to waiting** (PRESS-0416)

- **A page you named "footer" is no longer mistaken for the site's footer on the Files screen** (PRESS-0415)

- **Changing your computer's clock can't leave Pressless using an expired Google sign-in** (PRESS-0411)

- **When something goes wrong while an AI app works on your site, the message makes sense in a chat** (PRESS-0402)

- **An AI app knows a page called "footer" from the site's footer** (PRESS-0420)

- **Connecting an AI app works however Pressless was started on Linux** (PRESS-0418)

- **A site you bring in waits for your first publish before it counts as on the web** (PRESS-0422)
  After bringing in a site from WordPress or a folder, Finish setting up waits for
  your first publish from Pressless before ticking Put your site on the web, also
  when you save the site to a file and open it on another computer (PRESS-0425). When a
  publish an AI app asked for fails unexpectedly, Pressless says your site has not
  changed, as its own Publish screen does.

- **A new blank site's getting-started list claims nothing it hasn't done** (PRESS-0419)
  On a site started without the ready-made pages, the Finish setting up list no
  longer ticks Home, the menu or putting your site on the web before they happen.
  After Undo, the message says when a page was taken off your site and kept
  waiting.

- **An AI app's refused publish offers the same way forward as yours** (PRESS-0417)
  A publish an AI app asked for, if refused, offers the same "Replace the site" or
  "Switch your site" link as your own. An AI app can tell a page named "footer" from
  the site's footer, and the AI helper screen says so plainly when Pressless cannot
  tell where its own program file is.

- **YouTube and Google sign-ins are kept and removed correctly** (PRESS-0405)
  Turning YouTube off now removes its saved key wherever it was filed, and saving
  YouTube settings without retyping the key no longer loses it. Setting your
  computer's clock back no longer leaves Pressless using an expired Google sign-in.

- **"Put your site on the web" is ticked only once Pressless has published** (PRESS-0393)
  On a site taken over from GitHub, or after you agree to replace a site, the
  getting-started step now stays to do until your first publish from Pressless
  has landed.

- **Page and template failures show a proper page** (PRESS-0414)
  When adding a page, throwing away its changes, or opening, saving, adding or
  binning a template fails, Pressless shows the reason and any notices. A page you
  named "footer", "header", "navigation" or "look" is shown by its own name on the
  Files screen. A folder import now names a link to a file that came across only
  inside other pages.

- **Closing Pressless's window on Windows shuts it down properly** (PRESS-0407)
  Pressless now runs its stop steps when you close its window on Windows, so the AI
  helper's connection file is removed instead of left behind.

- **An AI app's request that fails after you say Yes tells you why** (PRESS-0403)
  If you agree to an AI app removing an entry or file, or throwing away changes, and
  it fails, Pressless now shows the reason on whatever page you have open. When
  something goes wrong, the message the AI app passes on says where in Pressless to
  look, instead of pointing at details "below" that a chat does not have.

- **The entry editor saves cleanly and explains failures** (PRESS-0372)
  Saving an entry with an empty body no longer adds a blank line each time. When a
  save, upload or throw-away fails, Pressless now shows what went wrong and lets you
  see the details. An upload that is refused says so. Editor screens are now barred
  from loading styles, fonts or pictures from the internet.

- **"1 file", not "1 files"** (PRESS-0387)
  Bringing in a site and taking over an existing one now say "1 gap" and "1 file"
  where they used to use the plural for one.

- **Countdowns, the look and keyboard users** (PRESS-0374)
  A countdown now ends at the time you set, wherever in the world a visitor watches
  it. Footer links show where the keyboard is on every layout. Picking a layout to
  start from keeps CSS you have already typed. A contrast warning no longer shows a
  rounded-up ratio that looks like it passes.

- **Building your site copes with more odd cases** (PRESS-0375)
  A photograph that cannot be converted now stops the build with its name, instead
  of a vague message about the site folder. A site with one entry says "All 1
  entry". Your site's icon no longer carries the original photo's colour data. An
  old address pointing into Pressless's own folders no longer gets a forward.

- **Menus and the page editor behave as you'd expect** (PRESS-0373)
  Saving a menu with no links is refused instead of emptying it, and a logo or phone
  link already in a menu no longer blocks saving it. After you remove a page you land
  on the Pages list. A picture caption that holds a link is shown read-only, with a
  pointer to the code view. Typing in pages and in
  entries now behaves the same way.

- **JPEG XL pictures and Like buttons are more dependable** (PRESS-0386)
  On Windows, a JPEG XL picture in a folder with an accented name now opens. A
  double click on Add downloads the decoder once, and a computer the decoder cannot
  run on says so instead of downloading it. When you set up Like buttons, Check tells
  you if the key is wrong, and each of your sites keeps its own note in a visitor's browser.

- **Sign-in and your own web address are more dependable** (PRESS-0379)
  Signing in to GitHub again keeps a sign-in your other sites share. The web address
  wizard refuses a name like faß.de that older rules would turn into a different
  address. Turning Google off removes every key it stored, and choosing a property
  long after signing in still works. On Windows, a file another program holds open
  no longer spoils bringing in a site.

- **Updating is safer and tidier** (PRESS-0381)
  Pressing Update now twice no longer starts two updates. Files a stopped update
  left behind are cleared at the next start. An update file is checked more strictly
  before anything in it is unpacked.

- **Publishing reports what really went wrong** (PRESS-0377)
  When GitHub refuses a Pages change or the repository is empty, Pressless no longer
  says someone else changed the site. A short GitHub rate limit is waited out rather
  than reported as a refused key. On Windows, a file held briefly by a virus scanner
  no longer stops a publish. A page that loses touch with Pressless stops waiting,
  says so, and gives its buttons back.

- **Setup and Settings keep shared sign-ins and report a failed save** (PRESS-0378)
  A key typed in Settings no longer replaces the GitHub sign-in another of your sites
  shares. If setup cannot save over a settings file brought from another computer, it
  stays on that step and says so instead of finishing.

- **An AI app's requests are answered once, and a slow one says it is still working** (PRESS-0382)
  A request you answer is not asked again, the answer says what actually ran, and a
  request that takes too long now says so instead of failing. Pressless keeps Claude
  Desktop's own settings file exactly as it was before adding its entry.

- **Saved work survives a power cut, and a half-finished change finishes** (PRESS-0376)
  On Linux, a save now also records the file's place in its folder, so a
  power cut cannot bring back the old version. A page move interrupted part way is
  completed the next time instead of being refused. Undo says plainly when it cannot
  clear its working folder, and that your site is unchanged.

- **Pressless's screens are sturdier and more private** (PRESS-0371)
  A file too big to bring in is refused before it is written to the drive, and a
  full drive now says so. The log and uploaded files can be read only by you on
  Linux. A browser that stalls mid-request no longer ties Pressless up, and a stray
  cookie from another program no longer locks you out.

- **A WordPress post with an unreadable date no longer stops the import** (PRESS-0392)
  It takes the next date the export holds for it, and the Report lists the post with
  the date it took.

- **Bringing in a folder of web pages copes with more real sites** (PRESS-0385)
  Pages and addresses are read as a browser reads them. A file whose name a system
  cannot hold is left out rather than stopping the whole folder, and a download that
  fails says why. A bring-in stopped part way recovers at the next start.

- **Saying No to usage reports stops one already being sent** (PRESS-0380)
  A No given while a report was on its way could arrive too late to stop it. The
  answer is now read at the moment of sending.

- **YouTube figures show each video's date as your local day** (PRESS-0380)
  The published date was the day in UTC. Setup also refuses a key that cannot be
  one, and shows the paste-your-key hint without asking the key store.

- **Navigation, Header and Footer no longer open an error before setup** (PRESS-0367)
  Before setup writes them, Your site and Pages no longer link the parts of every
  page, which said Pressless could not find that entry. The tile says they are not
  set up yet.

- **A new site's Look screen no longer offers to keep stylesheets it lacks** (PRESS-0368)
  Before setup, the Look screen offered "Keep its own stylesheets" and opened on
  it. A site with nothing of its own to keep now gets the Pressless designs alone.

- **Saving, opening and backing up sites is more robust** (PRESS-0383)
  A removed site's number is never given to a new one. Daily backups carry on after
  a failed one, and leftover files from a stopped save or open are cleared at start.

- **A stopped WordPress import loses nothing** (PRESS-0384)
  A bring-in stopped part way keeps the files it held and its Report, and finishes
  its moves at the next start. Classic posts keep every line they show.

### Security

- **On Windows, the AI helper's key file is readable only by you** (PRESS-0382)
  The file an AI app uses to reach Pressless is now locked to your own Windows
  account before the key is written into it.

- **A site file can no longer write outside its folder on Windows** (PRESS-0383)
  Opening a site file now checks every part of every name inside it. Before, a
  crafted file could name another drive part way through a name and write there.
  Very large or oddly packed site files are refused before they are read.

- **A WordPress media download writes only into its own folder** (PRESS-0384)
  A crafted export and media ZIP could name a place outside the import folder and
  write a file there. Every file is now checked to land inside it first.

## [1.0.1] - 2026-11-17

Tagged but never released: its release build failed on Windows. Everything
meant for it is in 1.0.2.

## [1.0.0] - 2026-11-16

**Theme:** Every sign holds, and the format is frozen

### Added

- **Your site says how many changes are not on the site yet** (PRESS-0364)
  A line on Your site counts the pages, parts of every page and journal entries you
  have changed and not published. It counts on this computer, without going online.

- **Eight layouts and eleven colour styles** (PRESS-0359)
  Five new layouts join Sunrise, Meadow and Harbour: Studio for a portfolio, Market for
  a small business, Stage for a musician or band, Commons for a club or community, and
  Letter for a plain document. Any layout can wear any of eleven colour styles. The
  Look screen shows both as small drawings, each with the kind of site it suits.
  Choosing a colour style fills the colour boxes. Setup and WordPress import offer the
  eight layouts.

- **The update offer shows what changed** (PRESS-0363)
  When a new version is ready, a line under the buttons opens a list of what is new in
  every version since yours, not only the latest. It shows from the first release
  after this one.

### Changed

- **Pressless opens on Your site, and each part of a site has its own screen** (PRESS-0353)
  Your site shows a tile for your pages, journal, look, menu, files and visitors, with
  Publish and Undo at the top. The bar names the same parts. Pages and Journal are
  screens of their own.

- **Settings opens on a short list of sections** (PRESS-0353)
  Each section is a short screen of its own: your site's name and pictures, its address,
  GitHub, visitors, the journal, the AI helper, and this computer. Saving a section
  changes only what that section holds.

- **The Look screen can switch to a layout's own colours** (PRESS-0352)
  Choosing another layout keeps your colours, and the screen now says so. A button beside
  the layouts puts the chosen layout's own colours in place; Save keeps them.

### Fixed

- **On Windows, the page beside the editor no longer goes blank by chance** (PRESS-0365)
  Now and then, after a change, Pressless said it "could not write the folder your
  site is built into", and the page view stayed empty. Your change was saved. Windows
  was holding the folder for a moment, and Pressless now waits for it. Publishing
  could fail the same way, and is fixed too.

- **A new site with the journal on can publish its pages** (PRESS-0358)
  Pressless refused until an entry was published, though the site had no
  entries to lose. It still stops a publish that would wipe entries the site had.
  The list of what will change now says so up front, and a failure box closed
  with Escape no longer comes back on the next screen.

- **The manual's AI helper steps name the Connect Claude Desktop button** (PRESS-0357)
  The steps still said to click Copy, which is no longer the way for Claude Desktop.

## [0.15.0] - 2026-11-13

**Theme:** An AI helper can drive Pressless

### Added

- **An AI app on your computer can write and edit your site** (PRESS-0337)
  Click AI helper under the list of your writing, then Switch on. One button connects Claude Desktop, and the screen gives the steps for Claude Code. Nothing is published, undone or put in the bin
  until you click Yes, do it in Pressless, and the app cannot reach your keys, your
  settings or any page's code.
- **A manual opens from inside Pressless** (PRESS-0219)
  Help, in the bar at the top of every screen, shows how to do each task, with pictures
  and short captioned videos. A search box narrows the tasks as you type. It needs no
  internet.

### Fixed

- **Setup on Windows no longer starts over after a step** (PRESS-0351)
  When a virus scanner held setup's progress file for a moment, setup went back to its
  first step and asked GitHub to make the site a second time. It now reads the file again.
- **A new site refused a publish now says what to do** (PRESS-0355)
  With the journal on and no entry published, publishing a page stops with "would leave
  your site with no entries". It now says to publish an entry first or turn the journal
  off, where it used to say only to send the details to someone.

## [0.14.0] - 2026-11-10

**Theme:** more ways to bring a site in

### Added

- **Setup lists the sites already in your GitHub account** (PRESS-0290)
  On setup's A home for your site step, tick one of your account's sites to bring it
  into Pressless instead of typing its name. Make a new one is still there.
- **Bringing in a folder of web pages takes the folder itself** (PRESS-0335)
  On Import's folder step, Choose the folder picks your site's folder, with no ZIP file to
  make first. A ZIP file still works, and the steps for making one are folded below.
- **Setup takes over a site a workflow pushes to a branch** (PRESS-0336)
  A site whose build script publishes it to a branch such as `gh-pages` can switch to
  Pressless too, as one GitHub Actions builds already could. Its address stays, and the
  branch stays in the repository, no longer served.
- **A site with its own stylesheets can use the Look screen** (PRESS-0276)
  Keep those stylesheets and add your own CSS on top, or switch to a Pressless design. The
  preview shows either before you save, and the same choice switches back.
- **Photographs in JPEG XL can be added** (PRESS-0275)
  Click Add JPEG XL support below the list once. It downloads the JPEG XL project's own
  decoder, about 5 MB, which Pressless checks is the exact file it expects every time it
  uses it. The site gets a WebP copy that every browser shows.

### Fixed

- **The box before a press lists each page once** (PRESS-0345)
  The list of pages that will change no longer names About or the home page twice, or
  shows the header, menu and footer as file names. They count among the other files.

## [0.13.0] - 2026-11-06

**Theme:** anyone finds their way around

### Added

- **A text size for Pressless's own screens** (PRESS-0338)
  Under More in the top bar, Text size makes every Pressless screen Large, Larger or Largest,
  up to twice the normal size. Pressless remembers it for next time. Your published site is
  unchanged.

- **Your writing opens with a finish-setting-up list** (PRESS-0344)
  A new site shows five things to do, such as making the Home page your own and setting up the
  menu. Each ticks itself once done, and the list goes when all five are. The lists below it,
  Drafts, On your site, Your pages and Parts of every page, now fold shut under their counts,
  so the screen opens short. Click one to open it.

- **Journal entries are edited as they look** (PRESS-0346)
  An entry opens as it will appear on your site. Click a paragraph and type there; Bold,
  Italic, Link and Colour sit in a panel beside it, which also adds, moves and removes
  paragraphs, photographs and quotations. Entries keep their marks, and Show me the marks
  still opens them for anyone who prefers typing those.

- **Press to site shows what will change before it goes live** (PRESS-0345)
  Pressing an entry or page first opens a box listing the pages that will change and how many
  other files will be added or removed. Publish now goes ahead; Not yet leaves your site as it
  is. Pictures are counted by name, so a picture replaced under the same name is not listed,
  though publishing still sends it.

### Changed

- **Publishing a large site uses far less memory** (PRESS-0088)
  Pressless used to hold the whole site in memory while publishing. Now it holds about one
  file at a time. If a file changes while it is being published, the publish stops and the
  site is left as it was, so you can simply publish again.

- **Press to site says Publishing the moment you click it** (PRESS-0339)
  It used to stay silent for a few seconds while a save finished. The same goes for Rename and
  Remove on a page, and for Publish and switch to Pressless when taking over a site.

- **Setup speaks plainly about your site's home** (PRESS-0340)
  The steps that give Pressless permission, make your site's home and switch it on now say what
  happens in everyday words. GitHub's own terms, such as repository and GitHub Pages, are under
  a What's happening button on each step.

- **Header, Footer and Navigation have a card of their own** (PRESS-0341)
  They used to sit among your pages. Now Your writing lists them under Parts of every page, and
  their editor says that a change there shows on every page of your site.

- **The domain wizard shows only the records your name needs** (PRESS-0342)
  It used to show two sets for a name like example.co.za and leave you to choose. Pressless now
  knows which part of a name was bought, using the public suffix list that browsers use, so it
  shows just the records that fit.

- **The top bar fits on one line** (PRESS-0343)
  It keeps Your writing, Sites, View your site, Settings, Look and Files. Suggest or report a
  problem, Usage reports, About, Theme and Text size are now under More, which opens over the
  page.

- **A second site keeps your GitHub sign-in** (PRESS-0347)
  Setting up another site offers Continue as your GitHub name, so Next is all it takes. Sign in
  as someone else is still there for a different account.

## [0.12.0] - 2026-11-04

**Theme:** more figures, and likes

### Added

- **See your YouTube channel's public figures** (PRESS-0081)
  Settings has a new page that takes you through making your own free YouTube key. Once it is
  set up, a YouTube screen shows your channel's subscribers, views and videos, and each video's
  views, likes and comments. The key and the figures stay on your computer, and figures older
  than 30 days are deleted. A site that does not set this up is unchanged.

- **Visitors can like or dislike an entry** (PRESS-0211)
  Settings has a new page that takes you through making your own free Firebase database, with no
  billing account. Once it is set up, each entry publishes with Like and Dislike buttons and their
  counts. A visitor can vote, change the vote and take it back, and one browser gets one vote per
  entry. Your Privacy page gains the words it needs. A site that does not set this up publishes
  what it published before.

- **A site can be removed from the Sites screen** (PRESS-0291)
  It asks first, saves the site as one file in the backups folder, and never removes the site that is open. Opening that file brings it back. Its site on GitHub is not touched.

- **Insights shows which province or state readers come from** (PRESS-0209)
  A new table beside the countries, as Google names them. Cities are never asked for.

- **A wizard puts your site on your own domain name** (PRESS-0222)
  Settings, then Use your own domain name. It says what will change first, shows the exact records to enter at your domain seller, checks where the name leads, and turns the secure address on when GitHub's certificate is ready.

- **Setup can take over a site GitHub Actions builds, in the same repository** (PRESS-0333)
  Pressless downloads the live site and brings it in, changing nothing on GitHub. It says what will change first. The first publish has you remove the build file on GitHub's own page, publishes, and switches GitHub Pages. The address and any custom domain stay, and you are told afterwards what changed.

- **A site that is a folder of web pages comes into Pressless** (PRESS-0210)
  Hand over a ZIP, or choose a GitHub repository holding plain pages. Each page becomes a page you can edit, the header, footer and menu they share become single copies, and the stylesheets become the style code. Old addresses forward to their new pages. You are told what will come across before anything is written, and item by item afterwards.

- **Setup takes in a site Pressless already published to GitHub**
  (PRESS-0218) On another computer, or after a reinstall, point setup at
  your site's repository. Before anything is saved, it shows what it
  found and what will not come across, such as drafts and full-size
  photographs. Finish copies the site into Pressless. Nothing on GitHub
  changes, except that GitHub Pages is switched on where it was off. A
  repository holding a site Pressless did not make is refused for now,
  with a sentence saying so.

### Changed

- **The list Import shows at the end is in plain words** (PRESS-0294)
  After a WordPress site comes in, each thing that did not come across
  exactly is said so anyone can follow it: "a list, kept as plain lines"
  or "a heading, kept as an ordinary paragraph", rather than web code.
  Settings from the old look take one line per post or page, not one per
  piece of web code. Counts read "1 post" and "1 page", never "1 pages".

### Fixed

- **Signing in again from Settings to an account that cannot change the site no longer replaces a working sign-in** (PRESS-0334)
  Pressless now names the account, stores nothing, and the earlier sign-in keeps working.

- **The menu now highlights Journal on the journal's pages** (PRESS-0298)
  A Journal link you add to the menu, or point at the journal, is now
  marked so the journal's pages highlight it, as other pages highlight
  their own link. A menu saved by an earlier version is not changed:
  its Journal link is highlighted at the next publish anyway.

- **Renaming a page renames its menu link even when its words are styled** (PRESS-0328)
  If a menu link's words were wrapped in extra web code, for example to
  style them, renaming the page kept the old words on the link. Now the
  link gets the new words, as editing it in the menu view does. The
  styling around the old words goes with them.

- **Two messages now follow the rest of the app's wording** (PRESS-0320)
  The message when a backup fails, on the Sites screen, and the message
  when Pressless cannot move your site into its sites folder at start
  were written straight into the program. They now come from the same
  list as every other message, so they change with the rest of the
  app's wording.

- **Typing while a page is renamed or removed no longer brings it back** (PRESS-0329)
  If you kept typing while Pressless renamed or removed a page, the save
  of that typing could go to the page being moved, and write it back.
  Now saving waits until the move is done. After a rename, what you
  typed is saved under the new name. If the page did not move, it is
  saved where it is. A removed page takes it along, as Remove warns.

- **Saving a key never overwrites a damaged key file** (PRESS-0317)
  Where your keys are kept in a file rather than the system keyring, and
  the part of that file listing them is damaged, saving a key used to
  replace that part without saying so. Now Pressless stops and says the
  file cannot be used, and leaves it as it is.

- **Saving the look again after a full disk works** (PRESS-0312)
  Before the look replaces your own style code, Pressless keeps a copy of
  it in the bin. If that copy failed part-way, for example on a full disk,
  a cut-short copy stayed in the bin, and saving again straight away was
  refused. Now nothing is left behind, and saving again works.

- **Typing while an entry's address changes is saved** (PRESS-0309)
  If you kept typing while Pressless moved an entry to a new web address,
  the save of that typing could clash with the move, and the editor
  stopped with a failure. Now the save waits for the move, then saves
  what you typed under the new address.

- **A new entry that cannot be made says why** (PRESS-0308)
  If Pressless could not read its list of old addresses when you made a
  new entry, you got a bare error instead of an explanation. Now it shows
  the usual failure message and makes nothing.

- **A template named "con" or similar is made as "con-2"** (PRESS-0311)
  Windows keeps a few names, such as "con" and "nul", for itself, so
  Pressless never uses them. A new template given one of those names
  failed. Now it gets a number added, as a new entry already does.

- **A link the page editor accepts is never refused when saving** (PRESS-0306)
  When you add a link on the page itself, Pressless checks that its
  address is safe. The page editor could accept a few disguised unsafe
  addresses that the save then refused, so the page stopped saving. Now
  the editor turns them away as you add the link, as the save does.

- **Import can fetch files from a secure old site in the Linux download** (PRESS-0327)
  When bringing a WordPress site in, Pressless fetches its pictures and
  files from the old site. On some Linux systems the downloaded program
  looked for certificates where the system keeps none, so a secure old
  site's files could fail to come across. It now uses the certificates
  it carries, as publishing already does.

- **Opening a site file never loses the site that was open** (PRESS-0299)
  When a saved site was opened in place of a new, empty site, a failure at
  the last moment could leave that site missing. Now the old site is kept
  until the opened one is safely in place, and comes back if anything
  goes wrong.

- **Opening a site file or importing no longer gets stuck** (PRESS-0319)
  If the connection to Pressless dropped while a site file or an Import
  file was being sent, the button stayed greyed out and nothing was said.
  Now the button comes back and a message says the file was not sent.

- **An unclear publish names the right step in its details** (PRESS-0313)
  When GitHub's answer did not say whether your site was updated, the
  details could name a step Pressless had not taken. They now name the
  step that was actually sent.

- **A file that cannot be saved now says why** (PRESS-0304)
  When a large file you add cannot be written to your computer, for
  example because the drive is full, Pressless now shows its explanation.
  Before, the browser could show only a dropped connection.

- **A setup step no longer shows a meaningless code** (PRESS-0301)
  The step that says which GitHub permissions to choose ended with an
  internal reference number in brackets. It now ends at the sentence.

## [0.10.1] - 2026-10-22

**Theme:** their own look, and any file

### Added

- **Bring your own WordPress site into Pressless** (PRESS-0125)
  When a new site is set up empty, Pressless offers to bring a WordPress
  site in: its posts, pages, menu, comments, photographs and files. It
  shows how to make WordPress's export file, then fetches each photograph
  and file from the old site while it is still online. A page or post
  that was not published arrives as a draft. A report lists anything that
  did not come across. Import also keeps lists, links and italics, and
  no longer stops on one broken comment or missing photograph
  (PRESS-0156, PRESS-0157, PRESS-0158, PRESS-0161).

## [0.10.0] - 2026-10-19

**Theme:** their own look, and any file

### Added

- **An About page shows which Pressless you have** (PRESS-0278)
  It names the version, and says Pressless is independent of GitHub,
  Google and WordPress.

- **A music, video or download section can be added by uploading the file** (PRESS-0282)
  You pick the file; no address is typed first.

- **A step-by-step guide moves Pressless to a new computer** (PRESS-0221)
  *Move Pressless to a new computer*, on the Sites screen, saves each
  site to a file, says how to carry the files across, and how to open
  them there. On the new computer, setup's first screen points to the
  same place.

- **Pressless backs up every site by itself, each day** (PRESS-0225)
  Each day it saves every site to a file and keeps the last seven, in a
  Pressless-backups folder beside the program or a folder you choose on
  the Sites screen. A backup that fails is said there, and never stops
  your work.

- **A whole site saves to one file, and opens again as a site** (PRESS-0224)
  On the Sites screen, *Save this site to a file* downloads its writing,
  photographs and settings as one .zip file, which any computer can
  open. *Open a site file* turns such a file into a new site, on this
  computer or another. The publishing key never goes in the file.

- **One copy of Pressless looks after several websites** (PRESS-0223)
  A new Sites screen, in the bar beside Your writing, lists your sites,
  starts a new one, and opens another, which restarts Pressless in a new
  tab. Each site keeps its own writing, settings and publishing key. The
  first start moves the site you have into `Pressless-data/sites/site-1`.

- **Choose your site's icon and its sharing picture** (PRESS-0227)
  The Settings page has two new rows. The icon shows in a browser's tab
  beside your site's name; Pressless cuts its middle to a square. The
  sharing picture shows beside a link to your site when it is shared. A
  page that already names its own icon or sharing picture keeps it.

- **Upload songs, videos, PDFs, ZIP files and text files** (PRESS-0197)
  A video, music or download section now has an *Upload a file* button
  and a list of the files you have uploaded. A file a page uses goes on
  your website exactly as uploaded, up to 50 MiB. A new Files screen
  lists every uploaded file and the pages using it, and removes one no
  page uses.

- **A page can hold its own CSS, for anyone who knows how to write it** (PRESS-0273)
  Add "Your own CSS" from the list of sections. It styles the whole page
  it is on, or every page when placed in the header or footer, and shows
  in the preview. Pictures and fonts from other websites show only on the
  published site.

- **A Look screen changes your site's colours, fonts, text size, page width and layout, with a live preview** (PRESS-0196)
  Colours are set for light and dark. A text colour that is hard to
  read is warned about, and still saved. Three gentle effects can be
  switched on, and a visitor who asked for less motion sees none. Anyone
  who knows CSS can add their own. The change reaches the website at the
  next publish, and undo brings back an earlier look. A site imported
  from elsewhere keeps its own stylesheets.

- **You can add photographs in the AVIF format, and they are published as AVIF** (PRESS-0274)
  Like the other formats, each published copy is turned upright, made
  no larger than the site needs and stripped of location and camera
  details.

- **A new site made from Sunrise, Meadow or Harbour turns dark for a visitor whose computer is set to dark** (PRESS-0248)
  Every text colour stays at least 7:1 against its background in light
  and dark. A site made before this release keeps its light-only
  stylesheet.

### Changed

- **The top bar's links are shown as buttons** (PRESS-0286)

- **Code is coloured more strongly** (PRESS-0283)
  Tags, names and values stand apart, in colours each theme keeps
  readable.

- **The editor switches between the page and its code without reloading** (PRESS-0285)
  *View editor* and *Show me the code* change the view in place. What
  you typed just before is saved first and shows in the other view.

### Fixed

- **Every screen's top bar leads back to Your writing** (PRESS-0281)

- **The visual editor's "Changing" line stays in sight while the panel scrolls** (PRESS-0279)

- **A picked section can be unpicked** (PRESS-0280)
  Press Escape, or click outside every section.

- **Clicking a song or video player in the visual editor picks its section** (PRESS-0287)
  So it can be changed or removed. The published site's players still
  play.

- **The visual editor's panel shows Bold, Italic and Link only for the sections they work on** (PRESS-0288)
  The Add list now sits first, under the Changing line.

- **A picture that enlarges when clicked takes the photograph chosen with Add photograph** (PRESS-0289)

- **The page editor's own heading stays readable whatever the site's look** (PRESS-0284)

## [0.9.1] - 2026-10-15

**Theme:** pages, menus and the homepage are theirs

### Changed

- **Google has approved Pressless, so the visitor-numbers setup no longer says Google is still checking it** (PRESS-0243)
  The page also drops its steps for getting past Google's
  unverified-app warning.

### Fixed

- **After you agree to replace the site on GitHub, the warning asking you to do so no longer reopens** (PRESS-0272)

## [0.9.0] - 2026-10-15

**Theme:** pages, menus and the homepage are theirs

### Added

- **A page can hold ready-made interactive pieces, and a place for your own script** (PRESS-0217)
  A picture slideshow, questions that fold open, a picture that enlarges
  when clicked, a back-to-top link and a countdown are added from the
  visual editor's list like any section, and so is a box for your own
  script. They behave only on the published site; in Pressless each shows
  as it looks without its script, and your script never runs there.

- **Change the header, footer and menu without code.** (PRESS-0216)
  The header and footer open on the page, as a page does: click their
  words and type, or add a picture or a button. Words the site fills in
  for you, such as its name or the year, show as code so they are never
  overwritten. The menu opens as a list of its links: change a link's
  words or where it goes, move it up or down, remove it, or add one.

- **Drag a section into place with the mouse.** (PRESS-0265)
  The section you picked shows a Drag handle at its top right. Drag it,
  and a line shows where the section will land. The Move buttons still
  work, for the keyboard.

- **Move a section between columns, or out of them.** (PRESS-0264)
  The side panel's new Move to list offers the other columns, or Below
  the columns. A section just below some columns can move back into
  one of them.

- **Pressless remembers your choices between visits.** (PRESS-0263)
  Your list of pages offers the last page you opened, under "Carry on
  with". A page opens in the view you last switched to. The header,
  footer and menu show on the page you last picked. The preview keeps
  its true colours if you turned the dimming off. These are kept on your
  computer only and never sent anywhere.

- **The code box shows a page's code in colour.** (PRESS-0261)
  Tags, attributes and the words between them each take their own
  colour, and so do the selectors and settings in a page's style.
  Notes are dimmed. The colours come from the theme you chose, so they
  stay readable in every one. Typing and selecting work as before.

- **Pressless asks whether it may send anonymous usage reports.** (PRESS-0262)
  Setup asks once, and so does the list of your writing if you set up
  before this. Nothing is sent unless you say yes. A report says which
  screen you opened, which setup step you reached, how a press ended or
  what kind of error happened, with Pressless's version and your system.
  It never holds your writing, your pages' names, your site's address or
  your files. The new Usage reports screen, linked from the top of every
  screen, lists every report sent and turns them on or off.

- **Start or delete a paragraph straight in a page's words box.** (PRESS-0238)
  A blank line and new words save as a new paragraph after the one
  they follow, or a new list item after a list item. Deleting a
  paragraph's words removes that paragraph. Anything Pressless cannot
  place, such as a paragraph split in two, is refused and the box says so.

- **You can add, remove and rename your site's pages, and the menu keeps up.** (PRESS-0195)
  Your pages list has a New page box. A new page waits on your computer
  until you press it to your site, and that press adds it to your menu.
  A page's editor has Remove and Rename buttons. Each asks first, then
  changes your site straight away. A renamed page's old address still
  reaches it. Your menu stays your own: where it is laid out in a way
  Pressless does not change, Pressless says so and leaves it alone.

### Changed

- **Pages are edited on the page itself, and the words box is gone.** (PRESS-0260)
  Click a heading or paragraph on your page, shown as it will look, and
  type there. A panel beside it adds pictures, buttons, video, music,
  downloads, columns and code, and moves or removes them. Show me the
  code still opens the page's code.

- **Pages are now held as sections**, such as a heading, a paragraph or
  a picture, ready for the visual editor. (PRESS-0215) New pages are
  written this way. Nothing you see changes, and published pages look
  exactly as before.

### Fixed

- **In Firefox, Link or Ctrl+K with no words picked now adds the address as a link** (PRESS-0269)
  It did nothing there before; Chrome and Edge already did this.

- **In Firefox, the code box's colours now line up with the letters typed over them** (PRESS-0270)
  They sat a pixel high, and two pixels off when scrolled to the end.

- **After an Undo, Drafts now says which of two same-named entries is which.** (PRESS-0249)
  One line says the entry was taken off your site by Undo; the other
  says it is your later changes.

- **A failed publish's message box no longer comes back on every page.** (PRESS-0246)
  Pressing OK closes it for good, and so does turning the journal on or
  off, saving Settings, or saving your writing. Fixes PRESS-0251 too.

- **Reloading or going back to the first page Pressless opened now shows your list, not a blank Forbidden page.** (PRESS-0245)
  Any other browser is told the link has been used and to start
  Pressless again.

- **Choosing a different Analytics site now replaces the first site's counting code.** (PRESS-0253)
  If you switch Pressless to a different Google Analytics site, your pages stop counting visitors into the old one. A counting code you typed yourself is kept.

- **Choosing a site from an expired visitor-numbers list now says the list expired, instead of ignoring the choice.** (PRESS-0252)
  If you go back to the list of sites and pick a different one, Pressless now says the list has expired and nothing changed.

- **On a Windows PC with no password store, Pressless now stops with a one-line message instead of a wall of technical text naming folders** (PRESS-0257)

### Security

- **A script that came with your site never runs inside Pressless** (PRESS-0268)
  A preview page opened on its own, outside the editor's frame, could
  run a script file from your site with Pressless's own access. No file
  Pressless serves runs a script now; your published site is unchanged.

## [0.8.3] - 2026-10-12

**Theme:** a stranger can start from nothing

### Added

- **A Privacy link on the visitor-numbers page and in Settings opens Pressless's privacy policy** (PRESS-0255)

### Changed

- **Turning off visitor numbers now deletes the Google key and the saved figures from your computer** (PRESS-0254)
  It does this even when Google cannot be reached, and leaves your
  publishing key alone. If either cannot be deleted, the page says so.

### Security

- **A failure reading or saving your keys no longer carries a file path from your home folder** (PRESS-0256)
  When the password store would not start, or the credentials file
  could not be read or saved, the error kept the original problem
  attached. A crash report could then show the file's full path.
  Pressless now drops it.

## [0.8.2] - 2026-10-10

**Theme:** a stranger can start from nothing

Neither 0.8.0 nor 0.8.1 was published, so this is the first release
carrying their changes, listed under each in
[CHANGELOG.md](https://github.com/milnet01/Pressless/blob/main/CHANGELOG.md):
a starter site in three looks, setup that walks you through GitHub and
signs in with a short code, and buttons that stay where they are. This
release also fixes what checking 0.8.1 by hand on Windows found.

### Fixed

- On Windows, Update now installs the new version and opens Pressless
  again. It closed Pressless and nothing came back, so the update never
  happened. On an earlier version, update by downloading this release's
  zip.

## [0.8.1] - 2026-10-10

**Theme:** a stranger can start from nothing

0.8.0 was never published, so this is the first release carrying its
changes, listed under 0.8.0 in
[CHANGELOG.md](https://github.com/milnet01/Pressless/blob/main/CHANGELOG.md):
a starter site in three looks, setup that walks you through GitHub and
signs in with a short code, and buttons that stay where they are. This
release also fixes what checking 0.8.0 by hand found.

### Fixed

- A copy of Pressless moved to another folder publishes again. It kept
  building your site in the folder it was moved from, and the first press
  failed with "could not write the folder your site is built into".
- The list says the right thing about your journal again. It said the
  journal was on when it was off, and the other way round, and its button
  offered the wrong one.
- With the Meadow look, or any site whose own layout puts a menu beside
  the page, the editor keeps its usual layout. Your site's styling had laid
  out Pressless's own screen in two columns.

## [0.8.0] - 2026-10-10

**Theme:** a stranger can start from nothing

### Added

- **The starter site comes in three looks to choose from in setup: Sunrise, Meadow and Harbour.** (PRESS-0239)
  Each has large, clear text and strong contrast, and rearranges itself
  to fit a phone or a computer screen. Setup shows a small picture of
  each. You can still change anything in the look afterwards.

- **If you leave the page while your site is publishing, Pressless still shows it, then whether it worked.** (PRESS-0235)
  Every editor and the list show the publish in progress, and their
  publishing buttons wait until it ends.

- **The app's own pages show the Pressless icon in the browser tab.** (PRESS-0240)
  While Pressless is open in your browser, its tab shows the Pressless icon, so it is easy to find among other tabs.

- **One click from Pressless opens your site: "View your site" in the top bar, after a publish, and at the end of setup.** (PRESS-0232)

- **Sign in to GitHub with a short code instead of making a key.** (PRESS-0231)
  Setup then makes your site's repository and switches it on by
  itself, and Pressless keeps the sign-in fresh. A key you made by hand
  still works, and Settings can sign in again. If GitHub has not given
  Pressless the new repository, setup says which clicks add it.

- **A "?" beside each Settings box explains what goes in it and where to find it.** (PRESS-0228)

- **Restart Pressless from Settings.** (PRESS-0203)
  Pressless asks first, then opens again in a new tab, in the same
  window. The tab you restarted from says so instead of going dead.

- **The site's name and a short description belong to the site.** (PRESS-0213)
  First run and Settings ask for both. They travel with the site, undo
  brings them back, and a header or footer can show them, so a rename
  reaches every page. An existing site's name moves across by itself.

- **Setup walks a newcomer through GitHub, one screen at a time** (PRESS-0212)
  The first start is now a short wizard with Back and Next: a GitHub
  account, a repository, a key, and the site switched on. Pressless checks
  each step itself, switches GitHub Pages on, and remembers where you got
  to if you close it halfway. Settings is still one page.

- **Pressless can put itself in the Start Menu or app menu, and on the desktop** (PRESS-0183)
  Once setup is done, two ticked boxes offer a menu entry and a desktop
  icon; Settings shows them as they are and can take either away. If
  the program file moves, the next launch points them at its new place.
  Pressless now has its own icon, made from its logo.

- **Pressless puts Google's visitor counting on your site** (PRESS-0199)
  After you choose your site in the Google step, Pressless finds its
  counting code and puts it on every page you publish; you can also type
  it on the Settings page. Your previews are never counted. A Privacy
  page saying that visits are counted is added, with a link in your
  footer, and Pressless tells you to add how people can reach you.

- **A Suggest or report a problem link on every screen** (PRESS-0179)
  It opens a page that explains the report will be public, points a
  security problem to GitHub's private route, and then opens a new issue
  with only the Pressless version, the system and three questions filled
  in. Nothing else about you or your site is sent.

- **Someone starting from nothing gets a plain starter site** (PRESS-0126)
  Setup on a new, empty copy of Pressless offers a simple site: a
  homepage, an About page, a menu, a header, a footer and a plain, easy
  to read stylesheet, ready to change and publish. If the GitHub
  repository already holds a website, the first publish stops and asks
  before replacing it.

- **A site can switch its journal off** (PRESS-0214)
  A button on Your writing turns the journal off and on. Off, the site
  has no journal pages and publishes with no entries; switching it back
  on brings every entry back. Undo brings the switch back too.

### Changed

- **Buttons and boxes stay where they are while Pressless tells you something.** (PRESS-0236)
  A problem, a warning, or a hint about something you typed now opens in a
  box over the page with an OK button, and the box it is about gets an
  outline. Short notes, such as Saving, the photograph lines and Undo's
  line, have room kept for them, and the journal switch keeps its place
  whichever way it is set.

- **The page editors' buttons stay still: Press to site, View your site and Undo sit side by side, with one steady line below them.** (PRESS-0234)
  That line says whether the page is on your site, has changes not
  published yet, or is not on your site yet. View your site is greyed
  out until there is a site to see. A press that is refused says the
  page was not published, and why.

- **The Google step says Google is still checking Pressless** (PRESS-0200)
  So the "unverified app" warning reads as expected rather than alarming.
  The note goes away once Google has approved Pressless.

- **Your writing names the site you are editing, says what a journal is, and shows the journal and update switches as tidy rows.**

- **Setup links straight to github.com/new, the done page leads on to the list and says how to publish the starter site, the list says so until the first publish, and the starter site's pages are indented.**

- **Every file Pressless saves whole now goes through one shared routine** (PRESS-0141)
  The safe-save steps were copied into each module that saves a file;
  there is now one copy. On Windows the visitor-numbers cache, the theme
  choice and the update settings now also wait a moment when a virus
  scanner briefly holds the file, as Settings and the Store already did.

- **Settings says when visitor numbers are on** (PRESS-0207)
  Once visitor numbers are set up, the end of Settings reads "Visitor
  numbers are on: change the site or turn them off", instead of
  offering them as if for the first time.

### Fixed

- **Your pages shows each page's name with a capital letter, so "about" reads "About", like Home, Header and Footer.** (PRESS-0237)

- **A refused save in the page editor no longer pushes the buttons and the words box down.** (PRESS-0236)

- **Setup's key steps ask for Administration too, without which GitHub refused to switch the site on.** (PRESS-0230)

- **Setup no longer advises changing a repository that already publishes a site another way; it asks for a different repository.** (PRESS-0229)

- **The practice copy stops tidily when it is told to stop twice** (PRESS-0208)
  When the local web-server manager stopped the practice copy, a
  second stop signal could arrive while the first was shutting down,
  and it ended with an error report. It now finishes cleanly.

## [0.7.1] - 2026-10-02

**Theme:** he can see who is reading

### Added

- **Choose a different Google site without signing in again** (PRESS-0206)
  Settings, Visitor numbers, now has a "Choose a different site" button.
  It lists your Google Analytics sites again using the permission
  Pressless already keeps, and nothing changes until you pick one.

### Fixed

- **Round buttons sit beside their names** (PRESS-0201)
  When you pick your site for visitor numbers, each round button now
  sits to the left of the site's name, not centred on a line above it.
  Tick boxes line up the same way.

## [0.7.0] - 2026-10-02

**Theme:** he can see who is reading

### Added

- **See who is reading your site: how many people, where from, and what they read** (PRESS-0020)
  A "Who is reading" card at the top of your writing, and a page with
  the last 7 days, 4 weeks or 12 months: readers each day (each month
  for a year), their countries with flags, how they found you, and
  your most-read pages. Flags are pictures, so they show on Windows
  too. If Google cannot be reached, it shows the last numbers it had
  and says how old they are.

### Fixed

- **A Settings link on every page** (PRESS-0193)
  After first setup no page led back to Settings, so the Google
  sign-in and the site's details could not be found. The top bar now
  carries the link.

## [0.6.2] - 2026-10-01

**Theme:** pictures and helpers

### Added

- **A theme picker in the top bar** (PRESS-0190)
  Light, dark, two high-contrast themes, and themes inspired by games,
  films and TV. A pick changes the look at once and is remembered
  between runs. Every theme is tested for readable contrast.

- **Settings can sign in to Google, so Pressless can read your visitor numbers.** (PRESS-0122)
  You pick your site from a list of the Analytics sites your Google
  account can see, and you can turn it off again. It stays hidden until
  this copy of Pressless is registered with Google.

### Changed

- **In a dark look the editor's preview is dimmed, so a light site no longer glares; a tick box above it shows the true colours** (PRESS-0187)

- **Pressless's screens have a more modern look** (PRESS-0189)
  Each list sits in a rounded card, buttons are rounder, and the top
  bar stays in view while you scroll.

- **Pressless's own headings and name use a plain font (Arial, or Calibri) instead of a Times-like one.**
  Asked for by the user. Your site's preview keeps your site's own fonts.

### Fixed

- **A browser add-on's hidden panel no longer shows as a large white box over the top bar** (PRESS-0187)
  Pressless styled every frame on its pages like its own preview, so
  an add-on's empty frame (Firefox's Multi Find, for one) became a
  white card that hid the theme picker. Only the preview is styled now.

- **A refused request now gets a clear answer on Windows instead of a dropped connection** (PRESS-0191)
  Also, the release step that writes the Google secret no longer waits
  for ever on Windows when nobody is there to type it.

- **After pressing changes to an entry, Change address is offered again without a reload.** (PRESS-0186)

- **After pressing to site, the editor says the entry is on your site without a reload.** (PRESS-0185)
  It went on saying "A draft. It is not on your site." (or, for a proof,
  "These changes are not on your site yet.") beside "Published." until
  the page was reloaded.

## [0.6.1] - 2026-09-29

**Theme:** photographs, a new look, and tidier entries

Neither 0.6.0 nor 0.5.0 was published, so updating from 0.1.2 also
brings everything listed under both below.

### Fixed

- **Pressless can now update itself**
  0.6.0 was built before the key that signs releases existed, so a copy
  of it could never check an update and would never offer one. 0.6.0 was
  never published; this release replaces it.

## [0.6.0] - 2026-09-29

**Theme:** photographs, a new look, and tidier entries

0.5.0 was never published, so updating from 0.1.2 also brings everything
listed under 0.5.0 below.

### Added

- **An entry can show the whole years since a date, worked out when you publish** (PRESS-0123)
  Type `{years_since: 2010-01-01}` and the page shows the number. It
  updates each time you publish, and the preview shows the same number.
  A date that is not real, or is still to come, shows as you typed it.

- **An entry already on the site can change its web address** (PRESS-0182)
  Pressless asks first. The old address then holds a small page that
  sends readers to the new one, so links people shared keep working
  through later presses, renames and undo.

- **Throw an entry away from the editor** (PRESS-0128)
  A button at the foot of every entry asks first, then moves the entry
  and its comments to the bin in the Pressless-data folder. One already
  on the site leaves it at the next press, and Undo the last press
  brings it back.

- **Add a photograph: a button in the editor keeps your photograph and puts it where you were typing.** (PRESS-0016)
  Pressless keeps the original untouched and gives it a plain name
  (Sea Front.JPG becomes sea-front.jpg). A different photograph with a name
  already taken is kept too, as name-2. A file that is not a JPEG, PNG,
  WebP or GIF picture, or one cut short, is refused when you add it rather
  than when you press. While you write, the editor names any photograph an
  entry mentions that Pressless does not have.

### Changed

- **Pressless has a look of its own, light or dark to match your computer** (PRESS-0178)
  Every screen now wears the logo's colours, cream paper, dark ink and
  amber, instead of the browser's plain white. When your computer is
  set to dark, so is Pressless. The editor puts the box and the proof
  side by side on a wide window, and a problem now shows at the top of
  the page rather than below the box. The box still uses your site's
  own font.

## [0.5.0] - 2026-09-28

**Theme:** undo, your other pages, templates, and it updates itself

The number jumps from 0.1.2 because release numbers now follow the
roadmap's milestones, and every item up to the 0.5.0 milestone is done.

### Added

- **Start something new from a template** (PRESS-0017)
  The New entry form offers a list of templates, and picking one opens
  a draft already holding its words. Four come ready -- a poem, a lyric
  with verses, an entry around one photograph, a plain journal entry --
  and each can be changed, binned, or joined by new ones.

- **A cheat sheet below the writing box, and a page to print** (PRESS-0018)
  It lists every mark with an example and one plain line, and is
  made from the same table Pressless reads marks with, so it cannot
  teach a mark that does not work.

- **Pressless looks for a new version when it starts, offers Update now, Later or Skip this version, and installs only a release signed by its maintainer.** (PRESS-0023)
  The looking can be turned off from the line under the list. Only
  one Pressless can run against a folder at a time; a second start
  says the first is already running.

- **Your fixed pages, header, footer and navigation can be edited from your list** (PRESS-0014)
  A page opens as its words in one box, with the real page beside
  it; Show me the code opens the page's own code for anything the
  box cannot do. The header, footer and navigation open as code,
  with a choice of which page to see them on. Changes wait in a
  copy of their own until you press Publish on that page, so
  publishing anything else never sends them out half-finished.

- **Undo the last publish, in one step, from either page** (PRESS-0015)
  Puts your site back the way it was before the last time you published,
  and leaves your own files agreeing with it. An entry that was not on the
  site before becomes a draft again rather than being deleted, and marks
  itself so that publishing it later keeps its original date. Where your
  copy of something differs from the older version, your copy is kept as a
  draft beside the one put back, so nothing of yours is lost. Anything the
  older version did not include is left alone.

  It reaches back exactly one publish and is a toggle: press it again and
  you are back where you started. Your first publish cannot be undone,
  because there is no earlier version to go back to. If the upload fails
  outright your files are put back as they were; if it stops without
  saying whether it worked, your files are left matching what the site may
  already show.

### Changed

- **An extra blank line between paragraphs in the words box no longer stops the page saving.** (PRESS-0143)

### Fixed

- **Many small fixes from the September code review: a long line of unclosed marks no longer takes seconds to show, the editor offers "Throw away changes" right after the first save, and several failures now say what actually went wrong.** (PRESS-0162)

- **A photograph name Windows would change or could not keep, such as "nul.jpg" or "photo.jpg.", is refused on every system, so a picture saved on Linux is never lost on Windows.** (PRESS-0164)

- **On Windows, Undo names a file on the site that Windows cannot hold, instead of telling the writer to free disk space.** (PRESS-0160)

- **Readers from a country Google cannot name, such as "(not set)", are counted under one "unknown" entry instead of passing as a country.** (PRESS-0155)

- **Pressing Undo a second time no longer leaves a spare "before undo" draft of every entry the first press set aside.** (PRESS-0154)

- **The journal's index pages no longer describe one writer's posts, and a single entry reads "1 entry".** (PRESS-0152)

- **On Windows, an entry file renamed by hand can no longer be overwritten by a new entry** (PRESS-0159)
  Pressless now treats Seaside.txt as taking the address seaside, as
  Windows does. A file saved by Notepad with a byte-order mark keeps its
  title. Saving settings waits out a virus scanner holding the file.

- **The Windows half of the automatic checks passes again** (PRESS-0165)
  Three tests pretended to be Linux in a way the Windows runner could
  not follow. The checks also stop a hung run after twenty minutes.

- **Typing while a publish runs is saved afterwards, instead of the editor stopping with "Not saved" beside a publish that worked.** (PRESS-0135)
  Change address now waits for a save already on its way, and a change
  too large to send as you close the page makes the browser ask first.

- **On Windows, Update now restarts Pressless when it was started by double-clicking Pressless.exe, and from a folder whose name holds square brackets.** (PRESS-0135)

- **On Windows, a save waits a moment when another program, such as the virus scanner, is reading the file, instead of failing.** (PRESS-0135)

- **If an undo or a publish fails part-way, every file it changed is put back.** (PRESS-0135)

- **When Pressless cannot tell whether an entry was published and cannot tidy away its saved changes, it now says so.** (PRESS-0147)

- **A site folder that is a link to another folder keeps publishing, and a Windows folder junction inside it is refused rather than published.** (PRESS-0135)

- **Open folder says when it could not open the folder, and a failure's details never carry your publishing key.** (PRESS-0135)

- **A broken answer from Google no longer shows as a week nobody visited, and several failures now show their own sentence instead of the general one.** (PRESS-0135)

- **A category or tag typed like "Poems" or "Short Stories" is stored as poems and short-stories, so it no longer stops every preview and publish.** (PRESS-0148)

- **A note shown after a publish no longer also says your site has not changed.** (PRESS-0145)

- **Publishing and the dashboard reach GitHub and Google from the Linux download on Linux systems such as openSUSE, instead of saying they could not connect.** (PRESS-0142)

- **The Linux download opens the browser and the Open folder button on Linux systems whose shell is bash, such as openSUSE.** (PRESS-0146)

- **When Pressless cannot tell whether a page was published and cannot tidy away its saved changes, it now says so.** (PRESS-0144)

- **Seven tests from an earlier review now check what they claim to, or say plainly what they cannot** (PRESS-0139)

- **A rule about how spaces are coloured in rainbow text was checked by nothing, and could have been broken without a test noticing** (PRESS-0131)

- **A brand-new, empty GitHub repository works: setup finishes, and the first Publish starts it.** (PRESS-0127)
  Setup used to stop with a sentence about the site having changed.
  Now the first Publish puts one file of the site in by itself, then
  publishes the rest as usual. The writer does nothing extra.

### Security

- **A release is built from exact, hash-checked library versions** (PRESS-0150)
  Both release builds install every Python library from
  packaging/release-requirements.txt, with each download checked against
  its SHA-256 hash, so two builds of one version bundle the same code and
  a tampered download stops the build.

- **Another program on your computer can no longer frame Pressless's pages, and the link Pressless opens works only once** (PRESS-0151)
  A page served by another program on your own computer could show
  Pressless inside a hidden frame and trick a click on Publish or Undo.
  Every answer now forbids that. The private link Pressless opens in
  your browser is also no longer the key for the whole session: it is
  traded once for a separate key, so reading it from the list of
  running programs gets nobody in.

## [0.1.2] - 2026-09-18

### Added

- **Publish: one button beside the entry sends it to the live site, and double-clicking Pressless opens it in the browser.** (PRESS-0013)
  A new entry is dated when it is first published. If publishing
  fails, his files go back to how they were and he is told what to do;
  if Pressless cannot tell whether GitHub took it, publishing again
  settles it. Pressless refuses to replace the site with an empty one.
  The console window stays open while Pressless runs; closing it stops
  Pressless.

- **The editor: a list of entries, New entry, and a box with the real finished page beside it.** (PRESS-0012)
  His words save themselves a moment after he stops typing. Changes
  to an entry already on his site wait in a separate copy until he
  publishes that entry. The preview never counts as a visit and a link
  followed inside it stays on his computer. Not yet reachable by a
  double-click; PRESS-0013 wires that.

- **Setup asks for the publishing key once, and the same page reopens as Settings.** (PRESS-0021)
  Anyone can set up, with or without writing brought in: type the
  repository, the site's name and address, and the key. Pressless
  checks them with GitHub before saving anything, keeps the key where
  only this computer's account can read it, and works out which files
  on the site it must leave alone. The Daily Prompt filter is now an
  optional field. The page is reached once writing and publishing
  arrive (PRESS-0013).

### Fixed

- **A damaged file fetched back from GitHub is refused instead of saved as an empty file** (PRESS-0129)
  Before, a garbled answer from GitHub could be written to disk as an
  empty file, with the fetch reporting success. It is now a failure he
  is told about.

## [0.1.1] - 2026-09-17

### Changed

- **Every push runs the gate on Windows as well as Linux** (PRESS-0121)
  The same gate script runs on both systems, so a change that breaks
  Windows is caught when it is pushed rather than at the next release.

- **A release's notes are its CHANGELOG section** (PRESS-0022)
  The release workflow publishes this version's section as the release
  notes, and refuses to publish a version the changelog has no section
  for.

### Fixed

- **The test suite passes on Windows, so the release can publish** (PRESS-0121)
  0.1.0 was tagged and never published: its Windows job ran the
  suite on Windows for the first time, and tests written with Linux
  assumptions failed there -- an example folder with no drive letter,
  permission warnings the app skips on Windows by design, a move that
  Windows makes with a rename, a file chmod cannot hide from Windows,
  and two file names that differ only in case, which Windows treats as
  one. No app code changed; the tests now hold on both systems.
  Everything listed under 0.1.0 below reaches a download for the
  first time in this release.

## [0.1.0] - 2026-09-17

### Added

- **The Builder turns his files into the finished site folder** (PRESS-0008)
  One call writes every page the live site serves today, at the same
  address, from his published entries, fixed pages and furniture:
  the journal and its pages, each category and tag, the archive, the
  sitemap and robots.txt, plus `content/`, the Store's own files
  byte for byte. Drafts never reach it. A Daily Prompt entry the
  filter excludes is in `content/` and on no page. Each photograph an
  entry shows is re-encoded, at most 1600 pixels on a side, with no
  EXIF, XMP or comment block, so no location. The new site replaces
  the old folder only once it is whole, so a failed build changes
  nothing.

- **Settings holds the site's name and address** (PRESS-0001)
  The Builder puts the name in every page title and joins the
  address into the sitemap and robots.txt, so neither is written into
  this public repository's code; setup will ask for both (PRESS-0021). An address with a
  query, a fragment, a percent escape, whitespace or a non-ASCII host is
  refused, and the refusal names the setting without quoting it.

- **Import carries the WordPress archive into Pressless's own files, once** (PRESS-0007)
  `python -m pressless_import EXPORT ORIGINALS LIVE_SITE TEMPLATES INTO`
  makes a new Pressless-data folder holding every entry, draft, comment,
  photograph, fixed page and furniture file, plus a copy of the site's
  `assets/` for previews, or makes nothing at all. WordPress-HTML entries
  become marks, the lines a reader sees checked against the original.
  Whatever could not be carried as written is listed, entry by entry,
  for the maintainer to read before handing the folder over -- each
  picture's alt text included, so the few real descriptions can be
  captioned by hand.

- **Marks gains a link mark and a quote mark** (PRESS-0004)
  `{link: address}words{/}` makes a link. The address must be one http
  or https address, or the mark stays as typed. Lines beginning `>`
  make a quotation that keeps its line breaks; a blank line ends it.
  Import needs both to carry the archive's links and quotations
  (PRESS-0007).

- **The Face: Pressless's own web server, and a plain sentence for every failure.** (PRESS-0011)
  Pressless serves its pages from his own computer only, behind a secret
  made at launch, and every failure any part raises now becomes three
  parts: what happened, what it means for his site, and what to do next.
  Show details names the log file and the Pressless-data folder, with
  buttons to copy its location or open it, and never prints a path.

- **Pressless can be packaged: an AppImage for Linux and a zip for Windows, built by a release workflow from a version tag** (PRESS-0022)
  Each artefact keeps the writer's folder, Pressless-data, beside itself.
  Today it runs a self-check that reports where that folder is and which
  password store it found; the app itself replaces it later.

- **The Store deletes a file by moving it into a bin in Pressless's own folder** (PRESS-0099)
  move_to_bin keeps the file's place under a dated folder, so he can move
  it back by hand. Nothing the Store holds is ever unlinked.

- **A rolling plain-English log, beside the settings and bounded forever** (PRESS-0003)
  Pressless now keeps a plain diary of what it did, in its own folder
  next to the settings file. It rolls by size and keeps exactly one old
  copy, so it cannot fill the drive however long the app runs, and the
  two files together always cover the recent past.

  Nothing secret or identifying goes in it. It adds nothing to the
  message it is handed, and the design now places the obligation on the
  part that raises a failure rather than on whatever writes it down —
  so there is nothing downstream to strip. Where something fails that
  Pressless did not raise itself, only the failure's type is recorded,
  because a stock file error quotes the path it failed on.

  A log that cannot be written is simply not written. Nothing the writer
  does fails because the diary did.

- **On a drive that cannot make files private, Pressless says so and carries on** (PRESS-0097)
  Some drives — a memory stick, a shared network folder — will not let the
  app lock its files to you alone. Your settings and your writing still
  save, and you are told once. The part that holds your publishing key
  still refuses outright, because that one is a secret.

- **A real security policy: what Pressless protects, and how to report a problem privately** (PRESS-0065)
  SECURITY.md shipped with its sections still as the template's own
  prompts, under a header saying an empty policy is worse than none. It
  now names the four places data crosses into Pressless and what guards
  each, and points reporters at GitHub's private reporting rather than
  the public issue tracker.

- **A test pinning that every network open passes a timeout** (PRESS-0071)
  No static-analysis tool in the project's set reads urllib, so this
  guard could have been removed without anything noticing.

- **The Store also holds the fixed pages, the page furniture, the templates and the historical comments.** (PRESS-0006)
  His About page, the bits repeated on every page, the templates a new
  piece starts from and the old readers' comments all become ordinary
  files beside his writing, in the same folder Pressless keeps it in.

  A fixed page and a header or footer are kept exactly as typed, down to
  the line endings and any markup mistake -- so the plain box and the code
  view can edit the same file without either tidying the other's work
  away. A template is an ordinary entry file in a folder of its own, and
  there is no way to publish one by accident.

  The comments are the ones readers already left; the site takes no new
  ones. Replies stay attached to what they answer, and a reply pointing at
  a comment that is not there is refused rather than quietly dropped. What
  never comes across is the email address and the IP address WordPress
  collected around each comment -- a reader's own words are carried whole,
  whatever is in them, but nothing else about them is.

  Proven against the real archive: all 78 comments written out and read
  back with nothing changed, every reply still pointing at the right
  comment, and no address reaching any file.

- **The Store: one file per entry, with drafts kept apart from published.** (PRESS-0005)
  Every entry is an ordinary text file in an ordinary folder, openable in Notepad, and unfinished ones are kept off the web.

- **Pressless can ask Google Analytics how the site is being read** (PRESS-0019)
  Fetches the visitor numbers Google already collects -- how many
  people, and which countries they read from -- ready for the dashboard
  to show. Countries come back as the two-letter codes the flag pictures
  are keyed by, and the number of people is the one Google works out
  rather than the rows added up, which would count a visitor seen in two
  countries twice. It keeps the last answer on disk so opening the
  dashboard repeatedly does not spend the daily allowance Google gives,
  and if Google cannot be reached it shows the last answer it has,
  labelled as old, instead of an error. Setting this up is optional:
  decline it and nothing else about writing or publishing changes.

- **The Publisher can fetch back a previous state of the repository.** (PRESS-0010)
  Reads an earlier version of the site back out of GitHub -- half of what undo needs.

- **The Publisher makes GitHub match the folder it was handed.** (PRESS-0009)
  Sends the finished site to GitHub without git being installed, and never touches the few files that are not ours.

- **Checks now run before anything is published, on this machine and on GitHub** (PRESS-0024)
  One file holds the checks and GitHub runs that same file, so what
  passes here is what passes there. Before publishing, it makes sure
  nothing anywhere -- the files, their whole history, or the messages
  attached to them -- names the writer, then checks the code and runs
  the tests. The most important test needs the real blog export, which
  cannot be published; it now runs automatically on the machine that
  has it.

- **The two secrets are kept in the operating system's own credential store** (PRESS-0002)
  Pressless now has one place that keeps the publishing key and the
  Analytics key, and it puts them where the rest of your passwords
  already live rather than in a file of its own. It tells you which
  store answered, so a plain-file store can never pass itself off as a
  protected one. On Windows it refuses the file fallback outright: a
  file cannot be made private to one person there. Nothing it can go
  wrong with ever prints the key itself.

- **Settings — the one place that holds what is true of this machine.** (PRESS-0001)
  Where the finished site is written, which repository it is published
  to, which tag the Builder filters, which files in that repository are
  not ours to touch, which store the two secrets are filed under, and
  the Analytics property id. It holds no secret itself, only the names
  they are kept under. It reads nothing else — no store, no network, no
  other part of Pressless — because six parts depend on it and it may
  depend on nothing. A save is whole or not at all: a crash mid-write
  leaves the previous settings, never half of the new ones, and a key
  written by a later Pressless survives an older one saving over it.

- **Marks — the small styling language, and the first working code.** (PRESS-0004)
  Bold, italic, the site's own two colours, any colour picked as a hex
  code, a per-character rainbow, and a photograph on a line of its own.
  One table, one parser, one renderer, so the box the writer types into
  and the page his readers see cannot disagree. It touches no disk and
  no network. Proved against the real twelve-year archive: 556 raw-text
  entries render byte-identically to today's generator, so migrating
  loses no line of a poem.

- **The design is broken into PRESS-NNNN roadmap items.**
  Every sign of success in discovery is named by at least one item, and
  every item records what must close before it can start.

### Changed

- **Each way publishing can be refused now says which one it was** (PRESS-0116)
  Five different things can stop a publish — a missing site folder, a
  stray file, a build that would empty the site, a folder that cannot be
  written, and something absent inside the repository. They used to look
  identical to the part that explains them, so it could only offer one
  generic sentence. Each is now its own kind, so each can say what to do
  next.

- **The first publish spends half as long waiting** (PRESS-0114)
  Pressless paused a second between every file it uploaded. Measured against
  GitHub, that pause is not asked for on file uploads -- 550 went up in one
  rate-limit hour at a sustained 136 a minute, every one accepted. Uploads now
  pause half a second, which is still slower than the rate GitHub was measured
  accepting.

  The three requests that finish a publish keep the full second. Those are the
  ones GitHub's limits are plausibly about, nothing has measured them, and
  there are only three of them.

  On a first publish of the whole site that is roughly seven minutes of
  waiting instead of fourteen.

- **A stray file in the folder Pressless publishes from now stops the publish instead of going up with the site** (PRESS-0089)
  The folder Pressless builds into is Pressless's alone. Anything else that
  turns up in it -- a hidden file your computer left there, a shortcut, a
  leftover from another program -- used to be published to the live site or
  quietly ignored. Now the publish stops and names the file, so you find out
  rather than not.

  Anything on the untouchable list is left alone as before, so the file
  holding your domain name is never what stops a publish.

- **A photograph with a caption now describes itself to a screen reader** (PRESS-0059)
  The caption the writer already types becomes the picture's description as
  well, so a reader who cannot see the photograph is told what it is. A
  photograph with no caption stays decorative, as before.

- **CI runs the suite in random order, as the maintainer's machine already did** (PRESS-0027)
  pytest-randomly is declared in the dev extra rather than merely
  installed locally, so the shared gate script no longer runs the
  suite two different ways.

- **The design now says what the publishing part may write, and where it goes.** (PRESS-0026)
  The rule permitted reading only, while fetching back a previous state
  writes files to disk. It now names that write and pins where it lands --
  inside Pressless's own folder, never the folder that gets published.

- **The flag-rendering claim behind the dashboard design is measured rather than assumed.**
  Confirmed on a Windows 10 test box: country flags have no glyphs and
  must ship as images. The same box makes the packaged Windows executable
  testable before release.

- **The roadmap is served from the Ants roadmap store rather than from ROADMAP.md.**
  The file is now a generated render of the store, so a hand edit to it
  is discarded by the next write.

### Fixed

- **Failure messages from the Store and the Publisher no longer name a folder on his computer or the account his site is published under** (PRESS-0117)
  A file is named by its own name, an entry by its slug, and a request by
  what it asked for. A system error is reported by its reason, never by
  its own words, which quote the path it failed on.

- **Failure messages no longer name a folder on his computer** (PRESS-0117)
  The Publisher, Insights, Credentials and Settings all put the full
  folder path into messages when something went wrong, and Credentials
  named the account his key is filed under. Both identify him, and the
  message is what he would send to whoever helps him. They now name the
  thing that failed instead.

- **A file error no longer repeats the path in its own words** (PRESS-0117)
  Where the operating system reported a problem, its own wording was
  pasted into the message, and that wording quotes the file it failed
  on. So every one of those messages named the path twice. Only the
  reason is kept now.

- **Setup no longer pastes a password store's own error text into its message** (PRESS-0068)
  The store Pressless asks can be a plain file, and its errors quote
  their own location under his home folder. Setup now reports what kind
  of failure it was and nothing more.

- **The entry-format promise now says which parser it is about** (PRESS-0060)
  ADR-0001 promised that anything the parser does not recognise is kept
  exactly as written, without saying which parser. It means the one that reads
  your formatting marks. The design document had extended the same promise to
  the entry file's header, and that half was measurably untrue -- an
  unrecognised header field keeps its name and its value, but not the exact
  spacing around it. Both documents now say what actually happens.

- **If GitHub asks Pressless to wait twice, it now waits longer the second time** (PRESS-0113)
  GitHub asks callers to back off by an increasing amount, and warns that
  keeping up the same pace risks being blocked. Pressless waited the same
  interval every time. The first wait is unchanged; each one after it is
  longer.

- **The tests that prove twelve years of writing survives can no longer stop running in silence** (PRESS-0108)
  Those tests compare against a generator that lives outside this
  repository. Every way of failing to load it -- a typo in the path, a
  renamed function, a broken file -- was reported as "it is not on this
  machine", which is the one cause that is normal and skips. So the most
  important test in the project could have stopped running without anyone
  noticing. Only genuine absence skips now; everything else fails and says
  why.

- **Several tests checked for one spelling of a problem and would have missed the same problem written another way** (PRESS-0110)
  One guard listed seven things the text-formatting code must not use, so
  anything not on the list passed -- including the very thing it exists to
  keep out. It now lists what IS allowed. Another checked that files are
  saved safely by pairing each save with the wrong temporary file, so a
  faulty save could pass. Each fix was proved by breaking the code on
  purpose and watching the test catch it.

- **Saving no longer leaks a file handle when the privacy notice is treated as an error** (PRESS-0075)
  A caller configured to treat warnings as errors could make the
  could-not-make-this-private notice fail the save part-way, leaving one
  operating-system file handle open each time. Both the settings file and
  your entries were affected.

- **Comments with a missing or repeated identifier are refused rather than written** (PRESS-0094)
  A comment with no identifier could be replied to, and the reply would
  silently be treated as a top-level comment instead of an answer. Two
  comments sharing an identifier left a reply pointing at both. Either now
  refuses the whole set and writes nothing.

- **A stray file in a folder no longer stops the site building** (PRESS-0098)
  Drop a file with an unusable name into your entries, pages or templates
  folder and Pressless now builds from the files it can read and tells you
  which one it passed over. Before, the listing handed that name back and
  the next step refused it.

- **Publishing over a file you renamed yourself now says what it found** (PRESS-0093)
  If you rename an entry file by hand and then publish that entry, the
  folder can end up holding both. The publish still goes through — nothing
  is written over — and Pressless now names the second file, which it could
  not otherwise reach.

- **The dashboard's cache keeps one answer per time span** (PRESS-0101)
  Google is asked how the site is being read, and the answer is kept for
  an hour so the site's hourly allowance is not spent on every click.
  That store held one answer, so offering a second time span would have
  made each one evict the other and every click ask again. It now holds
  one answer per span. Existing cache files are ignored and refetched
  once; nothing needs deleting by hand.

- **A credentials file whose version is missing or the wrong type is refused** (PRESS-0100)
  The check accepted `true` and `1.0` as version 1, because Python treats
  them as equal, and said nothing about a file carrying no version at all.
  It now matches the settings file next door, which was always strict.

- **A blob GitHub sends back malformed now reports as itself rather than crashing.** (PRESS-0095)
  One kind of bad answer from GitHub reached the writer as "something
  went wrong" instead of a sentence about his site. It is now one of the
  Publisher's own named failures, like every other answer it can get.

- **An entry no longer gains header lines it never had when it is saved** (PRESS-0060)
  Saving an entry written without a Categories or Tags line added an
  empty one of each. Every imported entry would have gained two.

- **A file whose `Slug` header is not a legal slug is refused when it is read** (PRESS-0074)
  Only the file name and the header were compared, so a hand-created
  file agreeing with its own header opened as an entry the Store then
  refused to save.

- **Saving settings no longer overwrites a file written by a different version of Pressless** (PRESS-0001)
  The check that stops one version relabelling another version's settings
  file was stricter when reading than when writing, so a file Pressless
  refuses to open was one it would happily save over.

- **The dashboard stops trusting a clock that went backwards, keeps its cache out of the published folder, and reads a quiet week as zero** (PRESS-0056)
  A cache whose timestamp is in the future is refetched rather than treated
  as fresh for ever. The cache is refused a home inside the folder that gets
  published, so readership figures cannot end up on the public site. A week
  nobody read now reports zero instead of an error. And a property id that
  is not the numeric one is refused at the point it is entered, rather than
  becoming a puzzling failure from Google later.

- **The settings file is checked properly before Pressless acts on it** (PRESS-0066)
  A version written by another Pressless is no longer mistaken for one this
  build understands. A repository name carrying punctuation that would
  change what gets asked of GitHub is refused, while every real repository
  name still loads. A settings file too deeply nested to parse now gets a
  sentence rather than a crash, and a save that cannot get started no
  longer leaves a file handle open.

- **Publishing reports a server error honestly, waits out GitHub's real rate limits, and never leaves a half-fetched folder** (PRESS-0046)
  A server error answering the last step of a publish now says the outcome
  is unknown rather than claiming the site did not move. GitHub's main rate
  limit is waited out instead of being read as a rejected key, a slow-down
  with no interval waits the minute GitHub asks for, and a wait too long to
  sit through is reported rather than slept. Fetching the previous state
  puts nothing in the folder until every file has arrived.

- **An entry dated with a time zone is refused instead of being silently moved by hours.** (PRESS-0067)
  An entry file records the date and time you wrote at, with no time zone.
  Handing Pressless a date that carried one used to store the clock reading
  and drop the zone without saying so — which could put the entry hours
  away from when it was written, and near midnight give it a different
  published address.

  It now refuses that date and says what to do instead. A date with
  fractions of a second is still accepted, rounded down to the second, so
  saving with the current time goes on working.

- **An entry carrying a character that cannot be saved now says so, instead of showing an unexpected error.** (PRESS-0067)
  A few characters cannot be written to a text file at all. Pasting one
  into an entry used to reach the unexpected-error screen; it is now
  refused the way any other unsaveable entry is, with nothing written and
  the previous version of the entry untouched.

  Interrupting a save yourself is still reported as an interruption, not
  as a fault in your writing.

- **An older copy of Pressless can no longer quietly relabel a file a newer one wrote.** (PRESS-0053)
  Both the settings file and the credentials file carry a version number,
  and Pressless already refuses to READ one written by a newer version.
  It did not check when SAVING -- so an older copy would keep the newer
  copy's contents while stamping its own version on top, after which
  neither could read the file properly.

  This cannot happen yet, because there is only one version. Holding it
  now is what stops it happening the first time there are two.

- **Three more publishing failures now explain themselves instead of showing an unexpected error.** (PRESS-0073)
  A reply from GitHub missing a piece of information, a disk with no room
  left while fetching an older version of the site, and a file in the site
  folder that cannot be read. All three used to surface as an unexpected
  error; each now says what happened.

- **A leftover password-store setting on your machine no longer causes an unexpected-error screen during setup.** (PRESS-0050)
  Your system's password store is chosen by a small config file. If that
  file named a store that is no longer installed -- the ordinary state
  after removing one -- setup failed with an unexpected error instead of
  saying what went wrong.

- **A settings file with one damaged character now gives a clear message instead of crashing.** (PRESS-0049)
  If a single character in the settings file could not be read -- which
  happens when a file written on Windows is opened elsewhere -- Pressless
  crashed rather than telling you which file was at fault. It now names
  the file, both when opening it and when saving over it.

- **A line with a great many marks on it no longer crashes, and no longer crawls.** (PRESS-0054)
  Two ways an unusual line could go wrong. A line nesting marks
  thousands deep crashed outright, where the rule is that anything
  Pressless cannot make sense of is left as plain text. And a long line
  of unfinished marks got slower and slower the longer it was -- four
  thousand of them took over eight seconds.

  Both are fixed: deeply nested text falls back to plain text as it
  should, and that same line now takes about four hundredths of a
  second.

- **Typing a curly bracket inside coloured text no longer makes the colour vanish.** (PRESS-0054)
  Colour marks are written as {accent}like this{/}. If the words in
  between happened to contain a curly bracket of their own, Pressless
  lost track of where the colour ended -- and the whole line came out as
  plain text with the marks showing. Nothing warned you; the colour was
  just gone from the published page.

  Checked against your own writing: across every post in the archive,
  including the lines that contain curly brackets, this change alters
  nothing that was already correct.

- **An unusual field name in an entry can no longer overwrite the entry's title or scramble it.** (PRESS-0048)
  An entry file can carry extra labelled lines beyond the ones Pressless
  knows about, and it keeps them. But three kinds of label quietly broke
  the file.

  A label containing a colon was split in the wrong place when read back.
  A label with the same name as one Pressless already uses -- Title, for
  instance -- REPLACED the entry's real title and then vanished; if it
  was Slug, the file could not be opened again at all. And a label with a
  stray space in front of it, like " Title", was treated as a new one, so
  the entry lost its title and gained a second, empty title line.

  All three are now refused when saving, before anything is written, and
  a label with a stray space is read as the label it plainly is. Ordinary
  extra labels are still kept exactly as before.

- **Fetching part of the site with "/" now means the whole site, not nothing.** (PRESS-0069)
  Asking for a folder of "/" matched no file at all, and reported
  success -- so you got an empty result that looked like a completed
  fetch.

- **Branch names with unusual characters now work.** (PRESS-0069)
  A branch name containing a `#`, or letters outside the English
  alphabet, was put into the web address as-is. The `#` silently cut the
  address short and the accented letters made the request fail
  outright. Both are now encoded properly.

- **A missing branch is no longer reported as a missing repository.** (PRESS-0069)
  If GitHub said a branch or a file was not there, Pressless told you
  your repository setting pointed at nothing -- sending you to check a
  setting that was correct. It now says the repository is there and the
  thing inside it is not.

- **A reply that arrives cut short is reported as a connection failure, not a crash.** (PRESS-0040)
  A reply that arrived truncated or malformed slipped past the app's
  error handling and reached you as an unexpected-error screen. It is
  now treated as what it is -- no answer -- so the dashboard falls back
  to the numbers it already has, and a publish says plainly that it does
  not know the outcome.

- **A connection that goes quiet no longer leaves the app hanging forever.** (PRESS-0041)
  Every request now gives up after thirty seconds. Before this, a
  connection that was accepted and then never answered would wait
  indefinitely with nothing able to cancel it -- so the dashboard could
  not fall back to yesterday's numbers, and a publish could leave you
  never learning whether it went out.

- **An entry whose address is a name Windows reserves is refused everywhere, and a hand-renamed file suffix no longer hides an entry from half the app.** (PRESS-0067)
  Two more items of the same cluster. A handful of short names — con,
  nul, com1 and their kin — cannot be filenames on Windows, so an entry
  addressed that way saved on Linux and vanished on Windows. They are now
  refused on both, so an entry that saves on one machine saves on the
  other. Separately, the two ways the app looks for an entry disagreed
  about a file whose .txt had been renamed .TXT by hand; they now share
  one rule and cannot disagree.

- **Publishing an entry can no longer overwrite one that appears while the check is running, and a stray file cannot break a listing.** (PRESS-0067)
  Two items of a larger cluster. The refusal to overwrite is now made by
  the move itself rather than by a check taken beforehand, so a second
  copy of the app running at the same time cannot destroy an entry. A file
  named only ".txt" is no longer read as an entry with no name.

- **An entry saved with Windows line endings is rejected, and the message misstates the cause.** (PRESS-0047)
  An entry opened and saved in a Windows editor was refused with a
  message naming a blank line that was plainly there. Both spellings of
  the blank line ending the header are now read, and the body is handed
  back exactly as it was found.

- **Four atomic writers call os.replace with no fsync, so three specs promise durability the code does not have.** (PRESS-0039)
  Settings, Credentials, the Store and the Insights cache each renamed a
  temporary over the target without syncing it first, so a power loss
  could commit the rename before the data and leave an empty file. All
  four now write LF explicitly as well.

- **Five findings from the first whole-tree static-analysis sweep** (PRESS-0038)
  A dead case pattern in the pre-commit hook, a git blob hash that
  would refuse to run under a FIPS policy, a leftover test helper, a
  misspelling, and three lines over the project's own column limit.
  None changes what the app does.

- **The leak sweep searches every pattern on all three surfaces** (PRESS-0032)
  The history pass searched a subset, so a revision whose files
  carried only the analytics id or a private address was reported by
  no surface once the file itself was gone.

- **The Marks archive conformance test now runs instead of always skipping** (PRESS-0035)
  It resolved the sibling generator one directory too high, so the
  lookup failed and the test skipped with a message saying the
  generator was not on the machine. INV-5 had produced no result
  anywhere; it now runs and passes.

### Security

- **The leak sweep catches more ways the writer could be named** (PRESS-0119)
  The gate's sweep now matches the site's name with a separator in it,
  reads further patterns from a machine-local key that never enters the
  repository, and checks tag messages as well as commits. A checkout
  without the key says so on every run.

- **A failed read of the publishing key can no longer quote the store's own words** (PRESS-0100)
  When the operating system's password store fails, its own message can
  repeat what it was handling. Saving the key already guarded against
  that; reading it did not, so the store's text could reach an error
  report and the app's log. Both sides now name only the kind of fault.

- **A photograph's name is checked before it reaches the file system** (PRESS-0055)
  A name carrying a folder separator, a colon, a control character or `..`
  no longer forms a photograph mark; the line stays as the writer typed it.
  Marks hands that name straight to whatever looks the file up, so nothing
  further along could have caught it.

- **A shortcut left in your site folder is no longer published.** (PRESS-0069)
  Pressless publishes every file it finds in the site folder. If one of
  those was a shortcut pointing somewhere else on your computer,
  Pressless read what it pointed at and published that -- to a public
  site. Shortcuts are now skipped.

  Ordinary hidden files are still published, deliberately: .nojekyll is
  one, and the site needs it.

- **Fetching an older version of the site can no longer write files outside the folder you asked for.** (PRESS-0069)
  When Pressless fetches back a previous version, it takes the file
  names from GitHub's own listing. A specially crafted entry could name
  a path that climbs out of the folder you pointed it at. It is now
  checked before anything is written.

- **If your computer's password store fails oddly, its complaint can no longer quote the publishing key back.** (PRESS-0051)
  Pressless hands the key to your system's password store to save it. If
  that store then failed in an unusual way, its own complaint was copied
  into the error Pressless showed -- and the store had just been given
  the key, so its complaint could contain it.

  Pressless now records only what KIND of fault it was, never the store's
  own wording, and it no longer keeps the original fault attached
  underneath, where a crash report or the log would have printed it
  anyway.

- **The backup file holding your publishing key is now checked to be yours before it is read.** (PRESS-0085)
  Where your computer has no password store, Pressless keeps the key in
  a file of its own. It now refuses that file if it has been replaced by
  a shortcut to somewhere else, or if it belongs to another account on
  the machine -- so on a drive you share, nobody can swap in their own
  file and have Pressless use it.

  It deliberately does NOT refuse a file whose permissions look loose.
  That is the file you get when you carry your setup over from another
  machine, and refusing it would block the one case the fallback exists
  for.

  Two limits, stated rather than glossed: on a memory stick or an
  external drive formatted without ownership, every file looks like
  yours, so the ownership half cannot help there -- the shortcut check
  still does. And Windows offers neither check, where nothing writes
  this file in the first place.

- **The publishing key is no longer handed to a server the app was redirected to.** (PRESS-0052)
  If something on the network answered a request by pointing the app
  somewhere else, the app carried the key that can rewrite the whole
  site -- or the Google sign-in -- along to whoever answered. It now
  drops them whenever the redirect leads somewhere else, and keeps them
  when it stays in the same place, so an address that has simply moved
  still works.
