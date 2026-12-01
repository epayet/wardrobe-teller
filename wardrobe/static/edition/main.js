// The edition's page script (ADR 01 items 5 to 7, M3 Decisions 5 and 6): reads ?saved and
// ?day, fetches the rules and the forecast, asks the view for texts and links, and puts each
// in its slot. Text goes in with textContent only, never as markup, so nothing in a forecast
// can become markup or code.
(function () {
  "use strict";

  // London's forecast, asked exactly as wardrobe/weather.py's URL asks it.
  const OPEN_METEO = "https://api.open-meteo.com/v1/forecast?latitude=51.5072&longitude=-0.1276&timezone=Europe%2FLondon&forecast_days=2&daily=weather_code%2Ctemperature_2m_max%2Ctemperature_2m_min%2Capparent_temperature_max%2Capparent_temperature_min%2Cprecipitation_sum%2Cprecipitation_probability_max%2Cwind_speed_10m_max";

  // A JSON answer; redirects are refused, so no other host is ever reached.
  function getJson(url) {
    return fetch(url, { redirect: "error" }).then((response) => {
      if (!response.ok) throw new Error(`${url}: ${response.status}`);
      return response.json();
    });
  }

  // The rules and the days; any failure gives no days, so the page says "No forecast".
  function load(saved) {
    const answer = getJson(saved ? "saved-forecast.json" : OPEN_METEO);
    return Promise.all([getJson("../rules.json"), answer])
      .then(([rules, forecast]) => ({ rules, days: Wardrobe.parse(forecast) }))
      .catch(() => ({ rules: null, days: [] }));
  }

  function empty(value) {
    return value === null || value === undefined || value === false;
  }

  // The slots under `root`, filled from `values` (M3 Decision 5). An element is removed, not
  // hidden, when its value is empty: the shared CSS gives some of them a display that would
  // override `hidden`, and `dl div:first-child` must see the first row that's left.
  function fill(root, values) {
    for (const el of root.querySelectorAll("[data-show]")) {
      if (empty(values[el.dataset.show])) el.remove();
      else el.hidden = false;
    }
    for (const el of root.querySelectorAll("[data-text]")) {
      const value = values[el.dataset.text];
      if (empty(value)) el.remove();
      else el.textContent = String(value);
    }
    for (const el of root.querySelectorAll("[data-href]")) {
      const value = values[el.dataset.href];
      if (empty(value)) el.remove();
      else el.setAttribute("href", String(value));
    }
    for (const el of root.querySelectorAll("[data-class]")) {
      const value = values[el.dataset.class];
      if (!empty(value)) el.classList.add(String(value));
    }
    for (const template of root.querySelectorAll("template[data-list]")) {
      for (const item of values[template.dataset.list] || []) {
        const copy = template.content.cloneNode(true);
        fill(copy, item);
        template.before(copy);
      }
      template.remove();
    }
  }

  const params = new URLSearchParams(window.location.search);
  const saved = params.get("saved") === "1";
  const day = params.get("day") === "tomorrow" ? "tomorrow" : "today";
  // Each page names its view on <body data-view>: todayView or whyView.
  const view = document.body.dataset.view === "whyView" ? Views.whyView : Views.todayView;
  load(saved).then(({ rules, days }) => {
    fill(document, view(rules, days, day, saved));
  });
})();
