# Scenario tests and results

All dates, amounts and events below are synthetic. The tests exercise the submitted interpretation with those facts.

## Checks actually run

| Check | Result |
| --- | --- |
| Legalese L4 CLI `--version` | 1.7.119, revision `48f25ea` |
| `l4 check FILE --json` for every model and test file | All nine files passed with zero errors and warnings |
| `l4 run payment_tests.l4 --json` before extending the model | 25 assertions passed. Due-day trace fulfilled. Post-deadline trace reported breach by Customer. |
| `l4 run payment_tests.l4 --json` on final model | 34 assertions passed. Both native trace verdicts matched. |
| `l4 run agreement_tests.l4 --json` on final model | 122 assertions passed. |
| `python3 verify.py PATH_TO_L4` on final model | Passed all type checks, all 156 assertions and both trace comparisons. |

IDs match the comments in the [payment suite](payment_tests.l4) and [agreement suite](agreement_tests.l4). The test runner checks the actual assertion values and both trace verdicts in the CLI’s JSON output.

## Invoice, payment and cure

| Case | Expected result and contractual basis | Actual |
| --- | --- | --- |
| P01 Acceptance evidence | A January 2 Deliverable invoice qualifies after a reasonable January 1 determination. It is premature if written January 3 confirmation is required. §4.1(a), §3.1(d), Art. 15. | Pass |
| P02 Arrears and receipt | The last day of December is too early for December arrears under the chosen convention. Receipt on January 1 makes March 2 day 60. §§4.1(b), 4.2. | Pass |
| P03 Ordinary payment and partial dispute | A good-faith dispute of 250 from 1,000 leaves 750 payable. Credits of 300 then 450 by day 60 pay it on time and leave zero outstanding. §4.2. | Pass |
| P04 Entire amount disputed | Zero undisputed amount means no §4.2 payment deadline or §6.4 termination entitlement. §§4.2, 6.4. | Pass |
| P05 Defective notice | A notice received on the invoice due date is premature. A late notice missing the required General Counsel copy does not start cure under the strict reading. Payment can still be missed. §§4.2, 6.4, Art. 12. | Pass |
| P06 Cure on last day | Receipt of notice March 4 makes April 3 day 30. Full payment April 3 is late on the invoice but timely on cure. Supplier cannot terminate affected Services under this notice. §§4.2, 6.4. | Pass |
| P07 Missed cure | With no payment, cure remains open on April 3. On April 4 the model records a miss and allows Supplier to elect termination of affected Services. §6.4. | Pass |
| P08 Late payment after cure | Full payment April 4 is late cure. The master default preserves the right that accrued at expiry. The balance-at-exercise reading permits election while a balance remains after expiry and prevents it after full payment. §6.4. | Pass |
| P09 Schedule conflict | Executed applicable Schedule controls the conflicting issue. The master payment calculator returns review required. §14.13, Exhibit 2. | Pass |
| P10 Native payment timeline | A full-payment event at day 60 fulfills. A clock event at day 61 without payment takes the breach branch. §4.2. | `FULFILLED`. `DEONTIC BREACHED` by Customer. |
| P11 Missing trigger or missing invoice | Unreceived invoice leaves no payment date. An invoice before Acceptance does not start payment. An accepted Deliverable still awaits invoicing when unbilled. Missing an agreed arrears cycle is a miss, and absent a cycle requires review. A good-faith dispute alone leaves other performance duties in force. §§4.1–4.2, 6.4. | Pass |

## Other operative provisions

