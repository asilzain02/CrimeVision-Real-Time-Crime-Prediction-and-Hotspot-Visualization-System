/**
 * script.js — India Crime Prediction Dashboard
 * ──────────────────────────────────────────────
 * Works in TWO modes:
 *   1. API mode   → fetches live data from FastAPI backend at localhost:8000
 *   2. Offline mode → uses embedded static data (no backend needed)
 *
 * The system auto-detects which mode to use.
 */

const API_BASE = "http://localhost:8000";

// ── Embedded static data (used when backend is offline) ──────────────────────
const STATIC_CRIMES = [
  // Mumbai
  {crime_type:"Theft",          latitude:19.0890, longitude:72.8657, date:"2023-06-15", time:"22:10", location_description:"Railway Station", city:"Mumbai"},
  {crime_type:"Chain Snatching",latitude:19.0512, longitude:72.8270, date:"2023-07-20", time:"18:45", location_description:"Street",          city:"Mumbai"},
  {crime_type:"Robbery",        latitude:19.1170, longitude:72.9090, date:"2023-08-05", time:"23:30", location_description:"ATM",              city:"Mumbai"},
  {crime_type:"Pickpocketing",  latitude:18.9750, longitude:72.8258, date:"2023-09-12", time:"12:00", location_description:"Market",           city:"Mumbai"},
  {crime_type:"Assault",        latitude:19.2183, longitude:72.9781, date:"2023-10-01", time:"21:15", location_description:"Park",             city:"Mumbai"},
  // Delhi
  {crime_type:"Burglary",       latitude:28.7041, longitude:77.1025, date:"2023-05-10", time:"03:20", location_description:"Residential Area", city:"Delhi"},
  {crime_type:"Robbery",        latitude:28.6139, longitude:77.2090, date:"2023-06-28", time:"20:50", location_description:"Highway",          city:"Delhi"},
  {crime_type:"Assault",        latitude:28.5355, longitude:77.3910, date:"2023-07-15", time:"22:05", location_description:"Parking Lot",      city:"Delhi"},
  {crime_type:"Drug Offense",   latitude:28.6692, longitude:77.4538, date:"2023-11-03", time:"01:00", location_description:"Slum Area",        city:"Delhi"},
  {crime_type:"Cyber Crime",    latitude:28.4595, longitude:77.0266, date:"2023-09-18", time:"14:30", location_description:"IT Park",          city:"Delhi"},
  // Bengaluru
  {crime_type:"Chain Snatching",latitude:12.9716, longitude:77.5946, date:"2023-08-22", time:"19:00", location_description:"Street",          city:"Bengaluru"},
  {crime_type:"Vehicle Theft",  latitude:12.9352, longitude:77.6245, date:"2023-07-30", time:"02:00", location_description:"Parking Lot",     city:"Bengaluru"},
  {crime_type:"Theft",          latitude:13.0827, longitude:77.5832, date:"2023-10-11", time:"11:30", location_description:"Shopping Mall",   city:"Bengaluru"},
  {crime_type:"Eve Teasing",    latitude:12.8956, longitude:77.5956, date:"2023-06-05", time:"20:45", location_description:"Bus Stand",       city:"Bengaluru"},
  // Chennai
  {crime_type:"Robbery",        latitude:13.0827, longitude:80.2707, date:"2023-05-25", time:"23:10", location_description:"Street",          city:"Chennai"},
  {crime_type:"Theft",          latitude:13.1986, longitude:80.2545, date:"2023-09-14", time:"10:00", location_description:"Market",          city:"Chennai"},
  {crime_type:"Assault",        latitude:12.9165, longitude:80.1433, date:"2023-11-20", time:"21:30", location_description:"Park",            city:"Chennai"},
  // Hyderabad
  {crime_type:"Fraud",          latitude:17.3850, longitude:78.4867, date:"2023-07-08", time:"15:45", location_description:"Bank",            city:"Hyderabad"},
  {crime_type:"Chain Snatching",latitude:17.4474, longitude:78.3762, date:"2023-06-19", time:"08:20", location_description:"Auto Rickshaw",  city:"Hyderabad"},
  // Kolkata
  {crime_type:"Pickpocketing",  latitude:22.5726, longitude:88.3639, date:"2023-08-30", time:"09:00", location_description:"Metro Station",   city:"Kolkata"},
  {crime_type:"Assault",        latitude:22.5194, longitude:88.3808, date:"2023-10-22", time:"22:00", location_description:"Street",          city:"Kolkata"},
  // Pune
  {crime_type:"Vehicle Theft",  latitude:18.5204, longitude:73.8567, date:"2023-09-05", time:"01:30", location_description:"Parking Lot",     city:"Pune"},
  {crime_type:"Cyber Crime",    latitude:18.6298, longitude:73.7997, date:"2023-11-15", time:"14:00", location_description:"IT Park",         city:"Pune"},
];

