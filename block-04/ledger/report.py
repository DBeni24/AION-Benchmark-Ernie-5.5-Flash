"""Monthly gross cost aggregation for the ledger package.

Public entry point: :func:`summarize`.
"""

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# Keys every row must provide.
_REQUIRED_KEYS = ("id", "timestamp", "provider", "net_huf", "status")

# Only these statuses contribute to the totals. ``cancelled`` never counts.
_COUNTED_STATUSES = frozenset(("success", "failed"))

# Strict ISO calendar date: YYYY-MM-DD.
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

_CENT = Decimal("0.01")


def _to_decimal(value):
    """Return ``value`` as a finite :class:`Decimal` or raise ``ValueError``."""
    # ``Decimal`` is returned untouched; ``bool`` is rejected explicitly because
    # it is an ``int`` subclass but not a meaningful amount.
    if isinstance(value, Decimal):
        result = value
    elif isinstance(value, bool):
        raise ValueError("invalid net_huf")
    elif isinstance(value, int):
        result = Decimal(value)
    elif isinstance(value, float):
        # Convert through ``str`` to avoid binary floating point noise.
        result = Decimal(str(value))
    elif isinstance(value, str):
        try:
            result = Decimal(value)
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("invalid net_huf")
    else:
        raise ValueError("invalid net_huf")

    if not result.is_finite():
        raise ValueError("invalid net_huf")
    return result


def _parse_date(value):
    """Validate an ISO ``YYYY-MM-DD`` string and return it unchanged."""
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise ValueError("invalid timestamp")
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        raise ValueError("invalid timestamp")
    return value


def _parse_vat(vat):
    if isinstance(vat, bool):
        raise ValueError("invalid vat")
    try:
        vat_d = vat if isinstance(vat, Decimal) else Decimal(str(vat))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("invalid vat")
    if not vat_d.is_finite() or vat_d < 0:
        raise ValueError("invalid vat")
    return vat_d


def summarize(rows, month, vat=0.27):
    """Aggregate net costs per provider into gross HUF for a single month.

    ``rows`` is an iterable of mappings with ``id``, ``timestamp`` (ISO
    ``YYYY-MM-DD``), ``provider``, ``net_huf`` and ``status`` keys.  Only rows
    whose timestamp falls in ``month`` (``YYYY-MM``) and whose status is
    ``success`` or ``failed`` contribute.  For a repeated ``id`` only the first
    occurrence is considered.  ``cancelled`` rows never count.

    The per-provider gross amount (``net * (1 + vat)``) is rounded to two
    decimals with :data:`decimal.ROUND_HALF_UP`.  An empty input yields an
    empty ``dict``.  Invalid data raises :class:`ValueError`.
    """
    vat_d = _parse_vat(vat)

    totals = {}
    seen_ids = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("invalid row")
        for key in _REQUIRED_KEYS:
            if key not in row:
                raise ValueError("missing key: %s" % key)

        # Validate every row, even duplicates and out-of-month rows.
        timestamp = _parse_date(row["timestamp"])
        net = _to_decimal(row["net_huf"])
        if net < 0:
            raise ValueError("negative net_huf")

        row_id = row["id"]
        if row_id in seen_ids:
            continue
        seen_ids.add(row_id)

        if timestamp[:7] != month:
            continue
        if row["status"] not in _COUNTED_STATUSES:
            continue

        provider = row["provider"]
        totals[provider] = totals.get(provider, Decimal(0)) + net

    factor = Decimal(1) + vat_d
    result = {}
    for provider, net_total in totals.items():
        gross = (net_total * factor).quantize(_CENT, rounding=ROUND_HALF_UP)
        result[provider] = gross
    return result