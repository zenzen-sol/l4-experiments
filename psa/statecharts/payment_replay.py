"""Replay each distinct bounded TLC state through the checked-in L4 rules."""

import json
from datetime import date, timedelta
import re


START = date(2026, 1, 1)


def day(number):
    d = START + timedelta(days=number)
    return f"(YMD {d.year} {d.month} {d.day})"


def optional_day(number):
    return f"JUST {day(number)}" if number >= 0 else "NOTHING"


def flag(value):
    return "TRUE" if value else "FALSE"


def read_snapshots(output):
    return sorted({
        tuple(json.loads("[" + re.sub(r"\b(TRUE|FALSE)\b", lambda m: m[0].lower(), row) + "]"))
        for row in re.findall(r'^<<("PSA", .*)>>$', output, re.M)
    })


def assessment(name, observed, kind, balance, paid_on, notice_on, notice_valid, reading):
    received = "NOTHING" if kind == "awaiting" else f"(JUST {day(0)})"
    if kind == "invalid":
        basis = f"(DeliverableCharge (JUST {day(1)}))"
    else:
        basis = "(OtherMonthlyCharge (YMD 2025 12 31))"
    if kind == "payable" and balance < 2:
        credited = paid_on if paid_on >= 0 else observed
        credits = f"(LIST (PaymentCredit {day(credited)} {(2 - balance) * 100}))"
    else:
        credits = "EMPTY"
    if notice_on < 0:
        notice = "NOTHING"
    else:
        notice = f"(JUST (FormalNotice Supplier TRUE OvernightDelivery TRUE {flag(notice_valid)} TRUE TRUE (JUST {day(notice_on)})))"
    disputed = 200 if kind == "disputed" else 0
    return (
        f"{name} MEANS `assess invoice and nonpayment cure` "
        f"(InvoiceFacts MasterTerms {day(observed)} {basis} {day(0)} {received} "
        f"TRUE 200 {disputed} {credits} {notice} TRUE TRUE {reading})"
    )


def generate(snapshots):
    lines = ["IMPORT daydate", "IMPORT psa_core", "IMPORT psa_payment", "",
             "§ `Payment model replay into actual PSA evaluator`"]
    for i, snapshot in enumerate(snapshots, 1):
        _, observed, kind, balance, paid_on, notice_on, notice_valid, effective, cure_due, status, accrued, continuing = snapshot
        a, c = f"accrual{i}", f"continuing{i}"
        lines.extend(["", f"-- TLC state {i}",
                      assessment(a, observed, kind, balance, paid_on, notice_on, notice_valid, "RightAccruedAtExpiry"),
                      assessment(c, observed, kind, balance, paid_on, notice_on, notice_valid, "BalanceRequiredAtExercise")])
        if kind == "payable":
            if 0 <= paid_on <= 60:
                payment_status = "PerformedOnTime"
            elif observed <= 60:
                payment_status = "Pending"
            elif paid_on >= 0:
                payment_status = "PerformedLate"
            else:
                payment_status = "Missed"
        else:
            payment_status = "AwaitingTrigger" if kind == "awaiting" else "NotApplicable"
        if status == "no-cure":
            cure_status = "NotApplicable" if payment_status in ("NotApplicable", "PerformedOnTime") else "AwaitingTrigger"
        else:
            cure_status = {"pending": "Pending", "on-time": "PerformedOnTime", "late": "PerformedLate", "missed": "Missed"}[status]
        lines.extend([
            f"#ASSERT {a}'s dueOn = {optional_day(60 if kind == 'payable' else -1)}",
            f"#ASSERT {a}'s paymentStatus = {payment_status}",
            f"#ASSERT {a}'s qualifyingNoticeOn = {optional_day(notice_on if effective else -1)}",
            f"#ASSERT {a}'s cureEndsOn = {optional_day(cure_due)}",
            f"#ASSERT {a}'s cureStatus = {cure_status}",
            f"#ASSERT {a}'s supplierMayTerminateAffectedServices = {flag(accrued)}",
            f"#ASSERT {c}'s supplierMayTerminateAffectedServices = {flag(continuing)}",
        ])
        if kind == "payable":
            lines.append(f"#ASSERT {a}'s outstandingAsOf = {balance * 100}")
    return "\n".join(lines) + "\n"
