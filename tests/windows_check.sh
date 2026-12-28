#!/usr/bin/env bash
# Tests the Windows program on Linux, on a hidden screen with private folders.
# Usage: ELECTRON=path/to/electron tests/windows_check.sh [FOLDER_FOR_PICTURES]   (needs xvfb-run, dbus, python3 with cryptography)
set -u
cd "$(dirname "$0")/.."
T=$(mktemp -d /tmp/ddx.XXXX); mkdir -p "$T/run" "$T/home/.config" "$T/pics"; chmod 700 "$T/run"
export DD_PICS=${1:-$T/pics} DD_APP=$T/app; mkdir -p "$DD_PICS"
cp -r windows/app "$T/app"; cp -rL www "$T/app/www"
export XDG_RUNTIME_DIR=$T/run
export HOME=$T/home
export XDG_CONFIG_HOME=$T/home/.config
unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS AT_SPI_BUS_ADDRESS PULSE_SERVER XAUTHORITY
case "$XDG_RUNTIME_DIR$HOME" in */home/carol*) echo "not private"; exit 1;; esac
# run SCREEN ARGUMENTS: each part has its own hidden screen and session folder.
run() { local n=$1; shift; mkdir -m 700 "$T/run/$n"; XDG_RUNTIME_DIR=$T/run/$n timeout 100 dbus-run-session -- xvfb-run -n $n -s "-screen 0 1280x800x24" "$ELECTRON" --no-sandbox tests/windows_app.js "$@" 2>&1 | grep -E 'PASSED|FAILED|Error|expected|actual|never|at .*windows_app|^\+|^-' ; }
run 121 > "$T/a" & run 122 --remind-now > "$T/b" & XDG_CONFIG_HOME=$T/quiet DD_QUIET=1 run 123 --remind > "$T/c" & wait
cat "$T/a" "$T/b" "$T/c"
r=0
grep -q "WINDOW TEST PASSED" "$T/a" && grep -q "REMINDER TEST PASSED" "$T/b" || r=1
grep -q FAILED "$T/c" && r=1
# The last words were saved on closing, and the Linux version can open the diary.
python3 tests/web_pair.py read "$XDG_CONFIG_HOME/DailyDiary/diary.json" tulip | grep -q "Closing words" && echo "ok: saved on closing, and Linux can read it" || r=1
rm -rf "$T" 2>/dev/null; [ $r = 0 ] && echo "ALL WINDOWS TESTS PASSED" || echo "WINDOWS TESTS FAILED"; exit $r
