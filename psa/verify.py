"""Type-check the PSA and verify scenario assertions and native trace verdicts."""

import json
from pathlib import Path
import subprocess
import sys


DIRECTORY = Path(__file__).resolve().parent
SUITES = {
    "payment_tests.l4": (
        "FULFILLED",
        'DEONTIC BREACHED:\n  BREACH\n  BY Customer\n  BECAUSE '
        '"Section 4.2: undisputed balance remained unpaid after the invoice deadline"',
    ),
    "agreement_tests.l4": (),
}


def invoke(compiler, *args):
    completed = subprocess.run(
        [compiler, *args],
        cwd=DIRECTORY,
        capture_output=True,
        text=True,
    )
    if completed.returncode:
        raise RuntimeError(
            f"{' '.join(args)} exited {completed.returncode}\n"
            f"{completed.stdout}\n{completed.stderr}"
        )
    return completed.stdout


def check_result(report, name):
    if not report.get("ok"):
        raise RuntimeError(f"{name} failed\n{report}")
    for diagnostic in report["diagnostics"]:
        if "DiagnosticSeverity_Error" in diagnostic or "DiagnosticSeverity_Warning" in diagnostic:
            raise RuntimeError(f"{name} diagnostic\n{diagnostic}")


def verify(compiler):
    print(invoke(compiler, "--version").strip())
    for source in sorted(DIRECTORY.glob("*.l4")):
        check_result(json.loads(invoke(compiler, "check", source.name, "--json")), source.name)
        print(f"{source.name} type-check passed")

    for suite, expected_traces in SUITES.items():
        report = json.loads(invoke(compiler, "run", suite, "--json"))
        check_result(report, suite)
        assertions = [result for result in report["results"] if result["kind"] == "assertion"]
        expected_count = sum(
            line.startswith("#ASSERT ") for line in (DIRECTORY / suite).read_text().splitlines()
        )
        if not assertions or len(assertions) != expected_count:
            raise RuntimeError(f"{suite} expected {expected_count} assertions, ran {len(assertions)}")
        failures = [result for result in assertions if result.get("value") is not True]
        if failures:
            raise RuntimeError(f"{suite} assertion failures\n{json.dumps(failures, indent=2)}")

        traces = tuple(result["value"] for result in report["results"] if result["kind"] != "assertion")
        if traces != expected_traces:
            raise RuntimeError(f"{suite} unexpected trace verdicts\n{traces}")
        print(f"{suite} passed {len(assertions)} assertions and {len(traces)} traces")
        for verdict in traces:
            print(f"  {verdict.splitlines()[0].rstrip(':')}")


if __name__ == "__main__":
    cli = str(Path(sys.argv[1]).resolve()) if len(sys.argv) > 1 else "l4"
    try:
        verify(cli)
    except (OSError, RuntimeError, ValueError) as error:
        sys.exit(str(error))
