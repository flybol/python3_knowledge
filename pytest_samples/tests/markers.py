# 把“跳过规则”抽象成统一工具（推荐企业实践）
# 在大项目里，会单独放一个 tests/markers.py 或 tests/conditions.py：
# tests/conditions.py
import os
import socket
import sys
import pytest


def is_redis_up() -> bool:
    with socket.socket() as s:
        s.settimeout(0.3)
        try:
            s.connect(("127.0.0.1", 6379))
            return True
        except OSError:
            return False


skip_if_no_redis = pytest.mark.skipif(
    not is_redis_up(),
    reason="Redis 服务不可用"
)

skip_if_win = pytest.mark.skipif(
    sys.platform.startswith("win"),
    reason="Windows 下行为与生产环境不一致"
)

skip_if_no_external_key = pytest.mark.skipif(
    not os.environ.get("EXTERNAL_API_KEY"),
    reason="缺少 EXTERNAL_API_KEY"
)
