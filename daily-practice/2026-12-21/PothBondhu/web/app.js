const byId = id => document.getElementById(id);
const stops = {
  mirpur: ["Mirpur 10", "মিরপুর ১০", 72, 220],
  ecb: ["ECB", "ইসিবি", 185, 147],
  kuril: ["Kuril", "কুড়িল", 356, 169],
  nsu: ["NSU", "এনএসইউ", 485, 215],
  banani: ["Banani", "বনানী", 212, 271],
  badda: ["Badda", "বাড্ডা", 390, 295],
  uttara: ["Uttara", "উত্তরা", 160, 46],
  airport: ["Airport", "বিমানবন্দর", 305, 74],
  rampura: ["Rampura", "রামপুরা", 307, 355]
};
const labels = {
  tag: ["DHAKA  /  NSU COMMUTE", "ঢাকা  /  এনএসইউ যাতায়াত"],
  title: ["Plan your ride to campus", "ক্যাম্পাসে যাওয়ার পথ বেছে নিন"],
  notice: ["Practice network only. Routes, fares and travel times are examples. No live traffic data.",
           "এটি একটি নমুনা নেটওয়ার্ক। পথ, ভাড়া ও সময় কাল্পনিক। সরাসরি ট্রাফিক তথ্য নেই।"],
  fromLabel: ["From","কোথা থেকে"], toLabel: ["To","গন্তব্য"],
  time: ["Fastest","কম সময়"], fare: ["Cheapest","কম ভাড়া"],
  mapTitle: ["Route map","পথের মানচিত্র"], scale: ["Not to scale","দূরত্ব আনুপাতিক নয়"],
  active: ["Selected route","নির্বাচিত পথ"], avoid: ["Avoided road","বাদ দেওয়া রাস্তা"],
  conditions: ["Road conditions","রাস্তার অবস্থা"],
  help: ["Mark a road to avoid it in this tab. Changes are private and reset on reload.",
         "রাস্তা বাদ দিতে চিহ্নিত করুন। পরিবর্তন শুধু এই ট্যাবে থাকবে। রিলোড করলে মুছে যাবে।"],
  add: ["Avoid","বাদ দিন"]
};
let bn = false;
let sort = "time";
let roads = [];
let trips = [];
let selected = 0;
let requestNumber = 0;
const closed = new Map();
const nameOf = id => stops[id][bn ? 1 : 0];
const translate = (en, bangla) => bn ? bangla : en;
const number = value => Number(value).toLocaleString(bn ? "bn-BD" : "en");
const roadName = index => roads[index].map(nameOf).join(" – ");
const reasonName = value => value === "water" ? translate("Waterlogged","জলাবদ্ধ") : translate("Blocked","বন্ধ");

function fill(id, entries, value) {
  const select = byId(id);
  select.replaceChildren();
  for (const [key, text] of entries) select.add(new Option(text, key));
  select.value = value;
}

function setup(from, to) {
  document.documentElement.lang = bn ? "bn" : "en";
  byId("lang").textContent = bn ? "English" : "বাংলা";
  for (const [id, pair] of Object.entries(labels)) byId(id).textContent = translate(...pair);
  const options = Object.keys(stops).map(id => [id, nameOf(id)]);
  fill("from", options, from);
  fill("to", options, to);
  fill("road", roads.map((road, i) => [i, roadName(i)]), byId("road").value || "0");
  fill("reason", ["water","blocked"].map(key => [key, reasonName(key)]), byId("reason").value || "water");
  refresh();
}

function drawMap() {
  const path = trips[selected]?.slice(2) || [];
  const svg = byId("map");
  svg.replaceChildren();
  function shape(type, attributes) {
    const item = document.createElementNS("http://www.w3.org/2000/svg", type);
    for (const [key, value] of Object.entries(attributes)) item.setAttribute(key, value);
    svg.append(item);
    return item;
  }
  roads.forEach(([a,b], i) => {
    const [, , x1,y1] = stops[a];
    const [, , x2,y2] = stops[b];
    const used = path.includes(a) && Math.abs(path.indexOf(a) - path.indexOf(b)) === 1 && path.includes(b);
    shape("line", {x1,y1,x2,y2, stroke: closed.has(i) ? "#bf5038" : used ? "#08765c" : "#b7c9be",
      "stroke-width": used ? 8 : 5, "stroke-dasharray": closed.has(i) ? "9 7" : "none"});
  });
  for (const [id, [, ,x,y]] of Object.entries(stops)) {
    const endpoint = id === path[0] || id === path.at(-1);
    shape("circle", {cx:x, cy:y, r:endpoint ? 11 : 7, fill:endpoint ? "#dbff8f" : "white",
      stroke:path.includes(id) ? "#075648" : "#839f93", "stroke-width":4});
    shape("text", {x,y:y-19,"text-anchor":"middle"}).textContent = nameOf(id);
  }
}

