"""
후원 처리 공통 부분: 설정 읽기, 금액 변환, 금액표 매칭, 콘솔 출력.
실제 치지직 테스트(chzzk_donation_test_manual.py)와 가짜 후원 테스트(fake_donation_test.py)가 같이 쓴다.
"""
import json
import sys
from pathlib import Path

CONFIG_PATH = Path(__file__).with_name("config.json")
EXAMPLE_CONFIG_PATH = Path(__file__).with_name("config.example.json")


def load_config(allow_example: bool = False) -> dict:
    """config.json 을 읽는다. allow_example 이면 config.json 이 없을 때 config.example.json 을 쓴다."""
    path = CONFIG_PATH
    if not path.exists():
        if allow_example and EXAMPLE_CONFIG_PATH.exists():
            path = EXAMPLE_CONFIG_PATH
        else:
            sys.exit(
                "config.json 이 없습니다. config.example.json 을 복사해서 config.json 으로 만들고 값을 채워 주세요."
            )
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"{path.name} 형식이 잘못됐습니다. ({e.lineno}번째 줄 근처) 따옴표와 쉼표를 확인해 주세요.")


def load_rules(config: dict) -> dict[int, str]:
    """공통 금액표: 금액이 '정확히 일치'할 때만 효과가 정해진다."""
    return {int(amount): effect for amount, effect in config.get("rules", {}).items()}


def to_amount(value) -> int | None:
    """후원 금액을 정수(원)로 바꾼다. 문서상 문자열이지만 실제로는 숫자인 사례가 있어 둘 다 처리한다."""
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def match_effect(rules: dict[int, str], donation_type: str, raw_amount) -> str | None:
    """효과 이름을 돌려준다. 텍스트 후원(CHAT)이 아니거나 금액표에 없으면 None (무시)."""
    if donation_type != "CHAT":
        # 영상 후원 등은 효과 대상에서 뺀다. (참고 프로젝트와 같은 기준)
        return None
    amount = to_amount(raw_amount)
    return rules.get(amount) if amount is not None else None


def handle_donation(rules, *, channel, donation_type, nickname, raw_amount, message, prefix="[후원]") -> str | None:
    """후원 한 건을 처리하고 콘솔에 한 줄 찍는다. 정해진 효과 이름(없으면 None)을 돌려준다."""
    effect = match_effect(rules, donation_type, raw_amount)
    result = effect if effect else "없음(무시)"
    # raw 값도 같이 찍어서 pay_amount 가 '원 단위'인지 확인한다.
    print(
        f"{prefix} 채널={channel} / 종류={donation_type} / {nickname or '익명'} / "
        f"pay_amount={raw_amount!r} / {message or ''} → 효과: {result}"
    )
    # TODO: 효과를 팰월드 모드로 보낸다. (HANDOFF.md 의 파일 프로토콜 참고)
    return effect
