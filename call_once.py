"""AI API(Gemini)를 한 번 호출해 상태 코드와 응답 본문 원문을 출력한다.

키는 환경변수 AI_API_KEY 에서 읽고, 없으면 직접 입력받는다. 화면이나 파일에는 남기지 않는다.
"""

import getpass
import json
import os
import sys
import urllib.error
import urllib.request

MODEL = "gemini-3.5-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
PROMPT = "한 문장으로 자기소개를 써 주세요"


def main() -> int:
    key = os.environ.get("AI_API_KEY", "").strip()
    if not key and sys.stdin.isatty():
        key = getpass.getpass("KEY: ").strip()  # 입력한 글자를 화면에 표시하지 않는다
    if not key:
        print("[오류] 환경변수 AI_API_KEY 가 없고, 입력된 키도 없습니다.")
        return 1

    request = urllib.request.Request(
        URL,
        data=json.dumps({"contents": [{"parts": [{"text": PROMPT}]}]}).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "call-once/1.0",
            "x-goog-api-key": key,  # 주소에 넣으면 로그에 남을 수 있어 헤더로 보낸다
        },
    )
    print(f"[모델] {MODEL}")
    print(f"[요청] {PROMPT}")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status, body = response.status, response.read()
    except urllib.error.HTTPError as error:  # 4xx, 5xx 도 본문에 원인이 들어 있다
        status, body = error.code, error.read()
    except OSError as error:  # 연결 실패, 타임아웃
        print(f"[오류] 응답을 받지 못했습니다: {error}")
        return 1

    print(f"[상태 코드] {status}")
    print("[응답 본문]")
    print(body.decode("utf-8", errors="replace"))
    return 0 if status == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
