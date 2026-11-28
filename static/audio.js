/**
 * QuizQuest Audio Engine (static/audio.js)
 * - Continuous, pleasant multi-voice background music tailored for ages 5–16
 * - Plays automatically & continuously unless explicitly turned off by the user
 * - 3 age-matched tunes:
 *     1. "sunny" (Ages 5–8): Warm marimba & acoustic bass in C Major
 *     2. "quest" (Ages 9–12): Upbeat adventure synth melody & arpeggios
 *     3. "chill" (Ages 13–16): Smooth lo-fi / indie-game chord groove
 * - Tactile sound effects + Kid-friendly Read-Aloud (Web Speech API)
 */
(function () {
  const NOTE_FREQ = {
    C3: 130.81, D3: 146.83, E3: 164.81, F3: 174.61, G3: 196.00, A3: 220.00, B3: 246.94,
    C4: 261.63, D4: 293.66, E4: 329.63, F4: 349.23, G4: 392.00, A4: 440.00, B4: 493.88,
    C5: 523.25, D5: 587.33, E5: 659.25, F5: 698.46, G5: 783.99, A5: 880.00,
  };

  // 32-step (2-bar, eighth/sixteenth-note feel) looping arrangements
  const TRACKS = {
    sunny: {
      id: "sunny",
      title: "Sunny Meadow",
      ageLabel: "Ages 5–8 Tune",
      bpm: 114,
      leadWave: "sine",
      harmWave: "triangle",
      // Cheerful C-major marimba melody (32 eighth-note steps)
      melody: [
        "E5", null, "G5", null, "E5", "D5", "C5", null,
        "D5", null, "E5", "G5", "E5", null, "D5", null,
        "E5", null, "G5", null, "A5", null, "G5", "E5",
        "D5", "C5", "D5", "E5", "C5", null, null, null,
      ],
      harmony: [
        "C4", null, "E4", null, "G4", null, "E4", null,
        "B3", null, "D4", null, "G4", null, "D4", null,
        "A3", null, "C4", null, "F4", null, "C4", null,
        "G3", null, "B3", null, "E4", null, "G4", null,
      ],
      bass: [
        "C3", null, null, null, "G3", null, null, null,
        "G3", null, null, null, "D3", null, null, null,
        "A3", null, null, null, "F3", null, null, null,
        "G3", null, null, null, "C3", null, null, null,
      ],
      perc: [1, 0, 2, 0, 1, 0, 2, 0],
    },

    quest: {
      id: "quest",
      title: "Starlight Quest",
      ageLabel: "Ages 9–12 Tune",
      bpm: 126,
      leadWave: "triangle",
      harmWave: "sine",
      // Upbeat adventure melody in C/F/G
      melody: [
        "C5", "E5", "G5", null, "E5", null, "D5", "C5",
        "A4", "C5", "F5", null, "E5", null, "D5", null,
        "E5", "G5", "A5", null, "G5", "E5", "D5", "E5",
        "F5", "E5", "D5", "B4", "C5", null, "G4", null,
      ],
      harmony: [
        "E4", "G4", "C5", "G4", "E4", "G4", "C5", "G4",
        "F4", "A4", "C5", "A4", "F4", "A4", "C5", "A4",
        "C4", "E4", "G4", "E4", "A3", "C4", "E4", "C4",
        "F4", "A4", "G4", "B4", "E4", "G4", "C5", null,
      ],
      bass: [
        "C3", null, "C3", null, "G3", null, "E3", null,
        "F3", null, "F3", null, "C3", null, "G3", null,
        "C3", null, "E3", null, "A3", null, "G3", null,
        "F3", null, "G3", null, "C3", null, "C3", null,
      ],
      perc: [1, 0, 2, 0, 3, 0, 2, 0],
    },

    chill: {
      id: "chill",
      title: "Pixel Lo-Fi Groove",
      ageLabel: "Ages 13–16 Tune",
      bpm: 98,
      leadWave: "triangle",
      harmWave: "sine",
      // Cool lo-fi A-minor / Fmaj7 / C / G groove
      melody: [
        "E5", null, null, "D5", "C5", null, "A4", null,
        "C5", null, "D5", "E5", null, "C5", "A4", null,
        "G5", null, "E5", null, "D5", "C5", null, "D5",
        "E5", null, "D5", "B4", "A4", null, null, null,
      ],
      harmony: [
        "A3", "C4", "E4", "G4", null, "E4", "C4", null,
        "F3", "A3", "C4", "E4", null, "C4", "A3", null,
        "C4", "E4", "G4", "B4", null, "G4", "E4", null,
        "G3", "B3", "D4", "F4", null, "D4", "B3", null,
      ],
      bass: [
        "A3", null, null, "A3", null, null, "E3", null,
        "F3", null, null, "F3", null, null, "C3", null,
        "C3", null, null, "C3", null, null, "G3", null,
        "G3", null, null, "G3", null, "E3", "G3", null,
      ],
      perc: [1, 0, 2, 2, 3, 0, 2, 0],
    },
  };

  const AGE_TO_TRACK = {
    "5-8": "sunny",
    "9-12": "quest",
    "13-16": "chill",
  };

  class QuizAudioController {
    constructor() {
      this.ctx = null;
      this.masterGain = null;
      this.musicGain = null;
      this.sfxGain = null;

      const savedMusic = localStorage.getItem("qq_music_on");
      this.musicOn = savedMusic === null ? true : savedMusic === "true";

      const savedSfx = localStorage.getItem("qq_sfx_on");
      this.sfxOn = savedSfx === null ? true : savedSfx === "true";

      const savedVol = parseFloat(localStorage.getItem("qq_volume"));
      this.volume = Number.isFinite(savedVol) ? Math.min(1, Math.max(0.05, savedVol)) : 0.42;

      this.userLockedTrack = localStorage.getItem("qq_track_locked") === "true";
      this.currentTrackId = localStorage.getItem("qq_track_id") || "quest";
      if (!TRACKS[this.currentTrackId]) this.currentTrackId = "quest";

      this.stepIndex = 0;
      this.nextNoteTime = 0;
      this.schedulerTimer = null;
      this.isPlayingLoop = false;
      this.onStateChange = null;

      this._bindUnlockListeners();
    }

    _ensureContext() {
      if (!this.ctx) {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return false;
        this.ctx = new AudioCtx();

        this.masterGain = this.ctx.createGain();
        this.masterGain.gain.value = 1.0;
        this.masterGain.connect(this.ctx.destination);

        // Warm gentle low-pass filter so synth notes sound smooth and musical
        this.musicFilter = this.ctx.createBiquadFilter();
        this.musicFilter.type = "lowpass";
        this.musicFilter.frequency.value = 2400;
        this.musicFilter.Q.value = 0.7;

        this.musicGain = this.ctx.createGain();
        this.musicGain.gain.value = this.musicOn ? this.volume * 0.45 : 0.0001;
        this.musicFilter.connect(this.musicGain);
        this.musicGain.connect(this.masterGain);

        this.sfxGain = this.ctx.createGain();
        this.sfxGain.gain.value = 0.55;
        this.sfxGain.connect(this.masterGain);
      }
      return true;
    }

    _bindUnlockListeners() {
      const unlock = () => {
        if (this.musicOn) {
          this.startMusic();
        } else {
          this._ensureContext();
          if (this.ctx && this.ctx.state === "suspended") {
            this.ctx.resume().catch(() => {});
          }
        }
        this._notify();
      };

      ["pointerdown", "keydown", "touchstart", "click"].forEach((evt) => {
        window.addEventListener(evt, unlock, { capture: true, passive: true });
      });

      document.addEventListener("visibilitychange", () => {
        if (!document.hidden && this.musicOn && this.ctx && this.ctx.state === "suspended") {
          this.ctx.resume().then(() => this._notify()).catch(() => {});
        }
      });
    }

    _notify() {
      if (typeof this.onStateChange === "function") {
        this.onStateChange(this.getState());
      }
    }

    getState() {
      const running = Boolean(this.ctx && this.ctx.state === "running" && this.musicOn && this.isPlayingLoop);
      return {
        musicOn: this.musicOn,
        sfxOn: this.sfxOn,
        volume: this.volume,
        track: TRACKS[this.currentTrackId],
        tracks: Object.values(TRACKS),
        actuallyAudible: running,
        waitingForGesture: this.musicOn && !running,
      };
    }

    startMusic() {
      if (!this._ensureContext()) return;
      if (this.ctx.state === "suspended") {
        this.ctx.resume().then(() => this._notify()).catch(() => {});
      }

      if (this.musicGain) {
        const now = this.ctx.currentTime;
        this.musicGain.gain.cancelScheduledValues(now);
        this.musicGain.gain.setTargetAtTime(this.volume * 0.45, now, 0.08);
      }

      if (!this.isPlayingLoop) {
        this.isPlayingLoop = true;
        this.nextNoteTime = this.ctx.currentTime + 0.05;
        this._scheduleLoop();
      }
      this._notify();
    }

    stopMusic() {
      this.isPlayingLoop = false;
      if (this.schedulerTimer) {
        clearTimeout(this.schedulerTimer);
        this.schedulerTimer = null;
      }
      if (this.ctx && this.musicGain) {
        const now = this.ctx.currentTime;
        this.musicGain.gain.cancelScheduledValues(now);
        this.musicGain.gain.setTargetAtTime(0.0001, now, 0.05);
      }
      this._notify();
    }

    toggleMusic() {
      this.musicOn = !this.musicOn;
      localStorage.setItem("qq_music_on", String(this.musicOn));
      if (this.musicOn) {
        this.startMusic();
      } else {
        this.stopMusic();
      }
      this._notify();
      return this.musicOn;
    }

    toggleSfx() {
      this.sfxOn = !this.sfxOn;
      localStorage.setItem("qq_sfx_on", String(this.sfxOn));
      this._notify();
      return this.sfxOn;
    }

    setVolume(val) {
      this.volume = Math.min(1, Math.max(0.02, Number(val) || 0.4));
      localStorage.setItem("qq_volume", String(this.volume));
      if (this.ctx && this.musicGain && this.musicOn) {
        this.musicGain.gain.setTargetAtTime(this.volume * 0.45, this.ctx.currentTime, 0.05);
      }
      this._notify();
    }

    setTrack(trackId, manual = true) {
      if (!TRACKS[trackId]) return;
      this.currentTrackId = trackId;
      localStorage.setItem("qq_track_id", trackId);
      if (manual) {
        this.userLockedTrack = true;
        localStorage.setItem("qq_track_locked", "true");
      }
      this.stepIndex = 0;
      this._notify();
    }

    syncAgeGroup(ageGroup) {
      if (!this.userLockedTrack && AGE_TO_TRACK[ageGroup]) {
        this.currentTrackId = AGE_TO_TRACK[ageGroup];
        localStorage.setItem("qq_track_id", this.currentTrackId);
        this._notify();
      }
    }

    _scheduleLoop() {
      if (!this.isPlayingLoop || !this.ctx) return;

      const track = TRACKS[this.currentTrackId] || TRACKS.quest;
      const stepDuration = (60 / track.bpm) / 2; // eighth-note steps

      while (this.nextNoteTime < this.ctx.currentTime + 0.18) {
        if (this.ctx.state === "running" && this.musicOn) {
          this._playStep(track, this.stepIndex, this.nextNoteTime, stepDuration);
        }
        this.nextNoteTime += stepDuration;
        this.stepIndex = (this.stepIndex + 1) % 32;
      }

      this.schedulerTimer = setTimeout(() => this._scheduleLoop(), 60);
    }

    _playStep(track, idx, time, dur) {
      const leadNote = track.melody[idx];
      const harmNote = track.harmony[idx];
      const bassNote = track.bass[idx];
      const percCode = track.perc[idx % track.perc.length];

      if (leadNote && NOTE_FREQ[leadNote]) {
        this._playTone(NOTE_FREQ[leadNote], time, dur * 0.95, track.leadWave, 0.28);
      }
      if (harmNote && NOTE_FREQ[harmNote]) {
        this._playTone(NOTE_FREQ[harmNote], time, dur * 1.1, track.harmWave, 0.13);
      }
      if (bassNote && NOTE_FREQ[bassNote]) {
        this._playTone(NOTE_FREQ[bassNote], time, dur * 1.5, "triangle", 0.24);
      }
      if (percCode === 1) {
        this._playSoftKick(time);
      } else if (percCode === 2) {
        this._playShaker(time, 0.028);
      } else if (percCode === 3) {
        this._playShaker(time, 0.055);
      }
    }

    _playTone(freq, time, duration, waveType, peakGain) {
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = waveType || "sine";
      osc.frequency.setValueAtTime(freq, time);

      g.gain.setValueAtTime(0.0001, time);
      g.gain.linearRampToValueAtTime(peakGain, time + 0.018);
      g.gain.exponentialRampToValueAtTime(0.0008, time + duration);

      osc.connect(g);
      g.connect(this.musicFilter);

      osc.start(time);
      osc.stop(time + duration + 0.02);
    }

    _playSoftKick(time) {
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(115, time);
      osc.frequency.exponentialRampToValueAtTime(42, time + 0.09);

      g.gain.setValueAtTime(0.16, time);
      g.gain.exponentialRampToValueAtTime(0.001, time + 0.1);

      osc.connect(g);
      g.connect(this.musicFilter);
      osc.start(time);
      osc.stop(time + 0.11);
    }

    _playShaker(time, amp) {
      const bufferSize = Math.floor(this.ctx.sampleRate * 0.035);
      const buffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
      const data = buffer.getChannelData(0);
      for (let i = 0; i < bufferSize; i++) {
        data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (bufferSize * 0.35));
      }
      const noise = this.ctx.createBufferSource();
      noise.buffer = buffer;

      const hp = this.ctx.createBiquadFilter();
      hp.type = "highpass";
      hp.frequency.value = 5000;

      const g = this.ctx.createGain();
      g.gain.setValueAtTime(amp, time);
      g.gain.exponentialRampToValueAtTime(0.001, time + 0.035);

      noise.connect(hp);
      hp.connect(g);
      g.connect(this.musicGain);
      noise.start(time);
    }

    // ================= SOUND EFFECTS =================
    playClick() {
      if (!this.sfxOn || !this._ensureContext()) return;
      if (this.ctx.state === "suspended") return;
      const t = this.ctx.currentTime;
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(520, t);
      osc.frequency.exponentialRampToValueAtTime(760, t + 0.045);
      g.gain.setValueAtTime(0.14, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.05);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.055);
    }

    playCorrect() {
      if (!this.sfxOn || !this._ensureContext()) return;
      const t = this.ctx.currentTime;
      [523.25, 659.25, 783.99, 1046.5].forEach((freq, i) => {
        const osc = this.ctx.createOscillator();
        const g = this.ctx.createGain();
        osc.type = "triangle";
        const start = t + i * 0.065;
        osc.frequency.setValueAtTime(freq, start);
        g.gain.setValueAtTime(0.001, start);
        g.gain.linearRampToValueAtTime(0.24, start + 0.015);
        g.gain.exponentialRampToValueAtTime(0.001, start + 0.24);
        osc.connect(g);
        g.connect(this.sfxGain);
        osc.start(start);
        osc.stop(start + 0.26);
      });
    }

    playWrong() {
      if (!this.sfxOn || !this._ensureContext()) return;
      const t = this.ctx.currentTime;
      [330, 262].forEach((freq, i) => {
        const osc = this.ctx.createOscillator();
        const g = this.ctx.createGain();
        osc.type = "sine";
        const start = t + i * 0.11;
        osc.frequency.setValueAtTime(freq, start);
        osc.frequency.linearRampToValueAtTime(freq * 0.9, start + 0.15);
        g.gain.setValueAtTime(0.2, start);
        g.gain.exponentialRampToValueAtTime(0.001, start + 0.18);
        osc.connect(g);
        g.connect(this.sfxGain);
        osc.start(start);
        osc.stop(start + 0.2);
      });
    }

    playPowerup() {
      if (!this.sfxOn || !this._ensureContext()) return;
      const t = this.ctx.currentTime;
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(400, t);
      osc.frequency.exponentialRampToValueAtTime(1100, t + 0.18);
      g.gain.setValueAtTime(0.2, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.2);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.21);
    }

    playFanfare() {
      if (!this.sfxOn || !this._ensureContext()) return;
      const t = this.ctx.currentTime;
      const notes = [
        [523.25, 0, 0.12],
        [659.25, 0.12, 0.12],
        [783.99, 0.24, 0.12],
        [1046.5, 0.36, 0.42],
      ];
      notes.forEach(([freq, delay, dur]) => {
        const osc = this.ctx.createOscillator();
        const g = this.ctx.createGain();
        osc.type = "triangle";
        const start = t + delay;
        osc.frequency.setValueAtTime(freq, start);
        g.gain.setValueAtTime(0.26, start);
        g.gain.exponentialRampToValueAtTime(0.001, start + dur);
        osc.connect(g);
        g.connect(this.sfxGain);
        osc.start(start);
        osc.stop(start + dur + 0.02);
      });
    }

    // ================= READ-ALOUD HELPER (Ages 5-16) =================
    speak(text, ageGroup = "9-12") {
      if (!("speechSynthesis" in window)) return false;
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(text);
      utter.rate = ageGroup === "5-8" ? 0.9 : 0.98;
      utter.pitch = ageGroup === "5-8" ? 1.12 : 1.03;
      window.speechSynthesis.speak(utter);
      return true;
    }

    stopSpeaking() {
      if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    }
  }

  window.QuizAudio = new QuizAudioController();
})();
