# 인수인계: 팰월드 치지직 후원 연동 (베타)

다른 Claude 대화나 Claude Code에서 이 작업을 이어받기 위한 문서입니다. 이 폴더의 파일이 지금까지의 결과물입니다.

## 목표

- 치지직 후원이 들어오면 팰월드 안에서 효과가 실행되는 프로그램 (방송용, 베타)
- 원하는 효과
  - 아이템을 줬다가 뺏기
  - 하늘(공중)로 순간이동
  - 몸에 불 붙이기
- 가격 규칙 (사용자가 확정)
  - **모든 스트리머가 같은 금액표**를 쓴다.
  - 후원 금액이 금액표와 **정확히 일치할 때만** 발동한다. 표에 없는 금액은 무시한다.
- 효과 대상: **후원을 받은 스트리머 본인의 캐릭터**
- 방송 형태: 여러 명이 각자 자기 치지직 채널로 방송하고, 그중 한 명이 방장(호스트)이다.

## 서버 방식 (결정 과정)

| 방식 | 접속 | 특징 |
|---|---|---|
| 협동(초대 코드) | 초대 코드, 최대 4명 | 방장 PC에서 게임이 돈다. 비용 없음 |
| 전용 서버 | IP:8211 (UDP 포트포워딩 필요) | 호스팅 가능. PalDefender 명령 사용 가능 |

- 사용자는 "호스팅을 안 쓰면 초대 코드 방식"이라고 했고, 전용 서버를 직접 여는 방법은 모른다.
- 참고 프로젝트(아래)가 **협동 방에서 방장 PC 모드만으로 접속자 이름을 찾아 효과를 거는 방식**을 구현하고 있어서, **기본 방향은 협동(초대 코드) 방식**이다. 단, 그 프로젝트도 "실전 검증 단계"라고 밝히고 있어서 직접 검증이 필요하다.
- 전용 서버는 대안이다. (아래 "전용 서버 메모" 참고)

## 현재 상태

확인된 것
- 후원은 치지직 **공식 API**(`chzzkpy` v2)로 받기로 했다. 비공식 방식(네이버 쿠키)은 계정 보호조치 위험이 있어서 쓰지 않는다.
- `chzzk_donation_test_manual.py`: `chzzkpy` 2.2.0 소스와 대조해 후원 필드 이름을 고쳤다. (`donation.profile`/`message`는 없고 `donator_name`/`donation_text`가 맞다. 영상 후원(`type == VIDEO`)은 효과 없음 처리.) 가짜 후원 데이터로 금액표 매칭과 출력만 오프라인에서 확인했다. 실제 치지직 연결은 아직 확인 전.
- 금액 규칙과 설정 파일 구조(`config.example.json`)는 설계 완료.
- `fake_donation_test.py`: 치지직 없이 금액을 입력해 금액표 매칭을 시험한다. 공통 로직은 `donation_rules.py`. 이 작업 환경에서 실행 확인함. 사용자 PC(제작 PC)에 Python 3.13.17과 `chzzkpy` 2.2.0 설치 완료.

**확인되지 않은 것 (중요)**
- 후원이 실제로 콘솔에 찍히는지는 **한 번도 실행해 보지 못했다.** 이 작업 환경은 네트워크와 치지직 로그인이 불가능해서, 사용자 PC에서 테스트해야 한다.
- 처음 만든 자동 로그인 방식(`client.login()`)은 사용자 PC에서 브라우저가 **흰 화면에서 멈췄다.** 그래서 수동 코드 입력 방식으로 바꿨다. 수동 방식도 아직 실행 확인 전이다.
- 팰월드 Lua 모드: `mod/ChzzkDonation/` 1단계(heartbeat·runtime-version만)를 작성했다. 이 작업 환경의 Lua 5.4에 `LoopAsync`를 흉내 낸 가짜 함수로 돌려서 파일이 써지는 것만 확인했다. **실제 팰월드/UE4SS에서는 아직 실행 확인 전.** `check_mod.py`로 heartbeat를 확인한다.
- 불 붙이기를 구현하는 방법은 아직 모른다. 아는 한 어떤 참고 자료에도 없다.

## 환경 메모 (사용자 PC)

- Windows, Steam 팰월드. 파이썬은 **3.13**을 쓴다.
  - 제작 PC는 Windows 10 1803(빌드 17134)이라 python.org의 새 Python Install Manager(MSIX)가 설치되지 않았다. 예전 방식 `.exe` 설치 파일로 Python 3.13.17을 설치했다.
  - 3.15에서는 `aiohttp`, `pydantic-core` 빌드가 실패했다. (`py install 3.13` 후 `py -3.13 -m pip install chzzkpy`)
  - 실행은 `py -3.13 chzzk_donation_test_manual.py`
- PC가 두 대다. 제작용 PC(오래된 Windows 10, 파이썬 미설치)와 방송용 PC(파이썬 3.13과 `chzzkpy` 설치됨).
- 사용자는 개발 초보 수준이다. 설치와 설정은 단계별로, 화면 캡처 기준으로 안내하는 게 좋다. 비밀값(Client Secret)이 화면에 나오지 않게 안내할 것.

