// Private aggregate only. Discovery owns the detailed queue and all decisions.
window.SalusBoardAlert = (() => {
  "use strict";
  const host = document.getElementById("board-alert");
  let session, timer, controller, version = 0, rendered = "", inLibrary = false;
  function eligible() {
    return host && session && session === accessState && !window.discoveryPreview &&
      session.authenticated === true && session.auth_mode === "oidc" &&
      systemMode.auth_mode === "oidc" && session.user === currentUser &&
      currentRole === session.role && currentRole === "System Administrator" &&
      session.clearance === "Highly Sensitive" && workspaceState?.role === currentRole &&
      workspaceState.user === currentUser && workspaceState.experience === "Salus Personnel";
  }
  function clear() {
    rendered = "";
    host?.replaceChildren();
  }
  function suspend() {
    version++;
    clearTimeout(timer);
    controller?.abort();
    controller = null;
    clear();
  }
  function stop() {
    session = null;
    suspend();
  }
  async function review() {
    if (!eligible() || document.hidden) return;
    const account = session;
    if (currentView !== "discovery") await setView("discovery");
    if (!eligible() || document.hidden || account !== session || currentView !== "discovery") return;
    const box = document.getElementById("dl-boards");
    if (!box) return;
    const toggle = box.querySelector('[data-dl="queue"]');
    if (toggle?.getAttribute("aria-expanded") === "false") toggle.click();
    box.tabIndex = -1;
    box.focus({preventScroll:true});
    box.scrollIntoView({block:"start"});
  }
  function display(data) {
    if (!eligible() || document.hidden || !data) return clear();
    const {pending, checked, expected} = data;
    if (!Number.isSafeInteger(expected) || expected < 1) return clear();
    if (!Number.isInteger(checked) || checked < 0 || checked > expected ||
        (checked === 0 ? pending !== null :
          !Number.isInteger(pending) || pending < 0 || pending > checked * 1000)) return clear();
    if (!pending && checked === expected) return clear();
    const key = pending + "/" + checked + "/" + expected;
    if (rendered === key) return;
    rendered = key;
    const panel = document.createElement("section"), copy = document.createElement("div");
    panel.className = "card";
    const title = document.createElement("strong"), note = document.createElement("div");
    title.textContent = pending ? (checked < expected ? "At least " : "") + pending +
      (pending === 1 ? " pending access request" : " pending access requests") :
      "Discussion board access check incomplete";
    note.textContent = checked < expected ?
      checked + " of " + expected + " boards checked. Some counts are unavailable." :
      "Discovery Library · Discussion Board Access Requests";
    note.className = "subtle";
    const button = document.createElement("button");
    button.type = "button";
    button.className = "btn";
    button.textContent = pending ? (inLibrary ? "Go to requests" : "Review requests") : "Check boards";
    button.onclick = () => { if (button.isConnected) void review(); };
    copy.append(title, note);
    panel.append(copy, button);
    host.replaceChildren(panel);
  }
  async function poll() {
    if (!eligible()) return stop();
    if (document.hidden || inLibrary) return suspend();
    clearTimeout(timer);
    controller?.abort();
    const seq = ++version, request = new AbortController();
    controller = request;
    const timeout = setTimeout(() => request.abort(), 15000);
    try {
      const response = await fetch("/api/admin/discovery/board-requests/alert", {
        credentials:"same-origin", cache:"no-store", redirect:"error",
        headers:{"Content-Type":"application/json"}, signal:request.signal
      });
      if (seq !== version) return;
      if (response.status === 401 || response.status === 403) return stop();
      if (!response.ok) throw Error();
      const data = await response.json();
      if (seq === version) display(data);
    } catch {
      if (seq === version) clear();
    } finally {
      clearTimeout(timeout);
      if (seq === version && eligible() && !document.hidden && !inLibrary)
        timer = setTimeout(poll, 60000);
    }
  }
  function view(name) {
    if (!eligible()) return stop();
    const inside = name === "discovery";
    if (inLibrary === inside) return;
    inLibrary = inside;
    suspend();
    if (!inside) void poll();
  }
  function start() {
    stop();
    session = accessState;
    inLibrary = currentView === "discovery";
    if (!eligible()) return stop();
    if (!inLibrary) void poll();
  }
  function queue(summary) {
    if (inLibrary && currentView === "discovery") display(summary);
  }
  function resume() {
    if (document.hidden) suspend();
    else if (session && !inLibrary) void poll();
  }
  document.addEventListener("visibilitychange", resume);
  window.addEventListener("pagehide", suspend);
  window.addEventListener("pageshow", e => { if (e.persisted) resume(); });
  function openFromEmail() {
    if (!eligible() || document.hidden || currentView !== "overview") return false;
    // Use the same authenticated queue as the dashboard. Never choose a row for the user.
    void review();
    return true;
  }
  return {start, stop, view, queue, openFromEmail};
})();
