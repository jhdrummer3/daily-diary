# Keeper Keyring

This program was called Daily Diary before version 1.2.1. Your diary, password and reminder stay the same after the update. Some folders and files keep the old name so that nothing is lost.

A locked diary for four years, for blind and sighted people. For Linux and Sona, Windows and Android. Works with Linda, Orca, NVDA, JAWS, Narrator and TalkBack, and with the keyboard, mouse and touch.

- One page for every day for four years (1,461 pages), from January 1, 2027 to December 31, 2030. You can add four more years.
- The date and a famous quote of the day at the top of every page. No quote comes twice within a year.
- A voice says "Welcome! I'm your Keeper of Secrets, ideas and anything else you need kept." when you open it. You can turn it off in Settings.
- A daily reminder goes across the top of the screen, with a chime, and is spoken. It stays quiet if you already wrote that day.
- Locked with your password (AES-256). A recovery code opens it if you forget the password. Without one of the two, nobody can open it.
- A Library: every page you write on goes there by itself, on a shelf for its month, with a search.
- A Reading Log for books: title, author, when you started and finished, and what you thought.
- Extra pages for notes, contacts and birthdays.
- Birthdays show on their diary page and go into [Talking Calendar](https://github.com/sona-groop/talking-calendar), which reminds you.

Press F1 in the program for all the keys.

## Install

Windows: download KeeperKeyring-Setup.exe from the newest release and run it. Windows may warn that it does not know the maker, because the program is not signed; choose More info, then Run anyway. Or unpack KeeperKeyring-Windows.zip and run DailyDiary.exe.

Android 8 or newer: download KeeperKeyring.apk from the newest release and open it.

Each computer or phone has its own diary. They are not joined together.

On Windows, birthdays go into Talking Calendar by themselves, as on Linux. A phone app cannot reach another app's files, so on Android a button adds the birthday to the phone's own calendar instead.

Linux:

With Nix: `nix-build`, then `result/bin/daily-diary`. Or `nix profile install -f .`

## What is private

The pages, notes, contacts, birthdays and reading log are locked in `~/.local/share/DailyDiary/diary.json`. Birthdays you send to Talking Calendar can be read there without the diary password. The settings file only holds choices and the last date you wrote.

On Windows the diary is `diary.json` in `AppData\Roaming\DailyDiary`, and it is kept when the program is removed. On Android it is in the app's private storage, and it goes away if the app is removed.

## Building for Windows and Android

`www` holds the pages both share. `windows/build.sh` makes the installer and the zip. `mobile/android/build.sh` makes the APK; phones only accept updates signed with the same `release.keystore`, which is not in git. `tools/make_web_quotes.py` writes `www/quotes.js` again after the quotes change.

## Tests

`python3 tests/test_core.py` (runs in every build) and `tests/window_check.sh result/bin/daily-diary` (a hidden screen with its own folders, sound and speech).

`node tests/test_web.js` checks that the Windows and Android lock, quotes and dates match the Linux ones. `tests/windows_check.sh` uses the Windows program on a hidden screen.

## Credits

The voice is Piper's Kristin voice, made from LibriVox recordings (public domain). The chime was made for this program (`tools/make_sounds.py`). Most of the quotes come from Sona Daily Wisdom.

## License

Copyright (C) 2026 Carol and Josh (jhdrummer3). GNU Affero General Public License, version 3 or later. See LICENSE.
