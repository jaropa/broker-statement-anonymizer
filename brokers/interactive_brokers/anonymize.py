#!/usr/bin/env python3
"""
Anonymizer for Interactive Brokers HTML Activity Statements.

Replaces personally identifiable information (PII) while preserving
all financial data needed for tax calculation (trades, dividends,
interest, ISINs, symbols, dates, quantities, prices, commissions).

Anonymized fields:
  - Account IDs (U\d+) -> deterministic aliases (UANON0001, UANON0002, ...)
  - Account holder name -> "Anonim"
  - Account alias -> "ANON"

Usage:
  python anonymize.py input.htm -o output.htm
  python anonymize.py input.htm                  # prints to stdout
"""

import argparse
import re
import sys


def build_account_map(html: str) -> dict[str, str]:
    """Find all unique IB account IDs and assign deterministic aliases."""
    accounts = sorted(set(re.findall(r"U\d{5,}", html)))
    return {acc: f"UANON{i + 1:04d}" for i, acc in enumerate(accounts)}


def extract_holder_name(html: str) -> str | None:
    """Extract the account holder name from the Account Information table.

    Looks for: <td>Name</td>\n<td>Jan Kowalski</td>
    """
    match = re.search(
        r"<td>\s*Name\s*</td>\s*<td>([^<]+)</td>",
        html,
        re.IGNORECASE,
    )
    return match.group(1).strip() if match else None


def extract_account_alias(html: str) -> str | None:
    """Extract the account alias from the Account Information table.

    Looks for: <td>Account Alias</td>\n<td>PP_GBP</td>
    """
    match = re.search(
        r"<td>\s*Account Alias\s*</td>\s*<td>([^<]+)</td>",
        html,
        re.IGNORECASE,
    )
    return match.group(1).strip() if match else None


def anonymize(html: str) -> str:
    """Anonymize an Interactive Brokers HTML Activity Statement.

    Returns the anonymized HTML string.
    """
    account_map = build_account_map(html)
    holder_name = extract_holder_name(html)
    account_alias = extract_account_alias(html)

    result = html

    # 1. Replace account holder name (before account IDs, as name may appear
    #    in contexts where we need exact matching)
    if holder_name:
        result = result.replace(holder_name, "Anonim")

    # 2. Replace account alias
    if account_alias:
        # Only replace in the Account Information table cell to avoid
        # false positives if the alias string appears elsewhere
        result = result.replace(
            f"<td>{account_alias}</td>",
            "<td>ANON</td>",
        )

    # 3. Replace all account IDs consistently
    #    Sort by length descending to avoid partial replacements
    #    (e.g. U1234 matching inside U12345678)
    for original, alias in sorted(
        account_map.items(), key=lambda x: len(x[0]), reverse=True
    ):
        result = result.replace(original, alias)

    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Anonymize Interactive Brokers HTML Activity Statements.",
    )
    parser.add_argument(
        "input",
        help="Path to the IB HTML statement file",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output file path (default: stdout)",
        default=None,
    )

    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as f:
        html = f.read()

    result = anonymize(html)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"Anonymized statement saved to: {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
