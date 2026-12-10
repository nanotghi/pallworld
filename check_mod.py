"""
팰월드 모드 동작 확인

모드 폴더의 heartbeat.txt 가 최근에 갱신됐는지, runtime-version.txt 가 맞는지 본다.

- 실행: py -3.13 check_mod.py "모드 폴더 경로"
  예: py -3.13 check_mod.py "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Palworld\\Pal\\Binaries\\Win64\\ue4ss\\Mods\\ChzzkDonation"
- 경로를 안 주면 config.json 의 palworld.mod_dir 을 쓴다.
"""
import json
import sys
import time
from pathlib import Path

EXPECTED_PROTOCOL_VERSION = "1"
STALE_SECONDS = 5
CONFIG_PATH = Path(__file__).with_name("config.json")


def find_mod_dir() -> Path:
    if len(sys.argv) > 1:
        return Path(sys.argv[1].strip('"'))
    if CONFIG_PATH.exists():
        try:
            mod_dir = json.loads(CONFIG_PATH.read_text(encoding="utf-8")).get("palworld", {}).get("mod_dir")
        except json.JSONDecodeError:
            mod_dir = None
        if mod_dir:
            return Path(mod_dir)
    sys.exit('모드 폴더 경로를 알려 주세요. 예: py -3.13 check_mod.py "...\\ue4ss\\Mods\\ChzzkDonation"')


def main() -> None:
    mod_dir = find_mod_dir()
    print(f"모드 폴더: {mod_dir}")
    if not mod_dir.is_dir():
        sys.exit("✗ 이 폴더가 없습니다. 경로를 다시 확인해 주세요.")

    version_file = mod_dir / "runtime-version.txt"
    if not version_file.exists():
        sys.exit("✗ runtime-version.txt 가 없습니다. 모드가 한 번도 실행되지 않았습니다. (UE4SS 설치/모드 켜기 확인)")
    version = version_file.read_text(encoding="utf-8").strip()
    mark = "✓" if version == EXPECTED_PROTOCOL_VERSION else "✗"
    print(f"{mark} 프로토콜 버전: 모드={version}, 프로그램={EXPECTED_PROTOCOL_VERSION}")

    heartbeat_file = mod_dir / "heartbeat.txt"
    if not heartbeat_file.exists():
        sys.exit("✗ heartbeat.txt 가 없습니다.")
    age = time.time() - heartbeat_file.stat().st_mtime
    text = heartbeat_file.read_text(encoding="utf-8").strip()
    if age <= STALE_SECONDS:
        print(f"✓ 모드가 돌고 있습니다. (마지막 신호 {age:.1f}초 전: {text})")
    else:
        print(f"✗ 모드 신호가 {age:.0f}초 동안 없습니다. 게임이 꺼져 있거나 모드가 멈췄습니다. (마지막: {text})")


if __name__ == "__main__":
    main()
