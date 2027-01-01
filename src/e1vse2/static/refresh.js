// Without JavaScript the <noscript> refresh reloads the page; with it, only the answer is
// fetched, and a failed fetch keeps the last good screen instead of flashing an error page.
(() => {
  const $ = (selector) => document.querySelector(selector);
  // The page's STRINGS from web.py, and the same wording as its describe_* functions.
  const strings = JSON.parse($("main").dataset.i18n);
  const fill = (text, values) => text.replace(/\{(\w+)\}/g, (_, key) => values[key]);
  const when = (tram) => {
    if (typeof tram.minutes !== "number") return fill(strings.leaves_at, tram);
    const minutes = Math.floor(tram.minutes);
    return fill(minutes > 0 ? strings.leaves_in : strings.leaves_now, { ...tram, minutes });
  };
  const message = (data) => {
    const text = strings.messages[data.outcome];
    return text ? fill(text, data.first || {}) : data.message || "";
  };
  // Setting the same text again would make screen readers repeat it.
  const setText = (element, text) => {
    if (element.textContent !== text) element.textContent = text;
  };
  async function refresh() {
    if (document.hidden) return;
    let data;
    try {
      const res = await fetch("/api/anden", { cache: "no-store" });
      if (!res.ok) return;
      data = await res.json();
    } catch {
      return;
    }
    let number, headline, detail, other = "";
    if (data.outcome === "platform") {
      number = String(data.platform);
      headline = "Empalme " + number;
      detail = data.first ? data.first.destination + ", " + when(data.first) : "";
      const otherPlatform = data.platform === 1 ? 2 : 1;
      const tram = data["empalme_" + otherPlatform];
      if (tram) other = fill(strings.other, { platform: otherPlatform, when: when(tram) });
    } else if (data.outcome === "tie") {
      number = strings.tie;
      headline = "Empalme " + number;
      detail = message(data);
    } else {
      number = "?";
      headline = strings.unknown;
      detail = message(data);
    }
    document.title = headline + " · E1vsE2";
    $("h1.platform").setAttribute("aria-label", headline);
    const big = $(".number");
    setText(big, number);
    big.classList.toggle("number--tie", number.includes(" "));
    setText($(".detail"), detail);
    let line = $(".other");
    if (other && !line) {
      line = document.createElement("p");
      line.className = "small other";
      $(".detail").after(line);
    }
    if (other) setText(line, other);
    else if (line) line.remove();
    setText($(".checked"), fill(strings.checked, { time: data.checked_at || "" }));
  }
  setInterval(refresh, 30000);
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) refresh();
  });
})();