## 아키텍처 (협동 방식, 설계안)

```
치지직 채널들(스트리머별 승인)
   │  공식 API (세션 연결 → 후원 이벤트)
   ▼
파이썬 프로그램: 후원 수신 → 금액표 매칭(정확히 일치) → 대상 캐릭터 결정
   │  command.txt 에 한 줄 기록
   ▼
방장 PC의 UE4SS Lua 모드 (250ms 폴링) → 효과 실행 → result.txt 에 결과 기록
```

### 앱 ↔ 모드 파일 프로토콜 (설계안)

- 모드 폴더에 `command.txt`, `result.txt`, `heartbeat.txt`, `runtime-version.txt`를 둔다.
- 명령은 한 줄: `id|명령|인자1|인자2...` (필드에 `|`가 들어가면 거부)
- 파이썬은 임시 파일에 쓴 뒤 rename으로 `command.txt`를 교체한다. (읽는 도중 깨지는 것 방지)
- Lua는 읽은 뒤 `command.txt`를 지우고, 결과를 `id|ok|상세` 또는 `id|error|사유`로 `result.txt`에 쓴다.
- Lua는 `heartbeat.txt`를 주기적으로 갱신한다. 파이썬은 5초 이상 갱신이 없으면 "게임이 꺼져 있음"으로 본다.
- **프로토콜 버전 파일**을 둔다. (참고 프로젝트의 교훈: 구버전 모드는 대상 인자를 무시하고 방장에게 효과를 적용하는 사고가 날 수 있다. 버전이 다르면 실행을 막는다.)

### 명령 초안

`give_item`, `take_item`(특정 아이템 회수), `take_random_item`, `sky`(공중 이동), `random_move`, `full_heal`, `kill_player`, `ignite`(미정), `list_players`

## 참고 자료 1: Colla-Bot/palworld (README 기준 MIT)

- 구성: AutoConnectMod, LinkMod(Mumble 음성), DonationMod, launcher
- DonationMod: 외부 프로그램이 Windows 메일슬롯 `\\.\mailslot\DonationQueue`로 `(id, count)` 두 정수를 보내면, C++ UE4SS 모드가 게임 안 **블루프린트 `ModActor`의 `HandleDonation`**을 호출한다. 채팅 명령(`!give`, `!api`)용 Lua도 있다.
- **효과 로직은 블루프린트(pak)에 있는데 저장소에 포함되어 있지 않다.** 치지직 같은 후원 플랫폼 수신 코드도 없다.
- 전용 서버(IP:8211 + 비밀번호 접속) 전제로 보인다.
- 결론: 구조 참고용. 효과를 가져다 쓸 수는 없다.

## 참고 자료 2: palworld_donation_event (라이선스 파일 없음)

사용자가 ZIP으로 제공. 우리 목표와 거의 같은 프로젝트다.

- 치지직 공식 API: `GET /open/v1/sessions/auth`로 Socket.IO 세션 URL을 받고, 접속 후 `SYSTEM` 메시지의 `sessionKey`로 `POST /open/v1/sessions/events/subscribe/chat|donation`을 호출한다. 이벤트는 `CHAT`, `DONATION`. 후원은 `donationType == CHAT`(텍스트 후원)만 처리하고 나머지는 무시한다.
- 팰월드 협동(초대 코드) 방의 방장 PC에 UE4SS와 Lua 모드를 설치하고, `command.txt` 파일 방식으로 통신한다. 포트는 열지 않는다.
- 파티 모드: 대표 PC만 앱을 실행하고, 친구 방송인은 웹 링크에서 치지직 로그인과 캐릭터 이름 입력만 한다. 대표 PC가 여러 채널을 동시에 받고, 효과는 캐릭터 이름으로 대상을 찾아 실행한다. (인증 토큰 교환은 Cloudflare Worker를 거친다.)
- 금액 1천/3천/5천/8천/1만/5만원 **정확히 일치**일 때만 발동 (우리 규칙과 같음)
- 구현된 효과: 아이템 지급, 가방 아이템 한 묶음 랜덤 삭제, 체력 완전 회복, 즉사, 랜덤 이동, 슈퍼 점프(위로 발사). **불 붙이기는 없다.**
- 사용한 UE4SS: Okaetsu 포크의 `experimental-palworld` 릴리스 (`https://github.com/Okaetsu/RE-UE4SS/releases/download/experimental-palworld/UE4SS-Palworld.zip`). 기존 UE4SS나 Workshop 모드가 있으면 충돌하므로 설치를 중단한다. 팰월드 `Pal/Binaries/Win64`에 설치하고, 모드는 `ue4ss/Mods/<모드이름>/Scripts/main.lua`에 둔다.
- 앱의 인증 중계 주소가 저장소 운영자의 Cloudflare Worker로 **코드에 고정**되어 있다. 그대로 쓰면 로그인 토큰이 그 서버를 거친다. (Worker 내부는 상세 검토하지 않았다.)

### 주의: 라이선스