function showTrips() {
  const results = byId("results");
  results.replaceChildren();
  if (!trips.length) results.textContent = translate("No route available. Remove a restriction.","পথ পাওয়া যায়নি। একটি বাধা সরান।");
  trips.forEach(([minutes, fare, ...path], i) => {
    const card = document.createElement("button");
    card.className = i === selected ? "trip on" : "trip";
    card.setAttribute("aria-pressed", i === selected);
    const row = document.createElement("div");
    row.className = "row";
    const duration = document.createElement("b");
    duration.textContent = number(minutes) + translate(" min"," মিনিট");
    row.append(duration, "৳ " + number(fare));
    const route = document.createElement("span");
    route.textContent = path.map(nameOf).join(" → ");
    card.append(row, route);
    card.onclick = () => { selected = i; showTrips(); results.children[i].focus({preventScroll:true}); };
    results.append(card);
  });
  drawMap();
}

function showClosures() {
  byId("closures").replaceChildren();
  for (const [id, reason] of closed) {
    const row = document.createElement("div");
    row.className = "row";
    const remove = document.createElement("button");
    remove.textContent = translate("Remove","সরান");
    remove.onclick = () => { closed.delete(id); refresh(); };
    row.append(roadName(id) + " · " + reasonName(reason), remove);
    byId("closures").append(row);
  }
}

async function getText(url) {
  const response = await fetch(url);
  if (!response.ok) throw Error("Request failed");
  return response.text();
}

async function refresh() {
  const request = ++requestNumber;
  const from = byId("from").value;
  const to = byId("to").value;
  byId("save").textContent = translate("☆  Save as default commute","☆  যাতায়াতের পথ সংরক্ষণ করুন");
  byId("save").disabled = from === to;
  for (const id of ["time","fare"]) {
    byId(id).classList.toggle("on", id === sort);
    byId(id).setAttribute("aria-pressed", id === sort);
  }
  showClosures();
  selected = 0;
  trips = [];
  drawMap();
  if (from === to) {
    byId("results").textContent = translate("Choose two different stops.","দুটি আলাদা স্থান বেছে নিন।");
    return;
  }
  byId("results").textContent = "…";
  try {
    const query = new URLSearchParams({from, to, sort, closed:[...closed.keys()].join(",")});
    const data = await getText("/routes?" + query);
    if (request !== requestNumber) return; // Ignore a slower, older search.
    trips = data ? data.split("\n").map(line => line.split(",")) : [];
    showTrips();
  } catch {
    if (request === requestNumber) showError();
  }
}

function showError() {
  byId("results").textContent = translate("Restart the Java app and reload.","জাভা অ্যাপ চালু করে রিলোড করুন।");
}

async function start() {
  roads = (await getText("/roads")).split("\n").map(line => line.split(","));
  let from = "mirpur", to = "nsu";
  try {
    const saved = JSON.parse(localStorage.getItem("pothbondhu.default"));
    if (saved && Object.hasOwn(stops, saved.from) && Object.hasOwn(stops, saved.to)) {
      from = saved.from;
      to = saved.to;
      sort = saved.sort === "fare" ? "fare" : "time";
      bn = saved.bn === true;
    }
  } catch { /* Local storage can be disabled. Planning still works. */ }
  byId("save").onclick = () => {
    try {
      localStorage.setItem("pothbondhu.default", JSON.stringify({
        from:byId("from").value, to:byId("to").value, sort, bn
      }));
      byId("save").textContent = translate("✓ Saved on this device","✓ এই ডিভাইসে সংরক্ষিত");
    } catch { byId("save").textContent = translate("Storage unavailable","সংরক্ষণ করা যায়নি"); }
  };
  byId("lang").onclick = () => { bn = !bn; setup(byId("from").value, byId("to").value); };
  byId("from").onchange = byId("to").onchange = refresh;
  byId("swap").onclick = () => setup(byId("to").value, byId("from").value);
  for (const id of ["time","fare"]) byId(id).onclick = () => { sort = id; refresh(); };
  byId("add").onclick = () => {
    closed.set(Number(byId("road").value), byId("reason").value);
    refresh();
  };
  setup(from, to);
}
start().catch(showError);
