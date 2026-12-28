# PSA statecharts

| Chart | Scope | Evidence |
| --- | --- | --- |
| [Invoice payment and cure](invoice/chart.svg) · [Mermaid](invoice/chart.mmd) | Invoice eligibility, payment, qualifying notice and both §6.4 termination readings | [TLC report](invoice/report.md) |
| [Late-payment counterexample](comparison/chart.svg) · [Mermaid](comparison/chart.mmd) | The shortest path on which the §6.4 readings disagree | [TLC report and trace](comparison/report.md) |
| [Schedule termination and closeout](exits/chart.svg) · [Mermaid](exits/chart.mmd) | Customer termination for breach, late delivery and convenience, Schedule expiry, refund deadline, and wind-down trigger | [TLC report](exits/report.md) |

## What CI checks

The [L4 checks workflow](../../.github/workflows/l4.yml) runs on pushes and pull requests. It checks the payment and Schedule invariants and deadlocks with TLC 1.7.4. The comparison configuration must produce a reachable-state violation of `ReadingsAlwaysAgree`, the deliberate hypothesis that both readings always give the same result. The verifier treats other TLC errors or an unexpectedly successful comparison as failures.

TLC exports one snapshot for each reachable payment state. The verifier checks the export count against TLC’s state count, generates a concrete L4 replay for both readings, and evaluates it against the checked-in L4 modules. The current models have 138 payment states and 34 Schedule states. The payment replay has 1,101 assertions. The [representative Schedule replay](ScheduleReplay.l4) has 18 assertions. The verifier generates the payment replay in a temporary directory each run.

From the repository root, with Java and `l4` available:

```sh
python3 -B psa/verify_statecharts.py --tlc /path/to/tla2tools.jar
```

Use `--java` or `--l4` to specify a binary path.

## What the charts show

A valid invoice is due on day 60. A qualifying notice received on day 62 starts a cure window through day 92. If the invoice remains unpaid on day 93, both readings permit Supplier to terminate affected Services. Full payment on day 93 preserves the option under the accrual reading and removes it under the continuing-balance reading. The Schedule chart separates permission to terminate from receiving the written election and starting closeout.

The payment model follows one qualifying invoice for affected Services with a two-unit balance and representative day offsets. Replays preserve when the full balance cleared and use one representative ledger per modeled state. The chart merges partial credits, ineffective notices and calendar steps that leave its labels unchanged. Terminal self-loops are omitted. The Schedule chart stops after timely cure or the start of closeout. Concurrent Schedules, acceptance correction, waiver and parallel duties are outside these bounded models.

## Regenerate the diagrams

The [TLA+ specs](PSAPayment.tla) and [Schedule spec](PSASchedule.tla) drive the chart views. Run the pstack statechart command from this directory with new output folders:

```sh
statechart PSAPayment.tla --config PSAPayment.cfg --view payment-view.mjs --out invoice-new
statechart PSAPayment.tla --config PSAReadings.cfg --view payment-view.mjs --out comparison-new
statechart PSASchedule.tla --config PSASchedule.cfg --view schedule-view.mjs --out exits-new
```

The comparison command returns an expected nonzero exit with the counterexample. To render the committed output folders with Pele 1.9.0, run `node RenderCharts.mjs /path/to/node_modules/pele/dist/pele.js` from this directory.