이 프로젝트에는 **LICENSE 파일이 없다.** 코드를 그대로 복사하거나 재배포해도 되는지 알 수 없다. 이 저장소에서는 **통신 방식 같은 아이디어와 게임 함수 이름만 참고하고, 코드는 직접 작성**한다. 코드를 가져다 쓰려면 원작자에게 먼저 확인한다.

### 이 프로젝트가 쓰는 게임 함수 이름 (UE4SS Lua, 이 저장소에서는 미검증)

- 플레이어 찾기: `FindAllOf("PalPlayerCharacter")`, `player:GetPalPlayerState():GetPlayerName()`
- 아이템 지급: `GetInventoryData()` → `AddItem_ServerInternal(FName(id), count, false, 0, true)`
- 아이템 삭제: `/Script/Pal.Default__PalIncidentBase`의 `RequestConsumeInventoryItem(inventory, staticId, count)`
- 체력 회복: `GetCharacterParameterComponent():AddHPByRate_ToServer(1.0)`
- 위로 발사: `LaunchCharacter(FVector(0, 0, 1500), false, false)`
- 2D 이동: `GetPalPlayerController():Debug_Teleport2D(FVector(...))`
- 즉사: `GetPalPlayerController():SelfKillPlayer()`
- 게임 스레드 실행: `ExecuteInGameThread`, 폴링: `LoopAsync(250, ...)`

## 치지직 공식 API 메모

- 앱은 치지직 개발자센터에서 등록한다. 로그인 Redirect URL은 수동 방식에서 `https://localhost`로 맞춘다. (스크립트의 값과 정확히 같아야 한다.)
- 공식 API로는 **미션 후원을 받을 수 없다**는 보고가 있다. 일반 텍스트(채팅) 후원 중심이다.
- 후원 금액 필드(`payAmount`/`pay_amount`)는 문서상 문자열인데 실제로는 숫자인 사례가 있다. 항상 `int`로 변환해서 비교하고, 테스트 후원으로 **원 단위가 맞는지** 확인한다.
- 다른 저장소 README에 있던 내용(2차 정보): 앱 ID/이름에 `chzzk`, `치지직`, `naver`, `네이버`를 쓸 수 없고, 90일간 사용 이력이 없으면 앱이 자동 삭제될 수 있다. 리프레시 토큰은 1회용이라 동시에 두 번 갱신하면 토큰 체인이 끊긴다.
- **여러 스트리머**: 공식 API는 각 스트리머가 우리 앱을 승인(로그인)해야 그 채널 이벤트를 받는 구조로 보인다. (완전히 확인하지는 못했다.) 처음에는 승인 코드를 방장에게 전달하는 수동 방식으로 시작하고, 불편하면 Worker 방식을 검토한다.

## 전용 서버 메모 (대안)

- 설치: Steam의 Palworld Dedicated Server(AppID 2394010). 설정 파일은 `PalServer\Pal\Saved\Config\WindowsServer\PalWorldSettings.ini`. UDP 8211 포트포워딩과 방화벽 허용 필요.
- PalDefender(Windows 환경 필요, Linux는 Wine/Proton): `Pal/Binaries/Win64/`에 설치. `/delitem`, `/tp <UserId> <X> <Y> <Z>`, `/give` 등 명령이 있다. 상태이상·불붙이기 명령은 없다.
- PalDefender REST API는 `/give` 중심이고, 회수·순간이동은 RCON 명령 쪽에 있다. REST/RCON은 **외부에 공개하지 않는다.**
- 호스팅을 쓰려면 PalDefender 설치 가능 여부와 REST/RCON 포트 접근 가능 여부를 먼저 확인해야 한다.

## 다음 단계

1. 사용자 PC에서 `chzzk_donation_test_manual.py`를 실행해 **후원이 콘솔에 찍히는지, `pay_amount`가 원 단위인지** 확인한다. (막히면 화면 캡처로 진단)
2. 금액표(`rules`)로 효과를 고르고, 스트리머 여러 명을 동시에 받도록 확장한다.
3. 방장 PC에 UE4SS(팰월드 1.0용 빌드)를 설치하고, `heartbeat`만 쓰는 최소 Lua 모드로 "게임 안에서 Lua가 도는지" 확인한다.
4. `give_item` → 회수 → 공중 이동 → 체력 회복 순으로 효과를 하나씩 만들고, 각각 **방장 본인 → 다른 플레이어** 순서로 검증한다.
5. 파이썬과 모드를 파일 프로토콜로 연결한다.
6. 불 붙이기: UE4SS 오브젝트 덤프로 상태이상/데미지 관련 함수를 찾아 시험한다.
7. (필요 시) 전용 서버로 전환하는 경우 PalDefender 어댑터를 추가한다.

## 보안·운영 원칙

- `config.json`(Client Secret 포함)과 토큰은 **절대 커밋하지 않는다.** (`.gitignore`에 포함됨)
- 비공식 치지직 API는 쓰지 않는다.
- 참고 프로젝트의 코드를 그대로 복사하지 않는다. (위 "주의: 라이선스")
