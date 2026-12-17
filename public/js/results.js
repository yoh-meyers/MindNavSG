// Load build-time verified services.json
fetch("./services.json")
  .then(res => res.json())
  .then(data => {
    catalog = data.services || [];
    renderResults();
  })
  .catch(() => {
    document.getElementById("resultsHeading").textContent = "Could not load services.json — run python scripts/build_static.py first.";
  });


// Haversine formula in kilometers
function haversineKm(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
    Math.sin(dLon / 2) * Math.sin(dLon / 2);
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}


function renderResults() {
  const need = document.getElementById("needSelect").value;
  const residency = document.getElementById("residencySelect").value;
  const nonHospitalOnly = document.getElementById("nonHospitalToggle").checked;
  const lang = document.getElementById("langSelect").value;

  let filtered = catalog.filter(svc => {
    if (nonHospitalOnly && !svc.is_hospital_free) return false;
    if (residency === "work_or_visit_pass" && !svc.open_to_pass_holders) return false;
    if (need !== "all" && !svc.supported_needs.includes(need)) return false;
    return true;
  });

  // Compute distance if user provided postal code & service has coordinates
  filtered = filtered.map(svc => {
    let distanceKm = null;
    if (userCoords && typeof svc.lat === "number" && typeof svc.lng === "number") {
      distanceKm = haversineKm(userCoords.lat, userCoords.lng, svc.lat, svc.lng);
    }
    return { ...svc, distanceKm };
  });

  // Sort: closest physical centres first, then islandwide services
  filtered.sort((a, b) => {
    if (a.distanceKm !== null && b.distanceKm !== null) return a.distanceKm - b.distanceKm;
    if (a.distanceKm !== null) return -1;
    if (b.distanceKm !== null) return 1;
    const aLocal = !a.towns_served.includes("Islandwide");
    const bLocal = !b.towns_served.includes("Islandwide");
    return aLocal === bLocal ? 0 : aLocal ? -1 : 1;
  });

  const heading = document.getElementById("resultsHeading");
  heading.textContent = `${filtered.length} Verified Option${filtered.length === 1 ? "" : "s"} Matched`;

  const listEl = document.getElementById("resultsList");

  if (filtered.length === 0) {
    listEl.innerHTML = `<div class="bg-white border border-slate-200 rounded-2xl p-6 text-center text-sm text-slate-600">${t.noResults}</div>`;
    return;
  }

  listEl.innerHTML = filtered.map(svc => {
    const cardText = (svc.explained && svc.explained[lang]) || (svc.explained && svc.explained.english) || {};
    const distanceBadge = svc.distanceKm !== null
      ? `<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-50 text-amber-800 border border-amber-200">
          📍 ${svc.distanceKm.toFixed(1)} km away
        </span>`
      : `<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-100 text-slate-600">
          ${svc.towns_served.join(", ")}
        </span>`;
    return `<article class="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 space-y-3 hover:border-teal-300 transition">
      <div class="mb-1 space-y-2.5 text-sm text-slate-700">
        <div class="flex flex-wrap items-center gap-2">
          <span class="text-[11px] font-bold uppercase tracking-wide text-teal-700 bg-teal-50 px-2 py-0.5 rounded">
            ${svc.category}
          </span>
          ${svc.is_hospital_free ? `<span class="text-[11px] font-medium text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">${t.nonHospitalBadge}</span>` : ""}
          ${distanceBadge}
        </div>
        <h4 class="font-bold text-base text-slate-900 pt-0.5">
          ${svc.name}
        </h4>
        <p class="leading-relaxed">
          ${cardText.plain_summary || svc.referral_rule}
        </p>
        <p>
          <span class="font-semibold text-slate-900">${t.costLabel}</span> ${svc.cost_summary}
        </p>
        <p>
          <span class="font-semibold text-slate-900">${t.referralLabel}</span> ${svc.referral_rule}
        </p>
        <p>
          <span class="font-semibold text-slate-900">${t.waitLabel}</span> ${svc.typical_wait}
        </p>
        <p class="pt-1">
          📞 <span class="font-medium text-slate-900">${cardText.verified_contact || svc.contact}</span>
        </p>
        <p>
          <a href="${cardText.verified_url || svc.official_url}" target="_blank" rel="noopener" class="font-semibold text-teal-700 hover:underline">
            ${t.officialInfo}
          </a>
        </p>
      </div>
    </article>`;
  }).join("");
}
