"""CSV export for the ledger package.

Public entry point: :func:`to_csv`.
"""

import csv
import io
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

_CENT = Decimal("0.01")


def _format_amount(value):
    """Render ``value`` with exactly two decimals (ROUND_HALF_UP)."""
    if isinstance(value, Decimal):
        amount = value
    else:
        try:
            amount = Decimal(str(value))
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("invalid amount")
    if not amount.is_finite():
        raise ValueError("invalid amount")
    return format(amount.quantize(_CENT, rounding=ROUND_HALF_UP), "f")


def to_csv(summary):
    """Serialise a ``provider -> gross_huf`` mapping to CSV text.

    The header is ``provider,gross_huf``; data rows are sorted by provider name
    in ascending order, amounts use two decimals, standard CSV quoting applies
    and lines end with ``LF`` (``\\n``).
    """
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["provider", "gross_huf"])
    for provider in sorted(summary.keys()):
        writer.writerow([provider, _format_amount(summary[provider])])
    return out.getvalue()