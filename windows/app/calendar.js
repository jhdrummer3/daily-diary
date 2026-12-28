// SPDX-License-Identifier: AGPL-3.0-or-later
// Keeper Keyring. Copyright (C) 2026 Carol and Josh (jhdrummer3).
// Puts birthdays into Talking Calendar's reminders.txt, as diary_core.py does on Linux.
// While Talking Calendar is open, changes wait in a queue until it is closed.
"use strict";
const fs = require("fs"), path = require("path");
const HEADER = "# Talking Calendar reminders. id, date, time, repeat, minutes early, last rung, snoozed until, words (tab separated)\n";

// Writes a file so that a power cut never leaves half of it.
function writeFile(file, text) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const f = fs.openSync(file + ".new", "w", 0o600);
  try { fs.writeSync(f, text); fs.fsyncSync(f); } finally { fs.closeSync(f); }
  fs.renameSync(file + ".new", file);
}
const read = file => { try { return fs.readFileSync(file, "utf8"); } catch (e) { return null; } };

module.exports = function (folder, queueFile) {
  const people = () => (read(path.join(folder, "players.txt")) || "").split(/\r?\n/).filter(l => l.trim() && !l.startsWith("#")).map(l => l.split("\t")[0].trim());
  function person(chosen) {
    const all = people();
    if (all.includes(chosen)) return chosen;
    const last = (read(path.join(folder, "last-player.txt")) || "").trim();
    return all.includes(last) ? last : all[0] || "";
  }
  function isOpen() {
    const beat = parseInt(read(path.join(folder, "running.txt")), 10), now = new Date();
    const minutes = Math.floor(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate(), now.getHours(), now.getMinutes()) / 60000);
    return !isNaN(beat) && minutes - beat >= 0 && minutes - beat <= 2;
  }
  function file(who) {
    if (!who) return path.join(folder, "reminders.txt");
    const safe = [...who].map(c => c === " " ? "_" : /[A-Za-z0-9_-]/.test(c) ? c : "").join("");
    return path.join(folder, "players", safe || "player", "reminders.txt");
  }
  function edit(gone, fresh) {
    const at = file(gone.person), old = read(at);
    if (old === null && !fresh) return;
    const keep = [];
    let best = 0;
    for (const line of (old === null ? HEADER : old).split("\n")) {
      if (!line.trim()) continue;
      const f = line.replace(/\r$/, "").split("\t");
      if (line.startsWith("#") || f.length < 8) { keep.push(line); continue; }
      if (/^\d+$/.test(f[0])) best = Math.max(best, Number(f[0]));
      if (f[3] === "yearly" && f[1].slice(-5) === gone.date.slice(-5) && f.slice(7).join(" ").trim() === gone.words) continue;
      keep.push(f.join("\t"));
    }
    if (fresh) for (const early of fresh.early) keep.push([++best, fresh.date, "allday", "yearly", early, 0, 0, fresh.words].join("\t"));
    writeFile(at, keep.join("\n") + "\n");
  }
  function queue() { try { return JSON.parse(read(queueFile)) || []; } catch (e) { return []; } }
  function run() {
    const q = queue();
    if (!q.length) return true;
    if (isOpen()) return false;
    for (const [old, fresh] of q) { if (old) edit(old, null); if (fresh) edit(fresh, fresh); }
    fs.unlinkSync(queueFile);
    return true;
  }
  // True when done, false when it waits for Talking Calendar to close.
  function change(old, fresh) { writeFile(queueFile, JSON.stringify(queue().concat([[old, fresh]]))); return run(); }
  return { people, person, isOpen, run, change };
};
module.exports.writeFile = writeFile;
