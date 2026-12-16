
(() => {
  "use strict";

  const GA_ID = "G-HN62SJEHB5";
  const KEY = "topGamingAnalyticsConsent";
  const GA_COOKIE = "_ga_" + GA_ID.replace("G-", "");
  const root = new URL("../", document.currentScript.src);

  let loaded = false;
  let consent = null;

  function setupGoogleTag() {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {
      window.dataLayer.push(arguments);
    };

    window.gtag("consent", "default", {
      analytics_storage: "denied",
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied"
    });
  }

  function startAnalytics() {
    if (loaded || consent !== "accepted") return;

    loaded = true;
    window.gtag("consent", "update", {
      analytics_storage: "granted"
    });
    window.gtag("js", new Date());
    window.gtag("config", GA_ID);

    const script = document.createElement("script");
    script.async = true;
    script.src =
      "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(script);
  }

  function deleteAnalyticsCookies() {
    const names = ["_ga", GA_COOKIE];
    const host = location.hostname;

    for (const name of names) {
      document.cookie =
        name + "=; Max-Age=0; path=/; SameSite=Lax";
      document.cookie =
        name + "=; Max-Age=0; path=/; domain=" +
        host + "; SameSite=Lax";
    }
  }

  function save(choice) {
    consent = choice;

    try {
      localStorage.setItem(KEY, choice);
    } catch (error) {}

    if (choice === "accepted") {
      startAnalytics();
    } else {
      if (window.gtag) {
        window.gtag("consent", "update", {
          analytics_storage: "denied",
          ad_storage: "denied",
          ad_user_data: "denied",
          ad_personalization: "denied"
        });
      }
      deleteAnalyticsCookies();
    }

    banner.hidden = true;
  }

  function showBanner() {
    banner.hidden = false;
  }

  setupGoogleTag();

  const banner = document.createElement("section");
  banner.id = "top-consent-banner";
  banner.setAttribute("role", "dialog");
  banner.setAttribute("aria-label", "Privacy preferences");
  banner.hidden = true;

  banner.innerHTML = `
    <div class="top-consent-copy">
      <strong>Privacy preferences</strong>
      <p>
        We use Google Analytics to understand website traffic.
        Analytics is optional and will only run if you accept.
        You can change your choice at any time.
        <a href="${new URL("legal/datenschutz.html", root).href}">
          Privacy policy
        </a>.
      </p>
    </div>
    <div class="top-consent-actions">
      <button type="button" id="top-consent-reject">Reject</button>
      <button type="button" id="top-consent-accept">
        Accept analytics
      </button>
    </div>
  `;

  document.body.appendChild(banner);

  const settings = document.createElement("button");
  settings.id = "top-privacy-settings";
  settings.type = "button";
  settings.textContent = "Privacy settings";
  settings.addEventListener("click", showBanner);
  document.body.appendChild(settings);

  banner.querySelector("#top-consent-accept")
    .addEventListener("click", () => save("accepted"));

  banner.querySelector("#top-consent-reject")
    .addEventListener("click", () => save("rejected"));

  try {
    consent = localStorage.getItem(KEY);
  } catch (error) {
    consent = null;
  }

  if (consent === "accepted") {
    startAnalytics();
  } else if (consent === "rejected") {
    deleteAnalyticsCookies();
  } else {
    showBanner();
  }
})();
