from time import perf_counter


def _key(item: dict) -> tuple[str, int]:
    return item.get("document_id", ""), item.get("chunk_id", -1)


def precision_at_k(results: list[dict], relevant_ids: set[tuple[str, int]], k: int) -> float:
    if k <= 0:
        raise ValueError("k must be positive")
    return sum(_key(item) in relevant_ids for item in results[:k]) / k


def recall_at_k(results: list[dict], relevant_ids: set[tuple[str, int]], k: int) -> float:
    if not relevant_ids:
        return 0.0
    retrieved = {_key(item) for item in results[:k]}
    return len(retrieved & relevant_ids) / len(relevant_ids)


def mean_reciprocal_rank(results: list[dict], relevant_ids: set[tuple[str, int]]) -> float:
    for rank, item in enumerate(results, 1):
        if _key(item) in relevant_ids:
            return 1 / rank
    return 0.0


def timed(callable_, *args, **kwargs):
    started = perf_counter()
    value = callable_(*args, **kwargs)
    return value, (perf_counter() - started) * 1000
