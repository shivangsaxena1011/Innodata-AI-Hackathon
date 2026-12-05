/* CodeForge AI dashboard. All data comes from the local API (real pipeline output). */
"use strict";

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

async function api(path, opts = {}) {
  const res = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
  if (!res.ok) {
    let msg = res.statusText;
    try { msg = (await res.json()).detail || msg; } catch { /* keep status text */ }
    throw new Error(msg);
  }
  return res.json();
}

/* ---------- logos: prefer the team's original PNG artwork when present ---------- */
function useOriginalLogos() {
  const map = { codeforge: "/static/assets/codeforge-mark.svg", techtitan: "/static/assets/tech-titan-emblem.svg" };
  const altMap = { codeforge: "/static/assets/codeforge-logo.png", techtitan: "/static/assets/tech-titan-logo.png" };
  Object.entries(altMap).forEach(([key, url]) => {
    const probe = new Image();
    probe.onload = () => $$(`img[data-logo="${key}"]`).forEach((img) => { img.src = url; });
    probe.onerror = () => { /* keep SVG fallback */ void map[key]; };
    probe.src = url;
  });
}

/* ---------- responsive navbar (inline when wide, popover when narrow) ---------- */
function initNav() {
  if (!Object.hasOwn(HTMLElement.prototype, "popover")) {
    import("https://unpkg.com/@oddbird/popover-polyfill@latest/dist/popover.min.js").catch(() => {});
  }
  const header = $("#site-header");
  const inner = $(".nav-inner", header);
  const menu = $("#site-menu", header);
  if (!header || !inner || !menu) return;

  let lastWidth = 0;
  const sync = () => {
    const w = header.clientWidth;
    const wasWide = header.classList.contains("is-wide");
    if (!wasWide && w <= lastWidth && lastWidth !== 0) return;
    lastWidth = w;

    const wasOpen = menu.matches(":popover-open, .\\:popover-open");
    header.classList.add("is-wide");
    menu.removeAttribute("popover");
    const fits = inner.scrollWidth <= inner.clientWidth + 1;

    if (fits) {
      header.classList.add("is-wide");
      menu.removeAttribute("popover");
    } else {
      header.classList.remove("is-wide");
      menu.setAttribute("popover", "auto");
      if (wasOpen && typeof menu.showPopover === "function") {
        try { menu.showPopover(); } catch { /* ignore */ }
      }
    }
  };

  if ("ResizeObserver" in window) {
    const ro = new ResizeObserver(sync);
    ro.observe(header);
    ro.observe(menu);
  } else {
    addEventListener("resize", sync);
  }
  sync();

  $$("a", menu).forEach((link) => {
    link.addEventListener("click", () => {
      if (!header.classList.contains("is-wide") && typeof menu.hidePopover === "function") {
        try { menu.hidePopover(); } catch { /* ignore */ }
      }
    });
  });
}

/* ---------- status + hero stats ---------- */
async function loadStatus() {
  try {
    const s = await api("/api/status");
    const set = (k, ok, title) => {
      const d = $(`.dot[data-k="${k}"]`);
      if (!d) return;
      d.classList.toggle("ok", ok);
      d.classList.toggle("bad", !ok);
      d.title = title;
    };
    set("docker", !!s.docker, s.docker || "Docker not reachable");
    set("harbor", !!s.harbor, s.harbor ? `Harbor ${s.harbor}` : "Harbor CLI not found");
    const llmOk = !!(s.llm && (s.llm.gemini_key_present || s.llm.ollama_installed));
    set("llm", llmOk, s.llm ? `${s.llm.model} (free tier${s.llm.ollama_installed ? ", Ollama fallback" : ""})` : "Model status unavailable");

    const notice = $("#env-notice");
    const forgeBtn = $("#forge-btn");
    if (notice && forgeBtn) {
      if (!s.docker) {
        notice.innerHTML = '<strong>Cloud Preview Mode (No Docker Daemon)</strong> &mdash; Tree-sitter AST analysis (<code>Analyze repo</code>) and inspection/download of the 7 pre-validated Harbor tasks below are live. Full containerized task generation requires a local Docker engine (<code>codeforge serve</code>).';
        notice.classList.remove("hidden");
        forgeBtn.disabled = true;
        forgeBtn.title = "Docker Engine required to build & verify sandboxes (run locally via `codeforge serve`)";
      } else if (!llmOk) {
        notice.innerHTML = '<strong>Model Key Not Configured</strong> &mdash; Set <code>GEMINI_API_KEY</code> or start Ollama locally to generate new tasks. Repository AST analysis and task inspection remain active.';
        notice.classList.remove("hidden");
        forgeBtn.disabled = true;
        forgeBtn.title = "Set GEMINI_API_KEY or install Ollama to enable task synthesis";
      } else {
        notice.classList.add("hidden");
        forgeBtn.disabled = false;
        forgeBtn.title = "";
      }
    }
  } catch { /* status is cosmetic */ }
}

