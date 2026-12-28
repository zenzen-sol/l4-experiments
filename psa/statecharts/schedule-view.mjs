export const title = "PSA Schedule termination and closeout";

export function state(v) {
  switch (v.phase) {
    case "active": return "Executed Schedule active";
    case "breach-cure": return "Supplier cure window open";
    case "cured-timely": return "Cured on time: Schedule continues";
    case "may-elect": return v.route === "delivery"
      ? "Late delivery: Customer may terminate"
      : "Uncured breach: Customer may terminate";
    case "late-cure": return "Late cure: Customer may still terminate";
    case "convenience-notice": return "Convenience notice running";
    case "ended":
      if (v.route === "delivery") return "Ended: late-delivery refund due in 30 days";
      if (v.route === "expiry") return "Schedule expired";
      return "Schedule terminated";
    case "wind-down": return "Early cessation: wind-down required";
    case "closeout": return "Completed work: closeout";
    default: throw new Error("Unexpected phase");
  }
}

export function step(action, from, to) {
  switch (action) {
    case "GiveMaterialBreachNotice": return "Written material-breach notice received";
    case "ReachLastCureDay": return "Day 30 arrives";
    case "CureOnTime": return "Supplier cures by day 30";
    case "MissCure": return "30-day cure window expires";
    case "CureLate": return "Supplier cures after day 30";
    case "RecordMissedDelivery": return "Scheduled delivery date missed";
    case "ElectTermination": return "Written termination election received";
    case "GiveConvenienceNotice": return "Written convenience notice received";
    case "ConvenienceDateArrives": return "Specified date arrives after required lead time";
    case "ScheduleExpires": return "Schedule reaches expiry";
    case "StartCloseout": return to.incomplete
      ? "Services cease with work or Acceptance outstanding"
      : "Services cease with work complete";
    case "Done": return null;
    default: return action;
  }
}

export function group(v) {
  if (["may-elect", "late-cure", "breach-cure", "convenience-notice"].includes(v.phase)) return "Notice or election";
  if (["ended", "wind-down"].includes(v.phase)) return "Schedule end";
  if (["closeout", "cured-timely"].includes(v.phase)) return "Cure or closeout";
  return "Active Schedule";
}

export const colors = { "Active Schedule": "blue", "Notice or election": "yellow", "Cure or closeout": "teal", "Schedule end": "orange" };
