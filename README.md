# 팰월드 치지직 후원 연동 (베타)

치지직 후원이 들어오면 팰월드에서 효과(아이템 지급·회수, 공중 이동 등)가 실행되도록 연결하는 프로그램입니다. 개발 중입니다.

- 진행 상황과 설계: [HANDOFF.md](HANDOFF.md)
- Claude Code 작업 규칙: [CLAUDE.md](CLAUDE.md)

## 현재 있는 것

- `chzzk_donation_test_manual.py`: 치지직 공식 API로 후원을 받아서 금액표와 비교해 콘솔에 출력하는 테스트 스크립트 (아직 실제 실행 확인 전)
- `fake_donation_test.py`: 치지직 없이 금액을 직접 입력해서 후원 처리(금액표 매칭)를 시험하는 가짜 후원 테스트
- `mod/ChzzkDonation/`: 팰월드 UE4SS Lua 모드 (1단계: 1초마다 `heartbeat.txt`만 쓴다. 효과 없음)
- `check_mod.py`: 모드가 게임 안에서 돌고 있는지 확인
- `donation_rules.py`: 두 스크립트가 같이 쓰는 금액표 매칭·출력 코드
- `config.example.json`: 설정 파일 예시

## 실행 (Windows)

```
py -3.13 -m pip install -r requirements.txt
copy config.example.json config.json
```

`config.json`에 치지직 개발자센터에서 받은 `client_id`, `client_secret`을 넣고 실행합니다. 개발자센터의 로그인 Redirect URL은 `https://localhost`로 등록해야 합니다.

```
py -3.13 chzzk_donation_test_manual.py
```

터미널에 나오는 주소를 브라우저에 붙여넣어 로그인하고, 승인 후 주소창의 주소 전체를 터미널에 붙여넣습니다. (`code=` 값만 붙여넣어도 됩니다)

> `config.json`에는 비밀값이 들어 있으니 저장소에 올리지 마세요.

## 가짜 후원 테스트 (치지직 없이)

실제 후원 없이 금액표가 제대로 동작하는지 볼 수 있습니다. Client ID/Secret이 없어도 됩니다.

```
py -3.13 fake_donation_test.py
```

금액(예: `1000`)을 입력하고 Enter를 누르면 효과 이름이 찍힙니다. 영상 후원은 `1000v`, 끝내려면 `q`.
이 테스트는 치지직 로그인과 실제 후원 수신은 시험하지 않습니다.
