// Without JavaScript the <noscript> refresh reloads the page; with it, only the answer is
// fetched, and a failed fetch keeps the last good screen instead of flashing an error page.
(() => {
  const $ = (selector) => document.querySelector(selector);
  // The same wording as describe_when in web.py.
  const when = (tram) => {
    if (typeof tram.minutes !== "number") return "sale a las " + tram.leaves;
    const minutes = Math.floor(tram.minutes);
    return (minutes > 0 ? "en " + minutes + " min" : "ahora") + " · " + tram.leaves;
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
      if (tram) other = "El otro: Empalme " + otherPlatform + ", " + when(tram);
    } else if (data.outcome === "tie") {
      number = "1 o 2";
      headline = "Empalme 1 o 2";
      detail = data.message || "";
    } else {
      number = "?";
      headline = "No lo sé";
      detail = data.message || "";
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
    setText(
      $(".checked"),
      "Comprobado a las " + (data.checked_at || "") + ". Se actualiza solo.",
    );
  }
  setInterval(refresh, 30000);
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) refresh();
  });
})();
