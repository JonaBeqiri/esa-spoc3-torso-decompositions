"""Fast vertex elimination on plain adjacency sets.

networkx graph copies and edge insertions are slow; these helpers work on
a dict of Python sets instead, which gives identical results many times
faster.
"""

# The challenge guarantees, and scores against, a full width of at most 500.
WIDTH_LIMIT = 500


def adjacency(graph):
    """Return a cached {vertex: set(neighbors)} view of a networkx graph.

    The cache lives in graph.graph and is rebuilt if the graph's node or
    edge count changes.
    """

    key = (graph.number_of_nodes(), graph.number_of_edges())
    cached = graph.graph.get("_adjacency")

    if cached is None or cached[0] != key:
        adj = {v: set(graph.adj[v]) for v in graph.nodes()}
        graph.graph["_adjacency"] = (key, adj)
        return adj

    return cached[1]


def elimination_widths(graph, permutation, limit=None):
    """Out-degree of each vertex when eliminated in permutation order.

    widths[i] is the number of neighbors permutation[i] still has when it
    is eliminated (including fill-in edges), i.e. its out-degree in the
    oriented, filled graph.

    If limit is given and some width exceeds it, None is returned at once
    (the rest of the elimination is skipped).
    """

    adj = {v: set(nbrs) for v, nbrs in adjacency(graph).items()}
    widths = []

    for vertex in permutation:

        neighbors = adj.pop(vertex)
        widths.append(len(neighbors))

        if limit is not None and len(neighbors) > limit:
            return None

        if len(neighbors) == len(adj):
            # The vertex touches every remaining vertex, so its fill-in
            # turns the rest into a clique: whatever their order, the
            # remaining widths are r-1, r-2, ..., 0.
            widths.extend(range(len(adj) - 1, -1, -1))
            return widths

        for u in neighbors:
            nbrs_u = adj[u]
            nbrs_u.discard(vertex)
            nbrs_u.update(neighbors)
            nbrs_u.discard(u)

    return widths


def min_degree_order(graph, rng=None):
    """Minimum-degree elimination order.

    Without rng, ties are broken by smallest vertex id. With rng, a tie is
    broken by rng.choice over the tied vertices in graph node order (the
    same choice the original networkx-based randomized greedy made).
    """

    adj = {v: set(nbrs) for v, nbrs in adjacency(graph).items()}
    order_index = {v: i for i, v in enumerate(graph.nodes())}

    buckets = {}
    degree = {}

    for v, nbrs in adj.items():
        d = len(nbrs)
        degree[v] = d
        buckets.setdefault(d, set()).add(v)

    min_deg = min(buckets) if buckets else 0
    permutation = []

    while adj:

        while not buckets.get(min_deg):
            min_deg += 1

        candidates = buckets[min_deg]

        if rng is None:
            vertex = min(candidates)
        else:
            vertex = rng.choice(
                sorted(candidates, key=order_index.__getitem__)
            )

        candidates.discard(vertex)
        del degree[vertex]

        neighbors = adj.pop(vertex)
        permutation.append(vertex)

        if len(neighbors) == len(adj):
            # The rest becomes a clique: every remaining vertex has the
            # same degree from now on, so only the tie-break decides.
            permutation.extend(_clique_order(adj, order_index, rng))
            return permutation

        for u in neighbors:
            nbrs_u = adj[u]
            nbrs_u.discard(vertex)
            nbrs_u.update(neighbors)
            nbrs_u.discard(u)

            old, new = degree[u], len(nbrs_u)
            if old != new:
                buckets[old].discard(u)
                buckets.setdefault(new, set()).add(u)
                degree[u] = new

        # A neighbor's degree can drop by at most one below min_deg.
        min_deg = max(0, min_deg - 1)

    return permutation


def _clique_order(adj, order_index, rng):
    """Order the vertices of a clique the way min_degree_order would."""

    if rng is None:
        return sorted(adj)

    remaining = sorted(adj, key=order_index.__getitem__)
    order = []

    while remaining:
        vertex = rng.choice(remaining)
        remaining.remove(vertex)
        order.append(vertex)

    return order
