const log = document.getElementById("log");
const form = document.getElementById("form");
const input = document.getElementById("input");
const send = document.getElementById("send");
const chips = document.getElementById("chips");

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function scrollDown() {
  log.scrollTop = log.scrollHeight;
}

function addRow(side) {
  const row = document.createElement("div");
  row.className = "row " + side;
  log.appendChild(row);
  return row;
}

function addBubble(row, text, extra = "") {
  const bubble = document.createElement("div");
  bubble.className = "bubble " + extra;
  bubble.textContent = text;
  row.appendChild(bubble);
  scrollDown();
  return bubble;
}

// Paper plane that leaves the send button.
function flyPlane() {
  const rect = send.getBoundingClientRect();
  const plane = document.createElement("div");
  plane.className = "plane";
  plane.style.left = rect.left + 8 + "px";
  plane.style.top = rect.top + 8 + "px";
  plane.innerHTML =
    '<svg viewBox="0 0 24 24" width="24" height="24"><path d="M2 21 23 12 2 3v7l15 2-15 2z" fill="currentColor"/></svg>';
  document.body.appendChild(plane);
  plane.addEventListener("animationend", () => plane.remove());
}

// Closed envelope that arrives from the bot side.
function makeEnvelope() {
  const env = document.createElement("div");
  env.className = "envelope";
  env.innerHTML =
    '<div class="back"></div><div class="letter"></div><div class="front"></div><div class="flap"></div>';
  return env;
}

function addTable(bubble, rows) {
  if (!rows.length) return;
  const table = document.createElement("table");
  table.innerHTML =
    "<tr><th>Disease</th><th>Crisp</th><th>Bayes</th><th>D-S</th><th>D-S + att.</th></tr>" +
    rows
      .map(
        (r) =>
          `<tr><td>${r.disease}</td><td>${r.crisp}</td><td>${r.bayes}%</td><td>${r.ds}%</td><td>${r.att}%</td></tr>`
      )
      .join("");
  bubble.appendChild(table);
}

async function ask(question) {
  send.disabled = true;
  input.value = "";
  chips.hidden = true;

  addBubble(addRow("user"), question);
  flyPlane();

  const botRow = addRow("bot");
  const envelope = makeEnvelope();
  botRow.appendChild(envelope);
  scrollDown();

  let data;
  let failed = false;
  try {
    const [response] = await Promise.all([
      fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, llm: document.getElementById("llm").checked }),
      }),
      wait(1100), // let the plane leave and the envelope arrive
    ]);
    data = await response.json();
    failed = !response.ok;
  } catch (error) {
    data = { error: "The server is not reachable. Start it with: python src/api.py" };
    failed = true;
  }

  envelope.classList.add("open");
  await wait(850);
  envelope.remove();

  const bubble = addBubble(botRow, failed ? data.error : data.answer, "reveal" + (failed ? " error" : ""));
  if (!failed) addTable(bubble, data.ranking || []);
  if (!failed && data.llm_note) {
    const info = document.createElement("small");
    info.className = "llm-note";
    info.textContent = data.llm_note;
    bubble.appendChild(info);
  }
  scrollDown();

  send.disabled = false;
  input.focus();
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (question && !send.disabled) ask(question);
});

chips.addEventListener("click", (event) => {
  if (event.target.classList.contains("chip")) ask(event.target.textContent);
});

addBubble(addRow("bot"), "Hello. Ask me what a patient could have, or what a disease involves.");
