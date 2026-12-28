export const title = "PSA invoice payment and Supplier cure right";

function effectiveNotice(v) {
  return v.invoice === "payable" && v.noticeValid && v.noticeOn > 60 &&
    v.noticeOn <= v.day && (v.paidOn === -1 || v.noticeOn < v.paidOn);
}

export function state(v) {
  if (v.invoice === "awaiting") return "Awaiting invoice";
  if (v.invoice === "disputed") return "Fully disputed: no payment duty";
  if (v.invoice === "invalid") return "Premature invoice: no payment duty";
  if (effectiveNotice(v)) {
    const due = v.noticeOn + 30;
    if (v.paidOn !== -1) {
      return v.paidOn <= due ? "Cured on time" : "Paid after cure: readings differ";
    }
    return v.day <= due ? "Cure window open" : "Unpaid after cure: both permit termination";
  }
  if (v.paidOn !== -1) return v.paidOn <= 60 ? "Paid on time" : "Paid late without qualifying notice";
  return v.day <= 60 ? "Payment window open" : "Overdue, awaiting qualifying notice";
}

export function step(action, from, to) {
  switch (action) {
    case "ReceivePayableInvoice": return "Valid invoice received";
    case "ReceiveFullyDisputedInvoice": return "All charges disputed in good faith";
    case "ReceivePrematureInvoice": return "Deliverable invoiced before Acceptance";
    case "CreditPayment":
      return from.day === 62 && from.noticeOn === 62 && !effectiveNotice(to)
        ? "Balance clears on notice day"
        : "Balance paid in full";
    case "RecordNotice": return "Qualifying written notice received";
    case "AdvanceCalendar":
      if (from.day === 0) return "Calendar reaches invoice day 60";
      if (from.day === 60) return "60-day payment window expires";
      if (from.day === 61) return "Calendar reaches invoice day 62";
      if (from.day === 62) return effectiveNotice(from)
        ? "Calendar reaches cure day 30"
        : "Calendar reaches invoice day 92";
      return effectiveNotice(from) ? "30-day cure window expires" : "Calendar advances one day";
    case "Done": return null;
    default: return action;
  }
}

export function group(v) {
  const label = state(v);
  if (label.includes("readings differ") || label.includes("both permit")) return "Termination option";
  if (label.startsWith("Cure window") || label.startsWith("Overdue")) return "Deadline open";
  if (label.startsWith("Paid") || label.startsWith("Cured")) return "Payment complete";
  return "Invoice";
}

export const colors = { "Invoice": "blue", "Deadline open": "yellow", "Payment complete": "teal", "Termination option": "orange" };
