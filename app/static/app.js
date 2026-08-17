const $ = (sel) => document.querySelector(sel);
const screens = [...document.querySelectorAll(".screen")];

let config = null;
let step = 0;
let session = {};
let idleTimer = null;
let mediaRecorder = null;
let chunks = [];
let adminHoldTimer = null;
let buildTicker = null;

const questions = [
  {
    key: "base_animal",
    title: "What kind of creature should we start with?",
    help: "Pick one — or surprise the machine.",
    choices: [
      ["🫎","Moose"], ["🦖","Dinosaur"], ["🐻","Bear"],
      ["🦉","Bird"], ["🐙","Sea Creature"], ["🎲","Surprise Me"]
    ],
    placeholder: "Or type another animal..."
  },
  {
    key: "name",
    title: "What is your creature called?",
    help: "Make up the silliest, strangest name you can.",
    choices: [],
    placeholder: "Example: Mooseasaurus..."
  },
  {
    key: "habitat",
    title: "Where does it live?",
    help: "Choose a home, or invent your own.",
    choices: [
      ["🌲","Northern Maine Forest"], ["❄️","Snowy Mountains"], ["🌊","Ocean"],
      ["🚀","Outer Space"], ["🏙️","A Secret City"], ["☁️","In the Clouds"]
    ],
    placeholder: "Or tell us somewhere else..."
  },
  {
    key: "food",
    title: "What does it LOVE to eat?",
    help: "There are no boring diets in the Imagination Machine.",
    choices: [
      ["🥔","Potatoes"], ["🍕","Pizza"], ["🫐","Blueberries"],
      ["🌮","Tacos"], ["🍦","Ice Cream"], ["⭐","Starlight"]
    ],
    placeholder: "Or invent a favorite food..."
  },
  {
    key: "ability",
    title: "What makes it AMAZING?",
    help: "Give your creature one fantastic ability.",
    choices: [
      ["🪽","It can fly"], ["✨","It can glow"], ["💨","It runs super fast"],
      ["🗣️","It talks to animals"], ["❄️","It makes snow"], ["🌈","It changes colors"]
    ],
    placeholder: "Or invent a special ability..."
  }
];

const buildMessages = [
  "Mixing imagination...",
  "Adding the strange parts...",
  "Checking the habitat...",
  "Calculating snack requirements...",
  "Teaching it its special ability...",
  "Painting the creature...",
  "Almost ready..."
];

function show(id) {
  screens.forEach(s => s.classList.toggle("active", s.id === id));
  bumpIdle();
}

function bumpIdle() {
  if (!config) return;
  clearTimeout(idleTimer);
  idleTimer = setTimeout(resetSession, config.session_timeout * 1000);
}

function resetSession() {
  stopSpeaking();
  if (mediaRecorder && mediaRecorder.state === "recording") mediaRecorder.stop();
  session = {};
  step = 0;
  clearInterval(buildTicker);
  show("attract");
}

function startSession() {
  session = {};
  step = 0;
  renderQuestion();
}

function renderQuestion() {
  const q = questions[step];
  show("question");
  $("#questionStep").textContent = `STEP ${step + 1} OF ${questions.length}`;
  $("#questionTitle").textContent = q.title;
  $("#questionHelp").textContent = q.help;
  $("#progressBar").style.width = `${((step + 1) / questions.length) * 100}%`;

  const grid = $("#choiceGrid");
  grid.innerHTML = "";
  q.choices.forEach(([emoji, label]) => {
    const b = document.createElement("button");
    b.className = "choice";
    b.innerHTML = `<span class="emoji">${emoji}</span>${label}`;
    b.addEventListener("click", () => answer(label));
    grid.appendChild(b);
  });

  $("#textAnswer").value = session[q.key] || "";
  $("#textAnswer").placeholder = q.placeholder;
  $("#micStatus").textContent = "";
  setTimeout(() => {
    if (!q.choices.length) $("#textAnswer").focus();
  }, 100);
}

function answer(value) {
  const clean = (value || "").trim();
  if (!clean) return;
  session[questions[step].key] = clean;
  if (step < questions.length - 1) {
    step++;
    renderQuestion();
  } else {
    generateCreature();
  }
}