const STATIC_HOTSPOTS = {
  kmeans: { n_clusters: 9, centers: [
    {cluster_id:0, latitude:19.073844, longitude:72.881132, crime_count:426, top_crime:"Theft",           risk_level:"CRITICAL"},
    {cluster_id:1, latitude:28.646135, longitude:77.091459, crime_count:356, top_crime:"Chain Snatching", risk_level:"CRITICAL"},
    {cluster_id:2, latitude:12.988161, longitude:77.606381, crime_count:265, top_crime:"Theft",           risk_level:"CRITICAL"},
    {cluster_id:3, latitude:13.057793, longitude:80.214355, crime_count:199, top_crime:"Robbery",         risk_level:"HIGH"},
    {cluster_id:4, latitude:17.421038, longitude:78.481337, crime_count:194, top_crime:"Assault",         risk_level:"HIGH"},
    {cluster_id:5, latitude:22.535526, longitude:88.360397, crime_count:192, top_crime:"Theft",           risk_level:"HIGH"},
    {cluster_id:6, latitude:18.525340, longitude:73.863040, crime_count:157, top_crime:"Vehicle Theft",   risk_level:"MEDIUM"},
    {cluster_id:7, latitude:23.021340, longitude:72.580400, crime_count:119, top_crime:"Fraud",           risk_level:"MEDIUM"},
    {cluster_id:8, latitude:26.912434, longitude:75.787271, crime_count:92,  top_crime:"Burglary",        risk_level:"LOW"},
  ]},
};

const STATIC_STATS = {
  total_crimes: 2000,
  most_common_crime: "Theft",
  crime_distribution: {
    "Theft":380,"Chain Snatching":254,"Robbery":199,"Cyber Crime":193,
    "Assault":189,"Burglary":187,"Vehicle Theft":174,"Eve Teasing":148,
    "Pickpocketing":135,"Drug Offense":91,"Fraud":37,"Murder":13
  },
  city_distribution: {
    "Mumbai":426,"Delhi":356,"Bengaluru":265,"Chennai":199,
    "Hyderabad":194,"Kolkata":192,"Pune":157,"Ahmedabad":119,"Jaipur":92
  }
};

const STATIC_TEMPORAL = {
  by_hour: {"0":28,"1":22,"2":25,"3":18,"4":14,"5":12,"6":20,"7":48,"8":89,"9":112,"10":135,"11":148,"12":130,"13":118,"14":100,"15":105,"16":120,"17":148,"18":185,"19":210,"20":262,"21":220,"22":175,"23":85},
  by_day: {"Monday":275,"Tuesday":260,"Wednesday":285,"Thursday":295,"Friday":310,"Saturday":290,"Sunday":285}
};

// ── State ─────────────────────────────────────────────────────────────────────
let map, heatLayer, markerLayer;
let apiAvailable = false;
let simulationTimer = null;
let crimeData = [];
let chartHour, chartDay, chartType;
let currentCity = "all", currentCrime = "all";

// ── Boot ──────────────────────────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", async () => {
  startClock();
  initMap();
  await checkAPI();
  await loadAll();
});

