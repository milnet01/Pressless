"""The English screen words, as one table (PRESS-0242, PRESS-0467).

`ENGLISH` holds every word Pressless shows. A key is a dotted name grouped
by screen, never the English words, so rewording English changes no key.
`words` looks the table up and puts a language in front of it.

A word a page script reads lives under `script.`, once, and Python reads
that same key where it shows the word too. An entry holds words and the
markup its sentence needs, never a page's template, and names its gaps as
`{slot}`; a literal brace is written `{{`.

Two families come from their own sources: `country.<code>` from
`_flag_data.NAMES`, which scripts/make_flags.py goes on generating, and
`mark.<name>` and `mark.<name>.example` from `marks.MARKS`, whose `example`
stays the parse fixture. This module imports only those two modules.
"""

from __future__ import annotations

from pressless import _flag_data, marks

_WORDS: dict[str, str] = {
    # A failure's three parts (face.SENTENCES, with the parts that add to it):
    # failure.<module>.<Class>.what / .next / .link.
    "failure.again": (
        "Try again. If it keeps happening, send the details below to whoever helps you."
    ),
    "failure.paths.NotPackaged.what": "Pressless could not tell where it is running from.",
    "failure.paths.NotPackaged.next": "Start Pressless by double-clicking the file you downloaded.",
    "failure.paths.FolderUnusable.what": (
        "Pressless could not create or write its Pressless-data folder."
    ),
    "failure.paths.FolderUnusable.next": (
        "Move Pressless to a folder you can save files in, then start it again."
    ),
    "failure.store.StoreError.what": "Pressless could not use one of your files.",
    "failure.store.EntryNotFound.what": "Pressless could not find that entry.",
    "failure.store.EntryNotFound.next": "Go back to Journal and choose the entry again.",
    "failure.store.SlugInUse.what": (
        "Another entry already uses that address, so nothing was moved."
    ),
    "failure.store.SlugInUse.next": "Choose a different address and save again.",
    "failure.store.DanglingReply.what": (
        "A reply points at a comment that is not there, so nothing was saved."
    ),
    "failure.store.DanglingReply.next": "Send the details below to whoever helps you.",
    "failure.blocks.SectionRefused.what": "Pressless could not write that part of your page.",
    "failure.builder.BuildStopped.what": (
        "Pressless could not build your site from one of your files."
    ),
    "failure.builder.BuildStopped.next": (
        "Check the file named in the details below, then try again. If it keeps happening, "
        "send the details to whoever helps you."
    ),
    "failure.builder.SiteFolderUnusable.what": (
        "Pressless could not write the folder your site is built into."
    ),
    "failure.insights.InsightsError.what": "Google sent back an answer Pressless could not use.",
    "failure.insights.InsightsError.next": (
        "Try again later. If it keeps happening, send the details below to whoever helps you."
    ),
    "failure.insights.NotConfigured.what": "The visitor numbers are not set up.",
    "failure.insights.NotConfigured.next": (
        "Set up the dashboard in Settings if you want to see them."
    ),
    "failure.insights.Unreachable.what": "Pressless could not reach Google.",
    "failure.insights.Unreachable.next": "Check your internet connection and try again.",
    "failure.insights.Refused.what": "Google would not let Pressless read your visitor numbers.",
    "failure.insights.Refused.next": "Sign in to Google again from Settings.",
    "failure.insights.RateLimited.what": "Google asked Pressless to wait before asking again.",
    "failure.insights.RateLimited.next": "Try again later.",
    "failure.google_signin.Declined.what": (
        "You chose not to let Pressless read your visitor numbers."
    ),
    "failure.google_signin.Declined.next": "Sign in with Google from Settings whenever you like.",
    "failure.google_signin.Expired.what": "The sign-in with Google took too long.",
    "failure.google_signin.Expired.next": "Sign in with Google again from Settings.",
    "failure.credentials.NoStore.what": (
        "Pressless found nowhere safe on this computer to keep {secret}."
    ),
    "failure.credentials.NoStore.next": "Send the details below to whoever helps you.",
    "failure.credentials.NotStored.what": "Pressless does not have {secret} yet.",
    "failure.credentials.NotStored.next": "Enter it again in Settings.",
    "failure.credentials.CredentialError.what": (
        "Pressless could not safely reach {secret} in this computer's keyring."
    ),
    "failure.credentials.CredentialError.next": (
        "If your keyring is locked, unlock it and try again; otherwise enter it again in "
        "Settings. If this keeps happening, send the details below to whoever helps you."
    ),
    "failure.settings.NotSetUp.what": "Pressless is not set up yet.",
    "failure.settings.NotSetUp.next": "Go through setup first.",
    "failure.settings.SettingsError.what": "Pressless could not read or save its settings.",
    "failure.settings.SettingsError.next": (
        "Pressless changed nothing in them. Send the details below to whoever helps you."
    ),
    "failure.main.PortHeld.what": (
        "Pressless could not start on port {port}, which {name} asks for: another program "
        "is using it."
    ),
    "failure.main.PortHeld.next": "Close that program, or start Pressless without {name}.",
    "failure.publisher.PublishError.what": "GitHub answered in a way Pressless did not expect.",
    "failure.publisher.Unreachable.what": "Pressless could not reach GitHub.",
    "failure.publisher.Unreachable.next": "Check your internet connection and try again.",
    "failure.publisher.OutcomeUnknown.what": (
        "GitHub's answer did not say whether your site was updated."
    ),
    "failure.publisher.OutcomeUnknown.next": (
        "Check your internet connection and click Press to site again. Publishing again is "
        "safe and settles it."
    ),
    "failure.publisher.Refused.what": "GitHub would not accept your publishing key.",
    "failure.publisher.Refused.next": (
        "Enter your publishing key again in Settings, then try again."
    ),
    "failure.publisher.SignInRefused.what": "GitHub would not accept Pressless's sign-in.",
    "failure.publisher.SignInRefused.next": "Sign in to GitHub again in Settings, then try again.",
    "failure.publisher.SignInRefused.link": "Sign in to GitHub again",
    "failure.publisher.RepositoryMissing.what": "GitHub could not find your site's repository.",
    "failure.publisher.RepositoryMissing.next": (
        "Check the repository name in Settings, then click Press to site again."
    ),
    "failure.publisher.Conflict.what": (
        "Your site on GitHub changed while Pressless was publishing."
    ),
    "failure.publisher.Conflict.next": "Try again.",
    "failure.publisher.TooLarge.what": (
        "Something you are publishing is larger than GitHub accepts."
    ),
    "failure.publisher.TooLarge.next": (
        "If you added a large file, remove or shrink it. Then try again, and if it keeps "
        "happening, send the details below to whoever helps you."
    ),
    "failure.publisher.RateLimited.what": "GitHub asked Pressless to slow down.",
    "failure.publisher.RateLimited.next": "Wait a while, then try again.",
    "failure.publisher.NoPreviousState.what": (
        "There is no earlier version of your site to go back to."
    ),
    "failure.publisher.NoPreviousState.next": "Nothing needs undoing.",
    "failure.publisher.SiteFolderMissing.what": (
        "Pressless could not find the folder your site is built into."
    ),
    "failure.publisher.SiteFolderMissing.next": (
        "Build your site again, then click Press to site again. If it keeps happening, send "
        "the details below to whoever helps you."
    ),
    "failure.publisher.StrayFile.what": "Your site folder holds a file Pressless did not make.",
    "failure.publisher.StrayFile.next": (
        "Remove that file from your site folder, then click Press to site again."
    ),
    "failure.publisher.SiteWouldBeEmptied.what": (
        "Publishing now would empty your site, so Pressless stopped."
    ),
    "failure.publisher.SiteWouldBeEmptied.next": (
        "Build your site again, then click Press to site again."
    ),
    "failure.publisher.FetchNotWritten.what": (
        "Pressless could not save the earlier version of your site to this computer."
    ),
    "failure.publisher.FetchNotWritten.next": (
        "Free some space on this computer's drive, then try again."
    ),
    "failure.publisher.UnfetchablePath.what": (
        "The earlier version of your site names a file this computer cannot hold."
    ),
    "failure.publisher.UnfetchablePath.next": (
        "Rename the file named below on your site, publish, then try again."
    ),
    "failure.publisher.RepositoryMoved.what": (
        "GitHub says your site's repository has been renamed or moved."
    ),
    "failure.publisher.RepositoryMoved.next": (
        "Enter its new name in Settings, then click Press to site again."
    ),
    "failure.publisher.RemoteStateMissing.what": (
        "Something Pressless needed from GitHub was not there."
    ),
    "failure.publisher.RemoteStateMissing.next": "Try again.",
    # PRESS-0354: Netlify's own kind of each publishing failure.
    "failure.netlify.Unexpected.what": "Netlify answered in a way Pressless did not expect.",
    "failure.netlify.Unreachable.what": "Pressless could not reach Netlify.",
    "failure.netlify.OutcomeUnknown.what": (
        "Netlify's answer did not say whether your site was updated."
    ),
    "failure.netlify.NotAllowed.what": "Netlify would not let Pressless do that.",
    "failure.netlify.NotAllowed.next": (
        "Sign in to Netlify again in Settings with the account that owns the site, then "
        "try again."
    ),
    "failure.netlify.SignInAgain.what": "Netlify would not accept Pressless's sign-in.",
    "failure.netlify.SignInAgain.next": "Sign in to Netlify again, then try again.",
    "failure.netlify.SignInAgain.link": "Sign in to Netlify again",
    "failure.netlify.RateLimited.what": "Netlify asked Pressless to slow down.",
    "failure.netlify.Missing.what": "Something Pressless needed from Netlify was not there.",
    "failure.netlify.NoEarlier.what": (
        "Netlify holds no earlier version of your site that Pressless can go back to."
    ),
    "failure.netlify.PreviousGone.what": "Netlify no longer keeps the earlier version.",
    "failure.netlify.PreviousGone.next": (
        "Nothing was changed. Netlify keeps earlier versions for 30 days."
    ),
    "failure.netlify.UnsendablePath.what": (
        "A file in your site has a #, a ? or an unusual character in its name, which "
        "Netlify cannot be sent."
    ),
    "failure.netlify.UnsendablePath.next": (
        "Rename the file named in the details below, then click Press to site again."
    ),
    "failure.netlify.DeployFailed.what": "Netlify refused the publish.",
    "failure.netlify.NameTaken.what": "That name is taken on Netlify.",
    "failure.netlify.NameTaken.next": "Choose another name.",
    "failure.netlify.SitePrivate.what": (
        "Netlify is keeping your site private, so Pressless cannot read the earlier version "
        "to go back to."
    ),
    "failure.netlify.SitePrivate.next": (
        "Nothing was changed. To make the site public, open it on Netlify, then Site "
        "configuration, then Access & security, then Visitor access. Then try again."
    ),
    "failure.netlify_signin.PortTaken.what": (
        "Another program is using the port Netlify returns to."
    ),
    "failure.netlify_signin.PortTaken.next": (
        "Close that program, or wait a minute, then press Next to try again."
    ),
    "failure.netlify_signin.NotFinished.what": "Sign-in was not finished.",
    "failure.netlify_signin.NotFinished.next": "Press Next to try again.",
    "failure.github_signin.Pending.what": "GitHub has not heard from you yet.",
    "failure.github_signin.Pending.next": (
        "Type the code on GitHub's page, click Authorize, then try again."
    ),
    "failure.github_signin.Expired.what": "The code for signing in to GitHub ran out.",
    "failure.github_signin.Expired.next": "Sign in to GitHub again from Settings.",
    "failure.github_signin.Declined.what": "The sign-in was cancelled on GitHub.",
    "failure.github_signin.Declined.next": (
        "Sign in to GitHub again from Settings whenever you like."
    ),
    "failure.github_signin.SignedOut.what": "GitHub has signed Pressless out.",
    "failure.github_signin.SignedOut.next": "Sign in to GitHub again in Settings, then try again.",
    "failure.github_signin.SignedOut.link": "Sign in to GitHub again",
    "failure.face.FolderNotOpened.what": "Pressless could not open the folder.",
    "failure.face.FolderNotOpened.next": (
        "Use Copy location instead, and paste it into your file manager."
    ),
    "failure.sendlog.LogNotSent.what": "Your log was not sent.",
    "failure.sendlog.LogNotSent.next": (
        "Check that this computer is online, then try again in a few minutes."
    ),
    "failure.face.NoRoom.what": (
        "This computer's drive has too little free space to take that file."
    ),
    "failure.face.NoRoom.next": (
        "Free some space on this computer's drive, then send the file again."
    ),
    "failure.shortcuts.ShortcutError.what": (
        "Pressless could not change its shortcut in the menu or on the desktop."
    ),
    "failure.publishing.NothingToPublish.what": (
        "Publishing now would leave your site with no entries, so Pressless stopped."
    ),
    "failure.publishing.NothingToPublish.next": (
        "Publish an entry first, or click Turn the journal off on the Journal screen. If entries "
        "of yours have gone missing, send the details below to whoever helps you."
    ),
    "failure.publishing.JournalOff.what": (
        "Your journal is off, so entries are not on your site. This entry is still saved as a "
        "draft."
    ),
    "failure.publishing.JournalOff.next": (
        "Turn the journal on from the Journal screen, then publish this entry again."
    ),
    "failure.publishing.KeptFolderBuilt.what": (
        "Your site now makes {folder}, and Settings keeps {folder} on GitHub as it is, "
        "so publishing would leave your new files out."
    ),
    "failure.publishing.KeptFolderBuilt.next": (
        "Rename or move {folder} in your repository on GitHub, then save the "
        "Settings page again and publish."
    ),
    "failure.publishing.TakeoverOwed.what": (
        "Your site is still built by GitHub Actions, so nothing was published."
    ),
    "failure.publishing.TakeoverOwed.next": (
        "Follow the link below to switch it to Pressless. You are told what changes first."
    ),
    "failure.publishing.WouldReplaceASite.what": (
        "Your GitHub repository already holds a website, and publishing your starter site "
        "would replace it, so Pressless stopped."
    ),
    "failure.publishing.WouldReplaceASite.next": (
        "If you mean to replace it, choose Replace the site on GitHub below, then publish "
        "again."
    ),
    "failure.editor.ChangedElsewhere.what": (
        "This entry was changed in another window or outside Pressless, so Pressless did not "
        "save over it."
    ),
    "failure.editor.ChangedElsewhere.next": (
        "Copy anything you typed since, then open the entry again from Journal."
    ),
    "failure.editor.TooManyCopies.what": (
        "More than one draft holds unpublished changes to this entry, so Pressless did not "
        "open it."
    ),
    "failure.editor.TooManyCopies.next": (
        "Open your Pressless-data folder, keep one of those drafts, and move the others out of "
        "the drafts folder."
    ),
    "failure.photographs.NotAPhotograph.what": (
        "That file is not a picture Pressless can put on your site, so it was not added."
    ),
    "failure.photographs.NotAPhotograph.next": (
        "Choose a JPEG, PNG, WebP, GIF, AVIF or JPEG XL photograph."
    ),
    "failure.jpegxl.NotInstalled.what": "This is a JPEG XL photograph.",
    "failure.jpegxl.NotInstalled.next": "Add JPEG XL support from Settings first.",
    "failure.files.NotAllowed.what": (
        "That file is not a kind Pressless can put on your site, or its name does not match"
        " what is inside it, so it was not added."
    ),
    "failure.files.NotAllowed.next": (
        "Choose an MP3, Ogg, WAV, M4A, MP4, WebM, PDF, ZIP or plain-text file, named with"
        " the ending its kind has."
    ),
    "failure.files.TooLarge.what": (
        "That file is larger than {mib} MiB (about {mb} MB), so it was not added."
    ),
    "failure.files.TooLarge.next": (
        "Make the file smaller, or put it somewhere else and type its address instead."
    ),
    "failure.sitefile.Refused.what": "Pressless could not open that file as a site.",
    "failure.sitefile.Refused.next": "Choose a file Pressless saved, and open it again.",
    "failure.pressless_import.ImportStopped.what": (
        "Pressless could not bring your site in."
    ),
    "failure.pressless_import.ImportStopped.next": (
        "The details below say why. If it keeps happening, send them to whoever helps you."
    ),
    # PRESS-0337 § 4.7: a refusal whose own hint is the words.
    "failure.editor.AddressRefused.what": "{hint}",
    "failure.editor.AddressRefused.next": "Choose another address, or keep the one it has.",
    "failure.page_editor.NameRefused.what": "{hint}",
    "failure.page_editor.NameRefused.next": "Choose another name, or leave the page as it is.",
    "failure.files_screen.FileInUse.what": (
        "That file is used on {pages}, so it was not removed."
    ),
    "failure.files_screen.FileInUse.next": (
        "Take it out of those pages first, publishing or discarding any page still being"
        " edited, then remove it."
    ),
    "failure.manual.ManualMissing.what": (
        "Pressless could not find its manual, so this copy of Pressless may be damaged."
    ),
    "failure.manual.ManualMissing.next": (
        "Everything else still works. Download Pressless again to get the manual back."
    ),
    "failure.look.LookUnreadable.what": (
        "Pressless could not read the settings your site's look is made from, so it"
        " changed nothing."
    ),
    "failure.look.LookUnreadable.next": (
        "Your site keeps its current look. If look/choices.json in Pressless's own folder was"
        " edited by hand, put the earlier copy back from the bin."
    ),
    "failure.look_screen.LookRefused.what": (
        "One of the look's choices is not one Pressless offers, so nothing was saved."
    ),
    "failure.look_screen.LookRefused.next": "Open the Look screen again and choose once more.",
    "failure.editor.BlocksUnreadable.what": (
        "Not saved: Pressless could not keep your entry's paragraphs as you left them."
    ),
    "failure.editor.BlocksUnreadable.next": (
        "Open this entry again to carry on, or use Show me the marks."
    ),
    "failure.marks.Unwritable.what": (
        "Not saved: Pressless cannot keep that styling in your entry's marks."
    ),
    "failure.marks.Unwritable.next": (
        "Take the styling off those words, or use Show me the marks to see them."
    ),
    "failure.page_editor.SectionsUnreadable.what": (
        "Not saved: Pressless could not keep your page's sections as you left them."
    ),
    "failure.page_editor.SectionsUnreadable.next": (
        "Open this page again to carry on, or use Show me the code."
    ),
    "failure.menu.Unusual.what": "Pressless does not edit a menu laid out like yours.",
    "failure.menu.Unusual.next": "Change the link in the Navigation's code.",
    "failure.menu.Refused.what": (
        "Not saved: Pressless could not keep your menu's links as you left them."
    ),
    "failure.menu.Refused.next": "Open the menu again to carry on, or use Show me the code.",
    "failure.undo.NothingToUndo.what": "Pressless cannot undo your very first publish.",
    "failure.undo.NothingToUndo.next": "There is no earlier version of your site to go back to.",
    "failure.undo.FetchAreaInUse.what": (
        "Pressless could not clear its own working folder, so it changed nothing."
    ),
    "failure.undo.FetchAreaInUse.next": (
        "Another program may have a file open in Pressless's own folder. Close it, then try"
        " again."
    ),
    "failure.takein.TakeInStopped.what": (
        "Pressless already holds a site on this computer, so it did not copy this one in."
    ),
    "failure.takein.TakeInStopped.next": (
        "Nothing was changed. Open that site from Sites, or set this one up in a new folder."
    ),
    "failure.installer.UpdateError.what": "Pressless could not update itself.",
    "failure.installer.UpdateError.next": "Keep using this version, and try again later.",
    "failure.updater.DownloadFailed.what": "Pressless could not download the new version.",
    "failure.updater.DownloadFailed.next": (
        "Check your internet connection and click Update now again."
    ),
    "failure.updater.DiskFull.what": (
        "There is not enough room on this computer to download the new version."
    ),
    "failure.updater.DiskFull.next": (
        "Free some space on this computer, then click Update now again."
    ),
    "failure.updater.NotWritable.what": (
        "Pressless cannot save the new version, because it may not change"
        " the folder it runs from."
    ),
    "failure.updater.NotWritable.next": (
        "Ask whoever looks after this computer to let you change that folder,"
        " then click Update now again."
    ),
    "failure.updater.DownloadEndedEarly.what": "The download stopped before it finished.",
    "failure.updater.DownloadEndedEarly.next": "Click Update now again.",
    "failure.updater.UpdateRejected.what": (
        "The download did not prove it came from Pressless, so nothing was installed."
    ),
    "failure.updater.UpdateRejected.next": (
        "Keep using this version, and send the details below to whoever helps you."
    ),
    "failure.installer.InstallFailed.what": (
        "Pressless could not put the new version in place. This version is still installed."
    ),
    "failure.installer.InstallFailed.next": (
        "Try again later. If it keeps happening, send the details below to whoever helps you."
    ),
    # A failure no entry above names (face.sentence_for).
    "failure.unforeseen.what": "Something went wrong that Pressless did not expect.",
    "failure.unforeseen.next": "Try again, and send the details below to whoever helps you.",
    # What a credential sentence says where the Face named no secret.
    "failure.unnamed_secret": "that secret",
    # Every failure's Show details.
    "failure.show_details": "Show details",
    "failure.log": (
        "The log is {log}, and the older part of it {old}, in the Pressless-data folder, "
        "beside the program."
    ),
    "failure.copy_location": "Copy location",
    "failure.open_folder": "Open folder",
    # A notice's next step, and what a failure or notice means for the site.
    "notice.next": "Nothing was lost. Send this to whoever helps you if you did not expect it.",
    # Notices: a StoreNotice or SettingsNotice carries its key and slots.
    "notice.undo.look_kept": (
        "The look in the state you went back to could not be read, so your site keeps"
        " its current look; everything else was brought back"
    ),
    "notice.store.twin": (
        "{twin} names the same entry as {target} and is not the file Pressless reads; after "
        "this move the folder holds both, and {twin} can only be reached by renaming it"
    ),
    "notice.store.passed_over": "{file} was passed over: {reason}",
    "notice.store.not_private": (
        "{file} could not be made private: this filesystem granted mode {mode} rather than "
        "owner-only, so others with an account on this machine can read it"
    ),
    "notice.settings.not_private": (
        "the settings file could not be made private: this filesystem granted mode {mode} "
        "rather than owner-only, so others with an account on this machine can read it"
    ),
    "notice.editor.left_out.categories": (
        "“{name}” was left out of the categories: Pressless cannot make it part of "
        "a web address. Give it another name."
    ),
    "notice.editor.left_out.tags": (
        "“{name}” was left out of the tags: Pressless cannot make it part of a web "
        "address. Give it another name."
    ),
    "notice.publishing.starter_kept": (
        "Pressless could not note that your starter site is now published, so your next "
        "publish will ask once more before it replaces a site."
    ),
    "notice.publishing.takeover_kept": (
        "Pressless could not note that the change away from GitHub Actions is done, so "
        "your next publish sends you back to it. Press it there once more to finish."
    ),
    "notice.publishing.import_kept": (
        "Pressless could not note that your site is now published, so Finish setting up "
        "still lists putting it on the web until your next publish."
    ),
    # "A waiting draft", not "the draft of your changes": a copy of a demoted
    # entry bins two drafts, and a failure between them leaves the OLD one
    # (PRESS-0162).
    "notice.publishing.kept_copy": (
        "A waiting draft from this publish was left in place after publishing. You can throw "
        "it away."
    ),
    # After an unknown outcome the move stands, so the published entry already
    # holds the copy's changes and throwing the copy away loses nothing
    # (PRESS-0013 § 4.3, PRESS-0147).
    "notice.publishing.kept_copy_unknown": (
        "Pressless cannot tell whether your changes were published, and a waiting draft from "
        "this publish was left in place. You can throw it away."
    ),
    "notice.page_editor.kept_copy": (
        "Your changes were published, but their waiting copy was left in place. You can throw "
        "it away."
    ),
    # After an unknown outcome the live file already holds the changes
    # (PRESS-0014 § 4.7), so throwing the copy away loses nothing either way
    # (PRESS-0144).
    "notice.page_editor.kept_copy_unknown": (
        "Pressless cannot tell whether your changes were published, and their waiting copy "
        "was left in place. You can throw it away."
    ),
    "notice.look_screen.kept": (
        "Your look was published, but its waiting copy was left in place. You can bin it."
    ),
    "notice.look_screen.kept_unknown": (
        "Pressless cannot tell whether your look was published, and its waiting copy was "
        "left in place. You can bin it."
    ),
    "site.unchanged": "Your site has not changed.",
    "site.unknown": "Pressless cannot tell whether your site changed.",
    "site.updated": "Your site has been updated.",
    # The press row's lines (PRESS-0235 § 4.3): Python and the scripts read
    # these same keys.
    "script.press.publishing": "Publishing… this can take a few minutes the first time.",
    # PRESS-0434: the note every press shows at once, and a slow screen after a moment.
    "script.working": "Working on it… this can take a few minutes. Keep this page open.",
    "script.opening": "Opening…",
    # PRESS-0435: what a long job is doing, and how far it has got.
    "progress.line": "{what}: {parts}.",
    "progress.bare": "{what}.",
    "progress.of": "{done} of {total} files",
    "progress.so_far": "{done} files so far",
    "progress.size_of": "{size} of {whole}",
    "progress.downloading": "Downloading your site",
    "progress.sending": "Sending your site to GitHub",
    "progress.sending.netlify": "Sending your site to Netlify",
    "progress.building": "Building your pages",
    "progress.checking": "Checking which files have changed",
    "progress.bringing": "Bringing your site in",
    "progress.updating": "Downloading the new version",
    "progress.photographs": "Making your photographs ready for the web",
    "progress.packing": "Packing the site file",
    "progress.unpacking": "Unpacking the site file",
    "progress.waiting": "Pressless has used up its allowance for now; carrying on in {left}.",
    # The box before a press (pressing.py, PRESS-0345).
    "script.press.checking": "Checking what will change on your site…",
    "script.plan.title": "Before your site changes",
    "publishing.allowance_one": (
        "Published to Netlify {count} time in the last 30 days. The free plan allows about "
        "20 publishes a month across your whole account, fewer when your site is busy."
    ),
    "publishing.allowance": (
        "Published to Netlify {count} times in the last 30 days. The free plan allows about "
        "20 publishes a month across your whole account, fewer when your site is busy."
    ),
    "publishing.allowance.warning": (
        "If the allowance runs out, Netlify takes every site on the account offline until "
        "next month."
    ),
    "publishing.allowance.unknown": (
        "Pressless could not ask Netlify how many publishes are left."
    ),
    # PRESS-0503: where Netlify keeps the site from its visitors.
    "publishing.private": (
        "Netlify is keeping this site private, so visitors see a sign-in or password page "
        "instead of it. To make it public, open the site on Netlify, then Site "
        "configuration, then Access & security, then Visitor access."
    ),
    "script.plan.pages": "These pages will change:",
    "script.plan.added_one": "{count} other file will be added or changed.",
    "script.plan.added": "{count} other files will be added or changed.",
    "script.plan.removed_one": "{count} file will be removed.",
    "script.plan.removed": "{count} files will be removed.",
    "script.plan.nothing": "Nothing on your site would change.",
    "script.plan.go": "Publish now",
    "script.plan.wait": "Not yet",
    # PRESS-0337 § 4.6: the same box, when the AI helper asks.
    "script.assistant.title": "Your AI helper asks to change your site",
    "script.assistant.go": "Yes, do it",
    "script.assistant.wait": "Not yet",
    # The press row's lines again (PRESS-0235 § 4.3).
    "script.press.undoing": "Putting your site back… this can take a few minutes.",
    "script.press.published": "Published. Your site shows it within a few minutes.",
    "script.press.not_published": "Not published. The reason is below.",
    "script.press.undone": "Your site was put back.",
    "script.press.not_undone": "Your site was not put back. The reason is below.",
    # PRESS-0235 decision 5: a page that can no longer ask stops asking.
    "script.press.unreachable": (
        "Pressless could not reach itself, so this page cannot tell how the press ended. "
        "Check Pressless is still running."
    ),
    # The Face's frame, on every screen.
    "face.running": "Pressless is running.",
    "face.view_site": "View your site",
    "face.your_site": "Your site",  # the first screen (PRESS-0353)
    "face.pages": "Pages",
    "face.journal": "Journal",
    "face.visitors": "Visitors",
    "face.settings": "Settings",
    "face.sites": "Sites",
    "face.look": "Look",
    "face.files": "Files",
    "face.report": "Suggest or report a problem",
    "face.usage": "Usage reports",
    "face.about": "About",
    "face.more": "More",
    "face.help": "Help",
    "face.after_setup": "Ready once setup is finished",  # a locked top-bar link
    "face.message.ok": "OK",  # the message box's button (face.message_box)
    "script.message.ok": "OK",  # the same button on a box a script makes (presslessFailed)
    # The editor, and the Pages and Journal screens (editor.py).
    "editor.journal.on": (
        "Your journal is on: each published entry has a page of its own on your site, and "
        "your journal lists them, newest first."
    ),
    "editor.journal.on_published": (
        "Turning it off takes your published entries off your site at your next publish; "
        "turning it on again brings them back."
    ),
    "editor.journal.turn_off": "Turn the journal off",
    "editor.journal.off": (
        "Your journal is off. A journal is the dated part of a site, like a blog: each entry "
        "gets a page of its own, and the journal lists them, newest first. While it is off, "
        "your entries stay here and are not on your site. If your menu links to the journal, "
        "that link stays until you remove it from the header or navigation on the Pages screen."
    ),
    "editor.journal.turn_on": "Turn the journal on",
    "editor.journal.kept_off": (
        "These entries are kept here, and are not on your site while the journal is off."
    ),
    # Your site, the first screen (overview.py, PRESS-0353).
    "overview.publish": "Publish",
    "overview.parts": "Menu, header and footer",
    "overview.parts.none": "Not set up yet.",
    "overview.open_pages": "Open your pages",
    "overview.open_journal": "Open your journal",
    "overview.open_look": "Change the look",
    "overview.open_files": "Open your files",
    "overview.open_visitors": "See who is reading",
    "overview.journal.figures": "{published} on your site, {drafts}.",
    "overview.drafts.one": "{count} draft",
    "overview.drafts.many": "{count} drafts",
    "overview.journal.off": "Off.",
    "overview.files.one": "{count} file.",
    "overview.files.many": "{count} files.",
    "overview.visitors.not_set_up": "Not set up yet.",
    "overview.visitors.none_yet": "No figures yet.",
    "overview.visitors.read": "{people} read your site in {window}.",
    "overview.waiting.one": (
        "{count} change is not on your site yet: {kinds}. It goes out from its own Press to site."
    ),
    "overview.waiting.many": (
        "{count} changes are not on your site yet: {kinds}. Each goes out from its own "
        "Press to site."
    ),
    # PRESS-0366: Publish's answer where it would change nothing but changes wait.
    "overview.publish.nothing.one": (
        "Nothing on your site would change. {count} change is not on it yet: {kinds}. "
        "It goes out from its own Press to site, not from Publish."
    ),
    "overview.publish.nothing.many": (
        "Nothing on your site would change. {count} changes are not on it yet: {kinds}. "
        "Each goes out from its own Press to site, not from Publish."
    ),
    "overview.waiting.pages.one": "{count} page",
    "overview.waiting.pages.many": "{count} pages",
    "overview.waiting.parts.one": "{count} part of every page",
    "overview.waiting.parts.many": "{count} parts of every page",
    "overview.waiting.entries.one": "{count} journal entry",
    "overview.waiting.entries.many": "{count} journal entries",
    "overview.waiting.look": "the look",
    # The editor's site line and lists (editor.py).
    "editor.site_line.unnamed": "Your site",
    "editor.site_line": "Editing <b>{name}</b> at {address}",
    "editor.list.pages_unreadable": "Pressless cannot open your pages folder.",
    "editor.list.changed": "changes not on your site yet",
    "editor.list.undone": "taken off your site by Undo",
    "editor.list.later_changes": "your later changes",
    "editor.list.untitled": "untitled",
    "editor.list.unreadable": "Pressless cannot open this file",
    "editor.list.none": "None yet.",
    "editor.list.new": "New entry",
    "editor.list.drafts": "Drafts",
    "editor.list.on_site": "On your site",
    "editor.list.pages": "Your pages",
    # The finish-setting-up list on Your site (checklist.py, PRESS-0344).
    "checklist.title": "Finish setting up",
    "checklist.count": "{done} of {total} done.",
    "checklist.describe": "Describe your site in a line",
    "checklist.icon": "Choose your site's icon",
    "checklist.home": "Make the Home page your own",
    "checklist.menu": "Set up the menu",
    "checklist.publish": "Put your site on the web",
    "checklist.done": "Done",
    "checklist.to_do": "Still to do",
    # The editor again (editor.py): its lists, then the entry screen.
    "editor.list.parts": "Parts of every page",
    "editor.list.parts_note": "A change to one of these shows on every page of your site.",
    "editor.list.carry_on": "Carry on with:",
    "editor.list.blank": "A blank entry",
    "editor.list.start_from": "Start from",
    "editor.pages.home": "Home",
    "editor.pages.header": "Header",
    "editor.pages.footer": "Footer",
    "editor.pages.navigation": "Navigation",
    "editor.title": "Title",
    "editor.categories": "Categories",
    "editor.tags": "Tags",
    "editor.address": "Address",
    "editor.change_address": "Change address",
    "editor.press": "Press to site",
    "editor.undo": "Undo the last press",
    "editor.add_photograph": "Add a photograph",
    "editor.throw_draft": "Throw this draft away",
    "editor.proof_title": "Proof (preview)",
    "editor.bin_proof": "Bin this proof",
    "editor.standing.published": (
        "This entry is on your site. Your changes stay on this computer until you publish it."
    ),
    "editor.standing.waiting": "These changes are not on your site yet.",
    "editor.standing.draft": "A draft. It is not on your site.",
    "editor.hint.gone": "This entry is not there any more.",
    "editor.hint.proof": "A proof's address cannot be changed.",
    "editor.hint.proof_waiting": (
        "Press your changes to your site, or bin this proof, then change the address."
    ),
    "editor.hint.bad_address": "An address uses only the letters a to z, the digits 0 to 9 and -.",
    "editor.hint.taken": "Another entry already uses that address.",
    "editor.hint.forwarded": "Another entry's old address forwards from there.",
    "script.standing.on_site": "On your site",
    "script.standing.changes": "Changes not published yet",
    "script.standing.off_site": "Not on your site yet",
    "script.undo.back": "Back to Your site",
    "script.undo.unreachable": "Pressless could not reach itself. Your site was not changed.",
    "script.sendlog.unreachable": "Pressless could not reach itself. Your log was not sent.",
    "script.editor.throw_entry": "Throw this entry away",
    "script.editor.not_saved": "Not saved",
    "script.editor.missing_one": (
        "Missing photograph: {names}. Add it with Add a photograph, or fix its name, before "
        "you press."
    ),
    "script.editor.missing_many": (
        "Missing photographs: {names}. Add each with Add a photograph, or fix the names, "
        "before you press."
    ),
    "script.editor.missing_file_one": (
        "Missing file: {names}. Upload it in a page's video, music or download section, or"
        " fix its name, before you press."
    ),
    "script.editor.missing_file_many": (
        "Missing files: {names}. Upload each in a page's video, music or download section,"
        " or fix the names, before you press."
    ),
    "script.editor.saving": "Saving",
    "script.editor.saved": "Saved",
    # The Look screen's warnings (look_screen.py), worded there and by its script.
    "script.look.warning": (
        "Hard to read in {scheme}: {text} on {background} is {ratio}:1, under 4.5:1."
    ),
    "script.look.light": "Light",
    "script.look.dark": "Dark",
    "script.look.no_preview": (
        "The preview could not show your last change. Your choices are still here; Save keeps"
        " them."
    ),
    "script.editor.adding_photograph": "Adding the photograph\u2026",
    "script.editor.adding_file": "Adding the file\u2026",
    "script.editor.photograph_added": "Added {name}.",
    "script.editor.confirm_address": (
        "Change this entry's address? It moves now in your Pressless-data folder, and on "
        "your site the next time you press to site. Links to the old address will still "
        "reach it."
    ),
    "script.editor.confirm_throw_entry": (
        "Throw this entry away? It moves to the bin in your Pressless-data folder now, and "
        "leaves your site the next time you press to site. Undo the last press can bring it "
        "back after that."
    ),
    "script.editor.confirm_throw_draft": (
        "Throw this draft away? It moves to the bin in your Pressless-data folder."
    ),
    # The fixed pages and the furniture (page_editor.py).
    "notice.page_editor.stray": (
        "The text you put between the header or footer markers will be replaced from the one "
        "Header or Footer when your site is built. Edit the Header or Footer instead."
    ),
    "page_editor.show_code": "Show me the code",
    # The entry's visual view (PRESS-0346).
    "editor.show_marks": "Show me the marks",
    "editor.show_visual": "View editor",
    "editor.panel.title": "This section",
    "editor.panel.add": "Add:",
    "editor.panel.add_button": "Add",
    "editor.panel.bold": "Bold",
    "editor.panel.italic": "Italic",
    "editor.panel.link": "Link",
    "editor.panel.caption": "Caption, if any",
    "editor.panel.move_up": "Move up",
    "editor.panel.move_down": "Move down",
    "editor.panel.remove": "Remove",
    "editor.panel.colour.accent": "Your site's highlight",
    "editor.panel.colour.muted": "Your site's quieter ink",
    "editor.panel.colour.picked": "Any colour:",
    "editor.panel.colour.use": "Use this colour",
    "editor.panel.photograph": "Photograph",
    "editor.panel.choose": "Choose a photograph",
    "editor.panel.marks": "Its marks",
    "editor.panel.marks_note": (
        "This part uses marks the page cannot show as you type, such as rainbow letters "
        "or a number of years worked out for you. Change its marks here."
    ),
    "script.entry.kind.paragraph": "Paragraph",
    "script.entry.kind.photo": "Photograph",
    "script.entry.kind.quote": "Quotation",
    "script.entry.nothing": "Click a paragraph, photograph or quotation to change it.",
    "script.entry.below": "It goes below the part you picked.",
    "script.entry.end": "It goes at the end of your entry.",
    "script.entry.unpaired": (
        "Pressless could not find your entry's paragraphs on the page, so it shows the "
        "marks instead."
    ),
    "script.entry.link_refused": (
        "A link in an entry needs an address that starts with https:// or http://."
    ),
    # The page editor again (page_editor.py): its view switch, and the parts it
    # opens as code.
    "page_editor.show_visual": "View editor",
    "notice.page_editor.furniture_code_only": (
        "Pressless cannot find where this part of your site starts and ends, so it opens "
        "as code."
    ),
    "notice.page_editor.menu_code_only": (
        "Pressless edits a menu that is one list of links. Yours is laid out another way, "
        "so it opens as code."
    ),
    "notice.page_editor.code_only": (
        "Pressless cannot find the main part of this page to edit on the page, so it opens "
        "as code."
    ),
    # The visual view's side panel (PRESS-0260 § 4.3).
    "page_editor.panel.title": "This section",
    "page_editor.panel.bold": "Bold",
    "page_editor.panel.italic": "Italic",
    "page_editor.panel.link": "Link",
    "page_editor.panel.level": "Heading size, 1 the largest",
    "page_editor.panel.photograph": "A photograph you have, or an address",
    "page_editor.panel.address": "Address",
    # PRESS-0481: a YouTube video's frame title, in the site's language.
    "page_editor.video_title": "YouTube video",
    "page_editor.panel.add_file": "Upload a file",
    "page_editor.panel.alt": "Words that describe it",
    "page_editor.panel.caption": "Caption, if any",
    "page_editor.panel.label": "Words on it",
    "page_editor.panel.add_picture": "Add a picture",
    "page_editor.panel.add_question": "Add a question",
    "page_editor.panel.ends": "When it ends",
    "page_editor.panel.columns": "How many columns",
    "page_editor.panel.add_to_column": "Add to column {number}",
    "page_editor.panel.code": "Its code",
    "page_editor.panel.style_note": (
        "It styles the whole page it is on, or every page from the header or footer. "
        "Pictures and fonts from other websites show on your published site, not here."),
    "page_editor.panel.add": "Add:",
    "page_editor.panel.add_button": "Add",
    "page_editor.panel.move_up": "Move up",
    "page_editor.panel.move_down": "Move down",
    "page_editor.panel.remove": "Remove",
    "page_editor.panel.move_to": "Move to",
    "page_editor.panel.move": "Move",
    "page_editor.menu.title": "The menu's links",
    "page_editor.menu.words": "Words",
    "page_editor.menu.address": "Goes to",
    "page_editor.menu.add": "Add a link",
    "page_editor.drag": "Drag",
    "script.visual.file_too_large": (
        "That file is larger than {mib} MiB (about {mb} MB), so it was not sent."
    ),
    "script.visual.nothing": "Click a heading, paragraph or any section on the page to change it.",
    "script.visual.picked": "Changing: {kind}",
    "script.visual.below": "It goes below the section you picked.",
    "script.visual.end": "It goes at the end of the page.",
    "script.visual.needs_address": "Type its address first.",
    "script.visual.fewer_columns": "Move or remove what is in the last column first.",
    "script.visual.move.column": "Column {number}",
    "script.visual.move.below": "Below the columns",
    "script.visual.move.nowhere": "No other place",
    "script.visual.ask_link": "The address to link to:",
    "script.visual.link_refused": (
        "A link cannot go to that address. Use one that starts with https://, http:// "
        "or mailto:."
    ),
    "script.visual.caption_linked": (
        "This caption holds a link. Change it in the code view, so the link is kept."
    ),
    "script.visual.kind.text": "Paragraph",
    "script.visual.kind.heading": "Heading",
    "script.visual.kind.picture": "Picture",
    "script.visual.kind.pictures": "Row of pictures",
    "script.visual.kind.button": "Button",
    "script.visual.kind.video": "Video",
    "script.visual.kind.music": "Music",
    "script.visual.kind.download": "Download",
    "script.visual.kind.columns": "Columns",
    "script.visual.kind.code": "Code",
    "script.visual.kind.slideshow": "Picture slideshow",
    "script.visual.kind.questions": "Questions that fold open",
    "script.visual.kind.enlarge": "Picture that enlarges",
    "script.visual.kind.top": "Back to top",
    "script.visual.kind.countdown": "Countdown",
    "script.visual.kind.script": "Your own script",
    "script.visual.kind.style": "Your own CSS",
    "script.visual.top_label": "Back to top",
    "page_editor.newest": "Your newest entry",
    "page_editor.show_on": "Show it on:",
    "page_editor.standing": "Your changes stay on this computer until you publish this page.",
    # Adding, removing and renaming a page (PRESS-0195).
    "page_editor.rename": "Rename this page",
    "page_editor.remove": "Remove this page",
    "editor.list.page_name": "Page name",
    "editor.list.new_page": "New page",
    "starter.new_page.words": "Write this page's words here.",
    "page_hint.empty": "Give the page a name with at least one letter or number in it.",
    "page_hint.taken": "You already have a page with that name.",
    "page_hint.forwarded": (
        "A renamed page's old address forwards from there. Choose another name."
    ),
    "page_hint.unusable": "That name cannot be a page's address. Choose another name.",
    # PRESS-0423: a Home page and a menu for a site that holds neither.
    "editor.list.add_home": "Add a Home page",
    "editor.list.add_menu": "Add a menu",
    "page_hint.menu_empty": (
        "The menu links the pages on your site. Make a page and press it to your site, "
        "then add the menu."
    ),
    "page_hint.home": "The homepage cannot be removed or renamed.",
    "page_hint.not_on_site": (
        "This page is not on your site yet. Throw away its changes to remove it."
    ),
    "page_hint.privacy_remove": (
        "The Privacy page stays while your site counts visitors or has Like and Dislike buttons."
    ),
    "page_hint.privacy_rename": (
        "The Privacy page keeps its name: Pressless looks for it by that name."
    ),
    "page_hint.changes": (
        "Press your changes to your site, or throw them away, then rename this page."
    ),
    "notice.pages.menu_unusual": (
        "Your menu is laid out in a way Pressless does not edit, so it was left as it is. "
        "Change the link to this page in the Navigation's code."
    ),
    "notice.pages.no_link": (
        "Pressless found no link to this page in your menu. Check the Navigation's code."
    ),
    "notice.pages.other_links": (
        "Your header or footer still links to this page. Remove that link in its code."
    ),
    # The page editor reached no answer from Pressless, so it stops saving.
    "script.page.unreachable": (
        "Pressless did not answer, so this page has stopped saving. "
        "Check Pressless is still running, then open the page again."
    ),
    "script.pages.confirm_remove": (
        "Remove this page? It goes to the bin in your Pressless-data folder, with any "
        "changes you have not published. It leaves your site and your menu now."
    ),
    "script.pages.ask_rename": (
        "What should this page be called? Your site changes now, and the old address "
        "will still reach the page."
    ),
    # What Undo the last press did (undo.py), one clause each.
    "undo.summary": "Your site is back the way it was: {clauses}.",
    "undo.unchanged": "Your site was already as it was before the last publish.",
    "undo.next_publish": (
        "Netlify put the earlier version back. Anything newer that your files still hold, "
        "such as a template, reaches your site with your next publish."
    ),
    "undo.restored": "{count} put back",
    "undo.demoted_one": "{count} turned back into a draft",
    "undo.demoted_many": "{count} turned back into drafts",
    "undo.kept_one": "your own version of {count} kept as a draft",
    "undo.kept_many": "your own versions of {count} kept as drafts",
    "undo.one_entry": "{count} entry",
    "undo.entries": "{count} entries",
    "undo.waiting": "{count} taken off your site and kept waiting",
    "undo.one_page": "{count} page",
    "undo.pages": "{count} pages",
    # Replacing a site already on GitHub (publishing.py, PRESS-0126 § 4.5).
    "publishing.replace": "Replace the site on GitHub",
    "publishing.replace.intro": (
        "Your repository, {repository}, already holds a website. Publishing your starter "
        "site replaces its pages with yours."
    ),
    "publishing.replace.confirm": "Type <strong>{repository}</strong> to confirm",
    "publishing.replace.button": "Replace it",
    "publishing.keep": (
        "Pressless leaves these alone. Untick anything of the old site that should go:"
    ),
    "publishing.keep_none": "Nothing on it is marked to be left alone.",
    "publishing.hint": "Type the repository's name exactly as it is shown above.",
    "publishing.nothing.heading": "Nothing to replace",
    "publishing.nothing": "Your site has been published already.",
    "publishing.takeover": "Switch your site to Pressless",
    "publishing.takeover.intro": (
        "Your site on the web still comes from what GitHub Actions builds in {repository}. "
        "Switching it to Pressless changes these:"
    ),
    "publishing.takeover.steps": (
        "First, remove the build file yourself, because Pressless is not allowed to change it. "
        "Press each link below. It opens GitHub in a new tab. Press Commit changes there, then "
        "come back here."
    ),
    "publishing.takeover.delete": "Remove {file} on GitHub",
    "publishing.takeover.removed": "The build file has gone from the repository, so this is ready.",
    "publishing.takeover.button": "Publish and switch to Pressless",
    "publishing.takeover.still_there": (
        "The build file is still in the repository. Remove it on GitHub first. Nothing was changed."
    ),
    "publishing.takeover.not_switched": (
        "Your new site is on GitHub, but not yet on the web, because GitHub Pages did not "
        "switch. Your old site is still up. Press the button again."
    ),
    "publishing.takeover.already.root": (
        "GitHub Pages has already been changed, and now serves this repository's main folder. "
        "Pressless will publish there from now on."
    ),
    "publishing.takeover.already.elsewhere": (
        "GitHub Pages has already been changed, and now serves another folder or branch, so "
        "what Pressless publishes will not reach the web until you change it back."
    ),
    "publishing.takeover.already.off": (
        "GitHub Pages has already been changed, and is now off, so what Pressless publishes "
        "will not reach the web until you switch it on."
    ),
    "publishing.takeover.done.heading": "Your site now publishes from Pressless",
    "publishing.takeover.done.pages": "GitHub Pages switched to what Pressless publishes.",
    "publishing.takeover.done.file": "{file} is gone, and stays in the repository's history.",
    "publishing.takeover.done.address": "Your site kept its address, {address}.",
    "publishing.takeover.done.branch": (
        "The branch {branch} is still in the repository, and GitHub Pages no longer serves it."
    ),
    "publishing.takeover.done.domain": "Your site kept its own domain, {domain}.",
    "publishing.takeover.done.added": "Pressless added an empty file, .nojekyll.",
    "publishing.takeover.done.added_domain": (
        "Pressless made sure a file, CNAME, holds that domain."
    ),
    "publishing.takeover.done.stale": (
        "Pressless removed a file, CNAME, which named a domain this site does not use."
    ),
    "publishing.takeover.done.counts": (
        "{uploaded}, and {removed}. All of it stays in the repository's history."
    ),
    "publishing.takeover.done.uploaded.one": "{count} file was uploaded or changed",
    "publishing.takeover.done.uploaded.many": "{count} files were uploaded or changed",
    "publishing.takeover.done.removed.one": "{count} was removed",
    "publishing.takeover.done.removed.many": "{count} were removed",
    "publishing.takeover.done.earlier": "An earlier press already published the site.",
    "publishing.takeover.done.wait": (
        "GitHub takes a few minutes to build the site the first time, so the old site may show "
        "until then."
    ),
    "publishing.ready.heading": "Ready to replace your site",
    "publishing.ready": (
        "Now publish again from where you were. Your starter site will replace the site in "
        "{repository}."
    ),
    # Every wizard's frame (wizard.py).
    "wizard.step": "Step {number} of {total}",
    "wizard.next": "Next",
    "wizard.back": "Back",
    "wizard.help": "Help: {label}",
    "wizard.close": "Close",
    "wizard.happening": "What's happening",
    # Signing in to GitHub (github_setup.py), and the links its page shares with Google's.
    "setup.back": "Back to Settings",
    "setup.first": "Set up Pressless first, <a href=\"/setup\">on the setup page</a>.",
    "netlify_setup.title": "Sign in to Netlify",
    "netlify_setup.unavailable": "This copy of Pressless cannot sign in to Netlify.",
    "netlify_setup.how": (
        "Pressless signs in to Netlify in your browser. It never sees your password."
    ),
    "netlify_setup.how.1": "Press <b>Next</b>. Pressless shows a link to Netlify.",
    "netlify_setup.how.2": (
        "Open the link, sign in to Netlify if it asks, and click <b>Authorize</b>."
    ),
    "netlify_setup.how.3": "Come back here and press <b>Next</b>.",
    "netlify_setup.open_it": "Open the link below, then come back here and press Next.",
    "netlify_setup.open_link": "Open Netlify's sign-in page",
    "netlify_setup.not_heard": (
        "Netlify has not sent Pressless your sign-in yet. Finish signing in on Netlify's "
        "page, then press Next."
    ),
    "netlify_setup.not_finished": "Sign-in was not finished. Press Next to try again.",
    "netlify_setup.signed_in": "Signed in to Netlify as {name}.",
    "netlify_setup.back.working": "Finishing your sign-in…",
    "netlify_setup.back.done": "Signed in. Go back to Pressless and press Next.",
    "netlify_setup.back.not_done": (
        "Sign-in was not finished. Go back to Pressless and try again."
    ),
    "github_setup.title": "Sign in to GitHub",
    "github_setup.unavailable": (
        "This copy of Pressless cannot sign in to GitHub. Paste a publishing key in Settings "
        "instead."
    ),
    "github_setup.how": "Pressless signs in to GitHub with a short code rather than your password.",
    "github_setup.how.1": "Press <b>Next</b>. Pressless shows a code and a link to GitHub.",
    "github_setup.how.2": "Open the link, sign in to GitHub if it asks, and type the code.",
    "github_setup.how.3": "Click <b>Authorize</b> on GitHub's page.",
    "github_setup.how.4": "Come back here and press <b>Next</b> again.",
    "github_setup.code": "Your code: <strong>{code}</strong>",
    "github_setup.type_at": "Type it at {link}",
    "github_setup.type_it": (
        "Type this code on GitHub's page, click Authorize, then press Next here."
    ),
    "github_setup.not_heard": (
        "GitHub has not heard from you yet. Type the code on GitHub's page, click Authorize, "
        "then press Next here."
    ),
    "github_setup.cancelled": "The sign-in was cancelled on GitHub. Press Next to start again.",
    # The secret a credential failure names (PRESS-0011 § 4.2).
    "failure.secret.publishing_key": "your publishing key",
    "failure.secret.github_sign_in": "your GitHub sign-in",
    "failure.secret.netlify_sign_in": "your Netlify sign-in",
    "failure.secret.google_sign_in": "your Google sign-in",
    "failure.secret.youtube_key": "your YouTube key",
    "failure.youtube.YouTubeError.what": "YouTube answered in a way Pressless did not expect.",
    "failure.youtube.YouTubeError.next": "Try again later. Show details has YouTube's words.",
    "failure.youtube.Unreachable.what": "Pressless could not reach YouTube.",
    "failure.youtube.Unreachable.next": "Check your internet connection and try again.",
    "failure.youtube.Refused.what": "YouTube would not take your key.",
    "failure.youtube.Refused.next": (
        "Check the key in the YouTube setup. Show details has YouTube's words."
    ),
    "failure.youtube.RateLimited.what": "Your key has used up its allowance for today.",
    "failure.youtube.RateLimited.next": "Try again tomorrow.",
    "failure.youtube.ChannelNotFound.what": "YouTube knows no channel by that name.",
    "failure.youtube.ChannelNotFound.next": "Check the channel's address in the YouTube setup.",
    # Visitor numbers: signing in to Google (google_setup.py).
    "google_setup.title": "Visitor numbers",
    "google_setup.unavailable": (
        "This copy of Pressless cannot connect to Google, so it cannot show your visitor "
        "numbers."
    ),
    "google_setup.offer": (
        "Pressless can show how many people read your site, and from which countries, by "
        "reading them from Google Analytics. This is optional: without it, only the visitor "
        "numbers are missing."
    ),
    "google_setup.unverified": (
        "Google is still checking Pressless, so it will say it has not verified this app. "
        "Pressless only reads your visitor numbers. To carry on, click "
        "<strong>Advanced</strong>, then <strong>Go to Pressless</strong>."
    ),
    "google_setup.sign_in": "Sign in with Google",
    "google_setup.signed_in": "You are signed in to Google.",
    "google_setup.continue": "Continue",
    "google_setup.none_found.title": "No Analytics site found",
    "google_setup.none_found": (
        "This Google account can see no Google Analytics property. Sign in with the account "
        "that can."
    ),
    "google_setup.which": "Which site should Pressless show numbers for?",
    "google_setup.use": "Use this site",
    "google_setup.choose_hint": "Choose one of the sites in the list.",
    "google_setup.list_expired": (
        "That list of sites has expired, so nothing was changed. Ask for a fresh list below."
    ),
    "google_setup.reading": "Pressless reads visitor numbers for Analytics property {property}.",
    "google_setup.choose_other": "Choose a different site",
    "google_setup.sign_in_again": "Sign in again",
    "google_setup.turn_off": "Turn off visitor numbers",
    "google_setup.ready": "Visitor numbers are ready.",
    "google_setup.privacy_failed": (
        "Visitor counting is on, but the Privacy page or its link could not be added. Saving "
        "Settings tries once more."
    ),
    "google_setup.counting.failed": (
        "Pressless could not read this site's counting code from Google, so counting is "
        "still off. You can type its measurement id on the Settings page."
    ),
    "google_setup.counting.kept": "Counting stays on with {id}.",
    "google_setup.counting.failed_kept": (
        "Pressless could not read this site's counting code from Google, so counting "
        "stays on with {id}. You can change it on the Settings page."
    ),
    "google_setup.counting.removed": (
        "Pressless removed {id}, the previous site's counting code."
    ),
    "google_setup.counting.also": "Google also lists {ids} for this site.",
    "google_setup.counting.found": (
        "Pressless found this site's counting code ({id}) and will put it on every page you "
        "publish."
    ),
    "google_setup.counting.several": (
        "Google lists several web streams for this site: {ids}. Type the right measurement "
        "id on the Settings page to start counting."
    ),
    "google_setup.counting.none": (
        "This site has no web stream in Google Analytics yet, so counting is off. In Google "
        "Analytics open Admin, then Data streams, then Add stream, choose Web and enter your "
        "site's address. Then type the measurement id it shows on the Settings page."
    ),
    "google_setup.off": "Visitor numbers are off.",
    "google_setup.not_told": (
        "Pressless could not tell Google to forget its permission. You can remove it "
        "yourself at {link}."
    ),
    "google_setup.privacy": (
        "<a href=\"{url}\" target=\"_blank\" rel=\"noopener\">Privacy: how Pressless "
        "handles your Google data</a>"
    ),
    "google_setup.not_removed": (
        "Pressless could not remove the Google key or the visitor figures, so they may still "
        "be on this computer."
    ),
    "google_setup.not_forgotten": (
        "Pressless could not clear the last property's visitor figures from this computer, "
        "so the dashboard may show them as this one's until it next asks Google."
    ),
    # Setup: the first-run wizard, Settings and the shortcuts (setup.py).
    "setup.step.welcome": "Set up Pressless",
    "move.title": "Move this site to Netlify",
    "move.explain": (
        "Pressless can publish this site to Netlify instead of GitHub. You sign in to "
        "Netlify, name the site there, and Pressless publishes it."
    ),
    "move.limit": (
        "Netlify's free plan allows about 20 publishes a month across your whole account. "
        "If the allowance runs out, Netlify takes every site on the account offline until "
        "next month."
    ),
    "move.github_stays": (
        "Your site on GitHub stays online and unchanged until you remove it yourself. "
        "Pressless never removes it."
    ),
    "move.left": "These files on GitHub were not made by Pressless, and stay on GitHub:",
    "move.dns_changes": (
        "Your site has its own address. After the move, its DNS records must change to "
        "point at Netlify; Pressless shows you which."
    ),
    "move.step.move": "Move",
    "move.ready": (
        "Press Next to publish your site to Netlify. Pressless switches to Netlify only "
        "once Netlify says the site is live."
    ),
    "move.done": "Your site is on Netlify.",
    "move.done.address": "Its address is {link}.",
    "move.done.github": "Your site on GitHub is still there, unchanged.",
    "move.done.dns": "Change your address's DNS records to the ones below.",
    "move.already": "This site is already published to Netlify.",
    "setup.move_netlify": "Move this site to Netlify",
    "setup.netlify_again": "Sign in to Netlify again",
    "setup.step.host": "Where your site lives",
    "setup.host.explain": (
        "Pressless publishes your site to a free host. You can move a GitHub site to "
        "Netlify later in Settings."
    ),
    "setup.host.github": "GitHub",
    "setup.host.github.cost": "No limit on how often you publish.",
    "setup.host.netlify": "Netlify",
    "setup.host.netlify.cost": "About 20 publishes a month on the free plan.",
    "setup.hint.choose_host": "Choose GitHub or Netlify.",
    "setup.step.netlify_name": "Your site's name on Netlify",
    "setup.netlify_name.explain": (
        "Your site's address will be this name followed by .netlify.app. Use lowercase "
        "letters, numbers and hyphens."
    ),
    "setup.netlify_name.label": "Name",
    "setup.hint.netlify_name": (
        "Use only lowercase letters, numbers and hyphens, not starting or ending with a "
        "hyphen, and at most 63 of them."
    ),
    "setup.hint.netlify_taken": "That name is taken on Netlify. Choose another name.",
    "setup.step.account": "A GitHub account",
    "setup.step.repository": "A home for your site",
    "setup.step.key": "A key for Pressless",
    "setup.step.install": "Let Pressless reach your site",
    "setup.step.pages": "Switch the site on",
    "setup.step.site": "Your site",
    "setup.welcome": (
        "Pressless publishes your site on GitHub, which hosts it for free. These steps take "
        "you through getting it ready, one screen at a time. You need an email address and "
        "about fifteen minutes."
    ),
    "setup.welcome.beside": (
        "Some steps happen on GitHub's own pages. Keep this page open beside them. If you "
        "close Pressless partway, it starts again where you left off."
    ),
    # PRESS-0503: the welcome where the host is chosen after it.
    "setup.welcome.hosts": (
        "Pressless publishes your site on a free host, GitHub or Netlify, which you choose "
        "in a moment. These steps take you through getting it ready, one screen at a time. "
        "You need an email address and about fifteen minutes."
    ),
    "setup.welcome.beside.hosts": (
        "Some steps happen on your host's own pages. Keep this page open beside them. If "
        "you close Pressless partway, it starts again where you left off."
    ),
    "setup.welcome.moving": (
        "Moving Pressless from another computer? Use Open a site file on the Sites screen "
        "for each site you saved there, instead of these steps."
    ),
    "setup.welcome.sites": "Go to the Sites screen",
    "setup.account.have": "If you already have a GitHub account, type its name below.",
    "setup.account.make": "If not, make one:",
    "setup.account.need": "You need a GitHub account. If you do not have one yet, make one now:",
    "setup.sign_up.1": (
        "Open <a href=\"https://github.com/signup\" target=\"_blank\" "
        "rel=\"noopener\">github.com/signup</a>."
    ),
    "setup.sign_up.2": (
        "Type your email address, a password and a username, and follow GitHub's steps. It "
        "sends a code to your email to check it is yours."
    ),
    "setup.sign_up.3": "When GitHub asks which plan, the free one is all Pressless needs.",
    "setup.signin.account": (
        "Type the name of the GitHub account your site will live in. If you have more than "
        "one, Pressless checks you sign in to this one."
    ),
    "setup.signin.which": "Another of your sites is signed in to GitHub already.",
    "setup.signin.continue_as": "Continue as {account}",
    "setup.signin.someone_else": "Sign in as someone else",
    "setup.install": (
        "Your site will live on GitHub, which hosts it for free. Give Pressless permission "
        "to put it there:"
    ),
    "setup.install.happening": (
        "Pressless works through its own app on GitHub, Pressless App, which reaches only "
        "the repositories you let it. A repository is the folder on GitHub a site lives in. "
        "Pressless makes your site's repository next, and at the end tells you how to let "
        "the app reach only that one."
    ),
    "setup.install.1": "Open {link}.",
    "setup.install.2": (
        "If GitHub asks you to select a user, click <b>Continue</b> beside <b>{account}</b>."
    ),
    "setup.install.3": (
        "Under <b>for these repositories</b>, leave <b>All repositories</b> chosen. "
        "Pressless narrows it at the end."
    ),
    "setup.install.4": "Click <b>Install</b>, then come back here and press <b>Next</b>.",
    "setup.install.already": (
        "If GitHub shows settings instead, with no <b>Install</b> button, Pressless already "
        "has permission. Come back here and press <b>Next</b>."
    ),
    "setup.pick.which": (
        "Your GitHub account already has these sites. Choose one to bring into "
        "Pressless, or make a new one."
    ),
    "setup.pick.new": "Make a new one",
    "setup.pick.unlisted": (
        "Pressless could not list the sites already in your GitHub account. To use one, "
        "type its name below."
    ),
    "setup.new_repository": (
        "Pressless now makes a home for your site on GitHub. Its name sets your site's "
        "address."
    ),
    "setup.new_repository.named": (
        "Named <b>{account}.github.io</b>, your site's address is "
        "https://{account}.github.io. Any other name works too, and gives "
        "https://{account}.github.io/<i>the-name</i>/."
    ),
    "setup.new_repository.happening": (
        "The home is a repository: the folder on GitHub your site lives in. Pressless makes "
        "it Public, because GitHub hosts sites for free only from public repositories."
    ),
    "setup.repository": "A repository is the folder on GitHub your site lives in. Make one:",
    "setup.new_repository.1": (
        "Open <a href=\"https://github.com/new\" target=\"_blank\" "
        "rel=\"noopener\">github.com/new</a>. Or, on GitHub, click the <b>+</b> at the top "
        "right, then <b>New repository</b>."
    ),
    "setup.new_repository.2": (
        "Under <b>Repository name</b>, type <b>{account}.github.io</b>. Your site's address "
        "is then https://{account}.github.io. Any other name works too, and gives "
        "https://{account}.github.io/<i>the-name</i>/."
    ),
    "setup.new_repository.3": (
        "Choose <b>Public</b>. GitHub hosts sites for free only from public repositories."
    ),
    "setup.new_repository.4": "Click <b>Create repository</b>. Leave everything else as it is.",
    "setup.key": (
        "Pressless needs a key that reaches your site's repository and no other. Make one:"
    ),
    "setup.key.kept": (
        "Pressless already has the key you gave it. Leave the box empty to keep it, or paste "
        "a new one."
    ),
    "setup.key.safe": (
        "Pressless keeps the key in your computer's own safe store, never in a file it shows "
        "anyone."
    ),
    "setup.new_key.1": "On GitHub, click your picture at the top right, then <b>Settings</b>.",
    "setup.new_key.2": (
        "At the bottom of the left-hand list, click <b>Developer settings</b>, then "
        "<b>Personal access tokens</b>, then <b>Fine-grained tokens</b>."
    ),
    "setup.new_key.3": (
        "Click <b>Generate new token</b>. Name it <b>Pressless</b>, and choose how long it "
        "lasts. When it runs out, make a new one the same way and paste it into Settings."
    ),
    "setup.new_key.4": (
        "Under <b>Repository access</b>, choose <b>Only select repositories</b>, then your "
        "site's repository."
    ),
    "setup.new_key.5": (
        "Under <b>Repository permissions</b>, set <b>Contents</b>, <b>Pages</b> and "
        "<b>Administration</b> each to <b>Read and write</b>. Pressless needs Administration "
        "to switch your site on."
    ),
    "setup.new_key.6": "Click <b>Generate token</b>, then copy it. GitHub shows it only once.",
    "setup.pages": (
        "Press Next and Pressless checks your site with GitHub. If it is not on the web "
        "yet, Pressless switches it on, and anything already in your site's home goes on "
        "the web too. A site already on the web stays as it is."
    ),
    "setup.pages.happening": (
        "GitHub Pages is what puts your repository on the web. Pressless checks it, and "
        "switches it on if it is off."
    ),
    "setup.pages.nojekyll": (
        "It also adds an empty file named .nojekyll to your repository, which tells GitHub "
        "to show your site's files exactly as Pressless makes them."
    ),
    "setup.site": (
        "Your site's address is {link}. It can take a few minutes after your first publish "
        "before it shows."
    ),
    "setup.site.finish": "Press Next to check everything with GitHub one last time and finish.",
    "setup.site.finish.netlify": "Press Next to save everything and finish.",
    "setup.takein": "This repository already holds a site Pressless made. Pressless found:",
    "setup.takein.name": "The site's name: {name}",
    "setup.takein.entries": "Published entries: {count}",
    "setup.takein.pages": "Pages: {count}",
    "setup.takein.comments": "Entries with comments: {count}",
    "setup.takein.photographs": "Photographs: {count}",
    "setup.takein.files": "Other files: {count}",
    "setup.takein.finish": (
        "Press Next to copy this site into Pressless on this computer and finish. Nothing "
        "on GitHub changes."
    ),
    "setup.takein.left": "These will not come across:",
    "setup.takein.left.path": "{path}, which Pressless does not use",
    "setup.takein.never.drafts": (
        "Your drafts. GitHub never holds them, because they were never published."
    ),
    "setup.takein.never.originals": (
        "The full-size photographs. GitHub holds the smaller copies your site shows, and "
        "those come across."
    ),
    "setup.takein.never.settings": (
        "Settings kept on your other computer: the Google Analytics measurement id, the "
        "Analytics property, the Like and Dislike buttons, the YouTube channel and the "
        "Daily Prompt filter. Set them again in Settings before you press anything to "
        "your site: until then, your next publish leaves Google Analytics and the Like "
        "and Dislike buttons off every page."
    ),
    "setup.bringin": (
        "This repository holds a site made of web pages, which Pressless did not make. "
        "Pressless can bring it in, with its look and its addresses. It found:"
    ),
    "setup.bringin.publish": (
        "Your next publish will then change these on GitHub. The old pages become "
        "forwards to their new addresses, and anything else here is replaced or removed. "
        "All of it stays in the repository's history:"
    ),
    "setup.bringin.gone": (
        "Among them, these will not come across, so that publish replaces or removes them:"
    ),
    "setup.bringin.link": "{page} links to {path}, so that link will then stop working.",
    "setup.bringin.stays": "These stay on GitHub, and Pressless will not touch them:",
    "setup.bringin.kept": "Among those, these will not come across into Pressless:",
    "setup.bringin.not_kept": "These will not come across into Pressless:",
    # A wizard puts the site on its own domain name (domain.py, PRESS-0222).
    "domain.settings_link": "Use your own domain name",
    "domain.step.name": "Your own domain name",
    "domain.step.change": "What will change",
    "domain.step.records": "Tell your domain seller",
    "domain.step.secure": "The secure address",
    "domain.intro": (
        "If you have bought a web address, such as example.com, your site can appear at it. "
        "Type it below. Nothing changes yet."
    ),
    "domain.field": "Your domain name",
    "domain.hint.name": "Type the name you bought, such as example.com.",
    "domain.hint.alphabet": (
        "Pressless cannot check a name in this alphabet yet. Type it as your domain seller "
        "shows it in the letters a to z, the form starting xn--."
    ),
    "domain.hint.takeover": (
        "Your site is still built by GitHub Actions. Switch it to Pressless first, by "
        "publishing, then come back."
    ),
    "domain.hint.not_serving": (
        "GitHub Pages is not serving this repository's main folder, so a domain name would "
        "not reach your site. Publish your site first, then come back."
    ),
    "domain.change": "Pressing Next changes these on GitHub:",
    "domain.change.address": "Your site's address becomes {domain}.",
    "domain.change.file": (
        "Pressless adds a file, CNAME, holding {domain}. It stays in the repository's history."
    ),
    "domain.change.gap": (
        "Your old address will forward to {domain}. Until your domain seller has the records "
        "below, your site cannot be reached, so have them ready to enter straight away."
    ),
    "domain.change.ready": "These are what you will enter at your domain seller:",
    "domain.change.verify": (
        "GitHub advises verifying the name with GitHub first, so no other account can claim "
        "it. It is optional, and is done in your GitHub account's Pages settings."
    ),
    "domain.change.next": "Press Next when you are ready.",
    "domain.records.type": "Type",
    "domain.records.name": "Name or host",
    "domain.records.value": "Value or points to",
    "domain.records.www": (
        "You bought {bought}, and want {domain}. Log in where you bought it, open its DNS "
        "settings, and add each of these. Remove any other record with the same name, "
        "because it can stop the secure address working:"
    ),
    "domain.records.whole": (
        "Log in where you bought {domain}, open its DNS settings, and add each of these. "
        "Remove any other A or AAAA record with the name @, because it can stop the secure "
        "address working:"
    ),
    "domain.records.part": (
        "{domain} is a part of {bought}. Log in where you bought {bought}, open its DNS "
        "settings, and add this one. Remove any other record with the name {part}, because "
        "it can stop the secure address working:"
    ),
    # PRESS-0503: the same, for a whole name with one record and a part with several.
    "domain.records.whole.one": (
        "Log in where you bought {domain}, open its DNS settings, and add this one. "
        "Remove any other A or AAAA record with the name @, because it can stop the secure "
        "address working:"
    ),
    "domain.records.part.many": (
        "{domain} is a part of {bought}. Log in where you bought {bought}, open its DNS "
        "settings, and add each of these. Remove any other record with the name {part}, "
        "because it can stop the secure address working:"
    ),
    "domain.set": (
        "GitHub now knows your site belongs at {domain}. Enter these at your domain seller now:"
    ),
    "domain.state.not_yet": (
        "This computer cannot find the name yet. After you enter the records, it can take up "
        "to 24 hours to reach everywhere."
    ),
    "domain.state.ready": "The name now leads to GitHub, as far as this computer can see.",
    "domain.state.elsewhere": (
        "The name leads somewhere besides GitHub. Check for another record, unless you "
        "use a service such as Cloudflare in front of your site."
    ),
    "domain.leave": (
        "You can close this and come back. Settings, then Use your own domain name, opens this "
        "step again. Press Next when the name leads to GitHub."
    ),
    "domain.secure": (
        "GitHub now makes a security certificate for {domain}, which lets it open with "
        "https. It can take a while after the name leads to GitHub. Press Next to check. "
        "If it is ready, Pressless switches the secure address on."
    ),
    "domain.hint.certificate_wait": (
        "The certificate is not ready yet. Nothing is wrong, and you can leave and come back. "
        "GitHub says it can take up to 24 hours."
    ),
    "domain.hint.certificate_failed": (
        "GitHub could not make the certificate. Check that your domain seller has only the "
        "records shown on the step before, then wait and press Next again."
    ),
    # PRESS-0354 § 4.9: the same steps on a Netlify site.
    "domain.change.netlify": "Pressing Next changes these on Netlify:",
    "domain.change.file.netlify": "Netlify keeps the name. Nothing is added to your site's files.",
    "domain.change.gap.netlify": (
        "Your site's .netlify.app address keeps working. Until your domain seller has the "
        "records below, {domain} does not open your site."
    ),
    "domain.change.verify.netlify": (
        "Netlify checks that the name is yours through the records below."
    ),
    "domain.set.netlify": (
        "Netlify now knows your site belongs at {domain}. Enter these at your domain seller now:"
    ),
    "domain.state.ready.netlify": (
        "The name now leads to Netlify, as far as this computer can see."
    ),
    "domain.state.elsewhere.netlify": (
        "The name leads somewhere besides Netlify. Check for another record, unless you "
        "use a service such as Cloudflare in front of your site."
    ),
    "domain.leave.netlify": (
        "You can close this and come back. Settings, then Use your own domain name, opens this "
        "step again. Press Next when the name leads to Netlify."
    ),
    "domain.secure.netlify": (
        "Netlify now makes a security certificate for {domain}, which lets it open with "
        "https. It can take a while after the name leads to Netlify. Press Next to check. "
        "If it is ready, Pressless switches the secure address on."
    ),
    "domain.hint.certificate_wait.netlify": (
        "The secure address does not answer yet. Nothing is wrong, and you can leave and come "
        "back. It can take up to 24 hours."
    ),
    "domain.done.remove.netlify": (
        "To stop using this name, remove it in your site's domain settings on Netlify, then "
        "change your site's address in Settings."
    ),
    "domain.done.heading": "Your site has its own domain name",
    "domain.done": "Your site's address is now {link}, and it opens securely.",
    "domain.done.publish": (
        "Publish once more, so that your site's map for search engines and its forwards "
        "carry the new address."
    ),
    "domain.done.remove": (
        "To stop using this name, remove it in your repository's Pages settings on GitHub, "
        "then change your site's address in Settings."
    ),
    # Taking over a site GitHub Actions builds (setup.py, takeover.py, PRESS-0333).
    "setup.takeover": (
        "GitHub Actions builds this site from what this repository holds. Pressless "
        "downloaded the site from its address, and can take over from that build, with its "
        "look and its addresses. It found:"
    ),
    "setup.takeover.owed": "Your site on the web still comes from GitHub's build.",
    "setup.takeover.unread": (
        "These could not be read from the site, so they will not come across:"
    ),
    "setup.takeover.limits": (
        "Pressless can find only what a link reaches, so a page nothing links to was not "
        "downloaded. A page a script builds in the browser came across as that script's empty "
        "shell. Look through your pages before your first publish."
    ),
    "takeover.changes": (
        "Nothing changes on GitHub, and the old site stays up, until your first publish. "
        "Pressless will ask you again then. That publish will change these:"
    ),
    "takeover.pages": "GitHub Pages switches from the build to what Pressless publishes.",
    "takeover.file": (
        "You remove the build file {file} on GitHub. It stays in the repository's history."
    ),
    "takeover.other_files": "Any other file in .github/workflows stays.",
    "takeover.branch": (
        "The branch {branch} stays in the repository as it is, but GitHub Pages stops "
        "serving it."
    ),
    "takeover.address": "Your site keeps its address, {address}.",
    "takeover.domain": "Your site keeps its own domain, {domain}.",
    "takeover.added": (
        "Pressless adds an empty file, .nojekyll, so that GitHub serves your pages as they are."
    ),
    "takeover.added_domain": (
        "Pressless makes sure a file, CNAME, holds {domain}, which keeps that domain on the "
        "site."
    ),
    "takeover.stale": (
        "Pressless removes a file, CNAME, which names a domain this site does not use."
    ),
    "setup.takein.moved": (
        "Your site on GitHub changed after Pressless showed it. Nothing was copied. Go Back "
        "to the GitHub Pages step to see it as it is now."
    ),
    "setup.narrow": (
        "The Pressless app can reach every repository in your account. To let it reach only "
        "your site's: on GitHub, click your picture, then <b>Settings</b>, then "
        "<b>Applications</b>. Click <b>Configure</b> beside <b>Pressless App</b>, choose "
        "<b>Only select repositories</b>, pick <b>{repository}</b>, and click <b>Save</b>."
    ),
    "setup.hint.repository": "Type it as owner/name, the way GitHub shows it.",
    "setup.hint.site_name": "Type the site's name on one line.",
    "setup.hint.site_description": "Write the description on one line, or leave it empty.",
    "setup.hint.site_icon": "Choose the picture again, or remove it.",
    "setup.hint.site_picture": "Choose the picture again, or remove it.",
    "setup.hint.site_address": "Type the site's full address, starting with https://.",
    "setup.hint.measurement_id": (
        "Type the measurement id as Google shows it: G- and then capital letters and "
        "numbers, or leave it empty."
    ),
    "setup.hint.no_such_repository": (
        "GitHub has no repository by that name that this key can reach."
    ),
    "setup.hint.key_missing": "Paste your publishing key.",
    "setup.hint.key_malformed": "A publishing key has no spaces or line breaks. Paste it again.",
    "setup.hint.type_account": "Type your GitHub account name, as GitHub shows it.",
    "setup.hint.no_account": (
        "GitHub has no account by that name. Check the spelling, or finish making it first."
    ),
    "setup.hint.not_public": (
        "GitHub shows no public repository by that name. Check the spelling, and that you "
        "chose Public when you made it."
    ),
    "setup.hint.key_not_granted": (
        "This key cannot reach that repository. On GitHub, edit the key and choose your "
        "site's repository under Repository access."
    ),
    "setup.hint.no_pages_read": (
        "This key cannot see GitHub Pages. On GitHub, edit the key and set Pages to Read and "
        "write under Repository permissions."
    ),
    "setup.hint.no_pages_write": (
        "This key cannot switch GitHub Pages on. On GitHub, edit the key and set Pages and "
        "Administration to Read and write under Repository permissions, then press Next "
        "again."
    ),
    "setup.hint.name_alone": (
        "Type the repository's name alone, as GitHub shows it after your account name."
    ),
    "setup.hint.not_installed": (
        "GitHub shows no Pressless app installed on your account yet. Follow the steps "
        "above, then press Next again."
    ),
    "setup.hint.taken": (
        "A repository by that name already exists in your account. Choose another name."
    ),
    "setup.hint.made_elsewhere": (
        "This repository holds what a tool builds a site from, not the site's web pages, "
        "and Pressless cannot bring that in yet. Press Back and choose another repository."
    ),
    "setup.hint.add_to_app": (
        "Pressless made the repository, but the Pressless app cannot reach it yet. On "
        "GitHub, click your picture, then Settings, then Applications. Click Configure "
        "beside Pressless App, click Select repositories, pick {repository}, and click Save. "
        "Then press Next again."
    ),
    "setup.hint.app_cannot_reach": (
        "The Pressless app cannot reach this repository. On GitHub, click your picture, then "
        "Settings, then Applications, and check that Pressless App's installation includes "
        "it. Then press Next again."
    ),
    "github_setup.cannot_write": (
        "You signed in to GitHub as {signed_in}, and that account cannot change {repository}. "
        "Nothing was stored, so your earlier sign-in still works. To use another account, "
        "switch to it on github.com, then press Next to sign in again."
    ),
    "setup.hint.sign_in_gone": (
        "That sign-in is no longer on this computer. Sign in as someone else, below."
    ),
    "setup.hint.other_account": (
        "You signed in to GitHub as {signed_in}, not {typed}. To use {typed}, switch to it "
        "on github.com, or correct the name above. Then press Next to sign in again."
    ),
    "setup.hint.elsewhere": (
        "This repository already puts a site on the web another way, so Pressless cannot "
        "publish to it. Press Back and choose a different, new repository. Leave this one's "
        "GitHub Pages settings as they are: changing them would take the site already there "
        "offline."
    ),
    "setup.hint.site_unreadable": (
        "GitHub Actions builds this repository's site, but Pressless could not read its "
        "front page at its address. Check that the site opens in your browser, then press "
        "Next again. If it does not open, press Back and choose a different repository. "
        "Nothing was changed."
    ),
    "setup.field.account": "Your GitHub account name",
    "setup.field.repository_name": "The repository's name",
    "setup.field.home_name": "Its name",
    "setup.field.paste_key": "Paste the key here",
    "setup.field.repository": "Your site's repository on GitHub (owner/name)",
    "setup.field.site_name": "Your site's name",
    "setup.field.site_description": "A short description of your site (optional)",
    "setup.field.site_icon": "Your site's icon (optional)",
    "setup.field.site_picture": "Your site's sharing picture (optional)",
    "setup.picture.choose": "Choose a picture",
    "setup.picture.remove": "Remove",
    "setup.field.site_address": "Your site's address",
    "setup.field.daily_prompt_filter": (
        "Leave out entries with a tag matching (optional, for example dailyprompt-*)"
    ),
    "setup.field.measurement_id": (
        "Google's measurement id, to count your visitors (optional, starts G-)"
    ),
    "setup.field.key": "Your publishing key",
    "setup.help.repository": (
        "Type the repository's owner and name with a slash between, as GitHub shows them at "
        "the top of the repository's page: <b>owner/name</b>. They are also the end of that "
        "page's address, after github.com/."
    ),
    "setup.help.repository.new": "To make a new repository:",
    "setup.help.site_name": (
        "Your own choice. Pressless puts it wherever your site's header and footer have a "
        "place for the site's name."
    ),
    "setup.help.site_description": (
        "One line about your site, in your own words. Pressless puts it wherever your site's "
        "header and footer have a place for it. Leave it empty if you do not want one."
    ),
    "setup.help.site_icon": (
        "The little picture in a browser's tab beside your site's name. Pressless cuts the "
        "middle of your picture to a square, so a picture with its subject in the middle "
        "works best."
    ),
    "setup.help.site_picture": (
        "The picture people see beside a link to your site when it is shared, for example "
        "on Facebook. A wide picture works best. A page that already names its own sharing "
        "picture keeps it."
    ),
    "setup.help.site_address": (
        "The address people type to reach your site, starting with https://. On GitHub, open "
        "your site's repository and click <b>Settings</b>, then <b>Pages</b>: once the site "
        "is live, its address is shown there."
    ),
    "setup.help.site_address.named": (
        "A repository named <b>your-name.github.io</b> is at https://your-name.github.io. "
        "Any other name is at https://your-name.github.io/<i>the-name</i>/. If you gave your "
        "site a domain of your own under <b>Custom domain</b> on that page, type that "
        "instead."
    ),
    "setup.help.daily_prompt_filter": (
        "Pressless leaves off your site every entry with a tag that matches this. A <b>*</b> "
        "stands for any letters, so <b>dailyprompt-*</b> matches dailyprompt-1 and "
        "dailyprompt-2024. Capital letters must match too."
    ),
    "setup.help.daily_prompt_filter.empty": "Leave it empty to keep every entry.",
    "setup.help.measurement_id": (
        "It tells Google Analytics which counter your visitors are counted on. Leave it "
        "empty and Pressless adds no counting code to your site. To find it:"
    ),
    "setup.help.measurement_id.1": (
        "Open <a href=\"https://analytics.google.com\" target=\"_blank\" "
        "rel=\"noopener\">analytics.google.com</a> and sign in."
    ),
    "setup.help.measurement_id.2": "Click <b>Admin</b>, the gear at the bottom left.",
    "setup.help.measurement_id.3": (
        "Under <b>Data collection and modification</b>, click <b>Data streams</b>, then your "
        "site's stream. If there is none, click <b>Add stream</b>, then <b>Web</b>, and type "
        "your site's address."
    ),
    "setup.help.measurement_id.4": "Copy the <b>Measurement ID</b>. It starts G-.",
    "setup.help.key": (
        "The key lets Pressless change your site's repository and its settings, and no other "
        "repository. Leave the box empty to keep the key Pressless already has. To make a "
        "new one:"
    ),
    "setup.signed_in": (
        "Pressless is signed in to GitHub. Typing a key below replaces the sign-in. <a "
        "href=\"/setup/github\">Sign in to GitHub again</a>."
    ),
    "setup.key_kept": "Leave the key box empty to keep the key Pressless already has.",
    "setup.save": "Check the repository again and save",
    "setup.save.netlify": "Save",
    # Settings' sections (setup.py, PRESS-0353 § 4.5): each one's name, and
    # the line saying what it holds.
    "setup.section.site": "Your site's name and pictures",
    "setup.section.site.holds": (
        "Its name, the line describing it, its icon and its sharing picture."
    ),
    "setup.section.address": "Your site's address",
    "setup.section.address.holds": "Where your site is on the web, and your own domain name.",
    "setup.section.connection": "GitHub",
    "setup.section.connection.holds": "The repository your site is published to, and its key.",
    "setup.section.connection.netlify": "Netlify",
    "setup.section.connection.holds.netlify": "Signing in to Netlify again.",
    "setup.section.visitors": "Visitors and Google",
    "setup.section.visitors.holds": "Counting your visitors with Google, and your YouTube videos.",
    "setup.section.journal": "Journal",
    "setup.section.journal.holds": "Entries left out of the journal by tag, and likes.",
    "setup.section.assistant": "AI helper",
    "setup.section.assistant.holds": "Letting an AI app on this computer work on your site.",
    "setup.section.computer": "This computer",
    "setup.section.computer.holds": (
        "Pressless in the menu and on the desktop, restarting, updates and JPEG XL."
    ),
    "setup.section.saved": "Saved.",
    "setup.section.elsewhere": "Not saved. First change this in {section}: {hint}",
    "setup.starter.box": (
        "Start with a starter site: a homepage, an About page, a menu, a header and a footer, "
        "ready for you to change."
    ),
    "setup.starter.look": "Its look (you can change anything in it later)",
    "setup.look.sunrise": "Sunrise",
    "setup.look.sunrise.about": "a personal site or journal",
    "setup.look.meadow": "Meadow",
    "setup.look.meadow.about": "writing, such as poems or stories",
    "setup.look.harbour": "Harbour",
    "setup.look.harbour.about": "news or a newsletter",
    "setup.look.studio": "Studio",
    "setup.look.studio.about": "a portfolio",
    "setup.look.market": "Market",
    "setup.look.market.about": "a small business",
    "setup.look.stage": "Stage",
    "setup.look.stage.about": "a musician or band",
    "setup.look.commons": "Commons",
    "setup.look.commons.about": "a club or community",
    "setup.look.letter": "Letter",
    "setup.look.letter.about": "a plain document",
    "setup.starter.box.empty": (
        "Leave it unticked if you will bring in a site you already have: that needs an empty "
        "copy of Pressless."
    ),
    "setup.starter.unpublished": "Your starter site is not on the web yet.",
    "setup.starter.publish": (
        "To put it on the web, open <b>Home</b> on the <b>Pages</b> screen, and "
        "press <b>Press to site</b>."
    ),
    "setup.done": "Setup is done.",
    "setup.done.address": "Your site's address is {link}.",
    "setup.done.brought": "Your site came in. This is what came across:",
    "setup.done.take_over": (
        "Your site on the web has not changed. Look through your pages here first. Your "
        "first publish will ask you to remove the build file, and then switches the site "
        "to Pressless."
    ),
    "setup.done.taken_in": "Your site came in from GitHub. Pressless now holds:",
    "setup.done.starter": (
        "Your starter site is in place. It is not on the web until you publish it."
    ),
    "setup.done.left_alone": "Pressless will leave these alone on your site:",
    "setup.done.nothing_left_alone": "Pressless found nothing on your site it must leave alone.",
    "setup.done.kept_key": "Your publishing key is kept in {store}.",
    "setup.done.kept_sign_in": "Your GitHub sign-in is kept in {store}.",
    "setup.done.kept_sign_in.netlify": "Your Netlify sign-in is kept in {store}.",
    # Where no keyring answers, in whole sentences: the file store's own name is "file".
    "setup.done.kept_key.file": (
        "No keyring was found on this computer, so your publishing key is kept in a file "
        "only your account can read, in the Pressless-data folder."
    ),
    "setup.done.kept_sign_in.file": (
        "No keyring was found on this computer, so your GitHub sign-in is kept in a file "
        "only your account can read, in the Pressless-data folder."
    ),
    "setup.done.kept_sign_in.netlify.file": (
        "No keyring was found on this computer, so your Netlify sign-in is kept in a file "
        "only your account can read, in the Pressless-data folder."
    ),
    "setup.onward": "Go to your site",
    # PRESS-0125: the Import wizard. Each report line's values come from the
    # export, and the page escapes the whole line.
    "import.offer": (
        "Have a WordPress site? <a href=\"{link}\">Bring it into Pressless</a>: its "
        "posts, pages, menu, comments, photographs and files."
    ),
    "import.offer.folder": (
        "Is your site a folder of web pages? <a href=\"{link}\">Bring that in instead</a>: "
        "it keeps its look and its addresses."
    ),
    "import.step.folder": "Your folder of web pages",
    "import.step.found": "What will come across",
    "import.folder.how": (
        "Choose your site's folder. If it is already in a ZIP file, choose that instead."
    ),
    "import.folder.choose_folder": "Choose the folder",
    "import.folder.make_zip": "How to make a ZIP file",
    "import.folder.windows": (
        "On Windows, right-click the folder in File Explorer, choose <b>Send to</b>, then "
        "<b>Compressed (zipped) folder</b>. On Windows 11, choose <b>Show more options</b> "
        "first."
    ),
    "import.folder.linux": (
        "On Linux, right-click the folder in your file manager and choose <b>Compress</b>, "
        "with <b>.zip</b> as the kind."
    ),
    "import.folder.choose": "Choose a ZIP file",
    "import.folder.held": "Pressless has your folder. Press Next.",
    "import.folder.none": "Choose your site's folder first.",
    "import.folder.built": (
        "This folder holds what a tool builds a site from, not the site's web pages. Build "
        "the site with that tool, then choose the folder of pages it makes."
    ),
    "import.folder.refused": (
        "Pressless could not read that ZIP file or folder, or could not fit it on this "
        "drive, or it names a file outside its folder. Nothing was kept."
    ),
    "import.folder.no_page": "That ZIP file or folder holds no web page, so nothing was kept.",
    "import.folder.counts": "Pressless found {pages}, {photographs} and {files}.",
    "import.folder.left": "These will not come across:",
    "import.folder.look": (
        "Your site keeps its own look. Its stylesheets become the site's style code, which "
        "you can change later."
    ),
    "import.step.export": "Your WordPress export",
    "import.step.media": "Your photographs and files",
    "import.step.gaps": "Anything missing",
    "import.step.look": "A look",
    "import.step.bring": "Bring it in",
    "import.export.how": (
        "Pressless reads the file WordPress makes of your whole site. To make it, sign "
        "in to your WordPress site and:"
    ),
    "import.export.1": "Choose <b>Tools</b>, then <b>Export</b>.",
    "import.export.2": "Choose <b>All content</b>.",
    "import.export.3": (
        "Press <b>Download Export File</b>. Your browser saves a file ending in .xml."
    ),
    "import.export.choose": "Choose the export file",
    "import.export.held": "Pressless has your export. Press Next.",
    "import.export.none": "Choose your WordPress export file first.",
    "import.export.refused": (
        "That file is not a WordPress export Pressless can read, so it was not kept. "
        "Choose the .xml file WordPress made."
    ),
    "import.export.too_large": (
        "That file is larger than any WordPress export Pressless reads, so it was not kept."
    ),
    "import.media.counts": "Your export holds {posts}, {pages} and {files}.",
    "import.count.posts.one": "{count} post",
    "import.count.posts.many": "{count} posts",
    "import.count.pages.one": "{count} page",
    "import.count.pages.many": "{count} pages",
    "import.count.held.one": "{count} photograph or file",
    "import.count.held.many": "{count} photographs and files",
    "import.count.published.one": "{count} published entry",
    "import.count.published.many": "{count} published entries",
    "import.count.drafts.one": "{count} draft",
    "import.count.drafts.many": "{count} drafts",
    "import.count.comments.one": "{count} comment",
    "import.count.comments.many": "{count} comments",
    "import.count.photographs.one": "{count} photograph",
    "import.count.photographs.many": "{count} photographs",
    "import.count.files.one": "{count} file",
    "import.count.files.many": "{count} files",
    "import.media.fetching": (
        "Pressless is copying them from your old site: {done} of {total} so far. Keep this "
        "page open; if Pressless closes, it carries on from here next time."
    ),
    "import.media.done": "Every photograph and file came across. Press Next.",
    "import.media.missing": (
        "{count} could not be copied from your old site. Press Next to see which."
    ),
    "import.media.wait": "Pressless is still copying. Wait until it says it has finished.",
    "import.media.retry": "Press Next to try copying them again.",
    "import.gaps.none": "Nothing is missing. Press Next.",
    "import.gaps.list.one": "{count} could not be copied from your old site:",
    "import.gaps.list.many": "These {count} could not be copied from your old site:",
    "import.gaps.how": (
        "If you can, download the folder <b>wp-content/uploads</b> from your web host as "
        "one ZIP file: most hosts' File Manager can compress a folder and download it. "
        "Then choose that ZIP here, and Pressless takes what is missing from it. Or press "
        "Next to go on without them; each is listed at the end."
    ),
    "import.gaps.choose": "Choose the ZIP file",
    "import.gaps.filled.one": "{count} was taken from the ZIP file.",
    "import.gaps.filled.many": "{count} were taken from the ZIP file.",
    "import.gaps.refused": (
        "That file could not be used. Choose a ZIP file of the uploads folder."
    ),
    "import.gaps.unwritten": (
        "Pressless could not save every file from that ZIP file on this computer: {why}. "
        "The ones it saved are kept."
    ),
    "import.gaps.damaged": (
        "That ZIP file is damaged partway through, so Pressless stopped taking files "
        "from it. The ones it took are kept."
    ),
    "import.look": (
        "Your WordPress theme does not come across, so choose how your site looks. You "
        "can change it later on the Look screen."
    ),
    "import.look.choose": "Choose one of the looks.",
    "import.bring": (
        "Press Next to bring your site in. It is written all at once, and nothing is on "
        "the web until you publish it."
    ),
    "import.report.title": "Your site is in Pressless",
    "import.report.about": (
        "This is what came across, and everything that did not come across as written. "
        "It is also kept in the import folder, as report.txt."
    ),
    "import.report.counts": "{published}, {drafts}, {comments}, {photographs} and {files}.",
    "import.report.pages": "Pages: {pages}.",
    "import.report.menu": "The menu came from {menu}.",
    "import.report.other_menus": "Other menus, not brought in: {menus}.",
    "import.report.review": "{slug} arrived as a draft: it was waiting for review.",
    "import.report.scheduled": "{slug} arrived as a draft: it was scheduled for {date}.",
    "import.report.unfetched": "{place} did not come across: {why}.",
    "import.report.renamed": "{wanted} was already taken, so it is now {given}.",
    "import.report.renamed_file": "{place} shared its name, so it is now {name}.",
    "import.report.other_type.one": "{count} item of the kind {kind} was not brought in.",
    "import.report.other_type.many": "{count} items of the kind {kind} were not brought in.",
    "import.report.dropped": "{where}: {what}.",
    "import.report.counts.folder": "{photographs} and {files}.",
    "import.report.moved": "{path} is now the page {name}. Its old address forwards to it.",
    "import.report.inside": (
        "{path} is now part of each page that used it. Check any script still works: one "
        "that names a file by its old address will not find it."
    ),
    "import.report.sheet_for_some": (
        "{path} was used by only some pages. Its rules now reach every page."
    ),
    "import.folder.why.dot": "its name begins with a dot, which marks a file not for the site",
    "import.folder.why.large": "it is larger than the {mib} MiB Pressless keeps",
    "import.folder.why.segment": "Windows cannot hold a name in its path",
    "import.folder.why.twin": "another file has the same name, but for capital letters",
    "import.folder.why.twin_folder": (
        "a folder in its path has the same name as another, but for capital letters"),
    "import.folder.why.long": "a name in its path is longer than Linux can hold",
    "import.folder.why.too_long": "its whole path is longer than this computer can hold",
    "import.folder.why.unwritable": "this computer could not write it there ({why})",
    "import.folder.why.cname": "it says which web address GitHub serves, and stays on GitHub",
    "import.folder.why.lost": (
        "GitHub would serve it at every missing address, where an old address's forward "
        "would reload for ever"
    ),
    "import.folder.why.verification": "it proves to a search engine that the site is yours",
    "import.folder.why.sheet": "no page links this stylesheet",
    "import.folder.why.deep": (
        "it is reached only through more than {most} stylesheets, each importing the next"),
    "import.folder.why.script": (
        "no page uses this script in a way Pressless can carry inside the page"
    ),
    "import.folder.why.svg": (
        "Pressless keeps an SVG only as a small picture a page shows, and this is not one"
    ),
    "import.folder.why.kind": "it is not a kind of file Pressless keeps",
    "import.fetch.why.no_room": "there was no room left on this drive",
    "import.fetch.why.too_slow": "it was still arriving after {minutes} minutes",
    "import.fetch.why.not_found": "the old site's name could not be found",
    "import.fetch.why.not_web": "its address is not a web address",
    "import.fetch.why.out_of_the_site": "it redirected out of the site",
    "import.fetch.why.parent": "its address climbs out of the site",
    "import.fetch.why.too_many": "the site holds too many files to bring in whole",
    "import.fetch.why.port": "its address names no port Pressless can use",
    "import.fetch.why.inside": "its address leads inside this computer or its network",
    "import.fetch.why.moved_nowhere": "the old site answered {status} and named no address",
    "import.fetch.why.answered": "the old site answered {status}",
    "import.fetch.why.silent": "the old site sent nothing for {seconds} seconds",
    "import.fetch.why.connection": "the connection failed ({what})",
    "import.fetch.why.cut_short": "the old site stopped sending before the end",
    "import.fetch.why.redirects": "the old site redirected it more than {most} times",
    "import.folder.front": "with no index page, {path} became the front page",
    "import.folder.not_carried": "a link to {path}, which did not come across",
    "import.folder.carried_link": (
        "a link to {path}, which came across only inside the pages that use it, "
        "not as a file a link can reach"
    ),
    "import.folder.base": (
        "it has a base element, which changes what its links mean, so they were left as written"
    ),
    "import.folder.older": "it was in an older encoding, and is now UTF-8",
    "import.folder.marks": "it held marks Pressless itself uses, which were removed",
    "import.folder.up": (
        "it holds the words {{{{UP}}}}, which Pressless fills with the way up to the site's root"),
    "import.folder.no_main": (
        "its main content could not be marked out, so the visual editor cannot reach it"
    ),
    "import.folder.own_header": "it keeps its own header",
    "import.folder.own_footer": "it keeps its own footer",
    "import.folder.own_menu": "it keeps its own menu, which the Menu screen does not change",
    "import.folder.no_header": "the pages share no header, so none was parted out",
    "import.folder.no_footer": "the pages share no footer, so none was parted out",
    "import.folder.no_menu": "the pages share no menu, so the Menu screen changes nothing shown",
    "import.folder.menu_stays": (
        "the menu stays in each page, so the Menu screen changes nothing the site shows"
    ),
    "import.folder.menu_unusual": (
        "this menu is kept as written, so a new page will not join it by itself"
    ),
    "import.folder.current_marks": (
        "Pressless now marks the current link with aria-current, so the site's own rule "
        "for its active, current or selected class no longer applies"
    ),
    "import.folder.unnamed": "nothing names this file, so it is kept but not published",
    "setup.google.on": (
        "Visitor numbers are on: <a href=\"/setup/google\">change the site or turn them "
        "off</a>."
    ),
    "setup.google.offer": (
        "Optional: <a href=\"/setup/google\">see how many people read your site</a>, from "
        "Google Analytics."
    ),
    "setup.privacy.failed": (
        "Your settings are saved, but the Privacy page or its link could not be added. Saving "
        "again tries once more."
    ),
    "setup.privacy.page": (
        "Your site now has a Privacy page saying what it records about visitors. Open it from "
        "Your pages and add how people can reach you."
    ),
    "setup.privacy.link": "Your footer now links to the Privacy page.",
    "setup.cannot_finish": "Setup cannot finish on this computer.",
    "setup.name_not_moved": (
        "Pressless could not move your site's name into your site's own files, and will try "
        "again next time it starts: {reason}"
    ),
    "setup.shortcuts.unavailable": (
        "Pressless can add itself to the menu and the desktop only when it runs from the "
        "file you downloaded."
    ),
    "setup.shortcuts.title.windows": "Start Menu and desktop",
    "setup.shortcuts.title": "App menu and desktop",
    "setup.shortcuts.start_menu": "the Start Menu",
    "setup.shortcuts.app_menu": "your app menu",
    "setup.shortcuts.menu": "Put Pressless in {menu}",
    "setup.shortcuts.desktop": "Put a Pressless icon on the desktop",
    "setup.shortcuts.untick": "Untick a box and save to take that one away again.",
    "setup.shortcuts.save": "Save these",
    "setup.shortcuts.pinning.windows": (
        "Pressless is in the Start Menu. To pin it to the taskbar, find it in the Start "
        "Menu, right-click it and choose Pin to taskbar."
    ),
    "setup.shortcuts.pinning": (
        "Pressless is in your app menu. To add it to your panel, find it in the menu, "
        "right-click it and choose the option that pins it or adds it to the panel. Its name "
        "differs between desktops."
    ),
    "setup.shortcuts.removed": "Pressless is no longer in {menu}.",
    "setup.shortcuts.icon_added": "There is a Pressless icon on your desktop.",
    "setup.shortcuts.icon_removed": "The Pressless icon is gone from your desktop.",
    "setup.shortcuts.unchanged": "Nothing needed changing.",
    # The visitor numbers page (dashboard.py).
    "dashboard.title": "Who is reading",
    "dashboard.window.7": "Last 7 days",
    "dashboard.window.7.phrase": "the last 7 days",
    "dashboard.window.28": "Last 4 weeks",
    "dashboard.window.28.phrase": "the last 4 weeks",
    "dashboard.window.365": "Last 12 months",
    "dashboard.window.365.phrase": "the last 12 months",
    "dashboard.off": (
        "Visitor numbers are off. Pressless can read them from Google Analytics if you sign "
        "in with Google: <a href=\"{page}\">turn on visitor numbers</a>."
    ),
    "dashboard.sign_in_again": (
        "If Google no longer accepts the sign-in, <a href=\"{page}\">sign in again</a>."
    ),
    "dashboard.stale": (
        "Google gave no new numbers just now, so these are the numbers from {when}."
    ),
    "dashboard.updated": "Last updated {when}.",
    "dashboard.count.none": "Nobody read your site in {window}, as far as Google can tell.",
    "dashboard.count.one": "<b>{count}</b> <span>person read your site in {window}.</span>",
    "dashboard.count.many": "<b>{count}</b> <span>people read your site in {window}.</span>",
    "dashboard.day": "{day}: {people}",
    "dashboard.nobody": "nobody",
    "dashboard.each_day": "People each day",
    "dashboard.each_month": "People each month",
    "dashboard.where": "Where they are",
    "dashboard.country": "Country",
    "dashboard.where_within": "Which province or state",
    "dashboard.region": "Province or state",
    "dashboard.people": "People",
    "dashboard.unknown_country": "Somewhere Google could not tell",
    "dashboard.how": "How they found you",
    "dashboard.came_from": "Came from",
    "dashboard.visits": "Visits",
    "dashboard.channel.organic_search": "A search engine",
    "dashboard.channel.paid_search": "A search advert",
    "dashboard.channel.direct": "Typed the address or used a bookmark",
    "dashboard.channel.referral": "A link on another site",
    "dashboard.channel.organic_social": "Social media",
    "dashboard.channel.paid_social": "A social media advert",
    "dashboard.channel.email": "An email",
    "dashboard.channel.organic_video": "A video site",
    "dashboard.channel.unassigned": "Google could not tell",
    "dashboard.what": "What they read",
    "dashboard.page": "Page",
    "dashboard.views": "Views",
    "dashboard.time_on_page": "Time on page",
    "dashboard.minutes": "{minutes}m {seconds}s",
    "dashboard.seconds": "{seconds}s",
    "dashboard.people.one": "{count} person",
    "dashboard.people.many": "{count} people",
    "dashboard.when": "{date} at {clock}",
    # PRESS-0337: the AI helper. The AI app reads the assistant. sentences
    # that are not the screen's.
    "assistant.title": "AI helper",
    "assistant.about": (
        "An AI app on this computer, such as Claude, can write and edit your site "
        "through Pressless. Nothing is published, undone or put in the bin until you press "
        "Yes in Pressless. It cannot reach your keys, your settings, or any page's code."
    ),
    "assistant.on": "On: an AI app can connect while Pressless is open.",
    "assistant.off": "Off: no AI app can connect.",
    "assistant.unopened": (
        "Pressless could not write the file an AI app finds it by, in Pressless's own "
        "folder, so no AI app can connect. Check that the folder can be written to, then "
        "switch the helper on again."
    ),
    "assistant.switch_on": "Switch on",
    "assistant.switch_off": "Switch off",
    "assistant.connect": "Connecting an AI app",
    "assistant.program": "The AI app starts this program, with this argument:",
    "assistant.block": "Or, where the app asks for its settings as text:",
    "assistant.no_program": (
        "Pressless cannot tell where its program is, so there is nothing for an AI app "
        "to start. If Pressless was moved or removed while it was open, start it again "
        "from where it is now."),
    "assistant.copy": "Copy",
    "assistant.app.claude_desktop": "Claude Desktop",
    "assistant.app.claude_code": "Claude Code",
    "assistant.app.other": "Another AI app",
    "assistant.connect.about": (
        "Pressless can connect Claude Desktop for you. The button adds Pressless to Claude "
        "Desktop's settings file and keeps everything else in it. A copy of the file as it "
        "was is kept beside it."
    ),
    "assistant.connect.button": "Connect Claude Desktop",
    "assistant.connect.done": (
        "Claude Desktop is connected. Quit Claude Desktop fully and start it again. Closing "
        "its window can leave it running."
    ),
    "assistant.connect.not_found": (
        "Pressless could not find Claude Desktop on this computer, so it changed nothing. "
        "Install Claude Desktop and open it once, then press the button again."
    ),
    "assistant.connect.unreadable": (
        "Pressless could not read or change Claude Desktop's settings file, so it is as it "
        "was. "
        "Follow the steps below instead."
    ),
    "assistant.steps.claude_desktop": (
        "To do it by hand instead: open Settings, then Desktop app. At the bottom of that "
        "page, click Manage beside Extensions, then Edit config. A folder opens with a file "
        "selected: open that file in a text editor. Paste the text above into it, keeping "
        "what is already there, save it, and start Claude Desktop again."
    ),
    "assistant.steps.claude_code": (
        "Copy this line, paste it into a terminal, and press Enter. Claude Code then finds "
        "Pressless whichever folder it starts in."
    ),
    "assistant.steps.other": (
        "An app that can start a local MCP server may work too: give it the program and "
        "argument above. Pressless is checked only with the two apps named here."
    ),
    "assistant.next.would_replace": (
        "If the writer means to replace it, they press Publish in Pressless and choose "
        "Replace the site on GitHub; then ask to publish again."
    ),
    # PRESS-0402: the rest of assistant._CHAT_NEXT, each a screen's next step
    # that points below. {log} is assistant.log.
    "assistant.log": "Pressless's log ({file}, in the Pressless-data folder beside the program)",
    "assistant.next.again": (
        "Try again. If it keeps happening, the writer can send {log} to whoever helps them."
    ),
    "assistant.next.again_later": (
        "Try again later. If it keeps happening, the writer can send {log} to whoever helps "
        "them."
    ),
    "assistant.next.unforeseen": (
        "Try again, and the writer can send {log} to whoever helps them."
    ),
    "assistant.next.send_log": "The writer can send {log} to whoever helps them.",
    "assistant.next.settings": (
        "Pressless changed nothing in them. The writer can send {log} to whoever helps them."
    ),
    "assistant.next.build_stopped": (
        "{log} names the file. The writer can check it, then ask again. If it keeps "
        "happening, they can send the log to whoever helps them."
    ),
    "assistant.next.credential": (
        "If the writer's keyring is locked, they unlock it, then ask again; otherwise they "
        "enter it again in Pressless's Settings. If it keeps happening, they can send {log} "
        "to whoever helps them."
    ),
    "assistant.next.too_large": (
        "If a large file was added, remove or shrink it, then try again. If it keeps "
        "happening, the writer can send {log} to whoever helps them."
    ),
    "assistant.next.unfetchable": (
        "{log} names the file. The writer renames it on the site and publishes; then ask "
        "again."
    ),
    "assistant.next.unsendable": (
        "{log} names the file. The writer renames it in the site and publishes again."
    ),
    "assistant.next.nothing_to_publish": (
        "Publish an entry first, or the writer turns the journal off on Pressless's Journal "
        "screen. If entries have gone missing, they can send {log} to whoever helps them."
    ),
    "assistant.next.takeover": (
        "The writer presses Publish in Pressless and follows Switch your site to Pressless, "
        "which says what changes first; then ask to publish again."
    ),
    "assistant.open_pressless": (
        "Pressless is not open, or its AI helper is switched off. Ask the writer to open "
        "Pressless and switch on AI helper, then try again."
    ),
    "assistant.still_working": (
        "Pressless took too long to answer, and may still be doing this. Check with "
        "site_overview, or request_status for a request, before trying again."
    ),
    "assistant.restart_app": (
        "Pressless was updated after this AI app started its helper. Restart the AI app."
    ),
    "assistant.bad_call": "That call cannot run: {why}.",
    # assistant_tools.problem's reasons, each the {why} of assistant.bad_call.
    # {type} is a JSON type's name, as the tool list gives it.
    "assistant.why.no_tool": "there is no tool {tool}",
    "assistant.why.not_object": "the arguments are not an object",
    "assistant.why.needs": "{tool} needs {argument}",
    "assistant.why.takes_no": "{tool} takes no {argument}",
    "assistant.why.type": "{argument} must be {type}",
    "assistant.why.whole_number": "{argument} must be a whole number",
    "assistant.why.one_of": "{argument} must be one of {choices}",
    "assistant.why.items": "each item of {argument} must be {type}",
    "assistant.not_json": "That call cannot run: it is not a JSON object.",
    "assistant.bad_data": "The file's data is not base64.",
    "assistant.one_waiting": (
        "A request is already waiting for the writer's answer. Ask request_status until it "
        "is answered."
    ),
    "assistant.locked_section": (
        "That change adds, changes, moves or removes a script, style or code section, which "
        "the AI helper may not do. Keep each locked section as it is, in its place."
    ),
    "assistant.sections_owed": "Give the page's sections.",
    "assistant.links_owed": "The navigation takes links, not sections.",
    "assistant.entry_or_page": "Name an entry or a page, not both.",
    "assistant.own_stylesheets": (
        "This site uses its own stylesheets, so its look is changed in Pressless's Look "
        "screen, not by the AI helper."
    ),
    "assistant.box.undo": "Put your site back as it was before the last publish.",
    # A name in the box may be the AI app's own text, so each is quoted.
    "assistant.box.remove": "Remove the page “{name}” from your site, now.",
    "assistant.box.rename": "Rename the page “{name}” to “{to}”, now.",
    "assistant.box.bin": "Put “{name}” in the bin.",
    "assistant.box.discard": "Throw away the changes waiting on “{name}”.",
    "assistant.status.waiting": (
        "Waiting for the writer's answer in Pressless's own window. Tell the writer, and ask "
        "again once they say they have answered. It waits up to 30 minutes."
    ),
    "assistant.status.refused": "The writer said not yet. Nothing changed.",
    "assistant.status.expired": "Nobody answered within 30 minutes. Nothing changed.",
    "assistant.status.running": "Running now.",
    "assistant.status.done": "Done.",
    "assistant.status.failed": "It did not finish.",
    "assistant.status.unknown": (
        "Pressless does not know that request. It may have been restarted since."
    ),
    "failure.assistant.Refused.what": "{said}",
    "failure.assistant.Refused.next": "Nothing changed.",
    # JPEG XL support (jpegxl_screen.py): its line in Settings.
    "jpegxl.line": "JPEG XL photographs: not added yet.",
    "jpegxl.ready": "JPEG XL photographs: ready.",
    "jpegxl.add": "Add JPEG XL support ({size} MB)",
    "jpegxl.no_connection": (
        "JPEG XL support could not be downloaded. Check your internet connection and try again."
    ),
    "jpegxl.disk_full": (
        "There is not enough room on this computer for JPEG XL support. Free some space, then "
        "try again."
    ),
    "jpegxl.not_writable": (
        "JPEG XL support could not be saved, because Pressless may not change the folder it "
        "runs from."
    ),
    "jpegxl.rejected": "The download was not the expected file, so it was thrown away.",
    "jpegxl.no_decoder": (
        "JPEG XL photographs cannot be read on this computer. Pressless's decoder runs on "
        "Windows, and on Linux on 64-bit Intel or AMD."
    ),
    # Updating (updating.py): the offer, the switch, Update now's pages and console line.
    "updating.offer": "Pressless {version} is ready to install. Your sites stay where they are.",
    "updating.update_now": "Update now",
    "updating.later": "Later",
    "updating.skip": "Skip this version",
    "updating.changes": "What is new since version {version}",
    "updating.changes.version": "Version {version}",
    "updating.checking": "Pressless looks for a new version each time it starts.",
    "updating.stop_looking": "Stop looking",
    "updating.not_checking": "Pressless does not look for new versions.",
    "updating.look": "Look when Pressless starts",
    "updating.installing": (
        "Pressless is installing version {version} and will open again by itself in a "
        "moment. This tab carries on by itself once it is back. If a new tab opens "
        "instead, use that one."
    ),
    "updating.not_reopened": (
        "Pressless is updated to version {version} but could not open again by itself. Close "
        "its window and start it again."
    ),
    "updating.console": "Pressless is updating. You can close this window.",
    # Restarting Pressless from Settings (restarting.py).
    "restarting.link": "Restart Pressless",
    "restarting.ask.title": "Restart Pressless?",
    "restarting.ask": (
        "Pressless will close and open again. Pressless tabs open now carry on once it is "
        "back, but anything typed in another tab and not saved is lost, so save it first."
    ),
    "restarting.restart": "Restart",
    "restarting.back": "Go back to Settings",
    "restarting.going.title": "Pressless is restarting.",
    "restarting.going": (
        "This tab carries on by itself once Pressless is back. If a new tab opens "
        "instead, use that one."
    ),
    # The Sites screen (sites_screen.py, PRESS-0223).
    "sites_screen.title": "Your sites",
    # Another site opens in a new tab: an old tab is never handed over (PRESS-0428).
    "sites_screen.going": "It opens again in a new tab in a moment. You can close this one.",
    "sites_screen.about": (
        "Pressless can look after more than one website. Opening another one restarts "
        "Pressless in a new tab, so save anything you are writing first."
    ),
    "sites_screen.open_now": "(open now)",
    "sites_screen.open": "Open",
    "sites_screen.remove": "Remove",
    "sites_screen.remove.keep": "Keep it",
    "sites_screen.remove.title": "Remove {site} from this list?",
    "sites_screen.remove.what": (
        "Pressless saves it first as one file in the {folder} folder, where your backups go, "
        "and then deletes it from this computer. Its site on GitHub stays on the web. To "
        "bring it back, open that file here."
    ),
    "sites_screen.removed": (
        "Removed. It is saved as {file} in the {folder} folder, which you can open here to "
        "bring it back."
    ),
    "sites_screen.new": "Start a new site",
    "sites_screen.unnamed": "New site",
    "sites_screen.not_a_site": "That site is not here any more. Choose one from the list.",
    "sites_screen.file_title": "Save or open a whole site",
    "sites_screen.file_about": (
        "A whole site, its writing, photographs and settings, saves as one file. Open that "
        "file here, or in Pressless on another computer, and it becomes a site again. The "
        "publishing key is not in the file, so Settings asks for it once the site opens."
    ),
    "sites_screen.save": "Save this site to a file",
    "sites_screen.open_file": "Open a site file",
    "sites_screen.file_unnamed": "Pressless site",
    "sites_screen.file_refused": (
        "That file could not be opened as a site. No site has changed. Choose a file "
        "Pressless saved."
    ),
    "sites_screen.file_newer": (
        "A newer Pressless saved that file. No site has changed. Update Pressless, then "
        "open the file again."
    ),
    "script.sites.opening": "Opening…",
    # A file box on the Sites and Import screens (face.file_box).
    "script.file_box.unreachable": (
        "Pressless could not reach itself, so the file was not sent. Nothing has changed. "
        "Check Pressless is still running, then try again."
    ),
    "script.file_box.sending_folder": "Sending the folder…",
    "script.file_box.too_large": (
        "That folder is too large to send in one go, so nothing was sent. Put it into a ZIP "
        "file, then choose that."
    ),
    "script.file_box.unreadable": (
        "Pressless could not read a file in that folder, so nothing was sent. Check the "
        "folder is still there, then try again."
    ),
    "sites_screen.move.button": "Move Pressless to a new computer",
    "sites_screen.move.title": "Move Pressless to a new computer",
    "sites_screen.move.step_save": "1. Save each site to a file",
    "sites_screen.move.save": (
        "Save every site you want to take. Each one downloads as a file, usually into "
        "your Downloads folder."
    ),
    "sites_screen.move.save_one": "Save {site}",
    "sites_screen.move.step_carry": "2. Take the files to the new computer",
    "sites_screen.move.carry": (
        "Copy the files onto a USB stick, or into a cloud folder both computers reach. "
        "Then download Pressless on the new computer and start it."
    ),
    "sites_screen.move.step_open": "3. Open each file there",
    "sites_screen.move.open": (
        "On the new computer, go to the Sites screen and use Open a site file for each "
        "file. The publishing key is never in a file, so enter it in Settings once each "
        "site opens."
    ),
    # The last backup's failure (backups.make_due), shown below the backups folder.
    "backups.trouble": "The last backup could not be made in the {folder} folder: {reason}.",
    "sites_screen.backups.title": "Daily backups",
    "sites_screen.backups.about": (
        "Each day Pressless saves every site to a file by itself, and keeps the last seven "
        "of each. A backup on another drive, a USB stick or a cloud folder, is safe even "
        "if this computer is lost."
    ),
    "sites_screen.backups.default_folder": (
        "Backups go to the Pressless-backups folder beside the program."
    ),
    "sites_screen.backups.chosen_folder": "Backups go to the folder you chose.",
    "sites_screen.backups.folder": "Another folder: paste its whole address",
    "sites_screen.backups.use": "Use this folder",
    "sites_screen.backups.chosen": "Backups now go to the folder you chose.",
    "sites_screen.backups.not_a_folder": (
        "That is not the address of a folder. Open the folder, copy its whole address, "
        "and paste it here."
    ),
    # Suggest or report a problem (report.py). The issue form it fills stays English.
    "report.what": (
        "This opens a new issue on Pressless's page on GitHub, with a short form already "
        "filled in: which Pressless you have, the system it runs on, and three questions for "
        "you to answer. Nothing else is sent, and you can read and change all of it before "
        "you submit it."
    ),
    "report.public": (
        "<strong>An issue is public</strong>: anyone can read it. Leave out your site's "
        "address, your writing and your publishing key."
    ),
    "report.security": (
        "Found a security problem? Please do not report it here. Use GitHub's <a "
        "href=\"{address}\" target=\"_blank\" rel=\"noopener noreferrer\">private report</a> "
        "instead."
    ),
    "report.open": (
        "<a href=\"{address}\" target=\"_blank\" rel=\"noopener noreferrer\">Open the report on "
        "GitHub</a>"
    ),
    "report.log": (
        "Something went wrong? Send your log too, so the developer can see what happened."
    ),
    # Send my log (sendlog.py, PRESS-0436), on Report a problem and failure pages.
    "sendlog.button": "Send my log",
    "sendlog.what": (
        "This sends Pressless's two log files to its developer, with your Pressless version "
        "and the name of your system."
    ),
    "sendlog.holds": (
        "The log says what Pressless did and what went wrong. It names your site, its pages "
        "and its files. It is written to leave out your keys, passwords, account names and "
        "full paths. If Google refused a request, it keeps Google's own short error "
        "message, which can name your Analytics property or YouTube channel."
    ),
    "sendlog.where": (
        "It goes privately to the developer, through Cloudflare and GitHub, and is kept where "
        "only the developer can read it."
    ),
    "sendlog.send": "Send",
    "sendlog.not_now": "Not now",
    "sendlog.sent": (
        "Sent. Thank you. If you write to the developer about this, quote the reference "
        "<strong>{reference}</strong>."
    ),
    # About Pressless (about.py), and setup's welcome step (PRESS-0278).
    "about.version": "This is Pressless {version}.",
    "about.independent": (
        "Pressless is an independent project. It is not made by, affiliated with or endorsed "
        "by GitHub, Netlify, Google or WordPress. You are responsible for what you publish, and "
        "for following the terms of use of the host your site is on, such as GitHub Pages or "
        "Netlify."
    ),
    "about.licence": (
        "It is free to use, change and share, under the MIT licence. Its source is on <a "
        "href=\"{address}\" target=\"_blank\" rel=\"noopener noreferrer\">Pressless's page "
        "on GitHub</a>."
    ),
    # Usage reports (usage.py), and their step in setup (PRESS-0262).
    "usage.title": "Usage reports",
    "usage.explain": (
        "Pressless can send anonymous reports of which screens you use, where setup stops and "
        "what goes wrong, with its version and your system. They help us fix what gets in "
        "people's way. They never hold your writing, your pages' names, your site's address "
        "or your files. You can see every report sent, and turn them off at any time, under "
        "Usage reports."
    ),
    "usage.agree": "Send anonymous usage reports",
    "usage.yes": "Yes, send them",
    "usage.no": "No thanks",
    "usage.on": "Usage reports are on.",
    "usage.off": "Usage reports are off. Nothing is sent.",
    "usage.turn_on": "Turn usage reports on",
    "usage.turn_off": "Turn usage reports off",
    "usage.sent": "Reports sent, newest first",
    "usage.none_sent": "No reports have been sent.",
    "usage.unavailable": (
        "Usage reports are not available in this copy of Pressless, so nothing is sent."
    ),
    # The cheat sheet (cheatsheet.py); each mark's own row is the mark.* family.
    "cheatsheet.you_type": "You type",
    "cheatsheet.does": "What it does",
    "cheatsheet.panel": "Cheat sheet: how to style your words",
    "cheatsheet.print": "A page to print",
    "cheatsheet.title": "Pressless cheat sheet",
    "cheatsheet.where": "Type these in the box where you write an entry.",
    # The manual (manual.py); its own words are in manual_files, not here.
    "manual.title": "Pressless manual",
    "manual.search": "Search the manual",
    "script.manual.found_one": "{count} task matches.",
    "script.manual.found": "{count} tasks match.",
    "script.manual.none": "No task matches. Try fewer words.",
    # The theme picker in the top bar (themes.py).
    "themes.label": "Theme",
    "themes.follow": "Follow my computer",
    # Its text-size picker beside it (PRESS-0338).
    "themes.size.label": "Text size",
    "themes.size.normal": "Normal",
    "themes.size.large": "Large",
    "themes.size.larger": "Larger",
    "themes.size.largest": "Largest",
    "themes.group.basic": "Basic",
    "themes.group.games": "Inspired by games",
    "themes.group.films": "Inspired by films",
    "themes.group.tv": "Inspired by TV",
    "themes.light": "Light",
    "themes.dark": "Dark",
    "themes.contrast_light": "High contrast, light",
    "themes.contrast_dark": "High contrast, dark",
    "themes.wasteland": "Wasteland terminal",
    "themes.forest_hero": "Forest hero",
    "themes.silver_sword": "Silver sword",
    "themes.neon_city": "Neon city",
    "themes.blocky_overworld": "Blocky overworld",
    "themes.pipe_land": "Pipe land",
    "themes.speed_zone": "Speed zone",
    "themes.ringworld": "Ringworld",
    "themes.test_chamber": "Test chamber",
    "themes.bonfire": "Bonfire",
    "themes.valley_farm": "Valley farm",
    "themes.hyperspace": "Hyperspace",
    "themes.digital_rain": "Digital rain",
    "themes.replicant_night": "Replicant night",
    "themes.middle_realm": "Middle realm",
    "themes.dream_house": "Dream house",
    "themes.spice_desert": "Spice desert",
    "themes.upside_down": "Upside down",
    "themes.desert_lab": "Desert lab",
    "themes.winter_is_near": "Winter is near",
    "themes.yellow_town": "Yellow town",
    "themes.time_box": "Time box",
    "themes.bounty_hunter": "Bounty hunter",
    # Templates (templates.py): the Journal's card, a template's page, and the starters.
    "templates.yours": "Your templates",
    "templates.unreadable": "Pressless cannot open your templates folder.",
    "templates.name": "Name",
    "templates.new": "New template",
    "templates.about": (
        "The template <strong>{name}</strong>. It is never put on\nyour site as a page; "
        "starting something new can begin from it."
    ),
    "templates.save": "Save",
    "templates.bin": "Bin this template",
    "templates.poem": "A poem",
    "templates.poem.body": (
        "The first line of the poem\nThe second line\n\nA blank line starts the next verse."
    ),
    "templates.lyric": "A lyric with verses",
    "templates.lyric.body": (
        "{{muted}}Verse 1{{/}}\nThe first line of the verse\nThe next "
        "line\n\n{{muted}}Chorus{{/}}\nThe chorus, written once\n\n{{muted}}Verse 2{{/}}\nThe "
        "second verse"
    ),
    "templates.photograph": "An entry around one photograph",
    "templates.photograph.body": (
        "{{photo: your-photograph.jpg | A caption for it}}\n\nA few lines about the photograph."
    ),
    "templates.journal": "A plain journal entry",
    "templates.journal.body": "What happened, in your own words.",
    # The desktop and menu shortcut's tooltip (shortcuts.py).
    "shortcuts.comment": "Write and publish your own site",
    # The starter site and its Privacy page (starter.py).
    "starter.header_note": "The site's header: every page is built with it.",
    "starter.footer_note": "The site's footer: every page is built with it.",
    "starter.menu": "Primary",
    "starter.home": "Home",
    "starter.about": "About",
    "starter.welcome": "Welcome to {name}",
    "starter.home.words": (
        "This is your homepage. Change these words to say what your site is about."
    ),
    "starter.about.title": "About — {name}",
    "starter.about.words": "Say who you are and what this site is for.",
    "starter.this_site": "this site",
    "starter.privacy": "Privacy",
    "starter.privacy.title": "Privacy — {name}",
    "starter.privacy.counting": (
        "This site counts its visits with Google Analytics, a service run by Google. Google "
        "Analytics uses cookies, small files your browser keeps, to tell one visit from "
        "another."
    ),
    "starter.privacy.counted": (
        "What is counted: the pages read, the country and region a visit comes from, and the "
        "kind of device and browser used. The counts are used only to see how the site is "
        "read."
    ),
    "starter.privacy.policy": (
        "Google's own privacy policy says what Google does with this information: <a "
        "href=\"https://policies.google.com/privacy\">policies.google.com/privacy</a>. To stop "
        "Google Analytics counting your visits to any site, you can install Google's <a "
        "href=\"https://tools.google.com/dlpage/gaoptout\">opt-out browser add-on</a>."
    ),
    "starter.privacy.questions": (
        "Questions about your information: replace this sentence with how to reach the "
        "person who runs this site."
    ),
    "starter.privacy.votes": (
        "Entries on this site have Like and Dislike buttons. Pressing one keeps a random id in "
        "your browser and your vote in a Google Firebase database. Your vote and the random id "
        "can be read by anyone."
    ),
    "starter.privacy.votes.who": (
        "No name, email address or account is involved. Google sees your internet address when "
        "you press a button or read the counts. Google's own privacy policy says what Google "
        "does with this information: <a href=\"https://policies.google.com/privacy\">"
        "policies.google.com/privacy</a>."
    ),
    "starter.privacy.recaptcha": (
        "To keep out automated votes, every entry page loads Google's reCAPTCHA and Firebase's "
        "App Check on each visit, before any button is pressed."
    ),
    # The buttons under an entry (PRESS-0211).
    "votes.like": "Like",
    "votes.dislike": "Dislike",
    # The buttons' setup screen (PRESS-0211 § 4.6).
    "votes_setup.settings_link": "Like and Dislike buttons under your entries, if you want them",
    "votes_setup.title": "Like and Dislike buttons",
    "votes_setup.not_on": (
        "The buttons are off. Your site publishes no buttons until this is set up."
    ),
    "votes_setup.on": "The buttons are on, counting in the Firebase project {project}.",
    "votes_setup.about": (
        "The counts live in your own free Firebase database, from Google. These steps make one. "
        "You do not need a billing account, and without one nothing can cost you money."
    ),
    "votes_setup.step.1": (
        "Open <a href=\"https://console.firebase.google.com\" target=\"_blank\" "
        "rel=\"noopener\">console.firebase.google.com</a> and add a project. Refuse any offer "
        "of a paid plan. Google Analytics is not needed."
    ),
    "votes_setup.step.2": (
        "Create a <b>Firestore</b> database in production mode, in the location nearest you."
    ),
    "votes_setup.step.3": (
        "In the database's <b>Rules</b>, replace the text with the text below, and publish."
    ),
    "votes_setup.step.4": (
        "In <b>Authentication</b>, press <b>Get started</b>, then turn on the"
        " <b>Anonymous</b> sign-in method."
    ),
    "votes_setup.step.5": (
        "Add a web app to the project, copy the <code>firebaseConfig</code> text it shows, and "
        "paste it into the box below."
    ),
    "votes_setup.copy": "Copy the rules",
    "votes_setup.copied": "Copied.",
    "votes_setup.warning": (
        "Once your site is published, GitHub may flag the key in that text, and Google may email "
        "you about it. That is expected: Firebase's web key is public by design."
    ),
    "votes_setup.box": "The firebaseConfig text",
    "votes_setup.app_check.title": "Optional, and best left off: App Check",
    "votes_setup.app_check": (
        "App Check makes it harder to script votes, but it puts Google's reCAPTCHA on every entry "
        "page, and every visit uses up its free allowance of 10,000 checks a month. With no "
        "billing account, the buttons then stop working until the next month."
    ),
    "votes_setup.app_check.steps": (
        "To use it anyway, register your web app in Firebase's App Check with reCAPTCHA "
        "Enterprise, and paste the site key below. Pressless cannot check this from your computer."
    ),
    "votes_setup.app_check.box": "The reCAPTCHA Enterprise site key",
    "votes_setup.save": "Save and check",
    "votes_setup.hint": (
        "That is not the whole firebaseConfig text. It needs apiKey, projectId and appId, as "
        "Firebase shows them. Nothing was saved."
    ),
    "votes_setup.hint.recaptcha": (
        "That is not a reCAPTCHA site key. Leave the box empty unless you chose App Check. "
        "Nothing was saved."
    ),
    "votes_setup.saved.title": "Saved.",
    "votes_setup.saved": (
        "The buttons appear at your next Press to site, and your Privacy page says what they "
        "record."
    ),
    "votes_setup.back": "Back to the buttons' page",
    "votes_setup.check": "Check it is ready",
    "votes_setup.off": "Turn the buttons off",
    "votes_setup.off.done": (
        "The buttons go at your next Press to site. The votes stay in your database, and your "
        "Privacy page keeps its words."
    ),
    "votes_setup.check.ready": "Ready: Google answered every check as it should.",
    "votes_setup.check.anonymous": (
        "Google refused an anonymous sign-in. Turn on Anonymous sign-in (step 4)."
    ),
    "votes_setup.check.key": (
        "Google refused the project's key. Paste the firebaseConfig text again (step 5). If "
        "you restricted the key in Google Cloud, this cannot be checked from your computer: "
        "try the buttons on your published site."
    ),
    "votes_setup.check.rules": "Google refused a vote. Paste the rules and publish them (step 3).",
    "votes_setup.check.rules_wrong": (
        "The database's rules are not the ones shown. Replace them and publish (step 3)."
    ),
    "votes_setup.check.database": "There is no database yet. Create it (step 2).",
    "votes_setup.check.unreachable": (
        "Pressless could not reach Google, so nothing is wrong yet. Try again later."
    ),
    "votes_setup.check.busy": (
        "Google asked Pressless to wait, so nothing is wrong yet. Try again in a few minutes."
    ),
    "votes_setup.check.recaptcha": (
        "With App Check on, this cannot be checked from your computer. Try the buttons on your "
        "published site."
    ),
    # The YouTube screen (youtube_screen.py, PRESS-0081).
    "youtube.settings_link": "Your YouTube channel's public figures, if you want them",
    "youtube.title": "YouTube",
    "youtube.off": "No channel is set up. <a href=\"{page}\">Set one up</a> to see its figures.",
    "youtube.to_setup": "Change the channel or the key",
    "youtube.card.ask": "<a href=\"{page}\">See your channel's figures</a>.",
    "youtube.card.read": "{title}: {views} views, as of {when}. <a href=\"{page}\">See more</a>.",
    "youtube.source": "From YouTube: its public figures, not worked out by Pressless.",
    "youtube.updated": "Fetched {when}.",
    "youtube.stale": "YouTube could not be asked, so these figures are from {when}.",
    "youtube.hidden": "hidden",
    "youtube.about": "about {count}",
    "youtube.subscribers": "Subscribers",
    "youtube.views": "Views",
    "youtube.videos": "Videos",
    "youtube.video": "Video",
    "youtube.published": "Published",
    "youtube.likes": "Likes",
    "youtube.comments": "Comments",
    "youtube.table": "Your most viewed videos",
    "youtube.some": "Showing {shown} of the {read} read, from {total} on the channel.",
    "youtube.terms": (
        "This uses YouTube's own services: see <a href=\"{terms}\">YouTube's Terms of Service</a> "
        "and <a href=\"{privacy}\">Google's Privacy Policy</a>."
    ),
    "youtube.not_on": "No channel is set up.",
    "youtube.on": "Showing the channel {channel}.",
    "youtube.turn_off": "Turn this off and remove the key",
    "youtube.about_key": (
        "YouTube gives its public figures to anyone with a key. You make your own, from your "
        "Google account, and it stays on this computer. These steps make one."
    ),
    "youtube.step.1": (
        "Go to <b>console.cloud.google.com</b> and sign in with your Google account. Click the "
        "project button at the top left, beside \"Google Cloud\", then <b>New project</b>. Give "
        "it any name and press <b>Create</b>. When it is ready, choose it with the same button. "
        "A project you already have works too: choose it instead."
    ),
    "youtube.step.2": (
        "In the search box at the top, type <b>YouTube Data API v3</b>, open it, and press "
        "<b>Enable</b>."
    ),
    "youtube.step.3": (
        "On that page, open the <b>Credentials</b> tab and press <b>Create credentials</b>, then "
        "<b>API key</b>, a new one even if you have others. Under \"Select API restrictions\", "
        "tick <b>YouTube Data API v3</b> only. "
        "Leave \"Application restrictions\" on <b>None</b>: Pressless runs on your computer, not "
        "on a website. Press <b>Create</b>, then copy the key."
    ),
    "youtube.step.4": (
        "Paste the key below, with your channel's address, and press <b>Save and check</b>."
    ),
    "youtube.box.channel": "Your channel's address, such as youtube.com/@yourname",
    "youtube.box.key": "The API key",
    "youtube.key_kept": "Leave the key empty to keep the one you have.",
    "youtube.save": "Save and check",
    "youtube.saved": (
        "Saved. YouTube knows the channel {title}. <a href=\"{page}\">See its figures</a>."
    ),
    "youtube.hint.channel": (
        "That is not a channel's address. Use the one with an @ in it, or the one with "
        "/channel/ in it."
    ),
    "youtube.hint.key": "Paste your API key too. Nothing was saved.",
    "youtube.hint.not_found": "YouTube knows no channel by that name. Nothing was saved.",
    "youtube.hint.refused": (
        "YouTube would not take that key. Check steps 2 and 3. Nothing was saved."
    ),
    "youtube.hint.unreachable": (
        "Pressless could not ask YouTube, so nothing was saved. Try again later."
    ),
    "youtube.off.done": "This is off. Pressless removed the key and the figures it kept.",
    "youtube.not_removed": (
        "Pressless could not remove everything it kept. You can also delete the key in Google's "
        "console."
    ),
    # The comments in the site's stylesheet (look.py).
    "look.style_note": (
        "Your site's look, made by Pressless's Look screen. Change it there:"
        " a change made here by hand is replaced at the next save, with a copy kept"
        " in the bin."
    ),
    "look.journal_note": "The journal's pages, should you turn it on.",
    "look.extra_note": "Your own CSS, from the box at the bottom of the Look screen.",
    # The Files screen (files_screen.py).
    "files_screen.title": "Your files",
    "files_screen.about": (
        "The songs, videos, PDFs, ZIP files and text files you have uploaded. A file goes on"
        " your website when a page uses it."
    ),
    "files_screen.none": (
        "You have not uploaded any files yet. Upload one from a video, music or download"
        " section on a page."
    ),
    "files_screen.name": "File",
    "files_screen.size": "Size",
    "files_screen.used_by": "Used on",
    "files_screen.unused": "No page",
    "files_screen.remove": "Remove",
    "files_screen.removed": "The file was moved to the bin.",
    "files_screen.header": "the header",
    "files_screen.footer": "the footer",
    "files_screen.navigation": "the menu",
    "files_screen.look": "the look",
    "files_screen.entry": "the entry {slug}",
    "files_screen.bytes": "{n} bytes",
    "files_screen.kb": "{n} KB",
    "files_screen.mb": "{n} MB",
    # The Look screen (look_screen.py).
    "look_screen.title": "Your site's look",
    "look_screen.about": (
        "Change a choice and the preview beside it shows it at once. Save keeps it here, and"
        " your website shows it once you press the look to your site."
    ),
    "look_screen.route": "How your site is styled",
    "look_screen.route.own": "Keep its own stylesheets, and add CSS on top",
    "look_screen.route.pressless": "Use a Pressless design",
    "look_screen.back": (
        "Pressing this to your site puts its own stylesheets back. Pressless keeps a copy of"
        " the current style code in the bin."
    ),
    "look_screen.extra.own_about": (
        "For anyone who knows CSS: it is added after your site's own stylesheets."
    ),
    "look_screen.saved": (
        "Saved. Your website keeps its current look until you press this one to your site."
    ),
    "look_screen.waiting": "This look is not on your site yet.",
    "look_screen.live": (
        "This is your site's look. Your changes stay on this computer until you press the"
        " look to your site."
    ),
    "look_screen.bin": "Bin this look",
    "look_screen.replaces": (
        "Pressing this to your site replaces its current style code with one made from these"
        " choices. Pressless keeps a copy of the current one in the bin."
    ),
    "look_screen.restart": "Choosing a layout here starts again from its own colours and fonts.",
    "look_screen.layout": "Layout",
    "look_screen.colours_kept": "Choosing another layout keeps your colours.",
    "look_screen.own_colours": "Use this layout's own colours",
    "look_screen.styles": "Colour styles",
    "look_screen.styles.about": (
        "Choosing one fills the colour boxes below. You can change any colour after."
    ),
    "look_screen.style.sunrise": "Sunrise",
    "look_screen.style.sunrise.about": "a personal site or journal",
    "look_screen.style.meadow": "Meadow",
    "look_screen.style.meadow.about": "writing, such as poems or stories",
    "look_screen.style.harbour": "Harbour",
    "look_screen.style.harbour.about": "news or a newsletter",
    "look_screen.style.ink": "Ink",
    "look_screen.style.ink.about": "any site, easiest to read",
    "look_screen.style.slate": "Slate",
    "look_screen.style.slate.about": "a business or a service",
    "look_screen.style.plum": "Plum",
    "look_screen.style.plum.about": "an artist or a maker",
    "look_screen.style.sand": "Sand",
    "look_screen.style.sand.about": "a café, a shop or a craft",
    "look_screen.style.coral": "Coral",
    "look_screen.style.coral.about": "a family or a children's group",
    "look_screen.style.teal": "Teal",
    "look_screen.style.teal.about": "health or wellbeing",
    "look_screen.style.night": "Night",
    "look_screen.style.night.about": "a band or an evening event",
    "look_screen.style.sky": "Sky",
    "look_screen.style.sky.about": "a school or a community group",
    "look_screen.colours": "Colours",
    "look_screen.colours.about": (
        "Light is used when a visitor's computer is set to light, and dark when it is set to"
        " dark."
    ),
    "look_screen.colour.paper": "Page background",
    "look_screen.colour.ink": "Text",
    "look_screen.colour.soft": "Quieter text",
    "look_screen.colour.link": "Links",
    "look_screen.colour.heading": "Headings",
    "look_screen.colour.band": "Header background",
    "look_screen.colour.on-band": "Header text",
    "look_screen.colour.band-soft": "Header description",
    "look_screen.colour.accent": "Menu marker",
    "look_screen.colour.foot": "Footer background",
    "look_screen.colour.on-foot": "Footer text",
    "look_screen.colour.foot-link": "Footer links",
    "look_screen.colour.line": "Lines",
    "look_screen.type": "Text and width",
    "look_screen.body_font": "Text font",
    "look_screen.heading_font": "Headings font",
    "look_screen.font.system": "Your visitor's computer's own",
    "look_screen.font.serif": "Classic, with serifs",
    "look_screen.font.humanist": "Rounded and friendly",
    "look_screen.font.mono": "Typewriter",
    "look_screen.text_size": "Text size",
    "look_screen.size.normal": "Normal",
    "look_screen.size.large": "Large",
    "look_screen.size.larger": "Larger",
    "look_screen.width": "Page width",
    "look_screen.width.narrow": "Narrow",
    "look_screen.width.medium": "The layout's own",
    "look_screen.width.wide": "Wide",
    "look_screen.effects": "Effects",
    "look_screen.effects.about": (
        "A visitor who has asked their computer for less motion sees none of these."
    ),
    "look_screen.effect.lift": "Pictures lift slightly under the pointer",
    "look_screen.effect.reveal": "Each part of a page fades in as it scrolls into view",
    "look_screen.effect.smooth": "Links within a page glide rather than jump",
    "look_screen.extra": "Your own CSS",
    "look_screen.extra.about": (
        "For anyone who knows CSS: it is added last, after everything above."
    ),
    "look_screen.save": "Save",
    "look_screen.preview_title": "Your homepage with this look",
    # The console lines a person reads (__main__.py); the self-check report stays English.
    "main.already": (
        "Pressless is already running. Use the browser tab it opened, or close its window "
        "and start it again."
    ),
    "main.could_not_start": (
        "Pressless could not start ({kind}). Close this window and start Pressless again. If "
        "it keeps happening, send that name to whoever helps you."
    ),
    "main.moving_in": (
        "Pressless could not move your site into the sites folder in its {folder} folder: "
        "{reason}. Nothing was lost. Close anything using that folder and start Pressless "
        "again."
    ),
    "main.open_link": "Open this link in your browser: {link}",
    "main.port_unusable": (
        "{name} must be a port number from 1 to 65535, but it is {value}. Correct it, or "
        "start Pressless without {name}."
    ),
    "main.running": (
        "Pressless is running. Keep this window open while you use it, and close it to stop "
        "Pressless."
    ),
    # The tray icon's tooltip and menu (tray.py).
    "tray.tooltip": "Pressless is running",
    "tray.open": "Open Pressless",
    "tray.restart": "Restart",
    "tray.stop": "Stop Pressless",
    # The Face: the preview's true-colours box, and the plain 403 and 404 replies.
    "face.true_colours": "Show the preview in its true colours",
    "face.forbidden": "Forbidden",
    "face.link_spent": "This link has already been used. Close this tab and start Pressless again.",
    "face.not_found": "Not found",
    # The top bar's language picker, and the list offered where the
    # computer's language cannot be told (PRESS-0241 § 4.3).
    "languages.label": "Language",
    "languages.follow": "Follow the computer",
    "languages.offer": "Pressless could not tell your computer's language. Choose one:",
    "setup.field.site_language": "Site language",
    "setup.help.site_language": (
        "The language of the words Pressless writes on your site, such as its dates and "
        "“Older →”. These screens keep their own language, chosen under More."
    ),
    "setup.hint.site_language": "Choose one of the languages offered.",
    # Months and days (PRESS-0241 § 4.2): filled by the date functions below.
    # A day is its short name; Monday is 0, as datetime.weekday() counts.
    **{f"date.month.{number}": month for number, month in enumerate((
        "January", "February", "March", "April", "May", "June", "July", "August",
        "September", "October", "November", "December"), start=1)},
    # The month as a date names it after its day: Russian, Ukrainian and
    # Polish change its ending there ("5 марта", "март"; PRESS-0498).
    **{f"date.of.{number}": month for number, month in enumerate((
        "January", "February", "March", "April", "May", "June", "July", "August",
        "September", "October", "November", "December"), start=1)},
    **{f"date.mon.{number}": mon for number, mon in enumerate((
        "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov",
        "Dec"), start=1)},
    **{f"date.day.{number}": day for number, day in enumerate((
        "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"))},
    "date.long": "{day} {month} {year}",
    "date.medium": "{day} {mon} {year}",
    "date.short": "{day} {mon}",
    "date.month_year": "{month} {year}",
    "date.mon_year": "{mon} {year}",
    "date.weekday": "{weekday} {day} {mon}",
    # The words the Builder writes onto a published site, in the site's own
    # language (PRESS-0241 § 4.4). Its counts keep unmarked digits.
    "site.entries.one": "{count} entry",
    "site.entries.many": "{count} entries",
    "site.journal": "The journal",
    "site.journal.span": "{entries}, from {first} to {last}.",
    "site.journal.none": "{entries}.",
    "site.category": "{entries} in {category}.",
    "site.tag": "{entries} tagged “{tag}”.",
    "site.eyebrow": "Journal",
    "site.newer": "← Newer",
    "site.older": "Older →",
    "site.page_of": "Page {number} of {pages}",
    "site.pagination": "Pagination",
    "site.all_entries": "← All journal entries",
    "site.archive": "Archive",
    "site.archive.description": "All {entries} by year.",
    "site.archive.lead": "All {entries}, newest first.",
    "site.comments": "Comments",
    "site.comments.one": "{count} comment",
    "site.comments.many": "{count} comments",
    "site.comments.kept": "Comments from the original journal, kept as they were written.",
    "site.comments.closed": "New comments are not open at the moment.",
    "site.anonymous": "Anonymous",
    "site.moved.entry": 'This entry has moved to <a href="{link}">{title}</a>.',
    "site.moved.page": 'This page has moved to <a href="{link}">{title}</a>.',
}


def _literal(text: str) -> str:
    """`text` as an entry with no gaps: a mark's own syntax uses braces."""
    return text.replace("{", "{{").replace("}", "}}")


ENGLISH: dict[str, str] = {
    **_WORDS,
    **{f"country.{code}": _literal(name) for code, name in _flag_data.NAMES.items()},
    **{f"mark.{row.name}": _literal(row.explains) for row in marks.MARKS},
    **{f"mark.{row.name}.example": _literal(row.example) for row in marks.MARKS},
}
