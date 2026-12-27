"use strict";
const lenses = {
  kit: "Kit’s practical concern is the missing calf and what can be documented for an assessment. The shared record does not establish a cause without a finding.",
  luis: "Luis’s task is to distinguish the report from a verified incident finding. A historical activity map cannot establish an individual loss.",
  nora: "Nora’s communication challenge is to acknowledge Kit’s concern while describing only the evidence available, without dismissing or asserting a cause."
};
const stages = {
  initial: {
    label: "Unknown",
    finding: "No incident finding has been recorded. The cause is not established.",
    expected: "unknown",
    next: "What would change the conclusion? A documented incident investigation finding. Until then, record the report separately from the possible cause."
  },
  confirmed: {
    label: "Observed in story · hypothetical finding",
    finding: "In this invented follow-up, a qualified investigation documents wolf involvement in this specific loss. No individual animal, intent, or current position is identified.",
    expected: "confirmed",
    next: "What remains unknown? Which individual animal was involved, its current position or intent, and whether the finding generalizes to other incidents."
  }
};
let current = "initial";
const feedback = document.querySelector("#feedback");
const form = document.querySelector("#decision");

function perspective(key) {
  document.querySelectorAll("[data-perspective]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.perspective === key)));
  document.querySelector("#lens").textContent = lenses[key];
}
function stage(key) {
  current = key;
  const record = stages[key];
  document.querySelectorAll("[data-stage]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.stage === key)));
  document.querySelector("#finding-label .label").textContent = record.label;
  document.querySelector("#finding").textContent = record.finding;
  document.querySelector("#next").textContent = record.next;
  form.reset();
  feedback.textContent = "";
}
function grade(answer, key) {
  if (answer === stages[key].expected) return key === "initial"
    ? "Supported. The report and past activity are documented, but the cause is not verified."
    : "Supported. The hypothetical finding confirms involvement in this incident only; it does not establish a wolf's identity, location, or intent.";
  if (answer === "absent") return "Not supported. A past collar record or an incident finding cannot establish current absence or presence.";
  return key === "initial"
    ? "Not supported yet. The report and map cannot confirm a cause."
    : "Not the strongest supported conclusion now. The invented investigation has established involvement in this incident; it has not established broader claims.";
}
document.querySelectorAll("[data-perspective]").forEach(b => b.addEventListener("click", () => perspective(b.dataset.perspective)));
document.querySelectorAll("[data-stage]").forEach(b => b.addEventListener("click", () => stage(b.dataset.stage)));
form.addEventListener("submit", e => {
  e.preventDefault();
  const answer = new FormData(form).get("verdict");
  feedback.textContent = answer ? grade(answer, current) : "Choose a conclusion before checking.";
});
perspective("kit");
stage("initial");