function startClock() {
  const el = document.getElementById("clock");
  setInterval(() => {
    el.textContent = new Date().toLocaleTimeString("en-IN", {timeZone:"Asia/Kolkata"}) + " IST";
  }, 1000);
}

async function checkAPI() {
  try {
    const r = await fetch(`${API_BASE}/`, { signal: AbortSignal.timeout(1500) });
    apiAvailable = r.ok;
  } catch { apiAvailable = false; }
  if (!apiAvailable) {
    console.info("[Dashboard] Running in offline mode with embedded data.");
  }
}

async function fetchJSON(path) {
  if (!apiAvailable) return null;
  try {
    const r = await fetch(`${API_BASE}${path}`);
    return r.ok ? r.json() : null;
  } catch { return null; }
}

// ── Map Initialisation ────────────────────────────────────────────────────────
function initMap() {
  map = L.map("map", { center: [20.5937, 78.9629], zoom: 5 });

  L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
    // attribution: "© OpenStreetMap contributors © CARTO",
    // maxZoom: 18,
  }).addTo(map);

  // Click-to-predict
  map.on("click", e => {
    document.getElementById("pLat").value  = e.latlng.lat.toFixed(5);
    document.getElementById("pLon").value  = e.latlng.lng.toFixed(5);
    runPrediction();
  });
}

// ── Load Everything ───────────────────────────────────────────────────────────
async function loadAll() {
  await Promise.all([
    loadStats(),
    loadHotspots(),
    loadCrimes(),
    loadTemporalCharts(),
    loadRules(),            // Technique #3: Apriori association rules
  ]);
}

// ── Stats ─────────────────────────────────────────────────────────────────────
async function loadStats() {
  const data = await fetchJSON(`/stats?city=${currentCity}`) || STATIC_STATS;
  document.getElementById("totalCrimes").textContent = data.total_crimes.toLocaleString("en-IN");
  document.getElementById("topCrime").textContent    = data.most_common_crime;
  renderTypeChart(data.crime_distribution);
}

// ── Hotspots ──────────────────────────────────────────────────────────────────
async function loadHotspots() {
  const data = await fetchJSON(`/hotspots?city=${currentCity}&crime_type=${currentCrime}`)
    || STATIC_HOTSPOTS;

  const centers = data.kmeans.centers;
  document.getElementById("hotspotCount").textContent = centers.length;

  // Map markers
  if (markerLayer) map.removeLayer(markerLayer);
  markerLayer = L.layerGroup().addTo(map);

  const RISK_COLORS = { CRITICAL:"#f85149", HIGH:"#e3b341", MEDIUM:"#58a6ff", LOW:"#3fb950" };

  centers.forEach((c, i) => {
    const color  = RISK_COLORS[c.risk_level] || "#888";
    const radius = Math.max(12, Math.min(35, c.crime_count / 20));

    L.circleMarker([c.latitude, c.longitude], {
      radius, color, fillColor: color, fillOpacity: 0.35, weight: 2,
    })
    .bindPopup(`
      <b>🔥 Hotspot #${i+1}</b><br>
      <b>City:</b> ${cityFromLatLon(c.latitude, c.longitude)}<br>
      <b>Crimes:</b> ${c.crime_count}<br>
      <b>Top Crime:</b> ${c.top_crime}<br>
      <b>Risk:</b> <span style="color:${color}">${c.risk_level}</span>
    `, { maxWidth: 220 })
    .addTo(markerLayer);
  });

  // Avg risk score (synthetic)
  const total  = centers.reduce((s,c)=>s+c.crime_count,0);
  const avgRisk= (centers.reduce((s,c)=>s + c.crime_count * riskScore(c.risk_level),0) / total).toFixed(2);
  document.getElementById("riskScore").textContent = avgRisk;

  // Table
  const tbody = document.getElementById("hotspotTableBody");
  tbody.innerHTML = centers.slice(0, 9).map((c, i) => `
    <tr>
      <td>${i+1}</td>
      <td>${cityFromLatLon(c.latitude, c.longitude)}</td>
      <td>${c.crime_count}</td>
      <td><span class="risk-badge risk-${c.risk_level}">${c.risk_level}</span></td>
    </tr>`).join("");
}

