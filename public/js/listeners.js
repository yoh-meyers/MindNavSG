document.getElementById("needSelect").addEventListener("change", renderResults);
document.getElementById("residencySelect").addEventListener("change", renderResults);
document.getElementById("nonHospitalToggle").addEventListener("change", renderResults);
document.getElementById("langSelect").addEventListener("change", (e) => { applyLanguage(e.target.value); });

const postalInput = document.getElementById("postalInput");
const clearPostalBtn = document.getElementById("clearPostal");

postalInput.addEventListener("input", (e) => {
  const cleaned = e.target.value.replace(/\D/g, "").slice(0, 6);
  e.target.value = cleaned;
  clearPostalBtn.classList.toggle("hidden", cleaned.length === 0);
  resolvePostalCode(cleaned);
});

clearPostalBtn.addEventListener("click", () => {
  postalInput.value = "";
  clearPostalBtn.classList.add("hidden");
  userCoords = null;
  document.getElementById("postalStatus").textContent = "";
  renderResults();
});
