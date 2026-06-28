import json
import os
import urllib.error
import urllib.request


API_URL = os.getenv(
    "DASHSCOPE_BASE_URL",
    "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
)
MODEL = os.getenv("DASHSCOPE_MODEL", "qwen-plus")
OUTPUT_FILE = "output.md"

MEETING_TEXT = """
> 张三：我们先过一下上周的进度。用户登录模块已经开发完了，这周开始联调。
> 李四：联调的时候发现接口文档有几个字段对不上，需要后端确认。
> 张三：好，李四你会后跟王五对齐接口，周五前给我结论。另外，产品那边提了一个新需求，要在首页加一个推荐位。
> 赵六：推荐位的算法方案我周二出初版，周三我们一起看。
> 张三：可以。那今天就这些，散会。
"""


def build_messages(meeting_text):
    return [
        {
            "role": "system",
            "content": (
                "你是会议纪要助手。请根据用户提供的会议文字，输出 Markdown 格式会议纪要，"
                "格式必须包含：会议主题、参会人员、讨论要点、决议事项、待办任务。"
                "会议记录: {原始文字}"
            ),
        },
        {"role": "user", "content": meeting_text.strip()},
    ]


def call_dashscope(api_key, messages):
    payload = json.dumps(
        {
            "model": MODEL,
            "messages": messages,
            "temperature": 0.2,
        },
        ensure_ascii=False,
    ).encode("utf-8")

    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"DashScope API error {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"DashScope request failed: {exc.reason}") from exc

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as exc:
        raise RuntimeError(f"Unexpected DashScope response: {data}") from exc


def main():
    api_key = os.getenv("ALIYUN_API_KEY")
    if not api_key:
        raise SystemExit("Please set ALIYUN_API_KEY before running this script.")

    minutes = call_dashscope(api_key, build_messages(MEETING_TEXT))
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        file.write(minutes.strip() + "\n")

    print(f"Wrote {OUTPUT_FILE} with model {MODEL}.")


if __name__ == "__main__":
    main()
