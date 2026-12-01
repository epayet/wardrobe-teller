// The edition's views (ADR 01 item 5, M3 Decisions 5 and 6): a forecast as a plain object of
// texts and links, as a Django view gives its template a context. The markup stays in the HTML;
// main.js puts each value in its slot. todayView mirrors `home` in wardrobe/views.py, and
// tests/test_views.py checks the two agree.
// A classic script, no modules: it sets globalThis.Views and reads globalThis.Wardrobe
// (rules.js), so the browser and pytest's mini-racer load it alike.
(function () {
  "use strict";

  const WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
  ];

  // Django's {{ day|date:"l j F" }}: "Thursday 19 November", from "2026-11-19".
  function longDate(day) {
    const [year, month, date] = day.split("-").map(Number);
    const when = new Date(Date.UTC(year, month - 1, date));
    return `${WEEKDAYS[when.getUTCDay()]} ${date} ${MONTHS[month - 1]}`;
  }

  // Python's round(): halves go to the even neighbour, as rules.js does.
  function pyRound(x) {
    const r = Math.round(x);
    return r - x === 0.5 && r % 2 !== 0 ? r - 1 : r;
  }

  // str(round(x)): "-0" never shows, as Python's int has no negative zero.
  function whole(x) {
    return String(pyRound(x) + 0);
  }

  // str(x) for a Python float: 7.4 reads "7.4", 0 reads "0.0".
  function float(x) {
    return Number.isInteger(x) ? x.toFixed(1) : String(x);
  }

  // The page's own links; they keep ?saved=1 when it is set.
  function link(page, saved, tomorrow) {
    const query = [saved ? "saved=1" : null, tomorrow ? "day=tomorrow" : null].filter(Boolean);
    return query.length ? `${page}?${query.join("&")}` : page;
  }

  // The today page for `day` ("tomorrow", else today), from parsed days: `home`'s context.
  function todayView(rules, days, day, saved) {
    const tomorrow = day === "tomorrow";
    const tabs = {
      todayLink: link("index.html", saved, false),
      tomorrowLink: link("index.html", saved, true),
    };
    const index = tomorrow ? 1 : 0;
    if (days.length <= index) {
      return { forecast: false, missing: true, ...tabs, todayTab: null, tomorrowTab: null };
    }
    const w = days[index];
    const outfit = Wardrobe.suggest(rules, w);
    const steps = Wardrobe.explain(rules, w);
    const chips = steps.flatMap((step) =>
      step.branches.filter((b) => b.taken).map((b) => ({ name: b.name })),
    );
    // is_rain_likely: the rain question's first answer, "Rain likely", taken.
    const rainLikely = steps[1].branches[0].taken;
    return {
      forecast: true,
      missing: false,
      ...tabs,
      todayTab: tomorrow ? null : "on",
      tomorrowTab: tomorrow ? "on" : null,
      date: longDate(w.day),
      description: Wardrobe.describe(w.code),
      tempMin: whole(w.tempMin),
      tempMax: whole(w.tempMax),
      feelsMin: whole(w.feelsMin),
      feelsMax: whole(w.feelsMax),
      rainChance: String(w.rainChance),
      rainMm: float(w.rainMm),
      rainClass: rainLikely ? "wet" : null,
      wind: whole(w.windMax),
      coat: outfit.coat,
      top: outfit.top,
      bottom: outfit.bottom,
      shoes: outfit.shoes,
      bring: outfit.bring.length ? outfit.bring.join(" · ") : null,
      why: outfit.why,
      whyLink: chips.length ? link("why.html", saved, tomorrow) : null,
      chips,
    };
  }

  // The why page for `day` ("tomorrow", else today), from parsed days: mirrors `why` in
  // wardrobe/views.py, and tests/test_views.py checks the two agree.
  function whyView(rules, days, day, saved) {
    const tomorrow = day === "tomorrow";
    const tabs = {
      todayLink: link("why.html", saved, false),
      tomorrowLink: link("why.html", saved, true),
    };
    const index = tomorrow ? 1 : 0;
    if (days.length <= index) {
      return {
        forecast: false,
        missing: true,
        message: "No forecast right now",
        ...tabs,
        todayTab: null,
        tomorrowTab: null,
        backLink: link("/", saved, tomorrow),
        path: [],
        steps: [],
        coat: null,
        top: null,
        bottom: null,
        shoes: null,
        bring: null,
        title: null,
        date: null,
      };
    }
    const w = days[index];
    const outfit = Wardrobe.suggest(rules, w);
    const steps = Wardrobe.explain(rules, w);
    const path = steps.flatMap((step) =>
      step.branches.filter((b) => b.taken).map((b) => ({ name: b.name })),
    );
    const dot = steps.map((step, i) => String(i + 1));
    return {
      forecast: true,
      missing: false,
      ...tabs,
      todayTab: tomorrow ? null : "on",
      tomorrowTab: tomorrow ? "on" : null,
      backLink: link("/", saved, tomorrow),
      title: "How it was chosen",
      date: longDate(w.day),
      path,
      steps: steps.map((step, i) => ({
        dot: dot[i],
        question: step.question,
        reading: step.reading,
        branches: step.branches.map((branch) => ({
          name: branch.name,
          test: branch.test,
          gives: branch.gives,
          taken: branch.taken ? "taken" : null,
          changes: step.changes ? step.changes.join("<br>") : null,
        })),
      })),
      coat: outfit.coat || null,
      top: outfit.top,
      bottom: outfit.bottom,
      shoes: outfit.shoes,
      bring: outfit.bring.length ? outfit.bring.join(" · ") : null,
    };
  }

  globalThis.Views = { todayView, whyView };
})();
