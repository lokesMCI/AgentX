exec(open('p1c_pairs.py').read().split("for n, m in")[0])
for n, m in [(6, 7), (6, 8), (7, 9), (8, 10)]:
    seen = {}
    for r in range(4000):
        G = nx.gnm_random_graph(n, m, directed=True, seed=int(rng.integers(1e9)))
        if not nx.is_weakly_connected(G): continue
        seen.setdefault(fp(n, list(G.edges()), 1, eps=0.5), []).append(G)
    coll = sep2 = sep2V = 0; ex=None
    for h, L in seen.items():
        reps = []
        for G in L:
            if not any(nx.is_isomorphic(G, R) for R in reps): reps.append(G)
        for i in range(len(reps)):
            for j in range(i + 1, len(reps)):
                coll += 1; a, b = list(reps[i].edges()), list(reps[j].edges())
                s = fp(n, a, 2, eps=0.5) != fp(n, b, 2, eps=0.5); sep2 += s
                sep2V += fp(n, a, 2, 1.0, eps=0.5) != fp(n, b, 2, 1.0, eps=0.5)
                if ex is None: ex=(a,b)
    print(f"[net-flow potential] n={n} m={m}: classes={len(seen)}; non-iso pairs identical 1-walker fp={coll}; 2-walker V=0 separates {sep2}; V=1 separates {sep2V}; ex {ex}")
