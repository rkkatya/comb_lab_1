import random
import itertools
import time
import math

random.seed(42)

# генерация случайного графа G(n, p)
def gen_graph(n, p=0.5):
    adj = [[False]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1, n):
            if random.random() < p:
                adj[i][j] = True
                adj[j][i] = True
    return adj

# проверяем есть ли клика заданного размера
def check_clique(adj, size):
    n = len(adj)
    for s in itertools.combinations(range(n), size):
        found = True
        for i in range(len(s)):
            for j in range(i+1, len(s)):
                if not adj[s[i]][s[j]]:
                    found = False
                    break
            if not found:
                break
        if found:
            return True
    return False

# проверяем есть ли независимое множество (антиклика)
def check_anticlique(adj, size):
    n = len(adj)
    for s in itertools.combinations(range(n), size):
        found = True
        for i in range(len(s)):
            for j in range(i+1, len(s)):
                if adj[s[i]][s[j]]:
                    found = False
                    break
            if not found:
                break
        if found:
            return True
    return False

def has_clique_or_anticlique(adj, clique_sz, anticlique_sz):
    return check_clique(adj, clique_sz) or check_anticlique(adj, anticlique_sz)

# оценка вероятности методом монте-карло
def monte_carlo(N, n, m, p, trials):
    cnt = 0
    for _ in range(trials):
        g = gen_graph(N, p)
        if has_clique_or_anticlique(g, n, m):
            cnt += 1
    return cnt / trials

def choose_trials(N, k):
    c = math.comb(N, k)
    if c > 1000000: return 100
    if c > 100000: return 300
    if c > 10000: return 500
    return 1000


########################################
# задание 1
########################################
print("="*60)
print("Задание 1: диагональные числа Рамсея R(n,n)")
print("="*60)

known = {3: "6", 4: "18", 5: "[43,46]", 6: "[102,160]"}
results1 = {}

for n in [3, 4, 5, 6]:
    start_N = math.ceil(2 ** (n/2))
    # ограничиваем максимальное N чтобы не ждать вечность
    limit = {3: 30, 4: 25, 5: 20, 6: 14}[n]
    print(f"\nn={n}, начинаем с N={start_N}")

    lower = start_N - 1
    for N in range(start_N, limit + 1):
        tr = choose_trials(N, n)
        t0 = time.time()
        prob = monte_carlo(N, n, n, 0.5, tr)
        dt = time.time() - t0
        print(f"  N={N:3d}:  P={prob:.4f}  ({tr} попыток, {dt:.1f}с)")

        if prob < 1.0:
            lower = N
        else:
            print(f"  -> вероятность = 1, значит R({n},{n}) > {N-1}")
            break
        if dt > 20:
            print(f"  -> слишком долго, стоп")
            break
    results1[n] = lower

print("\n--- итого ---")
print(f"{'n':>3} | {'теор.(2^n/2)':>12} | {'эксперимент':>12} | {'известное':>12}")
print("-"*48)
for n in [3,4,5,6]:
    print(f"{n:3d} | {2**(n/2):12.2f} | {'>' + str(results1[n]):>12} | {known[n]:>12}")


########################################
# задание 2
########################################
print("\n" + "="*60)
print("Задание 2: R(n,m), n != m, разные значения p")
print("="*60)

ps = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]

known2 = {
    (3,4): "9", (3,5): "14", (3,6): "18",
    (4,5): "25", (4,6): "[36,40]", (4,7): "[49,58]",
    (5,6): "[59,85]", (5,7): "[80,133]", (5,8): "[101,193]"
}

results2 = {}

for n in [3, 4, 5]:
    for d in [1, 2, 3]:
        m = n + d
        start_N = max(math.ceil(2**(n/2)), m+1)
        limit = {3: 20, 4: 16, 5: 12}[n]
        if m >= limit:
            limit = m + 3

        print(f"\nR({n},{m}):")
        best_p = 0.5
        best_low = start_N - 1

        for p in ps:
            low = start_N - 1
            for N in range(start_N, limit+1):
                tr = choose_trials(N, max(n,m))
                if tr < 50:
                    break
                t0 = time.time()
                prob = monte_carlo(N, n, m, p, tr)
                dt = time.time() - t0
                if prob < 1.0:
                    low = N
                else:
                    break
                if dt > 8:
                    break

            print(f"  p={p:.1f} -> R({n},{m}) > {low}")
            if low > best_low:
                best_low = low
                best_p = p

        results2[(n,m)] = (best_p, best_low)
        print(f"  лучшее: p={best_p}, R({n},{m}) > {best_low}")

print("\n--- итого ---")
print(f"{'(n,m)':>7} | {'лучшее p':>9} | {'оценка':>10} | {'известное':>12}")
print("-"*45)
for key in sorted(results2):
    n, m = key
    bp, bl = results2[key]
    kn = known2.get(key, "?")
    print(f"  ({n},{m}) | {bp:>9.1f} | {'>' + str(bl):>10} | {kn:>12}")


########################################
# задание 3 (со звездочкой)
########################################
print("\n" + "="*60)
print("Задание 3*: оптимальное p при m = k*n")
print("="*60)

print("""
Матожидание числа клик и антиклик:
  S(p) = C(N,n) * p^C(n,2) + C(N,m) * (1-p)^C(m,2)

Нужно найти p, при котором S(p) минимально.
Берем производную, приравниваем к нулю - аналитически сложно,
поэтому просто ищем минимум перебором по сетке p.
""")

def optimal_p(n, m, N_big=150):
    cn2 = n*(n-1)//2
    cm2 = m*(m-1)//2
    # считаем log(C(N,n)) и log(C(N,m))
    logCn = sum(math.log(N_big - i) - math.log(i+1) for i in range(n))
    logCm = sum(math.log(N_big - i) - math.log(i+1) for i in range(m))

    best_p = 0.5
    best_s = float('inf')
    for step in range(1, 1000):
        p = step / 1000
        if p < 0.01 or p > 0.99:
            continue
        # log S(p) = log(exp(t1) + exp(t2))
        t1 = logCn + cn2 * math.log(p)
        t2 = logCm + cm2 * math.log(1-p)
        mx = max(t1, t2)
        s = mx + math.log(math.exp(t1 - mx) + math.exp(t2 - mx))
        if s < best_s:
            best_s = s
            best_p = p
    return best_p

print(f"{'n':>3} | {'m':>3} | {'k':>5} | {'p_opt':>7}")
print("-"*25)
for nv in [3, 4, 5, 6]:
    for k in [1.0, 1.5, 2.0, 3.0]:
        mv = int(round(k * nv))
        if mv <= nv and k > 1.0:
            continue
        p = optimal_p(nv, mv)
        print(f"{nv:3d} | {mv:3d} | {k:5.1f} | {p:7.3f}")

print()
print("При k=1 получаем p=0.5 - классический результат Эрдёша.")
print("При k>1 оптимальное p смещается от 0.5, потому что нужно")
print("балансировать вклады клик размера n и антиклик размера m.")
print("Чем больше k, тем сильнее p отклоняется.")