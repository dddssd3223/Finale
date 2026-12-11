# 22회 원문 모음 해설 (부교재 원본 문항 해설)

양정고 2학년 미적분Ⅰ 기말 모의고사 22회에 쓰인 **부교재 원본 문항**(변형 전 원문)의 학생용 해설을 쓴다. 22회 변형 문항 해설이 아니다.

## 샘플 (먼저 볼 것)
- 문체·구성: `/home/user/Finale/output/build/기말/16회/haeseol/items_a.json`, `items_c.json` 을 읽고 그대로 따른다.
- 조판 모양: `/home/user/Finale/output/미적분1_기말고사_16회_정답및해설.pdf` 를 Read(pages: "3-5").

## 문체 규칙 (가장 우선)
- 모든 문장은 '-다.'로 끝낸다. '~임', '~함', '~습니다' 금지.
- 괄호 설명 금지: '(∵ …)', '(단, …)', '(i)' 쓰지 않는다. 이유는 '~이므로' 문장으로. 경우 나누기는 '첫째, ~이다.' 또는 ㉠ ㉡. 수학 기호 괄호만 허용.
- 짧은 문장 + 가운데 식 덩어리 \[\begin{aligned} … \\ \to\ & … \end{aligned}\], 결론은 ∴.
- 해법 꼬리표: 교과서 개념만이면 "교과서적", 실전 요령을 쓰면 "실전적".
- 개념 상자: 필요할 때만 1–2개. 생각의 시작: 9번 이후 권장. STEP 흐름 정리: 13번 이후와 서답 2에만 2–4단계. 논리적 정당화: 필요할 때만.
- 오답 선지 함정은 필요하면 본문 끝 문장 하나.

## 입력
- 22회 시험지 번호 → 원문 키: `cd /home/user/Finale/output/build/기말/22회 && python3 -c "import content3 as c; print({n:c.ITEMS[n]['key'] for n in c.ITEMS}, {s:c.SITEMS[s]['key'] for s in c.SITEMS})"`
- 원문: `python3 -c "import sys; sys.path.insert(0,'/home/user/Finale/output/build/부교재_기말'); import items_final as F; k='키'; print(F.I[k][0]); print(F.I[k][1]); print('정답', F.I[k][2]); print(F.D[k])"` — F.I[k][1]은 선지(없으면 단답), F.I[k][2]는 공식 정답, F.D[k] 끝의 짧은 메모는 풀이 요지.
- 그림 문항은 원문 body의 fig 파일(`/home/user/Finale/output/build/부교재_기말/parts/fig_*.svg`)을 Read로 볼 수 있다.

## 할 일
1. 맡은 원문을 직접 풀고 sympy로 확인한다. 답이 공식 정답과 다르면 보고에 적는다(공식 정답을 바꾸지 말고 이유를 적는다).
2. 해설을 쓴다. 원문에 소문항이 있으면 body 안에서 (1)(2)로 나눈다.

## 결과: `/home/user/Finale/output/build/기말/22회/srcbook/items_<a 또는 b>.json`
```json
[{"n": "1", "key": "I55", "method": "교과서적",
  "concepts": [{"kind": "교과서 개념", "title": "…", "body": "…"}],
  "think": "… 또는 null",
  "flow": [{"title": "…", "points": ["…"]}] 또는 null,
  "body": "<p>…</p> 와 식 덩어리 HTML",
  "justify": "… 또는 null"}]
```
- n은 22회 시험지 번호("1"–"18", 서답형은 "S1"/"S2").
- LaTeX 백슬래시는 JSON에서 \\. 정답 값은 본문 마지막 식에 써도 된다.
- 원문 문제 글을 파일에 옮겨 적지 않는다(조판이 붙인다). 다른 파일 고치지 말고 git commit 하지 않는다.
- 끝나면 json.load로 읽히는지 확인. 보고는 두 줄(완료 번호, 공식 정답과 다른 것 있었는지).
