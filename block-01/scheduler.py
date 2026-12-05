def pick(jobs, available, remaining):
    """Return the id of the job to run, or ``None``.

    A job is eligible when ``available`` is true, its ``state`` is ``queued``,
    its ``cost`` is a non-negative integer and it fits within ``remaining``
    (``cost <= remaining``).  Among eligible jobs the highest ``priority`` wins;
    ties are resolved by input order (the first such job).  The input is not
    modified.
    """
    if not available:
        return None

    eligible = []
    for job in jobs:
        state = job.get("state")
        cost = job.get("cost")
        if state != "queued":
            continue
        # ``bool`` is an ``int`` subclass but is not a meaningful cost.
        if isinstance(cost, bool) or not isinstance(cost, int):
            continue
        if cost < 0:
            continue
        if cost > remaining:
            continue
        eligible.append(job)

    if not eligible:
        return None

    # ``max`` returns the first maximal element, so equal priorities keep the
    # original input order.
    best = max(eligible, key=lambda job: job["priority"])
    return best["id"]