// ── Crime Points / HeatMap ────────────────────────────────────────────────────
async function loadCrimes() {
  let records = [];
  const data  = await fetchJSON(`/crimes?per_page=500&city=${currentCity}&crime_type=${currentCrime}`);
  records     = data ? data.data : STATIC_CRIMES;
  crimeData   = records;

  renderHeatmap(records);
  renderTicker(records);
}

function renderHeatmap(records) {
  if (heatLayer) map.removeLayer(heatLayer);
  const pts = records
    .filter(r => r.latitude && r.longitude)
    .map(r => [parseFloat(r.latitude), parseFloat(r.longitude), 1]);
  heatLayer = L.heatLayer(pts, { radius:18, blur:20, minOpacity:0.45,
    gradient:{"0.4":"#0d47a1","0.65":"#e65100","1":"#b71c1c"} }).addTo(map);
}

// ── Temporal Charts ────────────────────────────────────────────────────────────
async function loadTemporalCharts() {
  const data = await fetchJSON(`/temporal?city=${currentCity}`) || STATIC_TEMPORAL;

  // Hour chart
  const hourCtx = document.getElementById("hourChart").getContext("2d");
  if (chartHour) chartHour.destroy();
  chartHour = new Chart(hourCtx, {
    type: "bar",
    data: {
      labels: Object.keys(data.by_hour),
      datasets: [{ label:"Crimes", data: Object.values(data.by_hour),
        backgroundColor: Object.keys(data.by_hour).map(h => {
          const hr = parseInt(h);
          return (hr >= 20 || hr <= 5) ? "#f85149cc" : "#58a6ff88";
        }), borderRadius: 3 }],
    },
    options: { ...darkChartOpts("Hour of Day"), animation:false },
  });

  // Day chart
  const dayCtx = document.getElementById("dayChart").getContext("2d");
  if (chartDay) chartDay.destroy();
  chartDay = new Chart(dayCtx, {
    type: "bar",
    data: {
      labels: Object.keys(data.by_day),
      datasets: [{ label:"Crimes", data: Object.values(data.by_day),
        backgroundColor: "#bc8cff88", borderRadius: 3 }],
    },
    options: { ...darkChartOpts("Day of Week"), animation:false },
  });
}

function renderTypeChart(dist) {
  const ctx = document.getElementById("typeChart").getContext("2d");
  if (chartType) chartType.destroy();
  const COLORS = ["#f85149","#e3b341","#58a6ff","#3fb950","#bc8cff","#ff6b6b","#ffd93d","#6bcb77","#4d96ff","#845ec2","#d65db1","#ff9671"];
  chartType = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: Object.keys(dist),
      datasets: [{ data: Object.values(dist), backgroundColor: COLORS, borderWidth: 1 }],
    },
    options: {
      plugins: { legend: { labels: { color:"#e6edf3", font:{size:10} }, position:"right" } },
      responsive: true, maintainAspectRatio: true,
    },
  });
}

function darkChartOpts(xlabel) {
  return {
    responsive: true, maintainAspectRatio: true,
    plugins: { legend: { display:false } },
    scales: {
      x: { ticks:{ color:"#8b949e", font:{size:9} }, grid:{ color:"#30363d" },
           title:{ display:true, text:xlabel, color:"#8b949e", font:{size:10} } },
      y: { ticks:{ color:"#8b949e", font:{size:9} }, grid:{ color:"#30363d" } },
    },
  };
}

// ── Ticker ─────────────────────────────────────────────────────────────────────
function renderTicker(records) {
  const recent = [...records]
    .sort((a,b)=> new Date(b.date+' '+b.time) - new Date(a.date+' '+a.time))
    .slice(0, 15)
    .map(r => `🚔 ${r.crime_type} — ${r.city||"Unknown"} — ${r.date} ${r.time}`)
    .join("   |   ");
  document.getElementById("ticker").textContent = recent;
}

