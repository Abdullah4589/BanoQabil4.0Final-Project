/**
 * QuizQuest Frontend Application (static/app.js)
 * Built for ages 5–16: Sprouts (5–8), Explorers (9–12), Champions (13–16)
 */
(function () {
  const AVATARS = [
    "🦊", "🐼", "🦁", "🦄", "🐸", "🦉", "🦖", "🐙",
    "🚀", "🤖", "🧙", "🥷", "🐱", "🐶", "🦋", "⚡",
  ];

  const AGE_PRESETS = {
    "5-8": {
      label: "Sprouts (5–8)",
      greeting: "Ready for a super fun adventure? Tap any topic or press Read to Me!",
      questionTimeSec: 0, // Relaxed by default for 5-8!
      autoReadDefault: true,
    },
    "9-12": {
      label: "Explorers (9–12)",
      greeting: "Pick your quest world, build combo streaks, and unlock shiny badges!",
      questionTimeSec: 25,
      autoReadDefault: false,
    },
    "13-16": {
      label: "Champions (13–16)",
      greeting: "Test your speed and accuracy — climb the Hall of Fame leaderboard!",
      questionTimeSec: 18,
      autoReadDefault: false,
    },
  };

  const state = {
    profile: {
      username: localStorage.getItem("qq_username") || "FoxExplorer",
      avatar: localStorage.getItem("qq_avatar") || "🦊",
      age_group: localStorage.getItem("qq_age") || "9-12",
      xp: 0,
      level: 1,
      xp_in_level: 0,
      xp_for_next: 200,
      rank_title: "Curious Sprout 🌱",
      coins: 60,
      best_streak: 0,
      games_played: 0,
      badges: [],
    },
    categories: [],
    badgeCatalog: [],
    selectedMode: "classic", // classic | blitz | survival | zen
    questionCount: 10,
    autoRead: localStorage.getItem("qq_autoread") === "true",
    userTouchedAutoRead: localStorage.getItem("qq_autoread") !== null,

    // Active Quiz session
    activeQuiz: null,
    timerInterval: null,
  };

  // ================= HELPERS =================
  function $(id) {
    return document.getElementById(id);
  }

  function escapeHtml(str) {
    if (!str) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  let toastTimeout = null;
  function showToast(msg) {
    const el = $("toast-banner");
    if (!el) return;
    el.textContent = msg;
    el.hidden = false;
    if (toastTimeout) clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => {
      el.hidden = true;
    }, 3200);
  }

  // ================= VIEW NAVIGATION =================
  function switchView(viewName) {
    window.QuizAudio.playClick();
    if (viewName !== "play" && state.activeQuiz) {
      clearQuizTimers();
      window.QuizAudio.stopSpeaking();
      state.activeQuiz = null;
    }

    const views = ["home", "play", "results", "leaderboard", "badges", "workshop"];
    views.forEach((v) => {
      const sec = $(`view-${v}`);
      if (sec) sec.hidden = v !== viewName;
    });

    document.querySelectorAll(".nav-tab").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.view === viewName);
    });

    if (viewName === "leaderboard") loadLeaderboard();
    if (viewName === "badges") renderBadgesCabinet();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // ================= AUDIO JUKEBOX UI =================
  function initAudioUI() {
    const audio = window.QuizAudio;

    // Sync initial age tune and start continuous playback if musicOn is true
    audio.syncAgeGroup(state.profile.age_group);
    if (audio.musicOn) {
      audio.startMusic();
    }

    const renderJukebox = (st) => {
      const pill = $("music-toggle-pill");
      const label = $("music-pill-label");
      const muteBtn = $("jukebox-mute-btn");
      const sfxBtn = $("jukebox-sfx-btn");
      const volSlider = $("jukebox-volume");
      const trackList = $("jukebox-tracks");

      if (pill && label) {
        pill.classList.toggle("playing", st.musicOn);
        pill.classList.toggle("muted", !st.musicOn);
        if (!st.musicOn) {
          label.textContent = "Music Off";
        } else if (st.waitingForGesture) {
          label.textContent = `🎵 ${st.track.title}`;
        } else {
          label.textContent = st.track.title;
        }
      }

      if (muteBtn) {
        muteBtn.textContent = st.musicOn ? "🔇 Turn Music Off" : "🎵 Turn Music On";
        muteBtn.className = st.musicOn ? "tactile-btn btn-ghost" : "tactile-btn btn-teal";
      }

      if (sfxBtn) {
        sfxBtn.textContent = st.sfxOn ? "🔔 SFX: ON" : "🔕 SFX: OFF";
      }

      if (volSlider) {
        volSlider.value = Math.round(st.volume * 100);
      }

      if (trackList) {
        trackList.innerHTML = st.tracks
          .map(
            (t) => `
          <button type="button" class="jukebox-track-btn ${t.id === st.track.id ? "active" : ""}" data-track="${t.id}">
            <span>🎶 ${escapeHtml(t.title)}</span>
            <small>${escapeHtml(t.ageLabel)}</small>
          </button>
        `
          )
          .join("");

        trackList.querySelectorAll(".jukebox-track-btn").forEach((b) => {
          b.addEventListener("click", () => {
            audio.setTrack(b.dataset.track, true);
            if (!audio.musicOn) audio.toggleMusic();
            audio.playClick();
          });
        });
      }
    };

    audio.onStateChange = renderJukebox;
    renderJukebox(audio.getState());

    // Quick toggle vs popover
    $("music-quick-mute")?.addEventListener("click", (e) => {
      e.stopPropagation();
      const nowOn = audio.toggleMusic();
      showToast(nowOn ? "🎵 Background tune playing!" : "🔇 Background tune turned off");
    });

    $("music-toggle-pill")?.addEventListener("click", (e) => {
      e.stopPropagation();
      const pop = $("jukebox-popover");
      if (pop) pop.hidden = !pop.hidden;
    });

    $("jukebox-mute-btn")?.addEventListener("click", () => {
      const nowOn = audio.toggleMusic();
      showToast(nowOn ? "🎵 Music turned ON!" : "🔇 Music turned OFF");
    });

    $("jukebox-sfx-btn")?.addEventListener("click", () => {
      audio.toggleSfx();
      audio.playClick();
    });

    $("jukebox-volume")?.addEventListener("input", (e) => {
      audio.setVolume(Number(e.target.value) / 100);
    });

    document.addEventListener("click", (e) => {
      const pop = $("jukebox-popover");
      const wrap = $("jukebox-wrap");
      if (pop && !pop.hidden && wrap && !wrap.contains(e.target)) {
        pop.hidden = true;
      }
    });
  }

  // ================= PROFILE & AGE TIER =================
  async function syncProfileWithServer(pin = "") {
    try {
      const res = await fetch("/api/profile/sync", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: state.profile.username,
          avatar: state.profile.avatar,
          age_group: state.profile.age_group,
          pin,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        if (data.profile) {
          Object.assign(state.profile, data.profile);
          localStorage.setItem("qq_username", state.profile.username);
          localStorage.setItem("qq_avatar", state.profile.avatar);
          localStorage.setItem("qq_age", state.profile.age_group);
        }
        renderProfileUI();
        return { ok: true };
      } else {
        const err = await res.json().catch(() => ({ detail: "Could not sync profile" }));
        return { ok: false, detail: err.detail };
      }
    } catch (_) {
      renderProfileUI();
      return { ok: true };
    }
  }

  function applyAgeGroup(age, fromUserClick = false) {
    if (!AGE_PRESETS[age]) age = "9-12";
    state.profile.age_group = age;
    localStorage.setItem("qq_age", age);
    document.body.setAttribute("data-age", age);

    // Match tune automatically if user hasn't locked a custom tune
    window.QuizAudio.syncAgeGroup(age);

    // Helpful auto-read default for 5-8 early readers
    if (fromUserClick && !state.userTouchedAutoRead) {
      state.autoRead = AGE_PRESETS[age].autoReadDefault;
      const chk = $("pref-autoread");
      if (chk) chk.checked = state.autoRead;
    }

    document.querySelectorAll(".age-card").forEach((card) => {
      const selected = card.dataset.age === age;
      card.classList.toggle("selected", selected);
      card.setAttribute("aria-pressed", String(selected));
    });

    // Update workshop default age select too
    const wsAge = $("ws-age");
    if (wsAge) wsAge.value = age;

    renderProfileUI();
    if (fromUserClick) {
      window.QuizAudio.playClick();
      syncProfileWithServer();
    }
  }

  function renderProfileUI() {
    const p = state.profile;
    const preset = AGE_PRESETS[p.age_group] || AGE_PRESETS["9-12"];

    $("chip-avatar").textContent = p.avatar;
    $("chip-name").textContent = p.username;
    $("chip-sub").textContent = `Lv.${p.level} • 🪙 ${p.coins}`;

    $("hero-greeting").textContent = `Hi, ${p.username}! ${p.avatar}`;
    $("hero-subtitle").textContent = preset.greeting;
    $("hero-rank-pill").textContent = `${p.rank_title} (Lv.${p.level})`;
    $("hero-coins-pill").textContent = `🪙 ${p.coins} Coins`;
    $("hero-streak-pill").textContent = `🔥 Best Streak: ${p.best_streak}`;

    const pct = Math.min(100, Math.round(((p.xp_in_level || 0) / (p.xp_for_next || 200)) * 100));
    $("hero-xp-fill").style.width = `${pct}%`;
    $("hero-xp-text").textContent = `${p.xp_in_level || 0} / ${p.xp_for_next || 200} XP`;
  }

  function initProfileModal() {
    const modal = $("profile-modal");
    const grid = $("modal-avatar-grid");
    let tempAvatar = state.profile.avatar;

    const openModal = () => {
      window.QuizAudio.playClick();
      tempAvatar = state.profile.avatar;
      $("modal-username").value = state.profile.username;
      $("modal-age").value = state.profile.age_group;
      $("modal-pin").value = "";
      $("modal-error").textContent = "";

      grid.innerHTML = AVATARS.map(
        (av) =>
          `<button type="button" class="avatar-choice ${av === tempAvatar ? "selected" : ""}" data-av="${av}">${av}</button>`
      ).join("");

      grid.querySelectorAll(".avatar-choice").forEach((btn) => {
        btn.addEventListener("click", () => {
          tempAvatar = btn.dataset.av;
          grid.querySelectorAll(".avatar-choice").forEach((b) => b.classList.toggle("selected", b === btn));
          window.QuizAudio.playClick();
        });
      });

      modal.hidden = false;
    };

    $("open-profile-btn")?.addEventListener("click", openModal);
    $("close-profile-btn")?.addEventListener("click", () => {
      modal.hidden = true;
    });

    $("profile-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const uname = $("modal-username").value.trim();
      const age = $("modal-age").value;
      const pin = $("modal-pin").value.trim();

      if (uname.length < 2) {
        $("modal-error").textContent = "Please type at least 2 characters for your nickname!";
        return;
      }

      const prevName = state.profile.username;
      state.profile.username = uname;
      state.profile.avatar = tempAvatar;
      applyAgeGroup(age, true);

      const res = await syncProfileWithServer(pin);
      if (!res.ok) {
        state.profile.username = prevName;
        $("modal-error").textContent = res.detail || "Unable to save profile.";
        return;
      }

      modal.hidden = true;
      showToast(`Welcome, ${state.profile.avatar} ${state.profile.username}!`);
    });
  }

  // ================= CATEGORIES & HOME SETUP =================
  async function loadCategoriesAndStats() {
    try {
      const res = await fetch("/api/categories");
      const data = await res.json();
      state.categories = data.categories || [];
      state.badgeCatalog = data.badges || [];
      renderCategoryGrid();
    } catch (err) {
      console.error("Failed loading categories:", err);
    }
  }

  function renderCategoryGrid() {
    const grid = $("category-grid");
    if (!grid) return;

    grid.innerHTML = state.categories
      .map(
        (cat) => `
      <button
        type="button"
        class="category-card"
        id="cat-card-${cat.id}"
        style="--cat-color: ${cat.color}"
        data-cat="${cat.id}"
      >
        <div>
          <div class="cat-top">
            <div class="cat-icon">${cat.emoji}</div>
            <span class="cat-count">${cat.count} Questions</span>
          </div>
          <h3 class="cat-name" style="margin-top:12px;">${escapeHtml(cat.name)}</h3>
          <p class="cat-tagline">${escapeHtml(cat.tagline)}</p>
        </div>
        <div class="cat-play-row">
          <span>Start Adventure</span>
          <span>▶</span>
        </div>
      </button>
    `
      )
      .join("");

    grid.querySelectorAll(".category-card").forEach((card) => {
      card.addEventListener("click", () => {
        startQuizAdventure({ category: card.dataset.cat, mode: state.selectedMode });
      });
    });
  }

  // ================= CORE QUIZ ENGINE =================
  function clearQuizTimers() {
    if (state.timerInterval) {
      clearInterval(state.timerInterval);
      state.timerInterval = null;
    }
  }

  async function startQuizAdventure({ category = "mix", mode = "classic" }) {
    window.QuizAudio.playClick();
    clearQuizTimers();
    window.QuizAudio.stopSpeaking();

    const age = state.profile.age_group;
    let questions = [];

    try {
      if (mode === "daily") {
        const res = await fetch(`/api/daily?age_group=${encodeURIComponent(age)}`);
        const payload = await res.json();
        questions = payload.questions || [];
      } else {
        const fetchCount = mode === "blitz" || mode === "survival" ? 25 : state.questionCount;
        const url = `/questions?count=${fetchCount}&category=${encodeURIComponent(category)}&age_group=${encodeURIComponent(age)}`;
        const res = await fetch(url);
        questions = await res.json();
      }
    } catch (err) {
      showToast("Oops! Could not load quiz questions.");
      console.error(err);
      return;
    }

    if (!questions.length) {
      showToast("No questions found for this topic yet!");
      return;
    }

    const perQuestionSec = AGE_PRESETS[age]?.questionTimeSec ?? 20;
    state.activeQuiz = {
      category,
      mode,
      questions,
      index: 0,
      answers: [],
      correctSoFar: 0,
      streak: 0,
      maxStreak: 0,
      hearts: mode === "survival" ? 3 : null,
      blitzRemainingSec: mode === "blitz" ? 60 : null,
      questionRemainingSec: mode === "classic" && perQuestionSec > 0 ? perQuestionSec : null,
      perQuestionSec,
      timerFrozen: false,
      startedAtMs: Date.now(),
      answeredCurrent: false,
      coinsSpent: 0,
      powerupsUsed: { fifty: false, hint: false, freeze: false, skip: false },
    };

    switchView("play");
    renderCurrentQuestion();
    startModeTimers();
  }

  function startModeTimers() {
    clearQuizTimers();
    const qz = state.activeQuiz;
    if (!qz) return;

    if (qz.mode === "blitz") {
      state.timerInterval = setInterval(() => {
        if (!state.activeQuiz || state.activeQuiz.timerFrozen) return;
        state.activeQuiz.blitzRemainingSec -= 1;
        updateQuizHUD();
        if (state.activeQuiz.blitzRemainingSec <= 0) {
          clearQuizTimers();
          finishQuizSession();
        }
      }, 1000);
    } else if (qz.mode === "classic" && qz.perQuestionSec > 0) {
      state.timerInterval = setInterval(() => {
        if (!state.activeQuiz || state.activeQuiz.answeredCurrent || state.activeQuiz.timerFrozen) return;
        state.activeQuiz.questionRemainingSec -= 1;
        updateQuizHUD();
        if (state.activeQuiz.questionRemainingSec <= 0) {
          handleAnswerChoice(null, true); // Time's up!
        }
      }, 1000);
    }
  }

  function updateQuizHUD() {
    const qz = state.activeQuiz;
    if (!qz) return;

    const total = qz.questions.length;
    const currentNum = Math.min(qz.index + 1, total);
    $("hud-progress-label").textContent =
      qz.mode === "blitz"
        ? `⚡ Blitz Q${currentNum}`
        : qz.mode === "survival"
        ? `🛡️ Wave ${currentNum}`
        : qz.mode === "daily"
        ? `📅 Daily ${currentNum} / ${total}`
        : `Question ${currentNum} / ${total}`;

    const pct = Math.round((qz.index / total) * 100);
    $("quiz-progress-fill").style.width = `${pct}%`;

    $("hud-streak").textContent = `🔥 ${qz.streak}`;
    $("hud-score").textContent = `⭐ ${qz.correctSoFar}`;

    const timerBadge = $("hud-timer");
    if (qz.mode === "blitz") {
      timerBadge.hidden = false;
      timerBadge.textContent = `⏱️ ${Math.max(0, qz.blitzRemainingSec)}s`;
      timerBadge.classList.toggle("timer-urgent", qz.blitzRemainingSec <= 10);
    } else if (qz.mode === "survival") {
      timerBadge.hidden = false;
      timerBadge.textContent = "❤️".repeat(Math.max(0, qz.hearts)) || "💔";
      timerBadge.classList.remove("timer-urgent");
    } else if (qz.mode === "classic" && qz.perQuestionSec > 0) {
      timerBadge.hidden = false;
      timerBadge.textContent = qz.timerFrozen ? "❄️ Paused" : `⏱️ ${Math.max(0, qz.questionRemainingSec)}s`;
      timerBadge.classList.toggle("timer-urgent", !qz.timerFrozen && qz.questionRemainingSec <= 6);
    } else {
      timerBadge.hidden = false;
      timerBadge.textContent = "🧘 Relaxed";
      timerBadge.classList.remove("timer-urgent");
    }
  }

  function renderCurrentQuestion() {
    const qz = state.activeQuiz;
    if (!qz) return;
    if (qz.index >= qz.questions.length) {
      finishQuizSession();
      return;
    }

    const q = qz.questions[qz.index];
    qz.answeredCurrent = false;
    qz.timerFrozen = false;
    if (qz.mode === "classic" && qz.perQuestionSec > 0) {
      qz.questionRemainingSec = qz.perQuestionSec;
    }

    updateQuizHUD();

    const catMeta = state.categories.find((c) => c.id === q.category) || { emoji: "🌟", name: "Trivia" };
    $("q-topic-chip").textContent = `${catMeta.emoji} ${catMeta.name} • Ages ${q.age_group}`;
    $("q-text").textContent = q.question;

    const hintBox = $("q-hint-box");
    hintBox.hidden = true;
    hintBox.textContent = "";

    const feedbackBox = $("q-feedback-card");
    feedbackBox.hidden = true;

    const letters = ["A", "B", "C", "D"];
    const grid = $("q-options-grid");
    grid.innerHTML = q.options
      .map(
        (opt, idx) => `
      <button
        type="button"
        class="option-btn"
        id="opt-btn-${idx}"
        data-idx="${idx}"
        data-val="${escapeHtml(opt)}"
      >
        <span class="opt-key">${letters[idx]}</span>
        <span>${escapeHtml(opt)}</span>
      </button>
    `
      )
      .join("");

    grid.querySelectorAll(".option-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const chosenVal = q.options[Number(btn.dataset.idx)];
        handleAnswerChoice(chosenVal, false);
      });
    });

    renderPowerupButtons();

    if (state.autoRead) {
      readCurrentQuestionAloud();
    }
  }

  function readCurrentQuestionAloud() {
    const qz = state.activeQuiz;
    if (!qz) return;
    const q = qz.questions[qz.index];
    if (!q) return;
    const letters = ["A", "B", "C", "D"];
    const spoken = `${q.question}. ` + q.options.map((o, i) => `Option ${letters[i]}: ${o}`).join(". ");
    const ok = window.QuizAudio.speak(spoken, state.profile.age_group);
    if (!ok) showToast("Speech synthesis isn't supported on this browser.");
  }

  function renderPowerupButtons() {
    const qz = state.activeQuiz;
    if (!qz) return;
    const disabledAll = qz.answeredCurrent;

    $("pu-fifty").disabled = disabledAll || qz.powerupsUsed.fifty;
    $("pu-hint").disabled = disabledAll || qz.powerupsUsed.hint;
    $("pu-freeze").disabled =
      disabledAll ||
      qz.powerupsUsed.freeze ||
      (qz.mode !== "blitz" && !(qz.mode === "classic" && qz.perQuestionSec > 0));
    $("pu-skip").disabled = disabledAll || qz.powerupsUsed.skip || qz.questions.length <= 1;
  }

  function handleAnswerChoice(selectedText, timedOut = false) {
    const qz = state.activeQuiz;
    if (!qz || qz.answeredCurrent) return;
    qz.answeredCurrent = true;
    window.QuizAudio.stopSpeaking();

    const q = qz.questions[qz.index];
    const isCorrect = !timedOut && selectedText !== null && selectedText.trim() === q.answer.trim();

    qz.answers.push({
      question_id: q.id,
      answer: selectedText || "",
    });

    if (isCorrect) {
      qz.correctSoFar += 1;
      qz.streak += 1;
      qz.maxStreak = Math.max(qz.maxStreak, qz.streak);
      if (qz.mode === "blitz") {
        qz.blitzRemainingSec = Math.min(90, qz.blitzRemainingSec + 3);
      }
      window.QuizAudio.playCorrect();
    } else {
      qz.streak = 0;
      if (qz.mode === "survival") {
        qz.hearts -= 1;
      }
      window.QuizAudio.playWrong();
    }

    // Highlight buttons
    document.querySelectorAll("#q-options-grid .option-btn").forEach((btn) => {
      const val = q.options[Number(btn.dataset.idx)];
      btn.disabled = true;
      if (val.trim() === q.answer.trim()) {
        btn.classList.add("correct-choice");
      } else if (selectedText && val.trim() === selectedText.trim()) {
        btn.classList.add("wrong-choice");
      }
    });

    updateQuizHUD();
    renderPowerupButtons();

    // Show instant Fun Fact & Next CTA
    const fb = $("q-feedback-card");
    fb.className = `feedback-card ${isCorrect ? "is-correct" : "is-wrong"}`;
    const praises = ["Awesome job! 🎉", "Bullseye! 🌟", "Super Brain! 🧠", "Nailed it! 🚀"];
    const headline = isCorrect
      ? praises[qz.correctSoFar % praises.length] + (qz.streak >= 3 ? ` (${qz.streak}x Streak 🔥)` : "")
      : timedOut
      ? `⏰ Time's up! The answer was "${q.answer}"`
      : `Nice try! 💡 Correct answer: "${q.answer}"`;

    $("fb-headline").textContent = headline;
    $("fb-fact").textContent = `🌟 Fun Fact: ${q.fun_fact}`;

    const isGameOverSurvival = qz.mode === "survival" && qz.hearts <= 0;
    const isLastQuestion = qz.index + 1 >= qz.questions.length;
    $("next-question-btn").textContent =
      isGameOverSurvival || isLastQuestion ? "See My Trophy & Score 🏆" : "Next Question →";

    fb.hidden = false;
  }

  function goNextQuestion() {
    const qz = state.activeQuiz;
    if (!qz) return;
    window.QuizAudio.playClick();

    if ((qz.mode === "survival" && qz.hearts <= 0) || qz.index + 1 >= qz.questions.length) {
      finishQuizSession();
      return;
    }
    qz.index += 1;
    renderCurrentQuestion();
  }

  // ================= POWER-UPS =================
  function initPowerups() {
    $("pu-fifty")?.addEventListener("click", () => {
      const qz = state.activeQuiz;
      if (!qz || qz.answeredCurrent || qz.powerupsUsed.fifty) return;
      qz.powerupsUsed.fifty = true;
      window.QuizAudio.playPowerup();

      const q = qz.questions[qz.index];
      const wrongIndices = q.options
        .map((opt, idx) => ({ opt, idx }))
        .filter((x) => x.opt.trim() !== q.answer.trim())
        .sort(() => Math.random() - 0.5)
        .slice(0, 2)
        .map((x) => x.idx);

      wrongIndices.forEach((idx) => {
        const btn = $(`opt-btn-${idx}`);
        if (btn) btn.classList.add("eliminated");
      });
      renderPowerupButtons();
      showToast("✂️ 50/50 used! Two tricky options vanished!");
    });

    $("pu-hint")?.addEventListener("click", () => {
      const qz = state.activeQuiz;
      if (!qz || qz.answeredCurrent || qz.powerupsUsed.hint) return;
      qz.powerupsUsed.hint = true;
      window.QuizAudio.playPowerup();

      const q = qz.questions[qz.index];
      const hintBox = $("q-hint-box");
      hintBox.textContent = `💡 Foxy's Clue: ${q.hint}`;
      hintBox.hidden = false;
      renderPowerupButtons();
    });

    $("pu-freeze")?.addEventListener("click", () => {
      const qz = state.activeQuiz;
      if (!qz || qz.answeredCurrent || qz.powerupsUsed.freeze) return;
      qz.powerupsUsed.freeze = true;
      qz.timerFrozen = true;
      window.QuizAudio.playPowerup();
      updateQuizHUD();
      renderPowerupButtons();
      showToast("❄️ Timer frozen for this question!");
    });

    $("pu-skip")?.addEventListener("click", () => {
      const qz = state.activeQuiz;
      if (!qz || qz.answeredCurrent || qz.powerupsUsed.skip) return;
      qz.powerupsUsed.skip = true;
      window.QuizAudio.playPowerup();

      // Remove skipped question so total answered stays clean
      qz.questions.splice(qz.index, 1);
      if (qz.index >= qz.questions.length) {
        finishQuizSession();
      } else {
        renderCurrentQuestion();
        showToast("⏭️ Question skipped — your streak is safe!");
      }
    });
  }

  // ================= SUBMIT & CELEBRATION RESULTS =================
  async function finishQuizSession() {
    clearQuizTimers();
    window.QuizAudio.stopSpeaking();
    const qz = state.activeQuiz;
    if (!qz) return;

    if (qz.answers.length === 0) {
      switchView("home");
      return;
    }

    const elapsedSec = Math.max(1, Math.round((Date.now() - qz.startedAtMs) / 1000));
    const payload = {
      player_name: state.profile.username,
      player_avatar: state.profile.avatar,
      age_group: state.profile.age_group,
      category: qz.category,
      mode: qz.mode,
      max_streak: qz.maxStreak,
      time_taken_sec: elapsedSec,
      coins_spent: qz.coinsSpent,
      answers: qz.answers,
    };

    const finishedCategory = qz.category;
    const finishedMode = qz.mode;
    state.activeQuiz = null;

    try {
      const res = await fetch("/api/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();

      if (data.user_summary) {
        Object.assign(state.profile, data.user_summary);
        renderProfileUI();
      }

      renderResultsScreen(data, finishedCategory, finishedMode, elapsedSec);
    } catch (err) {
      console.error(err);
      showToast("Error saving score — please try again.");
      switchView("home");
    }
  }

  function renderResultsScreen(data, category, mode, elapsedSec) {
    switchView("results");
    window.QuizAudio.playFanfare();
    if (data.stars >= 2) launchConfetti();

    const starsStr = "⭐".repeat(data.stars) + "☆".repeat(Math.max(0, 3 - data.stars));
    $("res-stars").textContent = starsStr;

    const titles = [
      "Keep Exploring! 🌱",
      "Good Effort, Explorer! 🌟",
      "Awesome Adventure! 🚀",
      "Legendary Superstar! 👑",
    ];
    $("res-headline").textContent = titles[data.stars] || titles[2];
    $("res-sub").textContent = `You answered ${data.correct_answers} out of ${data.total_questions} right in ${elapsedSec}s!`;

    $("res-val-score").textContent = `${data.correct_answers}/${data.total_questions}`;
    $("res-val-pct").textContent = `${data.percentage}%`;
    $("res-val-xp").textContent = `+${data.xp_earned}`;
    $("res-val-coins").textContent = `+${data.coins_earned} 🪙`;

    // Newly unlocked badges
    const badgeBox = $("res-new-badges");
    if (data.new_badges && data.new_badges.length > 0) {
      const items = data.new_badges.map((bid) => {
        const b = state.badgeCatalog.find((x) => x.id === bid) || { emoji: "🏅", name: bid };
        return `${b.emoji} <strong>${escapeHtml(b.name)}</strong>`;
      });
      badgeBox.innerHTML = `🎉 <strong>New Badge Unlocked:</strong> ${items.join(" &nbsp;•&nbsp; ")}`;
      badgeBox.hidden = false;
    } else {
      badgeBox.hidden = true;
    }

    // Answer review list
    const reviewContainer = $("res-review-list");
    reviewContainer.innerHTML = (data.details || [])
      .map(
        (d, i) => `
      <div class="review-item ${d.is_correct ? "ok" : "miss"}">
        <div style="font-weight:800; margin-bottom:4px;">
          ${d.is_correct ? "✅" : "❌"} Q${i + 1}: ${escapeHtml(d.question_text)}
        </div>
        <div style="font-size:0.9rem; font-weight:700;">
          Your answer: <strong>${escapeHtml(d.your_answer || "(Skipped / Timed out)")}</strong>
          ${!d.is_correct ? ` &nbsp;→&nbsp; Correct: <strong>${escapeHtml(d.correct_answer)}</strong>` : ""}
        </div>
        ${d.fun_fact ? `<div style="font-size:0.85rem; margin-top:4px; color:var(--ink-body);">💡 ${escapeHtml(d.fun_fact)}</div>` : ""}
      </div>
    `
      )
      .join("");

    $("res-play-again-btn").onclick = () => startQuizAdventure({ category, mode });
  }

  // ================= LEADERBOARD & BADGES =================
  async function loadLeaderboard() {
    const ageFilter = $("lb-age-filter")?.value || "all";
    const modeFilter = $("lb-mode-filter")?.value || "all";
    const tbody = $("leaderboard-tbody");
    if (!tbody) return;

    tbody.innerHTML = `<tr><td colspan="5">Loading champions…</td></tr>`;
    try {
      const res = await fetch(
        `/api/leaderboard?age_group=${encodeURIComponent(ageFilter)}&mode=${encodeURIComponent(modeFilter)}`
      );
      const data = await res.json();
      const rows = data.entries || [];
      if (!rows.length) {
        tbody.innerHTML = `<tr><td colspan="5">No scores in this filter yet — be the first champion! 🏆</td></tr>`;
        return;
      }
      const medals = { 1: "🥇", 2: "🥈", 3: "🥉" };
      tbody.innerHTML = rows
        .map(
          (r) => `
        <tr>
          <td>${medals[r.rank] || `#${r.rank}`}</td>
          <td>${escapeHtml(r.player_avatar)} ${escapeHtml(r.player_name)}</td>
          <td>Ages ${escapeHtml(r.age_group)}</td>
          <td>${r.score}/${r.total_questions} (${r.percentage}%)</td>
          <td>⭐ ${r.xp_earned} XP ${r.max_streak >= 3 ? `• 🔥${r.max_streak}` : ""}</td>
        </tr>
      `
        )
        .join("");
    } catch (err) {
      tbody.innerHTML = `<tr><td colspan="5">Could not load leaderboard.</td></tr>`;
    }
  }

  function renderBadgesCabinet() {
    const grid = $("badges-cabinet-grid");
    if (!grid) return;
    const owned = new Set(state.profile.badges || []);

    grid.innerHTML = state.badgeCatalog
      .map((b) => {
        const unlocked = owned.has(b.id);
        return `
        <div class="badge-tile ${unlocked ? "earned" : "locked"}">
          <div class="badge-icon-big">${b.emoji}</div>
          <h3 style="font-size:1.1rem; margin-bottom:4px;">${escapeHtml(b.name)}</h3>
          <p style="margin:0; font-size:0.86rem; font-weight:700; color:var(--ink-body);">${escapeHtml(b.desc)}</p>
          <div style="margin-top:8px; font-size:0.78rem; font-weight:800;">
            ${unlocked ? "✅ UNLOCKED" : "🔒 Keep Playing!"}
          </div>
        </div>
      `;
      })
      .join("");
  }

  // ================= CREATE-A-QUESTION WORKSHOP =================
  function initWorkshopForm() {
    $("workshop-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {
        question_text: $("ws-question").value.trim(),
        option_a: $("ws-opt-a").value.trim(),
        option_b: $("ws-opt-b").value.trim(),
        option_c: $("ws-opt-c").value.trim(),
        option_d: $("ws-opt-d").value.trim(),
        correct_answer: $("ws-correct").value,
        category: $("ws-category").value,
        age_group: $("ws-age").value,
        hint: $("ws-hint").value.trim() || "Read all four options carefully!",
        fun_fact: $("ws-fact").value.trim() || `Crafted by ${state.profile.username} in the QuizQuest Workshop!`,
        author: state.profile.username,
      };

      try {
        const res = await fetch("/api/questions", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) {
          showToast(data.detail || "Please check all fields!");
          return;
        }
        window.QuizAudio.playFanfare();
        launchConfetti();
        e.target.reset();
        $("ws-age").value = state.profile.age_group;
        await syncProfileWithServer();
        await loadCategoriesAndStats();
        showToast("🎉 Question published! +50 XP & +25 Coins!");
      } catch (err) {
        showToast("Could not save question right now.");
      }
    });
  }

  // ================= CONFETTI CELEBRATION =================
  function launchConfetti() {
    const canvas = $("confetti-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;

    const colors = ["#ff6b4a", "#0284c7", "#f59e0b", "#16a34a", "#e11d48"];
    const pieces = Array.from({ length: 85 }, () => ({
      x: Math.random() * canvas.width,
      y: -20 - Math.random() * 180,
      w: 7 + Math.random() * 6,
      h: 10 + Math.random() * 8,
      vx: (Math.random() - 0.5) * 4,
      vy: 3 + Math.random() * 4.5,
      rot: Math.random() * Math.PI * 2,
      vrot: (Math.random() - 0.5) * 0.2,
      color: colors[Math.floor(Math.random() * colors.length)],
    }));

    let frame = 0;
    function tick() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      pieces.forEach((p) => {
        p.x += p.vx;
        p.y += p.vy;
        p.rot += p.vrot;
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.rot);
        ctx.fillStyle = p.color;
        ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
        ctx.restore();
      });
      frame++;
      if (frame < 130) {
        requestAnimationFrame(tick);
      } else {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
      }
    }
    requestAnimationFrame(tick);
  }

  // ================= KEYBOARD SHORTCUTS =================
  function initKeyboardShortcuts() {
    window.addEventListener("keydown", (e) => {
      if (!state.activeQuiz) return;
      if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName)) return;

      const key = e.key.toUpperCase();
      const qz = state.activeQuiz;
      if (!qz.answeredCurrent) {
        const map = { "1": 0, A: 0, "2": 1, B: 1, "3": 2, C: 2, "4": 3, D: 3 };
        if (key in map) {
          const btn = $(`opt-btn-${map[key]}`);
          if (btn && !btn.disabled && !btn.classList.contains("eliminated")) {
            btn.click();
          }
        }
      } else if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        goNextQuestion();
      }
    });
  }

  // ================= BOOTSTRAP =================
  document.addEventListener("DOMContentLoaded", async () => {
    initAudioUI();
    initProfileModal();
    initPowerups();
    initWorkshopForm();
    initKeyboardShortcuts();

    // Top navigation bindings
    $("brand-home-btn")?.addEventListener("click", () => switchView("home"));
    document.querySelectorAll(".nav-tab").forEach((btn) => {
      btn.addEventListener("click", () => switchView(btn.dataset.view));
    });

    // Age group card bindings
    document.querySelectorAll(".age-card").forEach((card) => {
      card.addEventListener("click", () => applyAgeGroup(card.dataset.age, true));
    });

    // Mode pill bindings
    document.querySelectorAll(".mode-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        state.selectedMode = pill.dataset.mode;
        document.querySelectorAll(".mode-pill").forEach((p) => p.classList.toggle("selected", p === pill));
        const countWrap = $("pref-count-wrap");
        if (countWrap) countWrap.style.display = state.selectedMode === "blitz" || state.selectedMode === "survival" ? "none" : "inline-flex";
        window.QuizAudio.playClick();
      });
    });

    // Count & Auto-Read bindings
    $("pref-count")?.addEventListener("change", (e) => {
      state.questionCount = Number(e.target.value) || 10;
    });

    const autoReadChk = $("pref-autoread");
    if (autoReadChk) {
      autoReadChk.checked = state.autoRead;
      autoReadChk.addEventListener("change", (e) => {
        state.autoRead = e.target.checked;
        state.userTouchedAutoRead = true;
        localStorage.setItem("qq_autoread", String(state.autoRead));
      });
    }

    // Daily Brain Teaser button
    $("start-daily-btn")?.addEventListener("click", () => {
      startQuizAdventure({ category: "mix", mode: "daily" });
    });

    // Quiz stage buttons
    $("speak-question-btn")?.addEventListener("click", () => readCurrentQuestionAloud());
    $("next-question-btn")?.addEventListener("click", () => goNextQuestion());
    $("quit-quiz-btn")?.addEventListener("click", () => switchView("home"));

    // Results buttons
    $("res-home-btn")?.addEventListener("click", () => switchView("home"));
    $("res-leaderboard-btn")?.addEventListener("click", () => switchView("leaderboard"));

    // Leaderboard filter bindings
    $("lb-age-filter")?.addEventListener("change", () => loadLeaderboard());
    $("lb-mode-filter")?.addEventListener("change", () => loadLeaderboard());

    // Apply initial age group & load server state
    applyAgeGroup(state.profile.age_group, false);
    await Promise.all([loadCategoriesAndStats(), syncProfileWithServer()]);
  });
})();
