---------------------------- MODULE PSAPayment ----------------------------
EXTENDS Integers

VARIABLES day, invoice, balance, paidOn, noticeOn, noticeValid

vars == <<day, invoice, balance, paidOn, noticeOn, noticeValid>>
NoDay == -1
InvoiceDue == 60
NoticeDay == 62
CureDays == 30
Days == {0, 60, 61, 62, 92, 93}
Payable == invoice = "payable"

Init ==
    /\ day = 0
    /\ invoice = "awaiting"
    /\ balance = 0
    /\ paidOn = NoDay
    /\ noticeOn = NoDay
    /\ noticeValid = FALSE

ReceivePayableInvoice ==
    /\ invoice = "awaiting"
    /\ invoice' = "payable"
    /\ balance' = 2
    /\ UNCHANGED <<day, paidOn, noticeOn, noticeValid>>

ReceiveFullyDisputedInvoice ==
    /\ invoice = "awaiting"
    /\ invoice' = "disputed"
    /\ UNCHANGED <<day, balance, paidOn, noticeOn, noticeValid>>

ReceivePrematureInvoice ==
    /\ invoice = "awaiting"
    /\ invoice' = "invalid"
    /\ UNCHANGED <<day, balance, paidOn, noticeOn, noticeValid>>

CreditPayment ==
    /\ Payable
    /\ balance > 0
    /\ \E amount \in 1..balance:
        /\ balance' = balance - amount
        /\ paidOn' = IF balance' = 0 THEN day ELSE NoDay
    /\ UNCHANGED <<day, invoice, noticeOn, noticeValid>>

RecordNotice ==
    /\ Payable
    /\ noticeOn = NoDay
    /\ day \in {InvoiceDue, NoticeDay}
    /\ noticeOn' = day
    /\ noticeValid' \in BOOLEAN
    /\ UNCHANGED <<day, invoice, balance, paidOn>>

AdvanceCalendar ==
    /\ Payable
    /\ day < 93
    /\ day' = CASE day = 0 -> 60
                  [] day = 60 -> 61
                  [] day = 61 -> 62
                  [] day = 62 -> 92
                  [] OTHER -> 93
    /\ UNCHANGED <<invoice, balance, paidOn, noticeOn, noticeValid>>

Done ==
    /\ invoice \in {"invalid", "disputed"} \/ (Payable /\ day = 93)
    /\ UNCHANGED vars

Next ==
    ReceivePayableInvoice \/ ReceiveFullyDisputedInvoice \/ ReceivePrematureInvoice
    \/ CreditPayment \/ RecordNotice \/ AdvanceCalendar \/ Done

EffectiveNotice ==
    /\ Payable
    /\ noticeValid
    /\ InvoiceDue < noticeOn
    /\ noticeOn <= day
    /\ paidOn = NoDay \/ noticeOn < paidOn

CureDue == IF EffectiveNotice THEN noticeOn + CureDays ELSE NoDay
CureStatus ==
    CASE ~EffectiveNotice -> "no-cure"
      [] paidOn # NoDay /\ paidOn <= CureDue -> "on-time"
      [] day <= CureDue -> "pending"
      [] balance > 0 -> "missed"
      [] OTHER -> "late"

\* The scope is one invoice for affected Services.
MayTerminateAccrued == CureStatus \in {"missed", "late"}
MayTerminateContinuing == CureStatus = "missed"

TypeOK ==
    /\ day \in Days
    /\ invoice \in {"awaiting", "payable", "disputed", "invalid"}
    /\ balance \in 0..2
    /\ paidOn \in Days \cup {NoDay}
    /\ noticeOn \in {NoDay, InvoiceDue, NoticeDay}
    /\ noticeValid \in BOOLEAN

NoRightWithoutEffectiveNotice ==
    (MayTerminateAccrued \/ MayTerminateContinuing) => EffectiveNotice

NoRightThroughCureDeadline ==
    (EffectiveNotice /\ day <= CureDue) => ~(MayTerminateAccrued \/ MayTerminateContinuing)

TimelyCureBarsBoth ==
    (EffectiveNotice /\ paidOn # NoDay /\ paidOn <= noticeOn + CureDays)
        => ~(MayTerminateAccrued \/ MayTerminateContinuing)

BothAllowUnpaidAfterCure ==
    (EffectiveNotice /\ noticeOn + CureDays < day /\ balance > 0)
        => (MayTerminateAccrued /\ MayTerminateContinuing)

SplitExactlyAfterLateFullPayment ==
    (MayTerminateAccrued # MayTerminateContinuing) <=>
        (EffectiveNotice /\ paidOn # NoDay /\ noticeOn + CureDays < paidOn /\ paidOn <= day)

\* A deliberately tested hypothesis, not a condition of the PSA.
ReadingsAlwaysAgree == MayTerminateAccrued = MayTerminateContinuing
=============================================================================
