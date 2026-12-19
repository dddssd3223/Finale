# -*- coding: utf-8 -*-
# 서답형1 (자체, 가장 가까운 원문 J6) · author='claude'
# 서답형2는 parts/p7b.py (I70). 그림 없음.
SITEMS = {
'S1': dict(
    body=r"""최고차항의 계수가 양수인 삼차함수 \(f(x)\)의 그래프가 \(x\)축과 서로 다른 세 점 \((a,\,0)\), \((0,\,0)\), \((b,\,0)\)에서 만난다. 실수 \(c\)에 대하여 세 수 \(\displaystyle\int_a^0|f(x)|\,dx\), \(\displaystyle\int_0^b|f(x)|\,dx\), \(\displaystyle\int_b^c|f(x)|\,dx\)가 이 순서대로 등차수열을 이루고 \(\displaystyle\int_a^c f(x)\,dx=3\)이다. 다음 물음에 답하시오. (단, \(a&lt;0&lt;b&lt;c\))""",
    subs=[(r"\(\displaystyle\int_a^c|f(x)|\,dx\)의 값을 구하시오.", '5점, 풀이 과정을 쓰시오.'),
          (r"\(\displaystyle\int_a^0 f(x)\,dx=2\int_b^c f(x)\,dx\)일 때, \(\displaystyle\int_a^b f(x)\,dx\)의 값을 구하시오.", '5점, 풀이 과정을 쓰시오.')],
    ans=[r'(1) \(9\)', r'(2) \(1\)'],
    rubric=[
        r"(1) ① 세 수를 차례로 \(A\), \(B\), \(C\)라 하고, \(a&lt;x&lt;0\)과 \(x&gt;b\)에서 \(f(x)&gt;0\), \(0&lt;x&lt;b\)에서 \(f(x)&lt;0\)이므로 \(\displaystyle\int_a^c f(x)\,dx=A-B+C\), \(\displaystyle\int_a^c|f(x)|\,dx=A+B+C\)임을 씀 [2점] ② 등차수열에서 \(A+C=2B\)를 써서 \(\displaystyle\int_a^c f(x)\,dx=B=3\)을 얻음 [2점] ③ \(\displaystyle\int_a^c|f(x)|\,dx=3B=9\) [1점]",
        r"(2) ① \(\displaystyle\int_a^0 f(x)\,dx=A\), \(\displaystyle\int_b^c f(x)\,dx=C\)이므로 조건이 \(A=2C\)임을 씀 [1점] ② (1)의 \(A+C=2B=6\)과 연립해 \(A=4\), \(C=2\) [2점] ③ \(\displaystyle\int_a^b f(x)\,dx=\int_a^0 f(x)\,dx+\int_0^b f(x)\,dx=A-B\)임을 씀 [1점] ④ \(4-3=1\) [1점]",
        r"동등한 풀이 인정: (1)에서 \(\displaystyle\int_a^c|f(x)|\,dx-\int_a^c f(x)\,dx=2B\), \(\displaystyle\int_a^c|f(x)|\,dx+\int_a^c f(x)\,dx=2(A+C)=4B\)로 두 식을 세워 풀어도 ①②를 준다. (1)에서 \(0&lt;x&lt;b\)의 부호를 놓쳐 \(\displaystyle\int_a^c f(x)\,dx=A+B+C\)로 두고 답을 \(3\)으로 쓰면 ①②③을 주지 않는다. (2)에서 \(\displaystyle\int_0^b f(x)\,dx\)를 \(B\)로 두어 \(7\)로 쓰면 ③④를 주지 않는다. (2)에서 \(C=2A\)로 거꾸로 읽어 \(-1\)로 쓰면 ②④를 주지 않는다.",
    ],
    sol=[
        r"(1) \(f(x)\)는 최고차항의 계수가 양수이고 \(x=a\), \(0\), \(b\)에서만 \(x\)축과 만나므로 \(a&lt;x&lt;0\)과 \(x&gt;b\)에서 \(f(x)&gt;0\), \(0&lt;x&lt;b\)에서 \(f(x)&lt;0\)이다. \(\displaystyle A=\int_a^0|f(x)|\,dx\), \(\displaystyle B=\int_0^b|f(x)|\,dx\), \(\displaystyle C=\int_b^c|f(x)|\,dx\)라 하면 \(\displaystyle\int_a^c|f(x)|\,dx=A+B+C\), \(\displaystyle\int_a^c f(x)\,dx=A-B+C\)이다. \(A\), \(B\), \(C\)가 이 순서대로 등차수열을 이루므로 \(A+C=2B\)이고, \(\displaystyle\int_a^c f(x)\,dx=2B-B=B=3\)이다. 따라서 \(\displaystyle\int_a^c|f(x)|\,dx=2B+B=3B=9\)이다.",
        r"(2) \(\displaystyle\int_a^0 f(x)\,dx=A\), \(\displaystyle\int_b^c f(x)\,dx=C\)이므로 조건은 \(A=2C\)이다. (1)에서 \(A+C=2B=6\)이므로 \(3C=6\), \(C=2\), \(A=4\)이다. 따라서 \(\displaystyle\int_a^b f(x)\,dx=\int_a^0 f(x)\,dx+\int_0^b f(x)\,dx=A-B=4-3=1\)이다.",
    ],
    fast=r"(1) \(\int f=A-B+C=B=3\), \(\int|f|=3B=9\). (2) \(A=2C\), \(A+C=6\) → \(A=4\), \(\int_a^b f=A-B=1\).",
    wrong=r"(1) \(0&lt;x&lt;b\)의 부호를 놓쳐 \(\int_a^c f=\int_a^c|f|\)로 두고 \(3\) · 등차를 쓰지 않고 \(\int_a^c|f|=\int_a^c f+B\)에서 멈춤 · (2) \(\int_0^b f=B\)로 두어 \(A+B=7\) · \(C=2A\)로 거꾸로 읽어 \(A=2\), \(A-B=-1\) · \(\int_a^0 f+\int_0^c f\)를 \(A-B+C\)로 착각해 \(3\).",
    note=r"J6(2021 수능완성: 양·음·양 세 부분 \(A\), \(B\), \(C\)가 등차, \(3\int_a^c|f|-4\int_a^c f=10\)에서 \(\int_a^c|f|\))을 가장 가까운 원문으로 삼은 자체 서술형이다. 원문 확인: \(\int|f|=A+B+C=3B\), \(\int f=A-B+C=B\)이므로 \(9B-4B=10\), \(B=2\), 답 \(6\)(verify에서 직접 풀었다). 원문 뼈대(부호 배열 양·음·양, 등차에서 \(A+C=2B\), \(\int|f|\)와 \(\int f\)를 각각 \(B\)로 나타내는 연립)는 그대로 두고, 원문의 넓이 정의를 '세 수 \(\int_a^0|f|\), \(\int_0^b|f|\), \(\int_b^c|f|\)'로 바꾸어 본문에 넓이 문장을 쓰지 않았다(OP11, 넓이 소재 상한 지킴). 그림은 빼고 '최고차항의 계수가 양수', 세 점, 단서 \(a&lt;0&lt;b&lt;c\)로 부호 배열을 정했다(원문 단서 그대로). 원문 (나)의 일차결합을 \(\int_a^c f=3\) 하나로 정리하고(OP27), (1)은 원문의 핵심 계산 한 번(\(\int f=B\) → \(\int|f|=3B\)), (2)는 비율 조건 하나를 더해 개별 값 \(A\)를 정한 뒤 부호가 바뀌는 구간의 \(\int_a^b f=A-B\)를 묻는다(OP45 단계화, OP35 구하는 식 교체). 21–24회 서1이 무거웠던 교훈에 따라 두 소문항 모두 식 하나·연립 한 번으로 끝난다. 존재: \(f(x)=kx(x-a)(x-1)\)에서 \(A:B=4:3\)인 \(a\)(약 \(-1.114\))와 \(k\), \(\int_1^c f=2\)인 \(c\)가 있음을 verify에서 확인했다. 인쇄된 N제 J6 37–42와 다르다: 42번(\(C-A=2\), \(\int_a^c f=4\) → \(\int|f|\))과 조건·수치가 다르고((1)에 차 조건 없음, 값 \(3\)), 38번(\(\int_a^b f=-1\)을 주고 \(\int_0^c f\))과 주는 값·묻는 값이 거꾸로이며 비율 조건 \(A=2C\)를 쓰는 문항은 없다. 빼 보기: 등차 조건을 빼면 \(\int|f|\)가 정해지지 않고, \(\int_a^c f=3\)을 빼면 값이 없으며, (2)의 비율 조건을 빼면 \(A\)가 정해지지 않는다. 서2(I70)는 칸마다 \(|f|\)가 주어져 부호를 고르는 장치이고, 이 문항은 부호 배열이 삼차함수 모양으로 정해져 있어 부호를 고르지 않는다. 정답이 본문의 수와 겹치지 않고 (2)의 답은 (1)의 답과 다르다. 배점 5+5, 지시어 '풀이 과정을 쓰시오'. 그림 없음. 예상 체감 약 3.0–3.5.",
    key='J6', src='자체 출제 (가장 가까운 원문 J6, 2021년 수능완성 [21054-0199])', author='claude', level='중',
    var=r"[자체 출제] 원문 J6의 '양·음·양 세 부분이 등차 → \(\int|f|=3B\), \(\int f=B\)'를 2단계 서술형으로. [조건 변경] 넓이 \(A\), \(B\), \(C\) → 세 정적분 \(\int|f|\), 그림 → 최고차항 부호·세 점, (나) 일차결합 → \(\int_a^c f=3\). [구하는 대상 변경] (1) \(\int_a^c|f|\) (2) 비율 조건 \(\int_a^0 f=2\int_b^c f\)를 더해 \(\int_a^b f\). [형식 변경] 단답 → 소문항 2개 5+5점, 풀이 과정 채점.",
    vtype=['자체 출제', '조건 변경', '숫자 변경', '구하는 대상 변경', '형식 변경'], effect='같음',
    bunseok=False, precedent='2026 2학기 중간 19번(서1 자체 2단계 서술) · J6 학교식_예상 2(OP37+OP35 개별 값 확정) · J6 조작_보강 1(OP11 같은 정보 다른 꼴)',
    db_ref='자체 (가장 가까운 J6)', ops=['OP11', 'OP27', 'OP35', 'OP45'],
),
}
