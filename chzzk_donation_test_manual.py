"""
치지직 후원 수신 테스트 (수동 로그인 방식)

- 설치: py -3.13 -m pip install -r requirements.txt
- 설정: config.example.json 을 config.json 으로 복사해서 값을 채운다 (config.json 은 저장소에 올리지 않는다)
- 실행: py -3.13 chzzk_donation_test_manual.py
- 개발자센터의 로그인 Redirect URL 이 config.json 의 redirect_url 과 정확히 같아야 한다.

주의: 이 스크립트는 아직 실제 치지직 계정으로 실행해 보지 못했다. 막히는 부분이 있으면 오류 화면을 확인할 것.
"""
import asyncio
from urllib.parse import parse_qs, urlparse

from chzzkpy import Client, Donation, UserPermission

from donation_rules import handle_donation, load_config, load_rules

STATE = "abcd12345"

CONFIG = load_config()
CLIENT_ID = CONFIG["chzzk"]["client_id"]
CLIENT_SECRET = CONFIG["chzzk"]["client_secret"]  # 외부에 공유 금지
REDIRECT_URL = CONFIG["chzzk"].get("redirect_url", "https://localhost")

# 공통 금액표: 금액이 '정확히 일치'할 때만 효과가 정해진다. 없으면 무시.
RULES = load_rules(CONFIG)

client = Client(CLIENT_ID, CLIENT_SECRET)


@client.event
async def on_donation(donation: Donation):
    # chzzkpy 2.2.0 의 Donation 필드: type(CHAT/VIDEO), channel, donator_name, pay_amount, donation_text
    handle_donation(
        RULES,
        channel=donation.channel,
        donation_type=donation.type,
        nickname=donation.donator_name,
        raw_amount=donation.pay_amount,
        message=donation.donation_text,
    )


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
