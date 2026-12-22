const $ = (id) => document.getElementById(id);
let timer = null;

function say(text) {
  $("message").textContent = text;
  window.scrollTo(0, 0);
}

// Every call to the backend goes through this function
async function api(path, method = "GET", data) {
  const headers = { "Content-Type": "application/json" };
  if (method !== "GET") {
    const t = await (await fetch("/api/csrf")).json();
    headers["X-CSRFToken"] = t.token;
  }
  const res = await fetch("/api" + path, { method, headers, body: data && JSON.stringify(data) });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.error || "Something went wrong");
  return json;
}

function onSubmit(id, handler) {
  $(id).addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.target;
    try {
      await handler(Object.fromEntries(new FormData(form)), form);
    } catch (error) {
      say(error.message);
    }
  });
}

async function showPage() {
  try {
    const me = await api("/me");
    $("username").textContent = me.name;
    $("guest").hidden = true;
    $("dashboard").hidden = false;
    $("admin").hidden = !me.is_admin;
    await loadContacts();
    if (me.is_admin) await loadAdmin();
  } catch {
    $("guest").hidden = false;
    $("dashboard").hidden = true;
  }
}

async function loadContacts() {
  const list = await api("/contacts");
  $("contacts").replaceChildren(...list.map((c) => {
    const li = document.createElement("li");
    li.textContent = `${c.name} (${c.email})`;
    const button = document.createElement("button");
    button.textContent = "Delete";
    button.onclick = async () => {
      try {
        await api(`/contacts/${c.id}`, "DELETE");
        await loadContacts();
      } catch (error) {
        say(error.message);
      }
    };
    li.append(button);
    return li;
  }));
}

function getLocation() {
  return new Promise((resolve) => {
    const none = { latitude: null, longitude: null };
    if (!navigator.geolocation) return resolve(none);
    setTimeout(() => resolve(none), 8000); // never wait forever
    navigator.geolocation.getCurrentPosition(
      (p) => resolve({ latitude: p.coords.latitude, longitude: p.coords.longitude }),
      () => resolve(none),
      { timeout: 7000 }
    );
  });
}

async function sendSOS() {
  say("Sending alert...");
  try {
    const r = await api("/sos", "POST", await getLocation());
    if (r.status === "failed") return say("Alert NOT sent. Call 112 now.");
    let text = "Email sent to: " + r.sent_to.join(", ");
    if (r.failed.length) text += "\nNOT sent to: " + r.failed.join(", ");
    if (!r.location) text += "\nLocation was not included.";
    say(text);
  } catch (error) {
    say("Alert NOT confirmed. Call 112 now.\n" + error.message);
  }
}

$("sos").onclick = () => {
  let left = 5;
  $("sos").disabled = true;
  $("cancel").hidden = false;
  say(`Sending in ${left} seconds`);
  timer = setInterval(async () => {
    left -= 1;
    if (left > 0) return say(`Sending in ${left} seconds`);
    clearInterval(timer);
    $("cancel").hidden = true;
    await sendSOS();
    $("sos").disabled = false;
  }, 1000);
};

$("cancel").onclick = () => {
  clearInterval(timer);
  $("cancel").hidden = true;
  $("sos").disabled = false;
  say("SOS cancelled");
};

onSubmit("register", async (data, form) => {
  await api("/register", "POST", data);
  form.reset();
  say("Account created. Now log in.");
});
onSubmit("login", async (data, form) => {
  await api("/login", "POST", data);
  form.reset();
  say("");
  await showPage();
});
onSubmit("add-contact", async (data, form) => {
  await api("/contacts", "POST", data);
  form.reset();
  say("Contact saved");
  await loadContacts();
});
onSubmit("analyze", async (data) => {
  const r = await api("/analyze", "POST", data);
  const sure = Math.round(r.confidence * 100);
  $("result").textContent = r.label === "distress"
    ? `This may be distress (${sure}%). If you are in danger, press SOS or call 112.`
    : `Looks safe (${sure}%). The checker can be wrong.`;
});
function item(text) {
  const li = document.createElement("li");
  li.textContent = text; // textContent keeps user text safe
  return li;
}

async function loadAdmin() {
  const data = await api("/admin/summary");
  $("totals").replaceChildren(...Object.entries(data.totals).map(([label, value]) => {
    const card = document.createElement("div");
    card.className = "card";
    card.textContent = `${label}: ${value}`;
    return card;
  }));
  $("admin-users").replaceChildren(...data.users.map((u) =>
    item(`${u.name} (${u.email}), contacts: ${u.contacts}`)));
  $("admin-alerts").replaceChildren(...data.alerts.map((a) =>
    item(`${a.name}: ${a.status}, ${new Date(a.created_at.replace(" ", "T") + "Z").toLocaleString()}`)));
}

$("helpline-button").onclick = () => $("helplines").scrollIntoView({ behavior: "smooth" });

$("map-button").onclick = async () => {
  say("Finding your location...");
  const { latitude, longitude } = await getLocation();
  if (latitude === null) {
    $("map-box").hidden = true;
    return say("Location not found. Allow location in your browser and try again.");
  }
  const point = `${latitude},${longitude}`;
  $("map").src = `https://maps.google.com/maps?q=${point}&z=15&output=embed`;
  $("map-link").href = `https://www.google.com/maps?q=${point}`;
  $("police-link").href = `https://www.google.com/maps/search/police+station/@${point},15z`;
  $("map-box").hidden = false;
  say("");
};

$("logout").onclick = async () => {
  try {
    await api("/logout", "POST");
    $("map-box").hidden = true;
    $("map").removeAttribute("src");
    for (const id of ["totals", "admin-users", "admin-alerts", "contacts"]) $(id).replaceChildren();
    say("");
    await showPage();
  } catch (error) {
    say(error.message);
  }
};

showPage();