function renderStats(tasks) {
  const valid = tasks.filter((t) => t.status === "valid");
  if (!valid.length) return;
  const avg = valid.reduce((a, t) => a + (t.score || 0), 0) / valid.length;
  const ms = valid.map((t) => t.mutation_score).filter((x) => x != null);
  $('[data-stat="tasks"]').textContent = String(valid.length);
  $('[data-stat="score"]').textContent = String(Math.round(avg * 10) / 10);
  if (ms.length) {
    $('[data-stat="mutants"]').textContent = `${Math.round(100 * ms.reduce((a, b) => a + b, 0) / ms.length)}%`;
  }
  $('[data-stat="archetypes"]').textContent = String(new Set(valid.map((t) => t.archetype)).size);
}

/* ---------- analysis ---------- */
async function analyze() {
  const btn = $("#analyze-btn");
  const box = $("#analysis");
  btn.disabled = true;
  btn.textContent = "Analyzing\u2026";
  try {
    const a = await api("/api/analyze", {
      method: "POST",
      body: JSON.stringify({ repo: $("#repo").value.trim() || "sample", ref: $("#ref").value.trim() || null }),
    });
    const total = Object.values(a.languages).reduce((x, y) => x + y, 0) || 1;
    box.innerHTML = `
      <h3>${esc(a.name)} ${a.is_sample ? '<span class="chip">bundled sample</span>' : ""}</h3>
      <div class="kv">
        <div><small>Commit</small><b><code>${esc(a.commit.slice(0, 12))}</code></b></div>
        <div><small>Language</small><b>${esc(a.language)}</b></div>
        <div><small>Framework</small><b>${esc(a.framework || "\u2014")}</b></div>
        <div><small>Tests</small><b>${esc(a.test_framework || "\u2014")}</b></div>
        <div><small>Files &middot; symbols</small><b>${a.files} &middot; ${a.symbols}</b></div>
        <div><small>Adapter</small><b>${a.supported ? esc(a.adapter) : "unsupported"}</b></div>
      </div>
      <div class="langbar">${Object.entries(a.languages).map(([l, n]) => `<span title="${esc(l)}" style="width:${(100 * n / total).toFixed(1)}%"></span>`).join("")}</div>
      <small class="sub">Extension points</small>
      <div class="chips">${a.extension_points.map((p) => `<span class="chip">${esc(p.split(" ").slice(1).join(" "))}</span>`).join("")}</div>
      <details><summary>Ranked repository map (LLM context)</summary><pre class="code" tabindex="0">${esc(a.repo_map)}</pre></details>
      ${a.supported ? "" : `<p class="chip no">${esc(a.unsupported_reason)}</p>`}`;
    box.classList.remove("hidden");
  } catch (e) {
    box.innerHTML = `<p class="chip no">${esc(e.message)}</p>`;
    box.classList.remove("hidden");
  } finally {
    btn.disabled = false;
    btn.textContent = "Analyze repo";
  }
}

/* ---------- live pipeline ---------- */
const STAGES = [
  ["repository", "Repository"],
  ["analysis", "Analysis"],
  ["environment", "Docker env"],
  ["baseline", "Baseline"],
  ["discovery", "Discovery"],
  ["spec", "Spec"],
  ["tests", "Hidden tests"],
  ["reference", "Reference"],
  ["validation", "Red \u00b7 Green"],
  ["mutation", "Mutation"],
  ["harbor", "Harbor"],
];

function resetStepper() {
  $("#stepper").innerHTML = STAGES.map(([k, label], i) => `<li data-stage="${k}"><span class="ic">${i + 1}</span>${label}</li>`).join("");
  $("#console").innerHTML = "";
  $("#candidates").innerHTML = "";
  $("#progress-fill").style.inlineSize = "0%";
  $("#live-stage").textContent = "Starting pipeline\u2026";
}

const STAGE_ALIAS = { strengthen: "mutation", repair: "validation" };

function updateProgress() {
  const total = STAGES.length;
  const doneCount = $$("#stepper li.done").length;
  const active = $("#stepper li.active");
  const pct = Math.min(100, Math.round(((doneCount + (active ? 0.5 : 0)) / total) * 100));
  $("#progress-fill").style.inlineSize = `${pct}%`;
}

