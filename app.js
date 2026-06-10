/* =========================================================================
   HSR COMPANION DASHBOARD - WEB LOGIC & COMPUTATIONS
   ========================================================================= */

// ---------------------------------------------------------
// TAB NAVIGATION LOGIC
// ---------------------------------------------------------
document.addEventListener("DOMContentLoaded", () => {
    // Penjelasan: Event listener DOMContentLoaded dipicu setelah seluruh dokumen HTML dimuat dan diurai sepenuhnya oleh browser tanpa menunggu resource gambar dan stylesheet selesai diunduh. Fungsi ini digunakan untuk memulai persiapan navigasi menu tab dan memicu fungsi setup awal modul.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/API/Document/DOMContentLoaded_event
    const navButtons = document.querySelectorAll(".nav-btn");
    const pages = document.querySelectorAll(".content-page");

    navButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            // Remove active classes
            navButtons.forEach(b => b.classList.remove("active"));
            pages.forEach(p => p.classList.remove("active"));

            // Add active to current
            btn.classList.add("active");
            const targetId = btn.getAttribute("data-target");
            document.getElementById(targetId).classList.add("active");
        });
    });

    // Run Initial setups
    initTimeTracker();
    initRNG();
    initPlanner();
});

// ---------------------------------------------------------
// MODULE 1: TIME TRACKER
// ---------------------------------------------------------
const SERVER_OFFSETS = {
    Asia: 8 * 60 * 60 * 1000,      // +8 Hours in ms
    America: -5 * 60 * 60 * 1000,  // -5 Hours in ms
    Europe: 1 * 60 * 60 * 1000     // +1 Hour in ms
};

const ROTATION_MODES = ["Apocalyptic Shadow", "Memory of Chaos", "Pure Fiction"];
// Anchor: 2024-06-17 04:00:00 (UTC+8) - AS 1 start
const ANCHOR_ROTATION_UTC = Date.UTC(2024, 5, 16, 20, 0, 0); // June is 5 in JS Date
// Patch Anchor: v2.3 release - June 19, 2024, 03:00:00 UTC
const ANCHOR_PATCH_UTC = Date.UTC(2024, 5, 19, 3, 0, 0);

let currentServer = "Asia";

function initTimeTracker() {
    // Penjelasan: Fungsi inisialisasi awal untuk modul pelacakan waktu (Time Tracker). Fungsi ini mengikat event listener perubahan pilihan wilayah server pada dropdown server-select serta menjadwalkan interval pembaruan timer setiap 1 detik.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Functions
    const serverSelect = document.getElementById("server-select");
    serverSelect.addEventListener("change", (e) => {
        currentServer = e.target.value;
        updateTimers();
    });

    // Start 1-second interval
    updateTimers();
    setInterval(updateTimers, 1000);
}

