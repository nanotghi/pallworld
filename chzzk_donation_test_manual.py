"""
치지직 후원 수신 테스트 (수동 로그인 방식)

- 설치: py -3.13 -m pip install -r requirements.txt
- 설정: config.example.json 을 config.json 으로 복사해서 값을 채운다 (config.json 은 저장소에 올리지 않는다)
- 실행: py -3.13 chzzk_donation_test_manual.py
- 개발자센터의 로그인 Redirect URL 이 config.json 의 redirect_url 과 정확히 같아야 한다.

주의: 이 스크립트는 아직 실제 치지직 계정으로 실행해 보지 못했다. 막히는 부분이 있으면 오류 화면을 확인할 것.
"""
import asyncio
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from chzzkpy import Client, Donation, UserPermission

CONFIG_PATH = Path(__file__).with_name("config.json")
STATE = "abcd12345"


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        sys.exit(
            "config.json 이 없습니다. config.example.json 을 복사해서 config.json 으로 만들고 값을 채워 주세요."
        )
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


CONFIG = load_config()
CLIENT_ID = CONFIG["chzzk"]["client_id"]
CLIENT_SECRET = CONFIG["chzzk"]["client_secret"]  # 외부에 공유 금지
REDIRECT_URL = CONFIG["chzzk"].get("redirect_url", "https://localhost")

# 공통 금액표: 금액이 '정확히 일치'할 때만 효과가 정해진다. 없으면 None (무시).
RULES = {int(amount): effect for amount, effect in CONFIG.get("rules", {}).items()}

client = Client(CLIENT_ID, CLIENT_SECRET)


def to_amount(value) -> int | None:
    """후원 금액을 정수(원)로 바꾼다. 문서상 문자열이지만 실제로는 숫자인 사례가 있어 둘 다 처리한다."""
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


@client.event
async def on_donation(donation: Donation):
    # chzzkpy 2.2.0 의 Donation 필드: type(CHAT/VIDEO), channel, donator_name, pay_amount, donation_text
    nickname = donation.donator_name or "익명"
    raw_amount = donation.pay_amount
    amount = to_amount(raw_amount)
    message = donation.donation_text or ""

    if donation.type != "CHAT":
        # 영상 후원 등은 효과 대상에서 뺀다. (참고 프로젝트와 같은 기준)
        effect = None
    else:
        effect = RULES.get(amount) if amount is not None else None
    result = effect if effect else "없음(무시)"

    # raw 값도 같이 찍어서 pay_amount 가 '원 단위'인지 확인한다.
    print(
        f"[후원] 채널={donation.channel} / 종류={donation.type} / {nickname} / "
        f"pay_amount={raw_amount!r} / {message} → 효과: {result}"
    )

    # TODO: 효과를 팰월드 모드로 보낸다. (HANDOFF.md 의 파일 프로토콜 참고)


def extract_code(text: str) -> str:
    """주소창 전체를 붙여넣어도, code 값만 붙여넣어도 code 를 꺼낸다."""
    text = text.strip()
    if "code=" in text:
        query = urlparse(text).query or text.split("?", 1)[-1]
        values = parse_qs(query).get("code")
        if values:
            return values[0]
    return text


async def main():
    url = client.generate_authorization_token_url(redirect_url=REDIRECT_URL, state=STATE)
    print("\n아래 주소를 브라우저에 붙여넣어 로그인/승인하세요:\n")
    print(url)
    print("\n승인 후 '연결할 수 없음' 페이지가 떠도 정상입니다.")
    print("주소창의 주소 전체를 복사해서 붙여넣으세요. (code 값만 붙여넣어도 됩니다)\n")
    code = extract_code(input("주소 붙여넣기: "))

    user_client = await client.generate_user_client(code, STATE)
    print("연결 완료. 후원을 기다리는 중...")
    await user_client.connect(UserPermission(donation=True))


if __name__ == "__main__":
    asyncio.run(main())
