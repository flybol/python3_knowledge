## 问题：介绍 Pytest测试框架的Fixture机制

先直接给一个结论：
**Fixture 就是 pytest 提供的“可复用测试准备/清理模块”，通过“参数注入”的方式，优雅地解决 `setup/teardown` 那堆 if 嵌套地狱问题。**

下面我按层次讲：**核心概念 → 基本用法 → 作用域 → 高级玩法（yield / params）→ 实战场景 → 扩展与练习**。

---

## 一、Fixture 是什么？🔧

在传统单元测试里，你可能会这样写：

```python
def setup_function():
    # 每个测试前执行
    ...

def teardown_function():
    # 每个测试后执行
    ...

def test_xxx():
    ...
```

或者在 `unittest.TestCase` 里用 `setUp/tearDown`。

**pytest 的 Fixture 机制**就是把这些“准备/收尾工作”抽象成一个个 **函数**，然后通过 **函数参数** 自动注入进测试用例：

* ✅ 谁需要，就在参数里写上它的名字；
* ✅ 不需要就不写；
* ✅ 可以复用、可以分层、可以有作用域、可以带清理逻辑。

简单一句话：

> **Fixture = 被 pytest 托管的“准备/清理函数”，通过参数注入给测试用例使用。**

---

## 二、最基础的 Fixture 用法 🧩

### 1. 定义 Fixture

```python
# test_sample.py
import pytest

@pytest.fixture
def sample_data():
    print("\n[setup] 准备测试数据")
    data = {"a": 1, "b": 2}
    return data
```

### 2. 在测试中使用：把 fixture 名字写在参数里

```python
def test_sum(sample_data):
    # pytest 会自动调用 sample_data() 并把返回值传进来
    assert sample_data["a"] + sample_data["b"] == 3
```

运行时流程大概是：

1. pytest 发现 `test_sum` 需要一个叫 `sample_data` 的参数；
2. 去找有没有标记了 `@pytest.fixture` 且名字叫 `sample_data` 的函数；
3. 找到 → 调用 → 把返回值注入给 `test_sum` 的参数。

**特点：**

* ✅ 没有显式调用 `sample_data()`，由 pytest 完成；
* ✅ 用例之间共享定义，但是否“每次新建”由 **scope** 决定（下一节讲）。

---

## 三、Fixture 的作用域 scope 🧭

Fixture 默认 `scope="function"`：

> 每个测试函数用一次，就执行一遍 fixture。

你可以通过 `scope` 参数控制生命周期：

```python
@pytest.fixture(scope="function")  # 默认值，写不写一样
def db_conn():
    ...

@pytest.fixture(scope="class")
def class_level_resource():
    ...

@pytest.fixture(scope="module")
def module_level_resource():
    ...

@pytest.fixture(scope="session")
def session_level_resource():
    ...
```

### 各种 scope 含义

* `function`（默认）
  每个测试函数/方法调用一次。

* `class`
  每个测试类创建一次，类里所有用到此 fixture 的测试方法 **共用同一个实例**。

* `module`
  每个 `test_xxx.py` 文件创建一次，文件中用到此 fixture 的测试共用。

* `session`
  pytest 整个运行过程只创建一次；适合昂贵资源，如

  * 启动一次 docker 容器
  * 启动一次测试服务

### 简单例子：

```python
import pytest

@pytest.fixture(scope="module")
def module_res():
    print("\n[setup] module_res")
    return {"value": 42}

def test_a(module_res):
    print("test_a:", module_res["value"])

def test_b(module_res):
    print("test_b:", module_res["value"])
```

输出中你会发现 `[setup] module_res` 只打印一次，说明 **整个文件只初始化一次**。

---

## 四、Fixture 的注入方式：参数、autouse、嵌套依赖 🧬

### 1. 通过参数显式注入（最常用）✅

```python
def test_example(db_conn, sample_data):
    # 直接在参数里写 db_conn, sample_data 即可
    ...
```

### 2. autouse：自动应用的 Fixture（慎用）⚠️

`autouse=True` 会让 fixture 自动对某个范围内所有测试生效（无需在参数中声明）：

```python
@pytest.fixture(autouse=True)
def print_before_after():
    print("\n[setup] 每个测试前都会打印")
```

适合：

* 全局日志配置
* monkeypatch 环境变量
* 临时工作目录切换等

但缺点是：**不够显式，很难从测试代码看出依赖了哪些 fixture**，要适度使用。

### 3. Fixture 之间也可以“互相依赖”🔁

```python
@pytest.fixture
def db_url():
    return "sqlite:///:memory:"

@pytest.fixture
def db_conn(db_url):
    # 使用 db_url 来创建连接
    conn = f"connect({db_url})"
    return conn

def test_db(db_conn):
    assert "sqlite" in db_conn
```

这里：

* `db_conn` 依赖 `db_url`；
* `test_db` 只用写 `db_conn`，不必关心 `db_url`；
* pytest 会自动解析依赖图，按顺序执行 fixture。

---

## 五、带清理逻辑的 Fixture：`yield` 写 teardown 🧹

很多时候我们需要：

1. 测试前：准备资源（文件、数据库连接、启动服务）
2. 测试后：释放资源（删除文件、关闭连接、停止服务）

pytest 推荐用 `yield` 写 teardown，而不是 `addfinalizer`（后者更旧）。

### 示例：打开文件并在用例执行后关闭

```python
import pytest

@pytest.fixture
def opened_file(tmp_path):
    # 1️⃣ setup 部分
    file_path = tmp_path / "demo.txt"
    file_path.write_text("hello pytest", encoding="utf-8")
    f = file_path.open("r", encoding="utf-8")
    print("\n[setup] 打开文件")

    # 2️⃣ 把资源“交给”测试用例使用
    yield f

    # 3️⃣ teardown 部分（yield 之后的代码）
    print("\n[teardown] 关闭文件")
    f.close()

def test_file(opened_file):
    content = opened_file.read()
    assert "pytest" in content
```