function updateTimers() {
    // Penjelasan: Fungsi utama yang berjalan secara berulang setiap detik untuk menghitung sisa waktu mundur menuju Daily Reset, Weekly Reset, rilis Patch HSR, serta menghitung dan menyusun daftar konten end-game (Memory of Chaos, Pure Fiction, Apocalyptic Shadow) yang sedang aktif di server.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date
    const now = new Date();
    const nowUtcMs = now.getTime() + (now.getTimezoneOffset() * 60000);
    const serverOffset = SERVER_OFFSETS[currentServer];
    
    // Server local time in milliseconds
    const serverTimeMs = nowUtcMs + serverOffset;
    const serverNow = new Date(serverTimeMs);

    // 1. Daily Reset Countdown (next 04:00 AM server time)
    let resetToday = new Date(serverTimeMs);
    resetToday.setUTCHours(4, 0, 0, 0);
    
    if (serverTimeMs >= resetToday.getTime()) {
        resetToday.setUTCDate(resetToday.getUTCDate() + 1);
    }
    const dailyRemaining = resetToday.getTime() - serverTimeMs;
    document.getElementById("daily-timer").innerText = formatTimeMs(dailyRemaining);

    // 2. Weekly Reset Countdown (next Monday 04:00 AM server time)
    // In JS, getUTCDay() returns 0 for Sunday, 1 for Monday... 6 for Saturday
    const currentDay = resetToday.getUTCDay();
    let daysToMonday = (1 - currentDay + 7) % 7;
    // If it is Monday and we haven't hit 4:00 AM yet, daily reset calculation takes care of it,
    // otherwise if it's after Monday 4:00 AM, we add 7 days.
    let weeklyReset = new Date(resetToday.getTime());
    weeklyReset.setUTCDate(weeklyReset.getUTCDate() + daysToMonday);
    
    // Check if we need to advance by 7 days if weeklyReset Monday is today but reset already passed
    if (daysToMonday === 0 && serverTimeMs >= resetToday.getTime()) {
        weeklyReset.setUTCDate(weeklyReset.getUTCDate() + 7);
    }
    const weeklyRemaining = weeklyReset.getTime() - serverTimeMs;
    document.getElementById("weekly-timer").innerText = formatTimeMs(weeklyRemaining);

    // 3. HSR Patch Countdown
    const patchCycleMs = 42 * 24 * 60 * 60 * 1000; // 6 weeks in ms
    const timeSinceAnchor = nowUtcMs - ANCHOR_PATCH_UTC;
    const cyclesElapsed = Math.floor(timeSinceAnchor / patchCycleMs);
    const nextPatchUtcMs = ANCHOR_PATCH_UTC + ((cyclesElapsed + 1) * patchCycleMs);
    
    const patchRemaining = nextPatchUtcMs - nowUtcMs;
    document.getElementById("patch-timer").innerText = formatTimeMs(patchRemaining);

    // Local patch date string
    const patchDateLocal = new Date(nextPatchUtcMs);
    document.getElementById("patch-label").innerText = `Patch (Local: ${formatDate(patchDateLocal)})`;

    // 4. Active End-Game Rotations
    // An end-game rotation starts every 14 days, and lasts 42 days (3 concurrently active)
    const rotationCycleMs = 14 * 24 * 60 * 60 * 1000;
    const serverAnchorMs = ANCHOR_ROTATION_UTC + serverOffset;
    
    const elapsedDays = Math.floor((serverTimeMs - serverAnchorMs) / (24 * 60 * 60 * 1000));
    const latestCycleIndex = Math.floor(elapsedDays / 14);

    let rotationsHtml = "";
    let activeCycles = [];

    for (let i = 0; i < 3; i++) {
        const cycleIndex = latestCycleIndex - i;
        const startMs = serverAnchorMs + (cycleIndex * rotationCycleMs);
        const endMs = startMs + (42 * 24 * 60 * 60 * 1000);

        if (serverTimeMs >= startMs && serverTimeMs < endMs) {
            const modeName = ROTATION_MODES[cycleIndex % 3];
            const phaseNum = cycleIndex + 1;
            const remaining = endMs - serverTimeMs;
            const startDateObj = new Date(startMs);
            const endDateObj = new Date(endMs);

            activeCycles.push({
                name: `${modeName} (Phase ${phaseNum})`,
                dates: `${startDateObj.getUTCMonth() + 1}/${startDateObj.getUTCDate()} - ${endDateObj.getUTCMonth() + 1}/${endDateObj.getUTCDate()}`,
                remaining: remaining
            });
        }
    }

    // Sort by earliest ending
    activeCycles.sort((a, b) => a.remaining - b.remaining);

    activeCycles.forEach(c => {
        rotationsHtml += `
            <div class="rotation-row">
                <div>
                    <div class="rot-name">${c.name}</div>
                    <div class="rot-dates">${c.dates}</div>
                </div>
                <div class="rot-remaining">${formatTimeMs(c.remaining)}</div>
            </div>
        `;
    });

    document.getElementById("rotations-container").innerHTML = rotationsHtml;
}

