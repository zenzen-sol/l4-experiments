# Master Professional Services Agreement in L4

This project models the **2012_01_22 PSA (MS Word format).doc** form. The party names, effective date, addresses, signatures, and Exhibit 2 Schedule terms are blank. Exhibit 1 contains an insurance table. Exhibit 3 has a heading and no NDA text. The source document was read locally and is unchanged. Its SHA-256 fingerprint is `99845a87da8c7062a2ca40e1879633c50aa9fe4d2f1074a982078d2c14102211`.

- [Clause-to-rule map and interpretation choices](clause-map.md)
- [Scenario expectations and actual results](scenario-results.md)
- [Statecharts, TLA+ models, and L4 replay checks](statecharts/README.md)

## Run the model

With the Legalese `l4` CLI on your PATH, run from this directory:

```sh
python3 verify.py
```

The verifier checks each L4 file, runs both test files, requires every assertion to pass, and checks the two native payment trace verdicts. To use an extracted CLI binary, pass its path as the first argument. You can also inspect a suite directly with `l4 run payment_tests.l4` or `l4 run agreement_tests.l4`.

The tested CLI was Legalese L4 **1.7.119**, revision `48f25ea`, extracted from the publisher’s macOS ARM64 VS Code extension into a temporary directory. The project uses built-in libraries `daydate` and `prelude` and runs locally. [L4 release](https://github.com/legalese/l4-ide/releases/tag/l4-ide-build-119) · [L4 CLI](https://legalese.com/l4/tutorials/getting-started/l4-cli) · [Testing L4 rules](https://legalese.com/l4/tutorials/getting-started/testing-your-rules)

## Apply the rules to a case

1. Identify the executed Schedule, its signing Customer entity, attached terms, and any binding amendments. Use `amendment supplement or modification binds under Master` and `controlling terms for issue` to select the rule source per issue. The invoice assessment returns `ReviewRequired` for non-master or unresolved terms. The remaining functions evaluate the master terms and take resolved Schedule facts, such as dates, rates, and criteria, as inputs. Apply a controlling Schedule or amendment separately wherever it changes those rules. Establish the agreement and Schedule term, including any relevant survival, before applying a duty.
2. Supply facts for **one identified invoice, person, Deliverable, Schedule, claim, copy of data, or insurance policy** as appropriate. Keep each Schedule’s parties, events and money separate. Use one currency and unit of account per assessment. Use nonnegative amounts. Avoid double counting the same payment, audit overpayment, fee, or refund across rules. Where a fact is disputed or unverified, run the plausible inputs or leave that issue open.
3. Start with [the payment tests](payment_tests.l4). To use case facts, copy a fixture and update its inputs. To evaluate acceptance, use `invoice acceptance date` with the applicable reading and pass that result to `DeliverableCharge`. Model every credit toward the undisputed amount as one dated entry. Provide an Article 12 notice and the evidence it identifies the specific default. Set `postCureReading` to `UseMasterDefault` to apply the reading that the right accrues at expiry. Select `BalanceRequiredAtExercise` to test the effect of requiring a continuing balance. Read the due date, payment status, cure deadline, and termination permission independently.
4. Evaluate the remaining issues in the relevant module. A right to elect a remedy is distinct from exercising it. An amount reported as due or refundable may have a separate notice, invoice, demand, or deadline requirement.

| Module | Entry points and subject |
| --- | --- |
| [psa_core.l4](psa_core.l4) | Controlling terms, formal notice, shared calendar and evidence helpers |
| [psa_payment.l4](psa_payment.l4) | Invoice eligibility and cadence, undisputed balance, payment deadline, cure and Supplier termination permission |
| [psa_commercial.l4](psa_commercial.l4) | Delivery and rejection, billing and audit, term, Customer termination and closeout |
| [psa_services.l4](psa_services.l4) | Schedule and affiliate scope, staffing, project IP, warranties and covenants |
| [psa_data.l4](psa_data.l4) | Confidentiality, sensitive data, incident and disposition duties, audit access |
| [psa_risk.l4](psa_risk.l4) | Claims and defense control, IP remedies, damages filters, and insurance |
| [psa_agreement.l4](psa_agreement.l4) | Assignment, force majeure, amendment, remedies, and other contract-wide rules |

A `MAYBE DATE` is `JUST date` for a dated event or `NOTHING` for an absent event or unavailable date. Distinguish absence from missing evidence in your case notes. A `Pending` dated duty is open through the displayed due date. `Missed` means nonperformance after the deadline and `PerformedLate` records eventual performance without erasing the miss. For a qualitative duty, `PerformedOnTime` means the supplied evidence satisfies the duty and `ReviewRequired` means its satisfaction needs review. Booleans for permissions and qualitative predicates operate on the facts supplied. The scenario results show model behavior under synthetic inputs.
