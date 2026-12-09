# 팰월드 치지직 후원 연동 (베타)

치지직 후원이 들어오면 팰월드에서 효과(아이템 지급·회수, 공중 이동 등)가 실행되도록 연결하는 프로그램입니다. 개발 중입니다.

- 진행 상황과 설계: [HANDOFF.md](HANDOFF.md)
- Claude Code 작업 규칙: [CLAUDE.md](CLAUDE.md)

## 현재 있는 것

- `chzzk_donation_test_manual.py`: 치지직 공식 API로 후원을 받아서 금액표와 비교해 콘솔에 출력하는 테스트 스크립트 (아직 실제 실행 확인 전)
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
