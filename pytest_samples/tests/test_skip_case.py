
import pytest
import sys


@pytest.mark.skip(reason="BUG-1234: 接口返回数据结构不稳定，修复后再启用")
def test_create_user_with_legacy_api():
    """暂时屏蔽有已知缺陷的用例"""
    # todo: 这里的测试目前已知会失败
    ...


@pytest.mark.skip(reason="支付网关 UAT 环境未就绪，先跳过支付相关用例")
def test_pay_order():
    """ 外部依赖还没准备好（新功能灰度中） """

@pytest.mark.skipif(sys.platform.startswith("win"),
                    reason="仅在类 Unix 系统上验证文件权限逻辑")
def test_unix_file_permissions():
    ...

@pytest.mark.skipif(sys.platform == "darwin",
                    reason="macOS 下行为不同，单独有用例覆盖")
def test_linux_only_feature():
    ...

pytestmark = pytest.mark.skipif(
    sys.version_info < (3, 10),
    reason="需要 Python>=3.10 的 match-case 语法"
)

def test_new_syntax_feature():
    ...

import os
needs_third_party_key = pytest.mark.skipif(
    not os.environ.get("THIRD_PARTY_API_KEY"),
    reason="缺少 THIRD_PARTY_API_KEY，跳过调用三方接口的用例"
)

@needs_third_party_key
def test_third_party_api_call():
    ...


# from .conftest import *
# @pytest.mark.skipif(
#     not pytest.config.getoption("--run-slow"),
#     reason="默认不跑慢测试，用 --run-slow 开启"
# )
# def test_generate_large_report():
#     ...


try:
    if redis := pytest.importorskip("redis"):
        HAS_REDIS = True
except ImportError:
    HAS_REDIS = False

skip_if_no_redis = pytest.mark.skipif(
    not HAS_REDIS,
    reason="未安装 redis 库，跳过依赖 redis 的用例"
)

@skip_if_no_redis
def test_cache_layer():
    ...

def test_cache_layer_v2():
    redis = pytest.importorskip("redis", reason="未安装 redis 库")

import socket
def is_port_open(host: str, port: int, timeout: float = 0.5) -> bool:
    with socket.socket() as s:
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        except OSError:
            return False

skip_if_no_redis_server = pytest.mark.skipif(
    not is_port_open("127.0.0.1", 6379),
    reason="本地未启动 Redis 服务，跳过缓存集成测试"
)

@skip_if_no_redis_server
def test_cache_integration():
    ...


ENV = os.getenv("APP_ENV", "dev")

skip_in_prod = pytest.mark.skipif(
    ENV == "prod",
    reason="生产环境禁止运行破坏性测试（比如清库、压测）"
)

@skip_in_prod
def test_drop_all_tables():
    ...

# 如果出现无法import导入解析，配置：python.analysis.include:["."]
from .markers import *
from .conditions import *