// ── Prediction ────────────────────────────────────────────────────────────────
async function runPrediction() {
  const lat    = parseFloat(document.getElementById("pLat").value);
  const lon    = parseFloat(document.getElementById("pLon").value);
  const hour   = parseInt(document.getElementById("pHour").value);
  const month  = parseInt(document.getElementById("pMonth").value);
  const dow    = parseInt(document.getElementById("pDay").value);
  const resEl  = document.getElementById("predResult");

  resEl.classList.remove("hidden");
  resEl.innerHTML = "<span style='color:#8b949e'>Predicting…</span>";

  let result = null;

  if (apiAvailable) {
    try {
      const r = await fetch(`${API_BASE}/predict`, {
        method: "POST",
        headers: { "Content-Type":"application/json" },
        body: JSON.stringify({ latitude:lat, longitude:lon, hour, month, day_of_week:dow }),
      });
      result = await r.json();
    } catch {}
  }

  if (!result) {
    // Offline heuristic prediction
    result = offlinePredict(lat, lon, hour, dow, month);
  }

  const riskColor = {"CRITICAL":"#f85149","HIGH":"#e3b341","MEDIUM":"#58a6ff","LOW":"#3fb950"};
  const color     = riskColor[result.risk_level] || "#888";

  resEl.innerHTML = `
    <div><b>🎯 Predicted Crime:</b> ${result.predicted_crime}</div>
    <div><b>Confidence:</b> ${(result.confidence*100).toFixed(1)}%</div>
    <div><b>Risk Score:</b> ${result.risk_score}</div>
    <div><b>Risk Level:</b>
      <span class="risk-badge risk-${result.risk_level}">${result.risk_level}</span>
    </div>
    <hr style="border-color:#30363d;margin:8px 0"/>
    <div style="font-size:.75rem;color:#8b949e"><b>Top Predictions:</b></div>
    ${(result.top_predictions||[]).slice(0,3).map(p=>
      `<div style="font-size:.75rem">• ${p.crime_type}: ${(p.probability*100).toFixed(1)}%</div>`
    ).join("")}
  `;

  // Drop a marker on the map
  L.marker([lat, lon])
    .bindPopup(`<b>Prediction Point</b><br>Risk: <b style="color:${color}">${result.risk_level}</b><br>Crime: ${result.predicted_crime}`)
    .addTo(map)
    .openPopup();
}

// Simple heuristic when API is offline
function offlinePredict(lat, lon, hour, dow, month) {
  const isNight   = hour >= 20 || hour <= 5;
  const isWeekend = dow >= 5;
  const crimeList = Object.keys(STATIC_STATS.crime_distribution);
  const weights   = Object.values(STATIC_STATS.crime_distribution);
  const total     = weights.reduce((a,b)=>a+b,0);
  const norm      = weights.map(w=>w/total);

  let riskScore = 0.3;
  if (isNight)   riskScore += 0.25;
  if (isWeekend) riskScore += 0.1;
  if (month >= 10 && month <= 12) riskScore += 0.1; // festival season
  riskScore = Math.min(riskScore, 0.99);

  const level = riskScore >= 0.6 ? "CRITICAL" : riskScore >= 0.45 ? "HIGH" : riskScore >= 0.25 ? "MEDIUM" : "LOW";
  const pickIdx = weightedRandom(norm);

  return {
    predicted_crime: crimeList[pickIdx],
    confidence: norm[pickIdx],
    risk_score: parseFloat(riskScore.toFixed(4)),
    risk_level: level,
    top_predictions: crimeList.slice(0,3).map((ct,i)=>({crime_type:ct, probability: norm[i]})),
  };
}

function weightedRandom(weights) {
  let r = Math.random(), cumulative = 0;
  for (let i = 0; i < weights.length; i++) {
    cumulative += weights[i];
    if (r < cumulative) return i;
  }
  return weights.length - 1;
}

