--------------------------- MODULE PSASchedule ---------------------------
EXTENDS Naturals

VARIABLES phase, route, day, incomplete

vars == <<phase, route, day, incomplete>>
Init ==
    /\ phase = "active"
    /\ route = "none"
    /\ day = 0
    /\ incomplete \in BOOLEAN

GiveMaterialBreachNotice ==
    /\ phase = "active"
    /\ phase' = "breach-cure"
    /\ route' = "breach"
    /\ UNCHANGED <<day, incomplete>>

ReachLastCureDay ==
    /\ phase = "breach-cure"
    /\ day = 0
    /\ day' = 30
    /\ UNCHANGED <<phase, route, incomplete>>

CureOnTime ==
    /\ phase = "breach-cure"
    /\ day <= 30
    /\ phase' = "cured-timely"
    /\ UNCHANGED <<route, day, incomplete>>

MissCure ==
    /\ phase = "breach-cure"
    /\ day = 30
    /\ day' = 31
    /\ phase' = "may-elect"
    /\ UNCHANGED <<route, incomplete>>

CureLate ==
    /\ phase = "may-elect"
    /\ route = "breach"
    /\ phase' = "late-cure"
    /\ UNCHANGED <<route, day, incomplete>>

RecordMissedDelivery ==
    /\ phase = "active"
    /\ phase' = "may-elect"
    /\ route' = "delivery"
    /\ day' = 1
    /\ UNCHANGED incomplete

ElectTermination ==
    /\ phase \in {"may-elect", "late-cure"}
    /\ phase' = "ended"
    /\ UNCHANGED <<route, day, incomplete>>

GiveConvenienceNotice ==
    /\ phase = "active"
    /\ phase' = "convenience-notice"
    /\ route' = "convenience"
    /\ UNCHANGED <<day, incomplete>>

ConvenienceDateArrives ==
    /\ phase = "convenience-notice"
    /\ phase' = "ended"
    /\ day' = 30
    /\ UNCHANGED <<route, incomplete>>

ScheduleExpires ==
    /\ phase = "active"
    /\ phase' = "ended"
    /\ route' = "expiry"
    /\ UNCHANGED <<day, incomplete>>

StartCloseout ==
    /\ phase = "ended"
    /\ phase' = IF incomplete THEN "wind-down" ELSE "closeout"
    /\ UNCHANGED <<route, day, incomplete>>

Done ==
    /\ phase \in {"wind-down", "closeout", "cured-timely"}
    /\ UNCHANGED vars

Next ==
    GiveMaterialBreachNotice \/ ReachLastCureDay \/ CureOnTime \/ MissCure
    \/ CureLate \/ RecordMissedDelivery \/ ElectTermination \/ GiveConvenienceNotice
    \/ ConvenienceDateArrives \/ ScheduleExpires \/ StartCloseout \/ Done

Ended == phase \in {"ended", "wind-down", "closeout"}
LateDeliveryRefundDue == Ended /\ route = "delivery"
WindDownRequired == Ended /\ incomplete

TypeOK ==
    /\ phase \in {"active", "breach-cure", "cured-timely", "may-elect", "late-cure",
                  "convenience-notice", "ended", "wind-down", "closeout"}
    /\ route \in {"none", "breach", "delivery", "convenience", "expiry"}
    /\ day \in {0, 1, 30, 31}
    /\ incomplete \in BOOLEAN

BreachEndingAfterWindow == (Ended /\ route = "breach") => day > 30
ConvenienceEndingHasLeadTime == (Ended /\ route = "convenience") => day >= 30
TimelyCureKeepsScheduleActive == phase = "cured-timely" => ~Ended
LateDeliveryRefundFollowsElection == LateDeliveryRefundDue => day > 0
WindDownOnlyForIncompleteWork == phase = "wind-down" => WindDownRequired
IncompleteWorkEntersWindDown == (Ended /\ phase # "ended" /\ incomplete) => phase = "wind-down"
=============================================================================
