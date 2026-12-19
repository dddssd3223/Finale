# 29회 18번(외부 문항, 동덕여고 2024 18) 검증: 부호열 전수 + 정수 a 전수로 정답 유일성
import itertools, json
E = json.load(open('/home/user/Finale/output/build/기말/외부문항/ext18.json'))['29']
def roots_count(vals, c):
    # 단위구간마다 강한 단조 → 꺾은선과 같은 근 개수. 열린구간 (0,6)
    xs = set()
    for k in range(6):
        a, b = vals[k] - c, vals[k + 1] - c
        if a == 0 and 0 < k < 6: xs.add(k)
        if b == 0 and 0 < k + 1 < 6: xs.add(k + 1)
        if a * b < 0: xs.add(k + 0.5)
    return xs
sols = []
for eps in itertools.product((1, -1), repeat=6):
    s = [0]
    for e in eps: s.append(s[-1] + e)
    for a in range(1, 60):
        g = [2 * a * s[k] - a * s[6] for k in range(7)]
        if roots_count(g, 0) != {2}: continue
        if len(roots_count(g, 4)) == 3: sols.append((eps, a))
A = {a for _, a in sols}
assert A == {2}, sols
ch = [int(c.strip('\\()')) for c in E['choices']]
assert ch[E['ans_no'] - 1] == 2 and ch.count(2) == 1
print('해', sols); print('ALL OK')
