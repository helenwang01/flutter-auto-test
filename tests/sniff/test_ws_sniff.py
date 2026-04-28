import os
import time
import json
import pytest

pytestmark = [pytest.mark.client, pytest.mark.chat, pytest.mark.sniff]


def _dump(prefix: str, msg):
    try:
        print(f"[SNIFF][{prefix}] {json.dumps(msg, ensure_ascii=False)}")
    except Exception:
        print(f"[SNIFF][{prefix}] <non-json>")


def test_ws_sniff(listener_a, listener_b):
    """
    手工嗅探：打印 A/B 频道在 N 秒内收到的所有 WS 消息，不做断言。
    用法：pytest -q tests/test_ws_sniff.py -s  # 默认 15s
         pytest -q tests/test_ws_sniff.py -s --maxfail=1  # 控制 pytest 行为
    可用环境变量：SNIFF_SECS=30 调整持续时间。
    """
    secs = int(os.environ.get("SNIFF_SECS", "15"))
    deadline = time.time() + secs
    while time.time() < deadline:
        m1 = listener_a.receive_message(timeout=0.5)
        if m1 is not None:
            _dump("deviceA", m1)
        m2 = listener_b.receive_message(timeout=0.5)
        if m2 is not None:
            _dump("deviceB", m2)