运行顺序：

1. 执行 `yield` 前的代码（setup）
2. 执行测试函数 `test_file`
3. 测试完成后，继续执行 `yield` 后的代码（teardown）

---

## 六、支持参数化的 Fixture：`params` 🔁

你可以让一个 fixture 在不同参数下运行，类似“数据集”的感觉：

```python
import pytest

@pytest.fixture(params=[1, 2, 3])
def number(request):
    # request.param 是当前参数
    return request.param

def test_number_is_positive(number):
    assert number > 0
```

这会生成 3 条用例：

* `test_number_is_positive[1]`
* `test_number_is_positive[2]`
* `test_number_is_positive[3]`

适合场景：

* 不同数据库后端（sqlite / mysql / postgres）
* 不同配置组合
* 不同实现版本（老/新版本逻辑同样的断言）

---

## 七、跨文件复用 Fixture：`conftest.py` 📁

**套路：**

1. 在测试工程的包/目录下创建 `conftest.py` 文件；
2. 把多个测试文件都需要的 Fixture 写在 `conftest.py` 里；
3. 同目录及子目录下所有 `test_*.py` 都自动可用，无需 import。

**示例项目结构：**

```text
tests/
├─ conftest.py     # 公共 fixture
├─ test_user.py
└─ test_order.py
```

`conftest.py`：

```python
import pytest

@pytest.fixture
def api_base_url():
    return "http://localhost:8000"
```

`test_user.py`：

```python
def test_get_user(api_base_url):
    assert api_base_url.startswith("http")
```

> 注意：**不要**在测试文件中 `from conftest import xxx`，pytest 会自动发现。手动导入反而容易出问题。

---

## 八、常见实战场景示例 🏭

### 1. 数据库连接 Fixture

```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

@pytest.fixture(scope="session")
def engine():
    # 一次性创建测试数据库引擎
    engine = create_engine("sqlite:///:memory:")
    # 这里可以建表
    return engine

@pytest.fixture
def db_session(engine):
    # 每个测试一个独立 session
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    # 回滚/关闭
    session.rollback()
    session.close()

def test_query_users(db_session):
    # 使用 db_session 操作数据库
    ...
```

### 2. FastAPI 客户端 Fixture（你会经常用到 😄）

```python
import pytest
from fastapi.testclient import TestClient
from myapp.main import app  # 你的 FastAPI 实例

@pytest.fixture(scope="module")
def client():
    return TestClient(app)

def test_read_root(client):
    resp = client.get("/")
    assert resp.status_code == 200
```

### 3. 利用内置 Fixture（tmp_path、monkeypatch、capsys…）

pytest 内置了大量 fixture，比如：

* `tmp_path`：测试用临时目录
* `capsys`：捕获 stdout/stderr
* `monkeypatch`：修改环境变量、函数、属性
* `tmp_path_factory`、`request`、`pytestconfig` 等

```python
def test_write_file(tmp_path):
    p = tmp_path / "hello.txt"
    p.write_text("hi", encoding="utf-8")
    assert p.read_text(encoding="utf-8") == "hi"
```

---

## 九、Fixture 设计的一些经验法则 💡

1. **一个 fixture 只做好一件事**

   * 准备数据、创建 client、创建用户等，尽量职责单一，方便组合。

2. **同类资源尽量用统一命名**

   * `client` / `db_session` / `settings` / `test_user`
     让阅读测试的人一眼就明白依赖关系。

3. **scope 决定性能**

   * 昂贵资源（如启动服务）→ `session` 或 `module`
   * 隔离要求高的资源（如事务）→ `function`

4. **autouse 不要滥用**

   * 可以用于全局日志、环境初始化；
   * 但业务相关的依赖最好通过显式参数注入。

5. **把公共 fixture 抽到 conftest.py**

   * 不要到处复制粘贴；
   * 注意目录层级，不同子目录可以有自己的 `conftest.py`。

---

## 十、关联知识 & 扩展方向 📚

* 🔗 **关联知识**

  * `pytest.mark.parametrize`：对测试函数进行数据驱动；
    和 fixture 的 `params` 有些类似，可以搭配使用。
  * `pytest.mark.skip / skipif / xfail`：和 fixture 配合控制条件环境（你之前已经问过 👍）。

* 🌱 **扩展方向**

  1. 学会用 `monkeypatch` + fixture 做“隔离外部依赖”（例如 mock 掉远程 API）。
  2. 用 fixture 管理“测试账号”：创建 → 使用 → 删除。
  3. 用 fixture 把“测试数据”组织成可复用模块（比如一套“订单场景数据”）。

---

## ✅ 建议你马上可以做的练习

你可以在一个 `tests/` 目录里做这些小练习（都很贴合你现在的项目场景）：

1. **写一个 `client` fixture**

   * 为你的 FastAPI demo 项目提供 `TestClient`。
   * 一个 test 文件里写 2～3 个接口测试，体会 scope="module" 的效果。

2. **写一个 `db_session` fixture**

   * 基于 sqlite memory 或临时文件；
   * 在 `yield` 后写 rollback / close。

3. **写一个带 `params` 的 fixture**

   * 比如不同排序字段、不同分页参数；
   * 配合你最近在练的“数据库分页测试”。

如果你愿意，下一步我可以 **根据你实际的 FastAPI + SQLModel 项目**，给你设计一整套：

> `conftest.py` + `db_session` + `client` + “创建测试用户”的 fixture 组合方案，直接可用在企业级项目。
