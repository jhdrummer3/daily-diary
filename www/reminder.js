// SPDX-License-Identifier: AGPL-3.0-or-later
// The Windows reminder: a chime, the words spoken, and the words going across the screen twice.
"use strict";
(function () {
  const words = document.getElementById("words"), done = () => { document.title = "done"; };
  const speak = () => { if (window.speechSynthesis) speechSynthesis.speak(new SpeechSynthesisUtterance(words.textContent)); };
  const chime = new Audio("sounds/reminder.wav");
  chime.onended = chime.onerror = speak;
  chime.play().catch(speak);
  words.addEventListener("animationend", done);
  document.addEventListener("click", done);
  setTimeout(done, 29000);
})();
