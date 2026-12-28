"""Check the PSA statechart invariants and replay results through the L4 evaluator."""

import argparse
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from statecharts.payment_replay import generate, read_snapshots
from verify import DIRECTORY, check_assertions, invoke


CHARTS = DIRECTORY / "statecharts"
SAFETY_VIOLATION = 12  # TLC's exit code for an invariant broken in a reachable state.


def run_tlc(java, jar, scratch, module, config):
    return subprocess.run(
        [
            java, "-XX:+UseParallelGC", "-cp", str(jar), "tlc2.TLC",
            "-workers", "1", "-fp", "0", "-lncheck", "final",
            "-metadir", str(scratch / f"states-{config}"),
            "-config", f"{config}.cfg", f"{module}.tla",
        ],
        cwd=scratch,
        capture_output=True,
        text=True,
        timeout=90,
    )


def require_complete(result, name):
    match = re.search(r"(\d+) distinct states found, 0 states left on queue\.", result.stdout)
    if result.returncode or match is None or int(match[1]) == 0:
        raise RuntimeError(f"{name}: TLC did not complete\n{result.stdout}{result.stderr}")
    return int(match[1])


def check_l4_replay(compiler, source):
    report = json.loads(invoke(compiler, "run", str(source), "--json"))
    passed = check_assertions(report, source)
    print(f"{source.name}: {passed} L4 assertions passed")


def verify_statecharts(java, jar, compiler):
    with TemporaryDirectory(prefix="psa-statecharts-") as directory:
        scratch = Path(directory)
        for pattern in ("*.tla", "*.cfg", "ScheduleReplay.l4"):
            for source in CHARTS.glob(pattern):
                shutil.copyfile(source, scratch / source.name)
        for source in DIRECTORY.glob("psa_*.l4"):
            shutil.copyfile(source, scratch / source.name)

        # Export snapshots in the same run that checks the normal payment invariants.
        payment_config = (scratch / "PSAPayment.cfg").read_text()
        (scratch / "PSAPaymentReplay.cfg").write_text(
            payment_config + "\nINVARIANT ReplaySnapshot\n"
        )
        payment = run_tlc(java, jar, scratch, "PSAPaymentReplay", "PSAPaymentReplay")
        payment_count = require_complete(payment, "Payment")
        snapshots = read_snapshots(payment.stdout)
        if len(snapshots) != payment_count:
            raise RuntimeError(f"Exported {len(snapshots)} of {payment_count} reachable payment states")
        print(f"Payment: invariants and deadlock check passed across {payment_count} states")

        schedule = run_tlc(java, jar, scratch, "PSASchedule", "PSASchedule")
        schedule_count = require_complete(schedule, "Schedule")
        print(f"Schedule: invariants and deadlock check passed across {schedule_count} states")

        comparison = run_tlc(java, jar, scratch, "PSAPayment", "PSAReadings")
        violation = "Error: Invariant ReadingsAlwaysAgree is violated."
        if comparison.returncode != SAFETY_VIOLATION or violation not in comparison.stdout.splitlines():
            raise RuntimeError(
                "TLC did not produce the expected disagreement counterexample\n"
                f"{comparison.stdout}{comparison.stderr}"
            )
        print("Comparison: TLC found the expected counterexample to ReadingsAlwaysAgree")

        replay = scratch / "PaymentReplay.l4"
        replay.write_text(generate(snapshots), encoding="utf-8")
        check_l4_replay(compiler, replay)
        check_l4_replay(compiler, scratch / "ScheduleReplay.l4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tlc", required=True, type=lambda path: Path(path).resolve())
    parser.add_argument("--l4", default="l4")
    parser.add_argument("--java", default="java")
    arguments = parser.parse_args()
    try:
        verify_statecharts(arguments.java, arguments.tlc, arguments.l4)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
