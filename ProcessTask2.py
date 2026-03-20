import sys
from itertools import product, combinations


def getVars(n):
    letters = ['A', 'B', 'C', 'D', 'E', 'F']
    return letters[:n]


def bitsToNum(b):
    return int("".join(str(x) for x in b), 2)

def readTable(n):
    total = 2 ** n
    print(f"\nEnter {total} rows (example: 010 1):\n")

    seen = set()
    tt = {}

    for i in range(total):
        line = input(f"Row {i+1}: ").split()

        if len(line) != 2:
            print("Invalid format.")
            sys.exit(1)

        bitsStr, out = line

        if len(bitsStr) != n or any(c not in '01' for c in bitsStr):
            print("Bad input bits.")
            sys.exit(1)

        if out not in ('0', '1'):
            print("Output must be 0 or 1.")
            sys.exit(1)

        b = tuple(int(c) for c in bitsStr)

        if b in seen:
            print("Duplicate row.")
            sys.exit(1)

        seen.add(b)
        tt[b] = int(out)

    if seen != set(product([0,1], repeat=n)):
        print("Missing combinations.")
        sys.exit(1)

    return tt

def makeSOP(tt, v):
    mins = []
    terms = []

    for b, out in sorted(tt.items()):
        if out == 1:
            idx = bitsToNum(b)
            mins.append(idx)

            part = []
            for var, bit in zip(v, b):
                if bit == 1:
                    part.append(var)
                else:
                    part.append(var + "'")

            terms.append("".join(part))

    expr = " + ".join(terms) if terms else "0"
    return mins, expr

def makePOS(tt, v):
    maxs = []
    terms = []

    for b, out in sorted(tt.items()):
        if out == 0:
            idx = bitsToNum(b)
            maxs.append(idx)

            part = []
            for var, bit in zip(v, b):
                if bit == 0:
                    part.append(var)
                else:
                    part.append(var + "'")

            terms.append("(" + " + ".join(part) + ")")

    expr = " ".join(terms) if terms else "1"
    return maxs, expr

def combine(a, b):
    diff = 0
    res = []

    for x, y in zip(a, b):
        if x == y:
            res.append(x)
        else:
            diff += 1
            res.append('-')

    return "".join(res) if diff == 1 else None

def getImplicants(mins, n):
    groups = {}

    for m in mins:
        s = format(m, f'0{n}b')
        ones = s.count('1')
        groups.setdefault(ones, []).append((s, {m}))

    primes = []

    while groups:
        new = {}
        used = set()
        keys = sorted(groups.keys())

        for i in range(len(keys)-1):
            g1 = groups[keys[i]]
            g2 = groups[keys[i+1]]

            for t1, c1 in g1:
                for t2, c2 in g2:
                    comb = combine(t1, t2)
                    if comb:
                        used.add((t1, tuple(sorted(c1))))
                        used.add((t2, tuple(sorted(c2))))
                        count = comb.count('1')
                        new.setdefault(count, [])

                        pair = (comb, c1 | c2)
                        if pair not in new[count]:
                            new[count].append(pair)

        for g in groups.values():
            for t, c in g:
                if (t, tuple(sorted(c))) not in used:
                    if (t, c) not in primes:
                        primes.append((t, c))

        groups = {}
        seen = set()

        for k, items in new.items():
            groups[k] = []
            for t, c in items:
                key = (t, tuple(sorted(c)))
                if key not in seen:
                    seen.add(key)
                    groups[k].append((t, c))

    return primes


def pickBest(primes, mins):
    chart = {m: [] for m in mins}

    for i, (_, cover) in enumerate(primes):
        for m in cover:
            if m in chart:
                chart[m].append(i)

    chosen = set()
    covered = set()

    for m, lst in chart.items():
        if len(lst) == 1:
            chosen.add(lst[0])

    for i in chosen:
        covered |= primes[i][1]

    left = [m for m in mins if m not in covered]

    if not left:
        return [primes[i] for i in chosen]

    rest = [i for i in range(len(primes)) if i not in chosen]

    for r in range(1, len(rest)+1):
        for combo in combinations(rest, r):
            cov = set()
            for i in combo:
                cov |= primes[i][1]

            if all(m in cov or m in covered for m in mins):
                chosen |= set(combo)
                return [primes[i] for i in chosen]

    return []


def termToStr(term, v):
    out = []
    for ch, var in zip(term, v):
        if ch == '1':
            out.append(var)
        elif ch == '0':
            out.append(var + "'")
    return "".join(out) if out else "1"


def simplifySOP(mins, n, v):
    if not mins:
        return [], "0"
    if len(mins) == 2**n:
        return [], "1"

    primes = getImplicants(mins, n)
    final = pickBest(primes, mins)

    parts = [termToStr(t, v) for t, _ in final]
    return final, " + ".join(parts)


def simplifyPOS(maxs, n, v):
    if not maxs:
        return [], "1"
    if len(maxs) == 2**n:
        return [], "0"

    primes = getImplicants(maxs, n)
    final = pickBest(primes, maxs)

    terms = []
    for t, _ in final:
        part = []
        for ch, var in zip(t, v):
            if ch == '1':
                part.append(var + "'")
            elif ch == '0':
                part.append(var)
        terms.append("(" + " + ".join(part) + ")")

    return final, " ".join(terms)


def checkSOP(tt, imps):
    for b, real in tt.items():
        val = 0
        for t, _ in imps:
            ok = True
            for x, y in zip(t, b):
                if x != '-' and int(x) != y:
                    ok = False
                    break
            if ok:
                val = 1
                break

        if val != real:
            return False

    return True


def checkPOS(tt, imps):
    zeroSet = set()
    for _, cover in imps:
        zeroSet |= cover

    for b, real in tt.items():
        idx = bitsToNum(b)
        val = 0 if idx in zeroSet else 1
        if val != real:
            return False

    return True


def main():
    if len(sys.argv) != 2:
        print("usage: python ProcessTask2.py n")
        return

    n = int(sys.argv[1])
    v = getVars(n)

    print("Vars:", v)

    tt = readTable(n)

    print("\nTruth Table:")
    for b, o in sorted(tt.items()):
        print(b, "->", o)

    mode = input("\nSOP or POS: ").upper()

    if mode == "SOP":
        mins, eq = makeSOP(tt, v)

        print("\nMinterms:", mins)
        print("Canonical:", eq)

        imps, simp = simplifySOP(mins, n, v)

        print("\nSimplified:", simp)

        ok = checkSOP(tt, imps)
        print("Validation:", "PASS" if ok else "FAIL")

    elif mode == "POS":
        maxs, eq = makePOS(tt, v)

        print("\nMaxterms:", maxs)
        print("Canonical:", eq)

        imps, simp = simplifyPOS(maxs, n, v)

        print("\nSimplified:", simp)

        ok = checkPOS(tt, imps)
        print("Validation:", "PASS" if ok else "FAIL")

    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()