// ── Simulation ────────────────────────────────────────────────────────────────
function toggleSimulation() {
  const btn = document.getElementById("simBtn");
  if (simulationTimer) {
    clearInterval(simulationTimer);
    simulationTimer = null;
    btn.textContent = "▶ Start";
    btn.classList.remove("active");
  } else {
    btn.textContent = "⏸ Stop";
    btn.classList.add("active");
    simulationTimer = setInterval(simulateCrime, 5000);
    simulateCrime(); // immediate first event
  }
}

function simulateCrime() {
  const CITIES = {
    Mumbai:     {lat:[18.87,19.27], lon:[72.77,72.99]},
    Delhi:      {lat:[28.40,28.88], lon:[76.84,77.35]},
    Bengaluru:  {lat:[12.83,13.14], lon:[77.46,77.75]},
    Chennai:    {lat:[12.90,13.22], lon:[80.13,80.30]},
    Hyderabad:  {lat:[17.27,17.55], lon:[78.35,78.62]},
    Kolkata:    {lat:[22.45,22.64], lon:[88.28,88.46]},
    Pune:       {lat:[18.43,18.62], lon:[73.79,73.97]},
  };
  const TYPES = ["Theft","Chain Snatching","Robbery","Assault","Burglary","Cyber Crime","Vehicle Theft","Pickpocketing"];
  const cityName = Object.keys(CITIES)[Math.floor(Math.random()*Object.keys(CITIES).length)];
  const city     = CITIES[cityName];
  const lat      = city.lat[0] + Math.random()*(city.lat[1]-city.lat[0]);
  const lon      = city.lon[0] + Math.random()*(city.lon[1]-city.lon[0]);
  const crime    = TYPES[Math.floor(Math.random()*TYPES.length)];
  const now      = new Date();

  const CRIME_COLORS = {
    "Theft":"blue","Robbery":"red","Assault":"darkred","Burglary":"orange",
    "Vehicle Theft":"cadetblue","Chain Snatching":"darkblue",
    "Cyber Crime":"purple","Pickpocketing":"lightblue",
  };

  const marker = L.circleMarker([lat, lon], {
    radius: 8, color: "#fff", fillColor: "#f85149", fillOpacity: 1, weight: 2,
  })
  .bindPopup(`<b>🚨 LIVE: ${crime}</b><br>${cityName}<br>${now.toLocaleTimeString("en-IN",{timeZone:"Asia/Kolkata"})} IST`)
  .addTo(map);

  setTimeout(() => map.removeLayer(marker), 15000);

  // Update ticker
  const ticker = document.getElementById("ticker");
  ticker.textContent = `🚨 NEW: ${crime} in ${cityName} at ${now.toLocaleTimeString("en-IN",{timeZone:"Asia/Kolkata"})} IST   |   ` + ticker.textContent;

  // Flash stats
  document.getElementById("totalCrimes").textContent =
    (parseInt(document.getElementById("totalCrimes").textContent.replace(/,/g,""))+1).toLocaleString("en-IN");
}

// ── Filters ────────────────────────────────────────────────────────────────────
async function applyFilters() {
  currentCity  = document.getElementById("filterCity").value;
  currentCrime = document.getElementById("filterCrime").value;
  const layer  = document.getElementById("filterLayer").value;

  if (heatLayer) { map.removeLayer(heatLayer); heatLayer = null; }

  await Promise.all([loadStats(), loadHotspots(), loadCrimes(), loadTemporalCharts()]);

  if (layer === "hotspots") {
    if (heatLayer) { map.removeLayer(heatLayer); heatLayer = null; }
  }
}

// ── Helpers ────────────────────────────────────────────────────────────────────
function cityFromLatLon(lat, lon) {
  const CITY_CENTERS = {
    "Mumbai":    [19.07, 72.88], "Delhi":     [28.65, 77.09],
    "Bengaluru": [12.99, 77.61], "Chennai":   [13.06, 80.21],
    "Hyderabad": [17.42, 78.48], "Kolkata":   [22.54, 88.36],
    "Pune":      [18.52, 73.86], "Ahmedabad": [23.02, 72.58],
    "Jaipur":    [26.91, 75.79],
  };
  let best = "India", bestDist = 99;
  for (const [name, [clat, clon]] of Object.entries(CITY_CENTERS)) {
    const d = Math.sqrt((lat-clat)**2 + (lon-clon)**2);
    if (d < bestDist) { bestDist=d; best=name; }
  }
  return best;
}

