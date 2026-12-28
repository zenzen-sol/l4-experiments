# PSAPayment

TLC reached 138 states and 226 steps. The chart draws 11 states and 14 arrows.
The chart does not draw 124 steps that stay in one chart state.
The view hides 42 steps, so the chart does not draw them.

## ReadingsAlwaysAgree breaks
The shortest path has 8 steps:
0. Awaiting invoice
1. Valid invoice received: Payment window open
2. Calendar reaches invoice day 60: Payment window open
3. 60-day payment window expires: Overdue, awaiting qualifying notice
4. Calendar reaches invoice day 62: Overdue, awaiting qualifying notice
5. Qualifying written notice received: Cure window open
6. Calendar reaches cure day 30: Cure window open
7. 30-day cure window expires: Unpaid after cure: both permit termination
8. Balance paid in full: Paid after cure: readings differ

## Rules that hold
TypeOK, NoRightWithoutEffectiveNotice, NoRightThroughCureDeadline, TimelyCureBarsBoth, BothAllowUnpaidAfterCure, SplitExactlyAfterLateFullPayment, NoDeadlock
