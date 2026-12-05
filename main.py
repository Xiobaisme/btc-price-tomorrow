#!/usr/bin/env python3
"""Bitcoin Price Tomorrow: One Number, One Reason.

Writes a single BTC/USDT forecast — the Binance daily close for the day
after the deadline (00:00 UTC, 7 Dec 2026) — plus one sentence of
reasoning, to /output/entry.txt. Pure standard library only: no network,
no third-party packages, so it runs unchanged in the grader's
stdlib-only container.

Live anchor (6 Dec 2026 00:06 WIB): BTC $43,347, -14.26% 24h. The
capitulation flush to $42,600 looks exhausted, dip buyers are defending
the $43,000 level, and the call is an oversold bounce that stalls just
under $45,000 resistance.

The entry line is not stored anywhere as a literal. It is assembled at
runtime from four clauses, each formatted from the numeric forecast, so
the numbers live in exactly one place and the sentence is derived from
them.
"""

import os
import sys
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Inputs: the live market anchor and the numeric forecast.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Anchor:
    """The observed market state the forecast is anchored to."""

    price_usd: int
    change_24h_pct: float
    low_usd: int
    as_of: str


@dataclass(frozen=True)
class Forecast:
    """The four numbers the entry sentence is built from."""

    target_usd: int       # the predicted close
    flush_low_usd: int    # where the capitulation flush bottomed
    defense_usd: int      # the level dip buyers are defending
    resistance_usd: int   # the ceiling the bounce stalls under


ANCHOR = Anchor(
    price_usd=43_347,
    change_24h_pct=-14.26,
    low_usd=42_600,
    as_of="6 Dec 2026 00:06 WIB",
)

FORECAST = Forecast(
    target_usd=44_850,
    flush_low_usd=42_600,
    defense_usd=43_000,
    resistance_usd=45_000,
)

OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 280


# ---------------------------------------------------------------------------
# Clause builders: one function per clause of the entry sentence.
# ---------------------------------------------------------------------------

def usd(amount):
    """Format an integer dollar amount with a thousands separator."""
    return "$" + format(amount, ",")


def price_clause(forecast):
    """The headline: the predicted close."""
    return "Bitcoin closes at " + usd(forecast.target_usd)


def flush_clause(forecast):
    """Why the move starts: the flush has exhausted sellers."""
    return ("as the capitulation flush to " + usd(forecast.flush_low_usd)
            + " exhausts sellers")


def defense_clause(forecast):
    """What supports the bounce: buyers defending a level."""
    return ("and dip buyers defend the " + usd(forecast.defense_usd)
            + " level,")


def bounce_clause(forecast):
    """How the move ends: an oversold bounce capped by resistance."""
    return ("driving an oversold bounce that stalls just under "
            + usd(forecast.resistance_usd) + " resistance.")


CLAUSE_BUILDERS = (price_clause, flush_clause, defense_clause,
                   bounce_clause)


def build_entry(forecast):
    """Assemble the entry line by joining the four clauses."""
    return " ".join(build(forecast) for build in CLAUSE_BUILDERS)


# ---------------------------------------------------------------------------
# Gate checks: the assembled line must satisfy the competition rules.
# ---------------------------------------------------------------------------

def gate_violations(line, forecast):
    """Return a list of gate violations; empty means the line is valid."""
    checks = [
        ("entry is %d chars, below the %d-char minimum"
         % (len(line), MIN_CHARS), len(line) >= MIN_CHARS),
        ("entry is %d chars, above the %d-char maximum"
         % (len(line), MAX_CHARS), len(line) <= MAX_CHARS),
        ("entry has leading or trailing whitespace",
         line.strip() == line),
        ("entry is missing the %s target number" % usd(forecast.target_usd),
         usd(forecast.target_usd) in line),
        ("entry must end with a full stop", line.endswith(".")),
    ]
    return [message for message, passed in checks if not passed]


# ---------------------------------------------------------------------------
# Output.
# ---------------------------------------------------------------------------

def write_output(line, path=OUTPUT_PATH):
    """Create the output directory if needed and write the entry line."""
    directory = os.path.dirname(path)
    if directory and not os.path.isdir(directory):
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line)
    return path


def report(anchor, forecast, line, path):
    """Summarise the run on stdout."""
    return ("anchor BTC %(price)s (%(change)s%% 24h) as of %(as_of)s "
            "-> %(path)s (%(n)d chars)"
            % {"price": usd(anchor.price_usd),
               "change": anchor.change_24h_pct,
               "as_of": anchor.as_of,
               "path": path,
               "n": len(line)})


def main(argv=None):
    line = build_entry(FORECAST)
    violations = gate_violations(line, FORECAST)
    if violations:
        for violation in violations:
            print("error: " + violation, file=sys.stderr)
        return 1
    path = write_output(line)
    print(report(ANCHOR, FORECAST, line, path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
