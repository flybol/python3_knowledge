import os
import pytest

# 1.3 模块级别：整个文件都不要跑
if os.environ.get("CI") != "1":
    # 本地不跑这个文件里的所有用例，只在 CI 中跑
    pytest.skip("仅在 CI 环境执行该集成测试模块", allow_module_level=True)

def test_full_flow():
    ...

def test_add():pass