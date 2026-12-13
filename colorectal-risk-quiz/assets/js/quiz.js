/* quiz.js — colorectal risk questionnaire, shared by the Thai, English and Lao pages.
   Each page defines window.QUIZ (its own words) before loading this file.
   Answers stay on the device: nothing is sent, stored or logged.

   riskLevel() is the clinic's 8-question rule set, unchanged from the original page
   (the same decisions for all 256 answer patterns; checked by tests/test_quiz.py).
   Change it only with the clinic doctor's sign-off and update the pinned hash in the test. */
// --- scoring: begin ---
function riskLevel(a) {
  var hasBlood = a[6] === true;
  var fitPositive = a[7] === true;
  var hasAlarm = a[2] === true || a[4] === true || a[5] === true || hasBlood || fitPositive;
  var familyHistory = a[1] === true;
  var age45 = a[0] === true;
  var score = a.filter(Boolean).length;
  if (hasBlood || fitPositive) return hasBlood ? "blood" : "fit";
  if (hasAlarm || familyHistory || score >= 2) return "medium";
  if (age45) return "age";
  return "low";
}
// --- scoring: end ---

(function (w, d) {
  var T = w.QUIZ;
  if (!T || !d.getElementById("quizScreen")) return;
  var BOX = { blood: "high", fit: "high", medium: "medium", age: "medium", low: "low" };
  var BADGE = { blood: "high", fit: "high", medium: "medium", age: "age", low: "low" };
  var n = T.questions.length, current = 0, answers = [];
  var mq = w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)");
  function $(id) { return d.getElementById(id); }
  function fill(s, v) { return s.replace("{n}", v).replace("{total}", n); }
  function calm() { return !!(mq && mq.matches); }
  function replay(el) { if (w.MMotion && el) w.MMotion.replay(el); }
  function reset() { answers = []; for (var i = 0; i < n; i++) answers.push(null); current = 0; }

  function showScreen(id) {
    var all = d.querySelectorAll(".screen");
    for (var i = 0; i < all.length; i++) all[i].classList.remove("active");
    var s = $(id);
    s.classList.add("active");
    w.scrollTo({ top: 0, behavior: calm() ? "auto" : "smooth" });
    var h = s.querySelector("h2[tabindex]");
    if (h) h.focus({ preventScroll: true });
  }
  function renderQuestion() {
    var q = T.questions[current];
    $("counter").textContent = fill(T.counter, current + 1);
    $("qnum").textContent = fill(T.qnum, current + 1);
    $("questionText").textContent = q.text;
    $("questionHelp").textContent = q.help;
    $("progressBar").style.transform = "scaleX(" + current / n + ")";
    $("progress").setAttribute("aria-valuenow", String(current));
    $("backBtn").style.visibility = current === 0 ? "hidden" : "visible";
    replay($("questionBlock"));
  }
  function answer(value) {
    answers[current] = value;
    if (current < n - 1) {
      current++;
      renderQuestion();
      $("questionText").focus({ preventScroll: true });
    } else {
      $("progressBar").style.transform = "scaleX(1)";
      $("progress").setAttribute("aria-valuenow", String(n));
      setTimeout(showResult, calm() ? 0 : 180);
    }
  }
  function goBack() {
    if (current > 0) { current--; renderQuestion(); $("questionText").focus({ preventScroll: true }); }
  }
  function showResult() {
    var key = riskLevel(answers), r = T.levels[key], box = $("resultBox"), list = $("selectedList");
    $("resultLevel").textContent = r.level;
    $("resultTitle").textContent = r.title;
    var badges = d.querySelectorAll("[data-badge]");
    for (var i = 0; i < badges.length; i++) badges[i].hidden = badges[i].getAttribute("data-badge") !== BADGE[key];
    $("resultBadge").className = "badge badge--" + BOX[key];
    box.className = "result-box " + BOX[key];
    box.textContent = "";
    var strong = d.createElement("strong");
    strong.textContent = r.heading;
    box.appendChild(strong);
    box.appendChild(d.createTextNode(r.message));
    list.textContent = "";
    answers.forEach(function (a, i) {
      if (!a) return;
      var li = d.createElement("li");
      li.innerHTML = '<svg class="icon" aria-hidden="true"><use href="' + T.sprite + '#i-check"></use></svg>';
      li.appendChild(d.createTextNode(T.questions[i].yes));
      list.appendChild(li);
    });
    $("yesTitle").textContent = answers.some(Boolean) ? T.yesTitle : T.allNo;
    showScreen("resultScreen");
    replay($("resultBadge"));
    if (w.MMotion) { w.MMotion.scan(list.parentNode); replay(list); }
  }
  function resultText() {
    var yes = [];
    answers.forEach(function (a, i) { if (a) yes.push("- " + T.questions[i].yes); });
    var r = T.levels[riskLevel(answers)];
    return T.copyHeader + "\n" + r.level + ": " + r.title + "\n" +
      (yes.length ? T.yesTitle + "\n" + yes.join("\n") : T.allNo) + "\n\n" + T.copyFooter;
  }
  function copyResult() {
    var text = resultText(), msg = $("copyStatus");
    function done(ok) { msg.textContent = ok ? T.copyDone : T.copyFail; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
    } else { done(false); }
  }
  function restart() { reset(); $("copyStatus").textContent = ""; showScreen("startScreen"); }

  reset();
  $("startBtn").addEventListener("click", function () { reset(); renderQuestion(); showScreen("quizScreen"); });
  $("yesBtn").addEventListener("click", function () { answer(true); });
  $("noBtn").addEventListener("click", function () { answer(false); });
  $("backBtn").addEventListener("click", goBack);
  $("copyBtn").addEventListener("click", copyResult);
  $("againBtn").addEventListener("click", restart);
})(window, document);
