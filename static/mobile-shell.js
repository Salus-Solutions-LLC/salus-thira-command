(() => {
  "use strict";

  const MOBILE_QUERY = "(max-width: 760px)";

  function initializeMobileShell() {
    const sidebar = document.querySelector(".sidebar");
    const topbar = document.querySelector(".topbar");
    if (!sidebar || !topbar || document.querySelector(".mobile-nav-toggle")) return;

    if (!sidebar.id) sidebar.id = "salcapa-navigation";

    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "mobile-nav-toggle";
    toggle.setAttribute("aria-controls", sidebar.id);
    toggle.setAttribute("aria-expanded", "false");
    toggle.textContent = "Menu";

    const close = document.createElement("button");
    close.type = "button";
    close.hidden = true;
    close.className = "mobile-nav-close";
    close.setAttribute("aria-label", "Close menu");
    close.textContent = "×";
    sidebar.prepend(close);

    const backdrop = document.createElement("button");
    backdrop.type = "button";
    backdrop.className = "mobile-nav-backdrop";
    backdrop.setAttribute("aria-label", "Close navigation");
    backdrop.tabIndex = -1;

    topbar.insertBefore(toggle, topbar.firstChild);
    document.body.appendChild(backdrop);

    const mobile = window.matchMedia(MOBILE_QUERY);
    const main = topbar.closest("main");
    let paused = false;

    function menuControls() {
      return [...sidebar.querySelectorAll('button:not(:disabled), summary, a[href], [tabindex="0"]')]
        .filter(el => el.tabIndex >= 0 && !el.closest('[hidden],[inert],[aria-hidden="true"]')
          && el.getClientRects().length && getComputedStyle(el).visibility === "visible");
    }

    function setOpen(open, returnFocus = false) {
      const narrow = mobile.matches && document.body.dataset.shell !== "signedout";
      const shouldOpen = narrow && open;
      const inMenu = sidebar.contains(document.activeElement);
      close.hidden = !shouldOpen;
      document.body.classList.toggle("mobile-nav-open", shouldOpen);
      toggle.setAttribute("aria-expanded", String(shouldOpen));
      if (!shouldOpen && paused) {
        main.inert = false;
        paused = false;
      }
      // Move focus before making its old container unavailable.
      if (!shouldOpen && (returnFocus || inMenu) && narrow) toggle.focus();
      if (narrow) {
        sidebar.setAttribute("aria-hidden", String(!shouldOpen));
      } else {
        sidebar.removeAttribute("aria-hidden");
      }
      sidebar.inert = narrow && !shouldOpen;
      if (shouldOpen) {
        sidebar.scrollTop = 0;
        close.focus({ preventScroll: true });
        if (main && !main.inert) {
          main.inert = true;
          paused = true;
        }
      } else if (!mobile.matches && (document.activeElement === close || document.activeElement === toggle)) {
        menuControls()[0]?.focus();
      }
    }

    close.addEventListener("click", () => setOpen(false, true));
    toggle.addEventListener("click", () => {
      setOpen(!document.body.classList.contains("mobile-nav-open"));
    });
    backdrop.addEventListener("click", () => setOpen(false, true));
    sidebar.addEventListener("click", event => {
      if (event.target.closest("button[data-view]")) setOpen(false);
    });
    document.addEventListener("keydown", event => {
      if (event.defaultPrevented || !document.body.classList.contains("mobile-nav-open")) return;
      // A nested guidance dialog owns its keys until it returns focus.
      if (event.target !== document.body && !sidebar.contains(event.target)) return;
      if (event.key === "Escape") {
        event.preventDefault();
        setOpen(false, true);
        return;
      }
      if (event.key !== "Tab") return;
      const controls = menuControls();
      const current = controls.indexOf(document.activeElement);
      if (current < 0 || (event.shiftKey ? current === 0 : current === controls.length - 1)) {
        event.preventDefault();
        controls[event.shiftKey ? controls.length - 1 : 0]?.focus();
      }
    });

    const synchronize = () => setOpen(false);
    if (typeof mobile.addEventListener === "function") {
      mobile.addEventListener("change", synchronize);
    } else {
      mobile.addListener(synchronize);
    }
    let shell = document.body.dataset.shell;
    new MutationObserver(() => {
      if (shell === document.body.dataset.shell) return;
      shell = document.body.dataset.shell;
      synchronize();
    }).observe(document.body, { attributes: true, attributeFilter: ["data-shell"] });
    synchronize();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeMobileShell, { once: true });
  } else {
    initializeMobileShell();
  }
})();