| Case | Expected result and contractual basis | Actual |
| --- | --- | --- |
| C01 Schedule and subcontracting | Bilateral affiliate Schedule attaches, unsigned one does not. Affiliate use is permitted. Ordinary non-dedicated and nonmaterial purchasing qualifies, whereas dedicated work needs prior written approval. Preamble, §§1.1–1.2, 2.3. | Pass |
| C02 Personnel escalation | Assignment before screening fails. Customer’s adverse background judgment permits immediate reassignment and creates no disclosure duty absent a legal requirement. A personal/family request qualifies for the reassignment exception. Replacement is unavailable through day 14 and available later if unresolved. Charging waits for Customer confirmation. §§2.2, 2.5–2.8. | Pass |
| C03 NDA, noncompete and reports | Personnel with access need an NDA and a copy on request. The six-month anniversary remains restricted. The next day is outside the modeled period. T&M report without resource information fails, and next-month submission is late under the supplied report-cycle deadline. §§2.10–2.12. | Pass |
| C04 Delivery and rejection | January 15 delivery against January 10 date is late. January 20 election makes 850 due February 19 and still pending on the deadline date. Without an election the late-delivery refund has not arisen. Rejection remedy opens after day 30 if not corrected, timely correction blocks it, and terminated plus unusable Deliverables yield 970. Reasonable expectation can support Acceptance without criteria, with written confirmation separately required. §§3.1(a)–(d), 4.1(a), Arts. 12 and 15. | Pass |
| C05 Work rights and warranty | Fallback assignment applies to project IP lacking original vesting. Contractors’ licensed use must serve Customer/affiliate. A defect preventing conformance on day 180 requires no-charge correction and day 181 is outside that window. Electronic repossession is prohibited. §§3.2–3.3, 5.6, 5.9. | Pass |
| C06 Rate and expense calculation | Saturday uses 150 absent authorization and 180 with authorization. 40 hours without consent is permitted, 41 needs advance written consent. No reimbursement for unapproved expense and no charge for Supplier income tax. Fixed fee 100, two units at 150, eligible expenses 20 and chargeable tax 10 total 430. §§1.1, 4.3–4.5. | Pass |
| C07 Accounting and audit amounts | Three years from February 29, 2024 ends February 28, 2027 under anniversary clamping. Audit overpayment of 140 is due January 31 and missed. Adjusted 100/1,000 meets the 10% threshold while 99/1,000 does not. A separate January 10 audit cost invoice is due February 9, and February 10 payment is late. §4.6(a)–(c). | Pass |
| C08 Termination, excuse and wind-down | Master end advances the incorporated Schedule end. Customer election for Supplier breach fails on day 30, succeeds after day 30 with uncured breach and fails with timely cure. Convenience allows 30 days’ notice and rejects 29. Customer-caused nonperformance is excused only when both notice and efforts requirements hold. Earned balance is 400, refund is 150, early wind-down applies, and rates produce 240 or separately agreed 175. §§6.1–6.3, 6.5–6.7, Art. 12. | Pass |
| C09 Data exceptions and incident | Public-domain predicate excludes ordinary information but leaves Sensitive Data protected. Consent without a signed sensitive-data flow-down fails for contractor access. Qualifying incident triggers practicable notice. Legally prohibited pre-notice excuses that step for ordinary compelled disclosure. Omitted required pre-notice fails. Compelled Sensitive Data without §7.5 protection goes to review. §§7.1–7.5, 7.9, Art. 15. | Pass |
| C10 Retention, disposal and access | Mandatory retention keeps copy under confidentiality. In-term request changes result under the two disposal readings. Discloser may seek an injunction. Ordinary security audit at 10 days’ notice qualifies, five days fails, and a data-protection investigation qualifies without advance notice. §§7.6, 7.8, 7.10. | Pass |
| C11 Indemnity and defense | Actual material prejudice is a limited relief flag. A formal response due January 20 makes January 10 the election cutoff. Timely affirmative election gives control, late election gives fallback and a demand triggers reimbursement. Cutoff before Claim notice is flagged. A binding settlement without written approval fails. §§8.1–8.3, Art. 12. | Pass |
| C12 IP and damages | Equivalent replacement is next after unavailable use rights and completed efforts. Unavailable options plus advice allow surrender. Eligible 150 amortization reduces 1,000 to 850 except for knowing/willful infringement. A confidentiality breach escapes the category bar but can still be barred as unforeseeable breach damage. §8.5, Art. 9. | Pass |
| C13 Insurance | E&O aggregate minimum is 5M and workers compensation limit is statutory. Umbrella 4M occurrence/aggregate passes with other criteria met, 3,999,999 aggregate fails. The change notice lead time qualifies at 30 days, and the shorter notice fails. Art. 10, Exhibit 1. | Pass |
| C14 Assignment, notice and amendment | Affiliate transfer by Customer is allowed. Nonconsensual Supplier transfer is void. Address change uses actual receipt. An avoidable event defeats force majeure. Electronic amendment requires prior non-electronic Customer agreement and bilateral authorized signature. Controlling amendment and unresolved scope have distinct results. Arts. 11–13, §§14.2, 14.13. | Pass |
| C15 General terms | Disallowed forum and barred defense flagged. Delay alone does not waive, remedies are cumulative absent express exclusivity, invalid part is severed, and named surviving duty continues. Unapproved publicity and Supplier binding Customer fail. §6.8, §§14.3–14.8, 14.10, 14.12. | Pass |
| C16 Warranty and export | Execution renews assurances. Acceptance day is inside the warranty period. The pre-acceptance day is outside it. The named TSR destination prohibition applies to covered exports and does not apply when TSR does not govern. Covered encryption triggers prompt written disclosure. Art. 5, including §§5.6 and 5.10(b)–(c). | Pass |

See the [clause map](clause-map.md#interpretation-choices-and-open-inputs) for identified ambiguities and case inputs. A passing case establishes what the L4 model returns for that case.
