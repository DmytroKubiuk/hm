import os, random, json, time, multiprocessing as mp
from Crypto.Hash import RIPEMD160

N, P = 16, 6
H = lambda x: int.from_bytes(RIPEMD160.new(x).digest(), "big") & (2**N - 1)
R = lambda s, y: s + y.to_bytes(2, "big")
step = lambda s, y: H(R(s, y))

def build(args):
    K, L, s, seed = args
    rng = random.Random(seed)
    t = {}
    for _ in range(K):
        x = x0 = rng.randrange(2**N)
        for _ in range(L):
            x = step(s, x)
        t.setdefault(x, x0)
    return t

def table(K, L, s):
    chunks = [(K // P + (i < K % P), L, s, random.randrange(10**9)) for i in range(P)]
    t = {}
    with mp.Pool(P) as pool:
        for d in pool.map(build, chunks):
            t.update({k: v for k, v in d.items() if k not in t})
    return t

def search(y0, L, salts, tables):
    ys, att = list(y0), 0

    for j in range(L):
        for i, tb in enumerate(tables):
            att += 1
            if ys[i] in tb:
                x = tb[ys[i]]
                for _ in range(L - j):
                    if step(salts[i], x) == y0[0]:
                        return True, R(salts[i], x), att
                    x = step(salts[i], x)
        ys = [step(salts[i], ys[i])
              for i in range(len(ys))]
    return False, None, att

def trials(args):
    n, L, salts, tables, seed = args
    rng = random.Random(seed)
    succ = att = 0
    for _ in range(n):
        y = H(rng.randbytes(32))
        ok, _, a = search([y] * len(tables), L, salts, tables)
        succ += ok; att += a
    return succ, att

def experiment(K, L, t_tables, N_trials):
    salts = [os.urandom(14) for _ in range(t_tables)]
    tabs = [table(K // t_tables, L, s) for s in salts]
    chunks = [(N_trials // P + (i < N_trials % P), L, salts, tabs, random.randrange(10**9)) for i in range(P)]
    with mp.Pool(P) as pool:
        res = pool.map(trials, chunks)
    succ, att = map(sum, zip(*res))
    return succ / N_trials, att / N_trials

if __name__ == "__main__":
    Ks, Ls, NT = [2**10, 2**12, 2**14], [2**5, 2**6, 2**7], 10000
    for part, (kk, t_tab) in enumerate([(Ks, 1), ([2**8, 2**10, 2**12], 4)], 1):
        res = {}
        for K in kk:
            for L in Ls:
                t0 = time.time()
                p, a = experiment(K, L, t_tab, NT)
                print(f"part{part} K=2^{K.bit_length()-1} L=2^{L.bit_length()-1} P={p:.4f}  time={time.time()-t0:.1f}s")
                res[f"K={K},L={L}"] = {"P": p}
        json.dump(res, open(f"part{part}_results.json", "w"), indent=2)