async function generateCreature() {
  show("building");
  let i = 0;
  $("#buildMessage").textContent = buildMessages[0];
  buildTicker = setInterval(() => {
    i = (i + 1) % buildMessages.length;
    $("#buildMessage").textContent = buildMessages[i];
  }, 1800);

  try {
    const response = await fetch("/api/generate", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(session)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Generation failed.");

    clearInterval(buildTicker);
    $("#creatureImage").src = data.image_data_url;
    $("#creatureName").textContent = data.profile.display_name;
    $("#scientificName").textContent = data.profile.scientific_name;
    $("#creatureDescription").textContent = data.profile.description;
    $("#funFact").textContent = data.profile.fun_fact;
    show("reveal");
    speak(`${data.profile.display_name}. ${data.profile.description} ${data.profile.fun_fact}`);
  } catch (err) {
    clearInterval(buildTicker);
    $("#errorText").textContent = err.message;
    show("error");
  }
}

function speak(text) {
  if (!("speechSynthesis" in window)) return;
  stopSpeaking();
  const u = new SpeechSynthesisUtterance(text);
  u.rate = 0.92;
  u.pitch = 1.05;
  speechSynthesis.speak(u);
}

function stopSpeaking() {
  if ("speechSynthesis" in window) speechSynthesis.cancel();
}

async function toggleRecording() {
  const btn = $("#micButton");
  if (mediaRecorder && mediaRecorder.state === "recording") {
    mediaRecorder.stop();
    return;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({audio: true});
    chunks = [];
    mediaRecorder = new MediaRecorder(stream);
    mediaRecorder.ondataavailable = e => chunks.push(e.data);
    mediaRecorder.onstop = async () => {
      btn.classList.remove("recording");
      $("#micStatus").textContent = "Understanding your idea...";
      stream.getTracks().forEach(t => t.stop());
      const blob = new Blob(chunks, {type: mediaRecorder.mimeType || "audio/webm"});
      const form = new FormData();
      form.append("audio", blob, "recording.webm");
      try {
        const response = await fetch("/api/transcribe", {method: "POST", body: form});
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Could not understand recording.");
        $("#textAnswer").value = data.text;
        $("#micStatus").textContent = "Got it! Touch NEXT or change the words.";
      } catch (err) {
        $("#micStatus").textContent = err.message;
      }
    };
    mediaRecorder.start();
    btn.classList.add("recording");
    $("#micStatus").textContent = "Listening… touch the microphone again when finished.";
  } catch (err) {
    $("#micStatus").textContent = "Microphone access is unavailable. You can type your answer.";
  }
}

async function loadConfig() {
  try {
    const [cfgRes, healthRes] = await Promise.all([fetch("/api/config"), fetch("/api/health")]);
    config = await cfgRes.json();
    const health = await healthRes.json();
    $("#museumName").textContent = config.museum_name;
    $("#statusDot").classList.toggle("ok", !!health.ok);
    $("#textProvider").textContent = config.providers.text;
    $("#imageProvider").textContent = config.providers.image;
    $("#speechProvider").textContent = config.providers.transcription;
    if (config.requires_access_code && !config.authenticated) {
      $("#accessOverlay").classList.remove("hidden");
      setTimeout(() => $("#demoAccessCode").focus(), 100);
    } else {
      $("#accessOverlay").classList.add("hidden");
    }
    bumpIdle();
  } catch { $("#statusDot").classList.remove("ok"); }
}


async function demoAccessLogin() {
  $("#demoAccessError").textContent = "";
  const code = $("#demoAccessCode").value;
  try {
    const res = await fetch("/api/demo/login", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({code})});
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Access denied.");
    $("#accessOverlay").classList.add("hidden");
    $("#demoAccessCode").value = "";
    await loadConfig(); resetSession();
  } catch (err) { $("#demoAccessError").textContent = err.message; }
}

function setupAdminHold() {
  const target = $("#museumName");
  const start = () => {
    clearTimeout(adminHoldTimer);
    adminHoldTimer = setTimeout(() => {
      $("#adminOverlay").classList.remove("hidden");
      $("#adminPin").focus();
    }, 4000);
  };
  const cancel = () => clearTimeout(adminHoldTimer);
  ["pointerdown","touchstart"].forEach(e => target.addEventListener(e, start));
  ["pointerup","pointerleave","touchend","touchcancel"].forEach(e => target.addEventListener(e, cancel));
}

async function adminLogin() {
  $("#adminError").textContent = "";
  const pin = $("#adminPin").value;
  try {
    const res = await fetch("/api/admin/login", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({pin})
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Incorrect PIN");
    $("#todayCount").textContent = data.stats.creatures_today;
    $("#allCount").textContent = data.stats.creatures_all_time;
    $("#adminLogin").classList.add("hidden");
    $("#adminPanel").classList.remove("hidden");
  } catch (err) {
    $("#adminError").textContent = err.message;
  }
}

document.addEventListener("pointerdown", bumpIdle);
document.addEventListener("keydown", bumpIdle);

document.querySelectorAll("[data-action=start]").forEach(b => b.addEventListener("click", startSession));
document.querySelectorAll("[data-action=restart]").forEach(b => b.addEventListener("click", resetSession));
document.querySelectorAll("[data-action=back]").forEach(b => b.addEventListener("click", () => {
  if (step > 0) { step--; renderQuestion(); } else resetSession();
}));

$("#demoAccessButton").addEventListener("click", demoAccessLogin);
$("#demoAccessCode").addEventListener("keydown", e => { if (e.key === "Enter") demoAccessLogin(); });

$("#continueButton").addEventListener("click", () => answer($("#textAnswer").value));
$("#textAnswer").addEventListener("keydown", e => {
  if (e.key === "Enter") answer($("#textAnswer").value);
});
$("#micButton").addEventListener("click", toggleRecording);
$("#speakButton").addEventListener("click", () => {
  speak(`${$("#creatureName").textContent}. ${$("#creatureDescription").textContent} ${$("#funFact").textContent}`);
});

$("#closeAdmin").addEventListener("click", () => $("#adminOverlay").classList.add("hidden"));
$("#adminLoginButton").addEventListener("click", adminLogin);
$("#adminPin").addEventListener("keydown", e => { if (e.key === "Enter") adminLogin(); });
$("#testVoice").addEventListener("click", () => speak("The Imagination Machine speakers are working!"));
$("#resetApp").addEventListener("click", () => {
  $("#adminOverlay").classList.add("hidden");
  resetSession();
});
$("#fullscreenButton").addEventListener("click", async () => {
  try {
    if (!document.fullscreenElement) await document.documentElement.requestFullscreen();
    else await document.exitFullscreen();
  } catch {}
});

setupAdminHold();
loadConfig();
show("attract");