function applyEvent(e) {
  const stageKey = STAGE_ALIAS[e.stage] || e.stage;
  const li = $(`#stepper li[data-stage="${stageKey}"]`);
  if (li) {
    if (e.status === "started") {
      $$("#stepper li.active").forEach((x) => { if (x !== li) x.classList.remove("active"); });
      li.classList.remove("done", "failed");
      li.classList.add("active");
      $("#live-stage").textContent = e.message || `Running ${stageKey}\u2026`;
    } else if (e.status === "done") {
      li.classList.remove("active", "failed");
      li.classList.add("done");
      li.querySelector(".ic").textContent = "\u2713";
    } else if (e.status === "failed") {
      li.classList.remove("active");
      li.classList.add("failed");
      li.querySelector(".ic").textContent = "!";
    }
    updateProgress();
  }
  if (e.stage === "discovery" && e.status === "done" && e.data?.candidates) {
    $("#candidates").innerHTML = e.data.candidates.map((c) => `
      <div class="cand">
        <span class="chip ${c.accepted ? "ok" : "no"}">${c.accepted ? "selected" : "rejected"}</span>
        <span class="chip">${esc(c.archetype)}</span>
        <b>${esc(c.title)}</b>
        <span class="why">${c.accepted ? `novelty ${Number(c.novelty).toFixed(2)}` : esc(c.reason || "")}</span>
      </div>`).join("");
  }
  const cls = e.status === "failed" ? "bad" : e.status === "done" ? "ok" : "st";
  const ts = esc((e.ts || "").slice(11, 19));
  const stage = esc((e.stage || "").padEnd(11));
  const line = `<span class="t">${ts}</span> <span class="${cls}">${stage}</span> ${esc(e.message)}\n`;
  const con = $("#console");
  con.insertAdjacentHTML("beforeend", line);
  con.scrollTop = con.scrollHeight;
}

async function forge(ev) {
  ev.preventDefault();
  const btn = $("#forge-btn");
  if (btn?.disabled) return;
  const repoInput = $("#repo");
  if (!repoInput.value.trim()) {
    repoInput.focus();
    return;
  }
  btn.disabled = true;
  btn.textContent = "Forging\u2026";
  $("#live").classList.remove("hidden");
  resetStepper();
  const pill = $("#run-state");
  pill.className = "pill running";
  pill.textContent = "running";
  try {
    const body = {
      repo: repoInput.value.trim() || "sample",
      ref: $("#ref").value.trim() || null,
      tasks: Number($("#count").value),
      harbor: $("#harbor").checked,
    };
    const { run_id } = await api("/api/runs", { method: "POST", body: JSON.stringify(body) });
    let since = 0;
    for (;;) {
      const r = await api(`/api/runs/${run_id}?since=${since}`);
      r.events.forEach(applyEvent);
      since = r.next;
      if (r.status !== "running") {
        pill.className = `pill ${r.status}`;
        pill.textContent = r.status;
        $$("#stepper li.active").forEach((x) => x.classList.remove("active"));
        if (r.status === "completed") {
          $("#progress-fill").style.inlineSize = "100%";
          $("#live-stage").textContent = "Run completed.";
        } else {
          $("#live-stage").textContent = `Run ${r.status}.`;
        }
        if (r.summary) appendRunLinks(run_id, r.summary, r.has_report !== false);
        await loadTasks();
        break;
      }
      await new Promise((res) => setTimeout(res, 1500));
    }
  } catch (e) {
    pill.className = "pill failed";
    pill.textContent = "error";
    $("#live-stage").textContent = "Run failed.";
    $("#console").insertAdjacentHTML("beforeend", `<span class="bad">${esc(e.message)}</span>\n`);
  } finally {
    btn.disabled = false;
    btn.textContent = "Start forge";
  }
}

function appendRunLinks(runId, s, hasReport = true) {
  const link = hasReport
    ? `  <a href="/api/runs/${esc(runId)}/report" target="_blank" style="color:var(--accent)">open evidence report \u2197</a>`
    : "";
  $("#console").insertAdjacentHTML(
    "beforeend",
    `<span class="ok">run ${esc(s.status)}: ${s.accepted} valid, ${s.rejected} rejected</span>${link}\n`
  );
}