function formatTimeMs(ms) {
    // Penjelasan: Mengubah besaran interval waktu berformat milidetik menjadi representasi string berformat hari, jam, menit, dan detik (contoh: "3d 04:12:30" atau "04:12:30") lengkap dengan padding nol di depan angka satu digit.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/padStart
    if (ms < 0) return "00:00:00";
    const totalSecs = Math.floor(ms / 1000);
    const days = Math.floor(totalSecs / 86400);
    const hours = Math.floor((totalSecs % 86400) / 3600);
    const mins = Math.floor((totalSecs % 3600) / 60);
    const secs = totalSecs % 60;

    const pad = (n) => String(n).padStart(2, "0");
    if (days > 0) {
        return `${days}d ${pad(hours)}:${pad(mins)}:${pad(secs)}`;
    }
    return `${pad(hours)}:${pad(mins)}:${pad(secs)}`;
}

function formatDate(date) {
    const pad = (n) => String(n).padStart(2, "0");
    return `${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

// ---------------------------------------------------------
// MODULE 2: ANTIGRAVITY RNG
// ---------------------------------------------------------
const HSR_ZONES = [
    // Herta Space Station
    {world: "Herta Space Station", name: "Base Zone"},
    {world: "Herta Space Station", name: "Storage Zone"},
    {world: "Herta Space Station", name: "Supply Zone"},
    {world: "Herta Space Station", name: "Seclusion Zone"},
    // Jarilo-VI
    {world: "Jarilo-VI", name: "Outlying Snow Plains"},
    {world: "Jarilo-VI", name: "Backwater Pass"},
    {world: "Jarilo-VI", name: "Silvermane Guard Restricted Zone"},
    {world: "Jarilo-VI", name: "Corridor of Fading Echoes"},
    {world: "Jarilo-VI", name: "Everwinter Hill"},
    {world: "Jarilo-VI", name: "Boulder Town"},
    {world: "Jarilo-VI", name: "Great Mine"},
    {world: "Jarilo-VI", name: "Rivet Town"},
    {world: "Jarilo-VI", name: "Robot Settlement"},
    {world: "Jarilo-VI", name: "Pillars of Creation"},
    {world: "Jarilo-VI", name: "Old Weapon Testing Ground"},
    // Xianzhou Luofu
    {world: "The Xianzhou Luofu", name: "Central Starskiff Haven"},
    {world: "The Xianzhou Luofu", name: "Cloudford"},
    {world: "The Xianzhou Luofu", name: "Stargazer Navalia"},
    {world: "The Xianzhou Luofu", name: "Exalting Sanctum"},
    {world: "The Xianzhou Luofu", name: "Aureum Alley"},
    {world: "The Xianzhou Luofu", name: "Divination Commission"},
    {world: "The Xianzhou Luofu", name: "Artisanship Commission"},
    {world: "The Xianzhou Luofu", name: "Alchemy Commission"},
    {world: "The Xianzhou Luofu", name: "Scalegorge Waterscape"},
    {world: "The Xianzhou Luofu", name: "Fyxestroll Garden"},
    {world: "The Xianzhou Luofu", name: "Shackling Prison"},
    // Penacony
    {world: "Penacony", name: "The Reverie (Reality)"},
    {world: "Penacony", name: "Golden Hour"},
    {world: "Penacony", name: "Dream's Edge"},
    {world: "Penacony", name: "The Reverie (Dream)"},
    {world: "Penacony", name: "Child's Dream"},
    {world: "Penacony", name: "Dewlight Pavilion"},
    {world: "Penacony", name: "Clock Studios Theme Park"},
    {world: "Penacony", name: "SoulGlad Scorchsand Audition Venue"},
    {world: "Penacony", name: "Penacony Grand Theater"},
    {world: "Penacony", name: "Radiant Feldspar"}
];

// Cyrb128 string hashing function to generate a 32-bit integer seed
function cyrb128(str) {
    // Penjelasan: Algoritma hash string 128-bit yang efisien untuk mengonversi string koordinat geohash acak menjadi seed angka berupa array integer 32-bit yang nantinya akan disuplai sebagai dasar pengacakan deterministik zona wilayah.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/imul
    let h1 = 1779033703, h2 = 3024733165, h3 = 3362453659, h4 = 50249495;
    for (let i = 0, k; i < str.length; i++) {
        k = str.charCodeAt(i);
        h1 = h2 ^ Math.imul(h1 ^ k, 597399067);
        h2 = h3 ^ Math.imul(h2 ^ k, 2869860233);
        h3 = h4 ^ Math.imul(h3 ^ k, 951274213);
        h4 = h1 ^ Math.imul(h4 ^ k, 2716044179);
    }
    h1 = Math.imul(h3 ^ (h1 >>> 18), 597399067);
    h2 = Math.imul(h4 ^ (h2 >>> 22), 2869860233);
    h3 = Math.imul(h1 ^ (h3 >>> 17), 951274213);
    h4 = Math.imul(h2 ^ (h4 >>> 19), 2716044179);
    return [(h1^h2^h3^h4)>>>0];
}

// Mulberry32 seedable pseudo-random generator
function mulberry32(a) {
    // Penjelasan: Generator angka acak semu (PRNG) 32-bit berbasis seed numerik. Fungsi ini mengembalikan fungsi generator lain yang setiap kali dipanggil akan menghasilkan nilai desimal acak yang terdistribusi seragam antara 0 dan 1.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/random
    return function() {
      let t = a += 0x6D2B79F5;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    }
}

function initRNG() {
    // Penjelasan: Inisialisasi awal modul Geohashing RNG. Fungsi ini mengatur nilai tanggal default ke hari ini dalam format YYYY-MM-DD pada input tanggal, mendaftarkan event listener click pada tombol recalc, dan memicu kalkulasi perdana.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date/toISOString
    // Set default date input to today
    const today = new Date().toISOString().split("T")[0];
    document.getElementById("date-input").value = today;

    const btnRecalc = document.getElementById("btn-recalc");
    btnRecalc.addEventListener("click", calculateRNG);

    calculateRNG();
}

function calculateRNG() {
    // Penjelasan: Menjalankan penghitungan koordinat geohash harian sesuai standar geohashing XKCD. Memanfaatkan MD5 untuk hashing string parameter tanggal dan nilai saham Dow Jones buatan, serta mengonversi pecahan heksadesimal presisi tinggi menggunakan kelas BigInt.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/BigInt
    const lat = parseFloat(document.getElementById("lat-input").value) || 31.1687;
    const lon = parseFloat(document.getElementById("lon-input").value) || 121.3975;
    const dateStr = document.getElementById("date-input").value;

    if (!dateStr) return;

    // 1. Recreate the HSR geohash datedow parameter
    const datedow = `${dateStr}-10458.68`;

    // 2. Compute MD5 Hash (Using CDN Library md5 function)
    const h = md5(datedow);
    
    // 3. Extract 16-character hex chunks
    const h1 = h.slice(0, 16);
    const h2 = h.slice(16, 32);

    // 4. Convert hex fraction to float (identical to float.fromhex in Python using BigInt)
    const pVal = BigInt("0x" + h1);
    const qVal = BigInt("0x" + h2);
    const maxVal = 18446744073709551616n; // 2^64
    const p = Number(pVal) / Number(maxVal);
    const q = Number(qVal) / Number(maxVal);

    // 5. Recreate Python's printing format (%d%s)
    const pStr = p.toFixed(6);
    const qStr = q.toFixed(6);

    const latInt = Math.trunc(lat);
    const lonInt = Math.trunc(lon);

    const finalLatStr = latInt + pStr.slice(1);
    const finalLonStr = lonInt + qStr.slice(1);
    const coordsStr = `${finalLatStr} ${finalLonStr}`;

    document.getElementById("rng-coords").innerText = coordsStr;

    // 6. Seed LCG/Mulberry32 generator with coordinate string and select zone
    const seed = cyrb128(coordsStr)[0];
    const randFunc = mulberry32(seed);
    const randVal = randFunc();

    const selectedZone = HSR_ZONES[Math.floor(randVal * HSR_ZONES.length)];

    document.getElementById("rng-zone").innerText = selectedZone.name;
    document.getElementById("rng-world").innerText = selectedZone.world;
}

// ---------------------------------------------------------
// MODULE 4: RESOURCE PLANNER
// ---------------------------------------------------------
const EXP_LEVELS = {
    1: 0,
    20: 112900,
    30: 353000,
    40: 825300,
    50: 1608300,
    60: 2907800,
    70: 4897300,
    80: 5797920
};

const ASCENSION_COSTS_5STAR = {
    1: [0, 5, 0, 0, 4000],
    2: [3, 10, 0, 0, 8000],
    3: [7, 0, 5, 0, 16000],
    4: [10, 0, 10, 0, 20000],
    5: [15, 0, 0, 5, 35000],
    6: [20, 0, 0, 8, 45000]
};

const ASCENSION_COSTS_4STAR = {
    1: [0, 4, 0, 0, 3200],
    2: [2, 8, 0, 0, 6400],
    3: [4, 0, 4, 0, 12800],
    4: [6, 0, 8, 0, 16000],
    5: [9, 0, 0, 4, 28000],
    6: [12, 0, 0, 6, 36000]
};

const TRACE_MAX_5STAR = { green: 18, blue: 69, purple: 139 };
const TRACE_MAX_4STAR = { green: 12, blue: 54, purple: 105 };

function initPlanner() {
    // Penjelasan: Inisialisasi modul perencanaan material karakter (Resource Planner). Mengumpulkan daftar elemen input formulir konseptual lalu mendaftarkan event listener input untuk memicu pembaruan kalkulasi material secara instan.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/API/HTMLElement/input_event
    const inputs = [
        "planner-rarity", "planner-start", "planner-target", 
        "planner-ascend", "planner-traces"
    ];

    inputs.forEach(id => {
        document.getElementById(id).addEventListener("input", updatePlanner);
    });

    updatePlanner();
}

function updatePlanner() {
    // Penjelasan: Fungsi kalkulator utama untuk menghitung akumulasi total kebutuhan EXP Guides, material boss Stagnant Shadow, Credits, dan material Traces (Hijau/Biru/Ungu), lalu mengonversinya menjadi estimasi total kebutuhan stamina game (Trailblaze Power) beserta durasi pemulihan stamina.
    // Referensi: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math
    const is5Star = document.getElementById("planner-rarity").value === "5";
    let startLvl = parseInt(document.getElementById("planner-start").value) || 1;
    let targetLvl = parseInt(document.getElementById("planner-target").value) || 80;
    const includeAscend = document.getElementById("planner-ascend").checked;
    const tracesVal = parseInt(document.getElementById("planner-traces").value) || 0;

    // Clean input bounds
    startLvl = Math.max(1, Math.min(startLvl, 80));
    targetLvl = Math.max(startLvl, Math.min(targetLvl, 80));

    // Update badges
    document.getElementById("traces-percent-badge").innerText = `${tracesVal}%`;
    let descText = "Avg Traces Level 6-8";
    if (tracesVal === 100) descText = "100% (All Traces Maxed)";
    else if (tracesVal === 0) descText = "0% (No Traces Level-up)";
    else if (tracesVal >= 80) descText = `${tracesVal}% (Major Traces Maxed, level 9-10)`;
    document.getElementById("traces-desc").innerText = descText;

    // 1. EXP and Guides Math
    const milestones = Object.keys(EXP_LEVELS).map(Number).sort((a,b) => a - b);
    
    function getCumulativeXp(lvl) {
        if (EXP_LEVELS[lvl] !== undefined) return EXP_LEVELS[lvl];
        // Linear interpolation
        for (let i = 0; i < milestones.length - 1; i++) {
            const m1 = milestones[i];
            const m2 = milestones[i+1];
            if (lvl >= m1 && lvl <= m2) {
                const xp1 = EXP_LEVELS[m1];
                const xp2 = EXP_LEVELS[m2];
                const pct = (lvl - m1) / (m2 - m1);
                return xp1 + pct * (xp2 - xp1);
            }
        }
        return EXP_LEVELS[80];
    }

    const xpNeeded = Math.max(0, getCumulativeXp(targetLvl) - getCumulativeXp(startLvl));
    const guidesNeeded = Math.ceil(xpNeeded / 20000);

    // 2. Ascension Costs
    let bossMats = 0;
    let creditsCost = xpNeeded * 0.1; // EXP leveling credits cost
    let mobGreen = 0, mobBlue = 0, mobPurple = 0;

    if (includeAscend) {
        const costsDb = is5Star ? ASCENSION_COSTS_5STAR : ASCENSION_COSTS_4STAR;
        const thresholds = [20, 30, 40, 50, 60, 70];
        
        thresholds.forEach((thresh, idx) => {
            if (startLvl <= thresh && thresh < targetLvl) {
                const step = idx + 1;
                const [b, mg, mb, mp, creds] = costsDb[step];
                bossMats += b;
                mobGreen += mg;
                mobBlue += mb;
                mobPurple += mp;
                creditsCost += creds;
            }
        });
    }

    // 3. Traces Materials
    const traceDb = is5Star ? TRACE_MAX_5STAR : TRACE_MAX_4STAR;
    const pct = tracesVal / 100.0;
    const tGreen = Math.ceil(traceDb.green * pct);
    const tBlue = Math.ceil(traceDb.blue * pct);
    const tPurple = Math.ceil(traceDb.purple * pct);

    const traceCreditsMax = is5Star ? 3000000 : 2400000;
    creditsCost += traceCreditsMax * pct;

    const traceGreenEquiv = tGreen + (tBlue * 3) + (tPurple * 9);

    // 4. Stamina Math
    const tpForXp = (xpNeeded / 45000) * 10;
    const tpForBoss = bossMats > 0 ? (bossMats / (5 / 3)) * 10 : 0;
    const tpForTraces = traceGreenEquiv > 0 ? (traceGreenEquiv / 3.92) * 10 : 0;
    const tpForCredits = (creditsCost / 24000) * 10;
    const totalTp = tpForXp + tpForBoss + tpForTraces + tpForCredits;
    const daysNeeded = totalTp / 240;

    // 5. Update UI
    document.getElementById("res-xp").innerText = `${guidesNeeded.toLocaleString()} Traveler's Guides`;
    document.getElementById("res-boss").innerText = `${bossMats} Stagnant Shadow Boss Mats`;
    document.getElementById("res-credits").innerText = `${Math.ceil(creditsCost).toLocaleString()} Credits`;
    document.getElementById("res-traces").innerText = `Green: ${tGreen} | Blue: ${tBlue} | Purple: ${tPurple}`;

    document.getElementById("budget-tp").innerText = `${totalTp.toFixed(1)} Trailblaze Power`;
    document.getElementById("budget-days").innerText = `${daysNeeded.toFixed(1)} Days of Natural Regen`;

    document.getElementById("budget-breakdown").innerHTML = `
        <div>• Character EXP Farm: <strong>${tpForXp.toFixed(1)} TP</strong></div>
        <div>• Boss Materials Farm: <strong>${tpForBoss.toFixed(1)} TP</strong></div>
        <div>• Traces Materials Farm: <strong>${tpForTraces.toFixed(1)} TP</strong></div>
        <div>• Credits Farming: <strong>${tpForCredits.toFixed(1)} TP</strong></div>
    `;
}
