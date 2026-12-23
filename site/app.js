// Draws the page from data.js, which scripts/build_site.py writes out of results/.
{
  "use strict";
  const $ = (id) => document.getElementById(id);
  const { history: H, explore: X, spirit: P } = DATA;
  const el = (tag, text = "", cls = "") => Object.assign(document.createElement(tag), { textContent: text, className: cls });
  const svg = (tag, attrs = {}, text) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const pct = (log, digits = 0) => { const v = 100 * Math.expm1(log); return `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(digits)}%`; };
  const size = (log) => `${Math.abs(100 * Math.expm1(log)).toFixed(0)}%`;
  const loss = (e) => Math.abs(e).toFixed(2);
  const path = X.routes_still_flown_in_2026Q1, end = path.at(-1);
  $("h-fare").textContent = size(end.fare);
  $("h-pax").textContent = size(end.passengers);
  $("routes").textContent = end.routes;

  const tip = $("tip");
  function drawPath() {
    const box = $("path"), W = Math.max(300, Math.round(box.clientWidth)), Ht = 280, left = 44, right = 58;
    const x = (i) => left + (i / (path.length - 1)) * (W - left - right), lo = -0.105, hi = 0.125, y = (v) => 14 + ((hi - v) / (hi - lo)) * (Ht - 50);
    const share = (log) => Math.expm1(log);
    const g = svg("svg", { viewBox: `0 0 ${W} ${Ht}`, role: "img", tabindex: 0, "aria-label": "Fares and passengers on Spirit's routes by quarter. Arrow keys read single quarters." });
    for (const v of [-0.1, -0.05, 0, 0.05, 0.1]) g.append(svg("line", { class: v ? "grid" : "axis", x1: left, x2: W - right, y1: y(v), y2: y(v) }), svg("text", { class: "s", x: left - 8, y: y(v) + 5, "text-anchor": "end" }, `${v < 0 ? "−" : v > 0 ? "+" : ""}${Math.abs(100 * v)}%`));
    path.forEach((p, i) => { if (p.quarter.endsWith("Q1")) g.append(svg("text", { class: "s", x: x(i), y: Ht - 8, "text-anchor": i ? "middle" : "start" }, p.quarter.slice(0, 4))); });
    const cut = x(path.length - 1.65);
    g.append(svg("line", { class: "cut", x1: cut, x2: cut, y1: 14, y2: Ht - 36 }), svg("text", { x: cut - 8, y: 24, "text-anchor": "end" }, "Spirit stops"));
    for (const [k, c] of [["fare", "var(--b)"], ["passengers", "var(--a)"]]) {
      g.append(svg("path", { d: path.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)} ${y(share(p[k])).toFixed(1)}`).join(""), fill: "none", stroke: c, "stroke-width": 2, "stroke-linejoin": "round" }));
      g.append(svg("circle", { cx: x(path.length - 1), cy: y(share(end[k])), r: 5, fill: c }), svg("text", { x: x(path.length - 1) + 10, y: y(share(end[k])) + 5, style: "font-weight:600" }, pct(end[k])));
    }
    const cross = svg("line", { class: "cross", y1: 14, y2: Ht - 36, visibility: "hidden" });
    g.append(cross, svg("rect", { x: left, y: 0, width: W - left - right + 20, height: Ht, fill: "transparent" }));
    let at = path.length - 1;
    const show = (i) => {
      at = Math.max(0, Math.min(path.length - 1, i));
      const r = g.getBoundingClientRect(), px = r.left + (x(at) / W) * r.width;
      cross.setAttribute("x1", x(at)); cross.setAttribute("x2", x(at)); cross.setAttribute("visibility", "visible");
      tip.textContent = `${path[at].quarter}\nFare ${pct(path[at].fare, 1)}\nPassengers ${pct(path[at].passengers, 1)}`; tip.hidden = false;
      tip.style.left = `${Math.max(8, Math.min(px + 12, innerWidth - tip.offsetWidth - 8))}px`; tip.style.top = `${r.top + 40}px`;
    };
    const hide = () => { tip.hidden = true; cross.setAttribute("visibility", "hidden"); };
    g.addEventListener("pointermove", (e) => { const r = g.getBoundingClientRect(); show(Math.round((((e.clientX - r.left) / r.width) * W - left) / (W - left - right) * (path.length - 1))); });
    g.addEventListener("pointerleave", hide); g.addEventListener("blur", hide);
    g.addEventListener("keydown", (e) => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); show(at + d); } });
    box.replaceChildren(g);
  }

  const now = X.periods["2023 to 2026"], quarter = P["2026Q2"].outcome;
  const METHODS = [["The airline changes its fares everywhere", H.methods.network, now.network], ["A low-cost airline arrives", H.methods.entry, now.entry], ["A low-cost airline shuts down", H.methods.shutdown, quarter]];
  function drawMethods() {
    const box = $("methods"), W = Math.max(300, Math.round(box.clientWidth)), rowH = 74, Ht = METHODS.length * rowH + 30, max = 2.4, x = (v) => 6 + (Math.abs(v) / max) * (W - 60);
    const g = svg("svg", { viewBox: `0 0 ${W} ${Ht}`, role: "img", "aria-label": METHODS.map(([n, a, b]) => `${n}: ${loss(a.elasticity)} before, ${loss(b.elasticity)} now`).join(". ") });
    for (const v of [0, 0.5, 1, 1.5, 2]) g.append(svg("line", { class: v === 1 ? "axis" : "grid", x1: x(v), x2: x(v), y1: 4, y2: Ht - 26 }), svg("text", { class: "s", x: x(v), y: Ht - 6, "text-anchor": v ? "middle" : "start" }, `${v}%`));
    METHODS.forEach(([name, a, b], i) => {
      const top = i * rowH;
      const label = svg("text", { x: 0, y: top + 18, style: "font-weight:600;paint-order:stroke;stroke:var(--bg);stroke-width:5" }, name);
      g.append(label);
      [[a, "var(--old)"], [b, "var(--new)"]].forEach(([m, c], j) => {
        const y = top + 35 + j * 20;
        g.append(svg("line", { x1: x(m.high), x2: x(m.low), y1: y, y2: y, stroke: c, "stroke-width": 3, "stroke-linecap": "round" }), svg("circle", { cx: x(m.elasticity), cy: y, r: 6, fill: c, stroke: "var(--bg)", "stroke-width": 2 }), svg("text", { x: x(m.low) + 10, y: y + 5 }, loss(m.elasticity)));
      });
    });
    box.replaceChildren(g);
  }
  $("three-text").textContent = `Much of the gap is probably not about price. A new airline brings cheap seats and more flights, and one that shuts down takes them away, so passengers move for both reasons. For a fare change on flights that keep running, the first row is the closest, but it is probably a little too low. An airline raises fares where demand is strong, and strong demand hides part of the loss.`;

  const draw = () => { drawPath(); drawMethods(); };
  draw();
  let last = innerWidth;
  addEventListener("resize", () => { if (innerWidth !== last) { last = innerWidth; draw(); } });
  addEventListener("scroll", () => { tip.hidden = true; }, { passive: true });

  const row = (cells, tag = "td", left = 1) => { const tr = el("tr"); tr.append(...cells.map((c, i) => (c instanceof Node ? c : el(i && tag === "td" ? "td" : "th", c, i < left ? "l" : "")))); return tr; };
  const CALC = [["Fares change everywhere", now.network], ["Plain comparison of routes", now.plain], ["A rival arrives or leaves", now.entry]];
  function calc() {
    const v = +$("change").value, ln = Math.log(1 + v / 100);
    $("change-out").textContent = `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v)}%`;
    const out = CALC.map(([n, m]) => [n, m.elasticity * ln, (1 + m.elasticity) * ln]);
    $("calc").replaceChildren(row(["If travellers react as when", "Passengers", "Total spent"], "th"), ...out.map(([n, q, r]) => row([n, pct(q, 1), pct(r, 1)])));
    const signs = new Set(out.map(([, , r]) => Math.sign(Math.round(1000 * r))));
    $("calc-text").textContent = !v ? "Move the slider to change the fare." : signs.size > 1 ? "The methods disagree on whether the route brings in more or less money. The size of the reaction decides it, so the choice of method decides it too." : "The methods agree on the direction.";
  }
  $("change").addEventListener("input", calc);
  calc();

  const AIR = { WV: ["Air South", "1997"], W7: ["Western Pacific", "1998"], NJ: ["Vanguard", "2002"], DH: ["Independence Air", "2006"], SX: ["Skybus", "2008"] };
  $("events").append(row(["Airline", "Year", "Route-quarters", "Fare", "Passengers", "Loss per 1%"], "th"), ...Object.entries(H.shutdowns).map(([k, m]) => [...AIR[k], m]).concat([["Spirit", "2026", quarter]]).map(([n, y, m]) => row([n, y, `${m.treated}`, pct(m.fare_change), pct(m.passenger_change), loss(m.elasticity)])));

  const word = (ok) => (ok ? "Passed" : "Failed");
  const A = P.withdrawals, B = P["2026Q2"], later = (w, f) => (P[w].score ? word(f(P[w].score)) : "Waiting for the data");
  const list = [
    ["A1", "Fares rose on routes Spirit left while still flying", pct(A.outcome.fare_change, 1), word(A.score.fare_rose)],
    ["A2", "Those routes were nearer to past shutdowns than to a price change", loss(A.outcome.elasticity), word(A.score.nearer_to_shutdowns_than_to_price_only)],
    ["B1", "Fares rose in the quarter Spirit stopped", pct(B.outcome.fare_change, 1), word(B.score.fare_rose)],
    ["B2", "That quarter was nearer to past shutdowns than to a price change", loss(B.outcome.elasticity), word(B.score.nearer_to_shutdowns_than_to_price_only)],
  ];
  for (const [id, w, name] of [["C", "2026Q3", "third quarter of 2026"], ["D", "2026Q4", "fourth quarter of 2026"]]) {
    const o = P[w].outcome;
    list.push([`${id}1`, `Fares higher by up to ${pct(H.next_shutdown.fare_change.high).slice(1)} in the ${name}`, o ? pct(o.fare_change, 1) : "", later(w, (s) => s.fare_rose && s.fare_in_interval)]);
    list.push([`${id}2`, `Passengers lower by up to ${pct(H.next_shutdown.passenger_change.low).slice(1)} in the ${name}`, o ? pct(o.passenger_change, 1) : "", later(w, (s) => s.passengers_in_interval)]);
    list.push([`${id}3`, `The ${name} is nearer to past shutdowns than to a price change`, o ? loss(o.elasticity) : "", later(w, (s) => s.nearer_to_shutdowns_than_to_price_only)]);
  }
  const count = (w) => list.filter((r) => r[3] === w).length;
  $("pred-text").textContent = `${count("Passed")} passed, ${count("Failed")} failed and ${count("Waiting for the data")} are still open. The open ones are about quarters that had not been published when the predictions were written.`;
  $("preds").append(row(["", "Prediction", "Result", ""], "th", 2), ...list.map(([id, name, value, state]) => row([id, el("td", name, "w"), value, el("td", state, "l")])));
}
