def route(task, providers):
    """Choose the best provider name for a task, or ``None``.

    ``task`` keys: ``private``, ``vision``, ``max_cost``, ``min_quality``.
    Each provider mapping has: ``name``, ``local``, ``vision``, ``enabled``,
    ``cost``, ``quality``, ``free_left``.

    A provider is excluded when it is disabled, when the task is private and the
    provider is not local, when the task needs vision and the provider has none,
    when ``cost > max_cost``, when ``quality < min_quality``, or when it is a
    free (``cost == 0``) non-local provider with ``free_left <= 0``.

    Among the remaining providers the lowest ``cost`` wins, then the higher
    ``quality``, then the ascending ``name``.  No network call is made, there is
    no automatic paid fallback and the inputs are not modified.
    """
    private = task["private"]
    needs_vision = task["vision"]
    max_cost = task["max_cost"]
    min_quality = task["min_quality"]

    eligible = []
    for provider in providers:
        if not provider["enabled"]:
            continue
        if private and not provider["local"]:
            continue
        if needs_vision and not provider["vision"]:
            continue
        if provider["cost"] > max_cost:
            continue
        if provider["quality"] < min_quality:
            continue
        # A free, non-local provider without remaining free quota is unusable.
        if provider["cost"] == 0 and not provider["local"] and provider["free_left"] <= 0:
            continue
        eligible.append(provider)

    if not eligible:
        return None

    best = min(
        eligible,
        key=lambda p: (p["cost"], -p["quality"], p["name"]),
    )
    return best["name"]