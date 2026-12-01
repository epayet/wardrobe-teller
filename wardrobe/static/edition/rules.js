// The rules for the static edition (ADR 01 items 3 and 4): a line-by-line port of
// wardrobe/outfit.py's suggest() and explain(), and of wardrobe/weather.py's _parse, _day and
// describe(). The values come from rules.json, passed in as `rules`; this file keeps the
// logic only. tests/test_outfit.py and tests/test_weather.py check both languages agree.
// A classic script, no modules: it sets globalThis.Wardrobe, so the browser and pytest's
// mini-racer load it alike.
(function () {
  "use strict";

  // ---------------------------------------------------------------------------
  // weather.py: Open-Meteo's answer as days, and the weather in a word
  // ---------------------------------------------------------------------------

  const FIELDS = [
    "weather_code",
    "temperature_2m_max",
    "temperature_2m_min",
    "apparent_temperature_max",
    "apparent_temperature_min",
    "precipitation_sum",
    "precipitation_probability_max",
    "wind_speed_10m_max",
  ];

  const WORDS = [
    [2, 3, "Cloudy"],
    [45, 45, "Fog"],
    [48, 48, "Fog"],
    [51, 57, "Drizzle"],
    [61, 67, "Rain"],
    [71, 77, "Snow"],
    [80, 82, "Showers"],
    [85, 86, "Snow showers"],
    [95, 99, "Thunder"],
  ];

  function describe(code) {
    if (code === 0) return "Clear";
    if (code === 1) return "Mostly clear";
    for (const [first, last, word] of WORDS) {
      if (first <= code && code <= last) return word;
    }
    return "Mixed";
  }

  function isObject(value) {
    return typeof value === "object" && value !== null && !Array.isArray(value);
  }

  // Open-Meteo's daily answer (already parsed from JSON) as days; throws for anything
  // unexpected, as _parse raises ValueError.
  function parse(answer) {
    if (!isObject(answer) || !isObject(answer.daily)) throw new Error("no daily forecast");
    const daily = answer.daily;
    const columns = ["time", ...FIELDS].map((name) =>
      Object.prototype.hasOwnProperty.call(daily, name) ? daily[name] : undefined,
    );
    if (!columns.every((column) => Array.isArray(column))) {
      throw new Error("a daily field is missing");
    }
    const length = columns[0].length;
    if (!columns.every((column) => column.length === length)) {
      throw new Error("the daily fields have different lengths");
    }
    const days = [];
    for (let i = 0; i < length; i++) days.push(toDay(columns.map((column) => column[i])));
    return days;
  }

  function toDay(row) {
    const [day, code, tMax, tMin, fMax, fMin, rain, chance, wind] = row;
    if (!isDate(day)) throw new Error(`not a date: ${day}`);
    return {
      day,
      code: whole(code),
      tempMin: number(tMin),
      tempMax: number(tMax),
      feelsMin: number(fMin),
      feelsMax: number(fMax),
      rainMm: number(rain),
      rainChance: whole(chance),
      windMax: number(wind),
    };
  }

  // A real day written YYYY-MM-DD (stricter than date.fromisoformat, never looser).
  function isDate(value) {
    if (typeof value !== "string") return false;
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
    if (!match) return false;
    const [year, month, date] = match.slice(1).map(Number);
    const when = new Date(Date.UTC(year, month - 1, date));
    return (
      when.getUTCFullYear() === year &&
      when.getUTCMonth() === month - 1 &&
      when.getUTCDate() === date
    );
  }

  // Open-Meteo sends null for a value it doesn't have; refuse it, and booleans and text.
  function number(value) {
    if (typeof value !== "number" || !Number.isFinite(value)) {
      throw new Error(`not a number: ${value}`);
    }
    return value;
  }

  function whole(value) {
    const n = number(value);
    if (!Number.isInteger(n)) throw new Error(`not a whole number: ${value}`);
    return n;
  }

  // ---------------------------------------------------------------------------
  // Python's rounding, not JavaScript's (M3 Decision 4)
  // ---------------------------------------------------------------------------

  // round(x): halves go to the even neighbour (4.5 → 4, -3.5 → -4); Math.round goes up.
  function pyRound(x) {
    const r = Math.round(x);
    return r - x === 0.5 && r % 2 !== 0 ? r - 1 : r;
  }

  // f"{x:.1f}": exact halves at the first decimal (0.25, 0.75) take the even digit,
  // where toFixed(1) takes the larger.
  function fixed1(x) {
    if (Object.is(x, -0)) return "-0.0";
    const quarters = x * 4; // exact: a power of two
    if (Number.isInteger(quarters) && quarters % 2 !== 0) {
      const below = Math.floor(x * 10);
      return ((below % 2 === 0 ? below : below + 1) / 10).toFixed(1);
    }
    return x.toFixed(1);
  }

  // Decimal(str(x)): the number's own shortest digits, exactly, as sign, coefficient, exponent.
  function decimal(x) {
    const match = /^(\d+)(?:\.(\d+))?(?:e([+-]\d+))?$/.exec(String(Math.abs(x)));
    const [, digits, fraction = "", exponent = "0"] = match;
    return {
      negative: x < 0 || Object.is(x, -0),
      coefficient: BigInt(digits + fraction),
      exponent: Number(exponent) - fraction.length,
    };
  }

  function signed(d, exponent) {
    const scaled = d.coefficient * 10n ** BigInt(d.exponent - exponent);
    return d.negative ? -scaled : scaled;
  }

  // a + b, or a - b when `minus`; a zero sum is negative only when both terms are.
  function addDecimal(a, b, minus) {
    const other = minus ? { ...b, negative: !b.negative } : b;
    const exponent = Math.min(a.exponent, other.exponent);
    const sum = signed(a, exponent) + signed(other, exponent);
    return {
      negative: sum === 0n ? a.negative && other.negative : sum < 0n,
      coefficient: sum < 0n ? -sum : sum,
      exponent,
    };
  }

  function halfOf(d) {
    return { ...d, coefficient: d.coefficient * 5n, exponent: d.exponent - 1 };
  }

  // _one_decimal: half up (away from zero), so 6.45 reads 6.5; the sign stays, as Decimal's.
  function oneDecimal(d) {
    let tenths;
    if (d.exponent >= -1) {
      tenths = d.coefficient * 10n ** BigInt(d.exponent + 1);
    } else {
      const unit = 10n ** BigInt(-1 - d.exponent);
      tenths = d.coefficient / unit;
      if (2n * (d.coefficient % unit) >= unit) tenths += 1n;
    }
    const text = tenths.toString().padStart(2, "0");
    return `${d.negative ? "-" : ""}${text.slice(0, -1)}.${text.slice(-1)}`;
  }

  // ---------------------------------------------------------------------------
  // outfit.py: the four questions
  // ---------------------------------------------------------------------------

  function lowest(band) {
    // The last band has no lowest: everything colder falls in it.
    return band.lowest === null ? -Infinity : band.lowest;
  }

  // HOT, WARM, MILD, COOL, COLD in outfit.py: the first five bands' lowest, warmest first.
  function warm(rules) {
    return lowest(rules.bands[1]);
  }

  function mild(rules) {
    return lowest(rules.bands[2]);
  }

  function bandGives(band) {
    const items = band.coat ? [band.coat] : [];
    return [...items, band.top, band.bottom, band.shoes, ...band.bring].join(" · ");
  }

  function isRainLikely(rules, w) {
    const t = rules.thresholds;
    return w.rainChance >= t.rain_likely_chance || w.rainMm >= t.rain_likely_mm;
  }

  function isRainPossible(rules, w) {
    return w.rainChance >= rules.thresholds.rain_possible_chance && !isRainLikely(rules, w);
  }

  function isWindy(rules, w) {
    return w.windMax >= rules.thresholds.windy_kmh;
  }

  function isBigSwing(rules, w) {
    return w.feelsMax - w.feelsMin >= rules.thresholds.big_swing;
  }

  function dressingOf(w) {
    return (w.feelsMin + w.feelsMax) / 2;
  }

  function bandOf(rules, dressing) {
    return rules.bands.find((band) => dressing >= lowest(band));
  }

  // The coat and shoes when rain is likely: a raincoat from Mild, boots under Warm.
  function inRain(rules, band, dressing) {
    const coat = dressing >= mild(rules) ? rules.items.raincoat : band.coat;
    const shoes = dressing < warm(rules) ? rules.items.rain_shoes : band.shoes;
    return [coat, shoes];
  }

  // A womenswear outfit for the day `w` by plain rules: Outfit's fields.
  function suggest(rules, w) {
    const items = rules.items;
    const dressing = dressingOf(w);
    const band = bandOf(rules, dressing);
    let coat = band.coat;
    let shoes = band.shoes;
    const rainLikely = isRainLikely(rules, w);
    const rainPossible = isRainPossible(rules, w);
    const windy = isWindy(rules, w);

    const bring = [];
    if (rainLikely) {
      bring.push(windy ? items.hood : items.umbrella);
      [coat, shoes] = inRain(rules, band, dressing);
    } else if (rainPossible) {
      bring.push(items.small_umbrella);
    }
    bring.push(...band.bring);
    if (isBigSwing(rules, w)) bring.push(items.layer);

    const fMin = pyRound(w.feelsMin);
    const fMax = pyRound(w.feelsMax);
    const parts = [fMin === fMax ? `Feels like ${fMin}°C` : `Feels like ${fMin} to ${fMax}°C`];

    if (rainLikely) {
      parts.push(", and rain is likely.");
    } else if (rainPossible) {
      parts.push(", with a chance of rain.");
    } else {
      parts.push(".");
    }

    if (windy) parts.push(" Windy too.");

    return { coat, top: band.top, bottom: band.bottom, shoes, bring, why: parts.join("") };
  }

  function feels(w) {
    const fMin = pyRound(w.feelsMin);
    const fMax = pyRound(w.feelsMax);
    return fMin === fMax ? `${fMin}°C` : `${fMin} to ${fMax}°C`;
  }

  function branch(name, test, gives, taken) {
    return { name, test, gives, taken };
  }

  function bandStep(rules, w, band) {
    // Decimal from the forecast's own digits, so 4.2 and 8.7 give 6.45 exactly.
    const fMin = pyRound(w.feelsMin);
    const fMax = pyRound(w.feelsMax);
    const between = fMin === fMax ? `${fMin}°C` : `${fMin} and ${fMax}°C`;
    const dressing = oneDecimal(halfOf(addDecimal(decimal(w.feelsMin), decimal(w.feelsMax))));
    return {
      question: "How warm does it feel?",
      reading: `${dressing}°C, halfway between feels like ${between}`,
      branches: rules.bands.map((b) => branch(b.name, b.test, bandGives(b), b === band)),
      changes: [],
    };
  }

  function rainStep(rules, w, band, dressing) {
    const t = rules.thresholds;
    const items = rules.items;
    const likely = isRainLikely(rules, w);
    const possible = isRainPossible(rules, w);
    const dry = !(likely || possible);
    const changes = [];
    if (likely) {
      const [coat, shoes] = inRain(rules, band, dressing);
      if (coat !== band.coat) changes.push(`Coat: ${band.coat || "none"} → ${coat}`);
      if (shoes !== band.shoes) changes.push(`Shoes: ${band.shoes} → ${shoes}`);
      changes.push(`Bring: + ${items.umbrella}`);
    } else if (possible) {
      changes.push(`Bring: + ${items.small_umbrella}`);
    }
    return {
      question: "Will it rain?",
      reading: `${w.rainChance}% chance, ${fixed1(w.rainMm)} mm`,
      branches: [
        branch(
          "Rain likely",
          `${t.rain_likely_chance}% or more, or ${t.rain_likely_mm} mm or more`,
          rules.gives.rain_likely
            .replace("{warm}", String(warm(rules)))
            .replace("{mild}", String(mild(rules))),
          likely,
        ),
        branch(
          "Rain possible",
          `${t.rain_possible_chance}% or more`,
          rules.gives.rain_possible,
          possible,
        ),
        branch("Dry", `under ${t.rain_possible_chance}%`, rules.gives.nothing, dry),
      ],
      changes,
    };
  }

  function windStep(rules, w) {
    const t = rules.thresholds;
    const items = rules.items;
    const windy = isWindy(rules, w);
    return {
      question: "Is it windy?",
      reading: `${pyRound(w.windMax)} km/h`,
      branches: [
        branch("Windy", `${t.windy_kmh} km/h or more`, rules.gives.windy, windy),
        branch("Calm", `under ${t.windy_kmh} km/h`, rules.gives.nothing, !windy),
      ],
      changes:
        windy && isRainLikely(rules, w) ? [`Bring: ${items.umbrella} → ${items.hood}`] : [],
    };
  }

  function swingStep(rules, w) {
    const t = rules.thresholds;
    const big = isBigSwing(rules, w);
    const apart = addDecimal(decimal(w.feelsMax), decimal(w.feelsMin), true);
    return {
      question: "Will it warm up much?",
      reading: `Feels like ${feels(w)}: ${oneDecimal(apart)}° apart`,
      branches: [
        branch("Big swing", `${t.big_swing}° or more`, rules.gives.big_swing, big),
        branch("Steady", `under ${t.big_swing}°`, rules.gives.nothing, !big),
      ],
      changes: big ? [`Bring: + ${rules.items.layer}`] : [],
    };
  }

  // The four questions the rules ask, every answer, and the one the day `w` took.
  function explain(rules, w) {
    const dressing = dressingOf(w);
    const band = bandOf(rules, dressing);
    return [
      bandStep(rules, w, band),
      rainStep(rules, w, band, dressing),
      windStep(rules, w),
      swingStep(rules, w),
    ];
  }

  globalThis.Wardrobe = { parse, describe, suggest, explain, pyRound };
})();
