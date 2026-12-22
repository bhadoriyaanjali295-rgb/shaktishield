const $ = (id) => document.getElementById(id);

async function api(path, method = "GET", data) {
  const headers = { "Content-Type": "application/json" };
  if (method !== "GET") {
    headers["X-CSRFToken"] = (await (await fetch("/api/csrf")).json()).token;
  }
  const res = await fetch("/api" + path, { method, headers, body: data && JSON.stringify(data) });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.error || "Something went wrong");
  return json;
}

// textContent is used everywhere so user text cannot run as code
function make(tag, text, className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  element.className = className;
  return element;
}

const time = (value) => new Date(value.replace(" ", "T") + "Z").toLocaleString();

function reportCard(r) {
  const card = make("div", `${r.kind} | ${time(r.created_at)}
From: ${r.name} (${r.email})
Place: ${r.place || "Not given"}
${r.description}
`, "report");
  if (r.latitude !== null) {
    const link = make("a", "Open location on map");
    link.href = `https://www.google.com/maps?q=${r.latitude},${r.longitude}`;
    link.target = "_blank";
    link.rel = "noopener";
    card.append(link);
  }
  const select = make("select", "");
  for (const status of ["new", "reviewing", "resolved"]) select.add(new Option(status, status));
  select.value = r.status;
  select.onchange = async () => {
    try {
      await api(`/admin/incidents/${r.id}`, "PUT", { status: select.value });
      $("message").textContent = "Status saved";
    } catch (error) {
      select.value = r.status;
      $("message").textContent = error.message;
    }
    r.status = select.value;
  };
  card.append(select);
  return card;
}

async function load() {
  try {
    const data = await api("/admin/summary");
    const reports = await api("/admin/incidents");
    $("totals").replaceChildren(...Object.entries({ ...data.totals, Reports: reports.length })
      .map(([label, value]) => make("div", `${label}: ${value}`, "card")));
    $("reports").replaceChildren(...(reports.length ? reports.map(reportCard) : [make("p", "No reports yet")]));
    $("users").replaceChildren(...data.users.map((u) =>
      make("li", `${u.name} (${u.email}), contacts: ${u.contacts}`)));
    $("alerts").replaceChildren(...data.alerts.map((a) =>
      make("li", `${a.name}: ${a.status}, ${time(a.created_at)}`)));
    $("content").hidden = false;
    $("message").textContent = "";
  } catch (error) {
    $("message").textContent = error.message;
  }
}

load();
