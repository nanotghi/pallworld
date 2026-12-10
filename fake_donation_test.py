"""
가짜 후원 테스트 (치지직 연결 없음)

치지직에 실제로 후원하지 않고, 금액을 직접 입력해서 '후원이 들어왔을 때'의 처리를 시험한다.
금액표 매칭과 콘솔 출력이 맞는지 확인하는 용도다. 치지직 로그인이나 후원 수신은 시험하지 않는다.

- 실행: py -3.13 fake_donation_test.py
  - 금액을 입력하고 Enter. 예: 1000
  - 영상 후원을 흉내 내려면 금액 뒤에 v 를 붙인다. 예: 1000v
  - 끝내려면 q
- 한 번에 여러 개: py -3.13 fake_donation_test.py 1000 3000 1500
- config.json 이 없으면 config.example.json 의 금액표를 쓴다. (Client ID/Secret 은 필요 없음)
"""
import sys

from donation_rules import handle_donation, load_config, load_rules

FAKE_CHANNEL = "가짜채널"
FAKE_NICKNAME = "테스트후원자"


def fake_donation(rules: dict[int, str], text: str) -> None:
    text = text.strip().replace(",", "")
    donation_type = "CHAT"
    if text.lower().endswith("v"):
        donation_type = "VIDEO"
        text = text[:-1].strip()
    if not text:
        return
    handle_donation(
        rules,
        channel=FAKE_CHANNEL,
        donation_type=donation_type,
        nickname=FAKE_NICKNAME,
        raw_amount=text,
        message="가짜 후원 테스트",
        prefix="[가짜 후원]",
    )


def main() -> None:
    rules = load_rules(load_config(allow_example=True))
    print("금액표:", ", ".join(f"{a}원 → {e}" for a, e in sorted(rules.items())) or "(비어 있음)")

    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            fake_donation(rules, arg)
        return

    print("금액을 입력하고 Enter. (영상 후원은 1000v 처럼, 끝내려면 q)\n")
    while True:
        try:
            text = input("후원 금액: ")
        except (EOFError, KeyboardInterrupt):
            break
        if text.strip().lower() in ("q", "quit", "exit"):
            break
        fake_donation(rules, text)


if __name__ == "__main__":
    main()