function riskScore(level) {
  return { CRITICAL:0.9, HIGH:0.65, MEDIUM:0.4, LOW:0.2 }[level] || 0.3;
}

// ── Association Rules (Apriori – Technique #3) ────────────────────────────────

/**
 * Static fallback rules shown when the backend is offline.
 * These mirror realistic patterns from the metro crime dataset.
 */
const STATIC_RULES = [
  { "if": ["city=Mumbai", "location=Railway Station"], "then": "crime=Theft",          "support": 0.11, "confidence": 0.72, "lift": 1.90 },
  { "if": ["city=Delhi",  "location=Slum Area"],       "then": "crime=Drug Offense",   "support": 0.07, "confidence": 0.68, "lift": 2.10 },
  { "if": ["city=Bengaluru", "location=Bus Stand"],    "then": "crime=Eve Teasing",    "support": 0.06, "confidence": 0.65, "lift": 2.45 },
  { "if": ["city=Mumbai", "location=Market"],          "then": "crime=Pickpocketing",  "support": 0.09, "confidence": 0.63, "lift": 1.75 },
  { "if": ["city=Delhi",  "location=Highway"],         "then": "crime=Robbery",        "support": 0.08, "confidence": 0.61, "lift": 1.88 },
];

/**
 * Fetch rules from GET /rules and render rule cards.
 * Falls back to STATIC_RULES when the API is unreachable.
 */
async function loadRules() {
  const grid   = document.getElementById("rulesGrid");
  const city   = document.getElementById("ruleCity")?.value || "all";

  // Show loading state
  grid.innerHTML = "<div class=\"rules-loading\">\u23f3 Mining patterns\u2026</div>";

  let rules = null;

  if (apiAvailable) {
    try {
      const res = await fetch(`${API_BASE}/rules?city=${city}`);
      if (res.ok) {
        const json = await res.json();
        rules = json.rules || [];
      }
    } catch { /* fall through to static data */ }
  }

  // Use static data if API unavailable or returned nothing
  if (!rules || rules.length === 0) {
    rules = city === "all"
      ? STATIC_RULES
      : STATIC_RULES.filter(r => r["if"].some(c => c.toLowerCase().includes(city.toLowerCase())));
    if (rules.length === 0) rules = STATIC_RULES;
  }

  // Render top 5 rule cards
  const top5 = rules.slice(0, 5);

  if (top5.length === 0) {
    grid.innerHTML = "<div class=\"rules-loading\">No patterns found for the selected filter.</div>";
    return;
  }

  grid.innerHTML = top5.map((rule, idx) => {
    const confPct  = Math.round(rule.confidence * 100);
    const suppPct  = (rule.support * 100).toFixed(1);
    const confClass = confPct >= 70 ? "conf-high" : confPct >= 55 ? "conf-medium" : "conf-low";

    const condTags = rule["if"]
      .map(c => `<span class="rule-cond">${c}</span>`)
      .join("");

    return `
      <div class="rule-card" id="rule-card-${idx}">
        <div class="rule-if">
          <span class="rule-if-label">IF</span>
          ${condTags}
        </div>
        <div class="rule-arrow">▼ THEN</div>
        <div class="rule-then">
          <span class="rule-then-label">CRIME</span>
          <span class="rule-result">${rule["then"].replace("crime=", "")}</span>
        </div>
        <div class="rule-meta">
          <div class="rule-conf-bar-wrap">
            <div class="rule-conf-bar" style="width:${confPct}%"></div>
          </div>
          <span class="rule-conf-pct ${confClass}">${confPct}%</span>
          <span class="rule-support">sup&nbsp;${suppPct}%</span>
        </div>
      </div>`;
  }).join("");
}