/* ---------- tasks ---------- */
function ring(score) {
  const r = 22, c = 2 * Math.PI * r, v = Math.max(0, Math.min(100, score || 0));
  return `<div class="ring"><svg width="56" height="56" viewBox="0 0 56 56" aria-hidden="true">
    <circle cx="28" cy="28" r="${r}" stroke="#1c2230" stroke-width="5" fill="none"/>
    <circle class="fg" cx="28" cy="28" r="${r}" stroke="#38bdf8" stroke-width="5" fill="none" stroke-linecap="round"
      stroke-dasharray="${c}" stroke-dashoffset="${c}" data-target="${c * (1 - v / 100)}"/></svg>
    <span class="val">${Math.round(v)}</span></div>`;
}

async function loadTasks() {
  let tasks = [];
  try { tasks = await api("/api/tasks"); } catch { return; }
  renderStats(tasks);
  const box = $("#task-cards");
  if (!tasks.length) {
    box.innerHTML = '<p class="empty">No tasks yet. Forge one above to get started.</p>';
    return;
  }
  box.innerHTML = tasks.map((t) => {
    const gates = t.gates || [];
    const passed = gates.filter((g) => g.status === "passed").length;
    return `
    <article class="card" data-repo="${esc(t.repo)}" data-id="${esc(t.task_id)}" tabindex="0" role="button">
      <div class="card-top">
        ${ring(t.score)}
        <div>
          <span class="eyebrow">${esc((t.archetype || "").replace(/_/g, " "))}</span>
          <h3>${esc(t.title)}</h3>
        </div>
      </div>
      <div class="gates" aria-label="${passed} of ${gates.length} gates passed">
        ${gates.map((g) => `<span class="g ${esc(g.status)}" title="${esc(g.gate)}: ${esc(g.summary)}"></span>`).join("")}
      </div>
      <div class="meta">
        <span>${esc(t.repo)} @ ${esc((t.commit || "").slice(0, 10))}</span>
        <span>${t.mutation_score != null ? `mutants ${Math.round(t.mutation_score * 100)}%` : ""}</span>
      </div>
    </article>`;
  }).join("");

  requestAnimationFrame(() => $$(".ring circle.fg").forEach((c) => { c.style.strokeDashoffset = c.dataset.target; }));
  $$(".card", box).forEach((card) => {
    const open = () => openTask(card.dataset.repo, card.dataset.id);
    card.addEventListener("click", open);
    card.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        open();
      }
    });
  });
}

/* ---------- drawer (<dialog>) ---------- */
let current = null;

