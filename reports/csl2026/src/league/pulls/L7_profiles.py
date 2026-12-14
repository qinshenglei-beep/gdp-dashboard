# PROFILE_PULL_L7 : ad-hoc pull of published player_iteration_profile_scores for the report's position lists
LISTS = {"CB":[[1885,15409],[15234,50715],[1882,103301],[15235,113882],[15235,16349],[1881,30068],[10046,50421],[6278,149461],[1881,6674],[1882,50327],[3513,38119],[15234,342191],[3514,135634],[1885,44119],[10047,50503],[1889,50412],[1881,206774],[1890,50500],[1889,40848],[15235,11221]],"FB":[[1881,249837],[15234,50313],[1884,177487],[1890,45592],[1882,177447],[10047,247857],[1882,79468],[1882,50327],[1881,32106],[1890,82148],[3513,115510],[10046,50558],[1884,31637],[15235,82172],[10046,16652],[3513,115519],[6279,50428],[10047,115456],[15234,103244],[1889,110170]],"CM":[[1882,11072],[1882,50698],[1889,15803],[15234,55408],[1890,50549],[1890,16466],[2938,82988],[1885,50382],[10047,67438],[1884,202983],[10046,50778],[6279,22238],[1881,39331],[1884,50277],[6279,3821],[1885,50343],[6278,50256],[15235,333897],[15235,1982],[15235,333893]],"OM":[[1884,39286],[2938,14943],[1882,11072],[10046,66405],[1884,5125],[10046,9257],[15234,115275],[2938,37543],[1890,5299],[10047,264],[15235,78777],[3514,33585],[1885,11357],[3513,115462],[3513,50346],[3513,11317],[1882,30205],[1890,50559],[10046,338903],[1881,57815]],"ST":[[3513,115509],[1882,16774],[3514,45130],[6279,5434],[1885,11165],[2938,177496],[1881,57079],[1884,66626],[1882,52077],[10047,3181]],"GK":[[1884,16666],[3514,50520],[1882,50319],[5056,50563],[15235,333894],[1881,16555],[15234,50350],[6278,207701],[1884,201533],[1890,67579],[1889,177501],[10047,66408],[10046,50444],[10047,50540],[2938,82991],[3513,50336],[6279,177448],[1885,50370],[15234,31782],[3514,93806],[10046,50283]]}
GROUP = {"CB": {"CENTRAL_DEFENDER"}, "FB": {"RIGHT_WINGBACK_DEFENDER", "LEFT_WINGBACK_DEFENDER"},
         "CM": {"DEFENSE_MIDFIELD", "CENTRAL_MIDFIELD"}, "OM": {"ATTACKING_MIDFIELD", "RIGHT_WINGER", "LEFT_WINGER"},
         "ST": {"CENTER_FORWARD"}, "GK": {"GOALKEEPER"}}
prof = load("player_profiles")
pset = prof.groupby("profile")["positions"].first().apply(lambda s: set(s)).to_dict()
ps = load("player_iteration_profile_scores", where={"iterationId": 1915})
labels = {}
for p in pset:
    lab = {}
    for lg in ["en", "de"]:
        try:
            lab[lg] = metric_label(p, lang=lg)
        except Exception as e:
            lab[lg] = None
    labels[p] = lab
out = {}
for g, prs in LISTS.items():
    rel = sorted(p for p, s in pset.items() if s & GROUP[g])
    rows = []
    for sq, pid in prs:
        sub = ps[(ps["squadId"] == sq) & (ps["playerId"] == pid)]
        sc = {}
        for p in rel:
            v = sub[p].dropna()
            assert len(v) <= 1, (g, sq, pid, p)
            if len(v): sc[p] = float(v.iloc[0])
        ms = {r["positions"]: float(r["matchShare"]) for _, r in sub.iterrows()}
        rows.append({"sq": sq, "id": pid, "scores": sc, "setShare": ms})
    out[g] = {"profiles": rel, "rows": rows}
result = {"iterationId": 1915, "labels": labels, "positions": {p: sorted(s) for p, s in pset.items()}, "lists": out}