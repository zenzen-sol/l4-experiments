------------------------- MODULE PSAPaymentReplay -------------------------
EXTENDS PSAPayment, TLC
ReplaySnapshot ==
    PrintT(<<"PSA", day, invoice, balance, paidOn, noticeOn, noticeValid,
            EffectiveNotice, CureDue, CureStatus, MayTerminateAccrued, MayTerminateContinuing>>)
=============================================================================