function md(text) {
  return esc(text)
    .replace(/^### (.*)$/gm, "<h4>$1</h4>")
    .replace(/^## (.*)$/gm, "<h4>$1</h4>")
    .replace(/^# (.*)$/gm, "<h3>$1</h3>")
    .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/^(?:- |\d+\. )(.*)$/gm, "<li>$1</li>")
    .replace(/\n{2,}/g, "<br>");
}

function diffHtml(d) {
  return d.split("\n").map((l) => {
    const c = l.startsWith("+++") || l.startsWith("---") ? "hunk" : l.startsWith("+") ? "add" : l.startsWith("-") ? "del" : l.startsWith("@@") ? "hunk" : "";
    return c ? `<span class="${c}">${esc(l)}</span>` : esc(l) + "\n";
  }).join("");
}

function bar(label, v) {
  const pct = v == null ? null : Math.round(v * 100);
  return `<div class="bar"><small>${label}: <b>${pct == null ? "n/a" : pct + "%"}</b></small><div class="track2"><div class="fill" data-w="${pct || 0}"></div></div></div>`;
}

function renderTab(tab) {
  $$("#tabs button").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
  const t = current, body = $("#tab-body"), m = t.manifest, v = m.validation || {};
  if (tab === "overview") body.innerHTML = `<div>${md(t.instruction || "")}</div>`;
  if (tab === "diff") body.innerHTML = `<p class="sub">${esc(m.reference?.explanation || "")}</p><pre class="code diff" tabindex="0">${diffHtml(t.diff || "")}</pre>`;
  if (tab === "tests") {
    body.innerHTML = Object.entries(t.feature_tests || {}).map(([p, c]) => `<h4><code>${esc(p)}</code></h4><pre class="code" tabindex="0">${esc(c)}</pre>`).join("")
      + `<h4>Requirement &rarr; test traceability</h4><ul>${(m.traceability || []).map((x) => `<li><code>${esc(x.test_name)}</code> &rarr; ${(x.criteria || []).map(esc).join(", ")}</li>`).join("")}</ul>`;
  }
  if (tab === "manifest") {
    body.innerHTML = `<h4>task_manifest.json</h4><pre class="code" tabindex="0">${esc(JSON.stringify(m, null, 2))}</pre><h4>task.toml</h4><pre class="code" tabindex="0">${esc(t.task_toml || "")}</pre>`;
  }
  if (tab === "validation") {
    const val = t.validation || {};
    const mut = val.mutation_result, sem = val.semantic_mutation_result;
    const score = val.score;
    body.innerHTML = `
      <div class="kv">
        <div><small>Status</small><b><span class="badge ${esc(v.status)}">${esc(v.status)}</span></b></div>
        <div><small>Validity score</small><b>${esc(v.validity_score)}</b></div>
        <div><small>Changed-line coverage</small><b>${v.coverage && v.coverage.percent != null ? v.coverage.percent + "%" : "n/a"}</b></div>
        <div><small>Harbor oracle / nop</small><b>${val.harbor_validation ? `${val.harbor_validation.oracle?.reward ?? "n/a"} / ${val.harbor_validation.nop?.reward ?? "n/a"}` : "n/a"}</b></div>
      </div>
      <div class="bars">${bar("Diff-scoped AST mutation score", v.mutation_score)}${bar("Semantic (LLM) mutants caught", v.semantic_mutant_score)}</div>
      <h4>Gates</h4>${(v.gates || []).map((g) => `<div class="gate-row"><b>${esc((g.gate || "").replace(/_/g, " "))}</b><span class="badge ${esc(g.status)}">${esc(g.status)}</span><span>${esc(g.summary)}</span></div>`).join("")}
      ${score ? `<h4>Score breakdown</h4>${(score.components || []).map((c) => `<div class="gate-row"><b>${esc(c.name)}</b><span>${Math.round(c.score * 100)}% &times; ${c.weight}</span><span class="sub">${esc(c.rule)}</span></div>`).join("")}<p class="sub">${esc(score.disclaimer)}</p>` : ""}
      ${sem?.outcomes?.length ? `<h4>Semantic mutants</h4>${sem.outcomes.map((o) => `<div class="mutant"><header><span>${esc(o.description)}</span><span class="badge ${o.killed ? "passed" : "failed"}">${o.killed ? "caught" : "survived"}</span></header></div>`).join("")}` : ""}
      ${mut?.outcomes?.length ? `<details><summary>AST mutants (${mut.killed}/${mut.total} killed)</summary>${mut.outcomes.map((o) => `<div class="mutant"><header><span><code>${esc(o.file)}:${o.line}</code> ${esc(o.operator)} &middot; ${esc(o.description)}</span><span class="badge ${o.killed ? "passed" : "failed"}">${o.killed ? "killed" : "survived"}</span></header><pre class="code diff" tabindex="0">${diffHtml(o.diff || "")}</pre></div>`).join("")}</details>` : ""}`;
    requestAnimationFrame(() => $$(".fill", body).forEach((f) => { f.style.inlineSize = f.dataset.w + "%"; }));
  }
}

async function openTask(repo, id) {
  try {
    current = await api(`/api/tasks/${encodeURIComponent(repo)}/${encodeURIComponent(id)}`);
  } catch (e) {
    alert(e.message);
    return;
  }
  const m = current.manifest;
  $("#drawer-title").textContent = m.title;
  $("#drawer-arch").textContent = (m.archetype || "").replace(/_/g, " ");
  $("#drawer-commit").textContent = `${m.repository?.name || repo} @ ${m.repository?.starting_commit_sha || ""}`;
  $("#drawer-download").href = `/api/tasks/${encodeURIComponent(repo)}/${encodeURIComponent(id)}/download`;
  const dlg = $("#drawer");
  if (!dlg.open) dlg.showModal();
  renderTab("overview");
}

function closeDrawer() {
  const dlg = $("#drawer");
  if (dlg.open) dlg.close();
}

/* ---------- boot ---------- */
document.addEventListener("DOMContentLoaded", () => {
  useOriginalLogos();
  initNav();
  loadStatus();
  loadTasks();
  $("#analyze-btn").addEventListener("click", analyze);
  $("#forge-form").addEventListener("submit", forge);
  $$("[data-preset-repo]").forEach((el) => {
    el.addEventListener("click", () => {
      $("#repo").value = el.dataset.presetRepo || "sample";
      $("#ref").value = el.dataset.presetRef || "";
    });
  });
  $$("[data-close]").forEach((el) => el.addEventListener("click", closeDrawer));
  $("#drawer").addEventListener("click", (e) => {
    if (e.target === e.currentTarget) closeDrawer();
  });
  $$("#tabs button").forEach((b) => b.addEventListener("click", () => renderTab(b.dataset.tab)));
});
