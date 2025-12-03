# Pytest中可以@pytest.mark.paramitrize()装饰器将每条数据变成一条用例。
import pytest
@pytest.mark.parametrize("a,b,result", [
    (1, 2, 3),
    (0, 0, 0),
    (-1, -2, -3),
    (0.1, 0.2, 0.3),
    (-0.1, -0.2, -0.3)
])
def test_add(a, b, result):
    assert a + b == result,"测试失败"


@pytest.mark.parametrize("status_code", [200, 201, 400, 404, 500])
def test_status_code(status_code):
    assert status_code >= 200 and status_code < 300, "测试失败"


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (1, 2, 3),
        (1_000_000, 2_000_000, 3_000_000),    # 大数
        (1.5, 2.5, 4.0),                      # 浮点
        (-1, 1, 0),                           # 正负
        (0, 0, 0),                            # 边界
    ],
)
def test_add_v2(a, b, expected):
    assert a + b == expected


# 使用 ids：给每组参数起名字（报告更好看）
@pytest.mark.parametrize(
    "a,b,expected",
    [
        (1, 2, 3),
        (0, 0, 0),
        (-1, -2, -3),
    ],
    ids=["positive", "zeros", "negative"]
)
def test_add_with_ids(a, b, expected):
    assert a + b == expected

def id_for_case(val):
    # a, b, expected = val
    # return f"{a}+{b}={expected}"
    print("val:", val,type(val))
    return f"{val}"

cases = [
    (1, 2, 3),
    (10, 20, 30),
    (-1, 1, 0),
]

@pytest.mark.parametrize("a,b,expected", cases, ids=id_for_case)
def test_add_with_dynamic_ids(a, b, expected):
    assert a + b == expected

from pytest import param
@pytest.mark.parametrize(
    "a,b,expected",
    [
        param(1, 2, 3, id="normal"),
        param(1, 0, 1, id="zero", marks=pytest.mark.xfail(reason="known bug")),
        param(10, 20, 31, id="wrong", marks=pytest.mark.xfail(reason="待修正")),
        param(100, 200, 300, id="skip-on-win", marks=pytest.mark.skipif(True, reason="demo")),
    ],
)
def test_add_with_marks(a, b, expected):
    """
    场景：某些用例已知失败 / 某平台不支持，想标记出来
    """
    assert a + b == expected


users = ["admin", "guest"]
permissions = ["read", "write", "delete"]
@pytest.mark.parametrize("user", users)
@pytest.mark.parametrize("perm", permissions)
def test_user_permission_matrix(user, perm):
    # 这里会生成 2 * 3 = 6 个用例
    print(f"Testing {user=} with {perm=}")
    assert True  # 这里只是示例

cases = [
    {"a": 1, "b": 2, "expected": 3},
    {"a": -1, "b": -2, "expected": -3},
    {"a": 1.5, "b": 2.5, "expected": 4.0},
]
@pytest.mark.parametrize("case", cases, 
    ids=lambda c: f"{c['a']}+{c['b']}={c['expected']}")
def test_add_with_dict(case):
    a = case["a"]
    b = case["b"]
    expected = case["expected"]
    assert a + b == expected

from dataclasses import dataclass

@dataclass
class AddCase:
    a: float
    b: float
    expected: float

cases = [
    AddCase(1, 2, 3),
    AddCase(-1, -2, -3),
]
@pytest.mark.parametrize("case", cases, ids=lambda c: f"{c.a}+{c.b}={c.expected}")
def test_add_with_dataclass(case: AddCase):
    assert case.a + case.b == case.expected

@pytest.mark.parametrize(
    "a,b,exc_type",
    [
        ("1", 2, TypeError),
        (None, 1, TypeError),
        (1, 0, ZeroDivisionError),
    ],
)
def test_divide_exceptions(a, b, exc_type):
    def divide(x, y):
        return x / y

    with pytest.raises(exc_type):
        divide(a, b)

@pytest.fixture
def number_pair(request):
    # request.param 就是 parametrize 传进来的那一组数据
    a, b, expected = request.param
    return {"a": a, "b": b, "expected": expected}

@pytest.mark.parametrize(
    "number_pair",
    [
        (1, 2, 3),
        (10, 20, 30),
    ],
    indirect=True,  # 告诉 pytest：把这些值传给 fixture，而不是直接当参数
)
def test_add_with_fixture(number_pair):
    assert number_pair["a"] + number_pair["b"] == number_pair["expected"]

@pytest.fixture(params=["mysql", "postgres", "sqlite"])
def db_engine(request):
    # 这里简单返回字符串，真实项目里可以创建不同的连接
    return request.param

def test_db_connection(db_engine):
    # 针对每种 db_engine 跑一次
    assert db_engine in ["mysql", "postgres", "sqlite"]


from urllib.parse import urlparse

@pytest.mark.parametrize(
    "url,expected_domain",
    [
        ("https://example.com", "example.com"),
        ("http://example.com/path", "example.com"),
        ("https://sub.example.com?q=1", "sub.example.com"),
        ("//example.com/path", "example.com"),       # scheme-less
        ("https://example.com:8080", "example.com"), # 带端口
    ],
    ids=lambda val: val[0]  # 直接用 url 做 id
)
def test_parse_domain(url, expected_domain):
    parsed = urlparse(url)
    # parsed.netloc 可能包含端口，需要剥掉
    host = parsed.netloc.split(":")[0]

    assert host == expected_domain




# models.py
from datetime import datetime
from sqlmodel import SQLModel, Field

class Employee(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    department_id: int
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

# repository.py
from typing import Sequence
from sqlmodel import Session, select, col

def query_employees(
    session: Session,
    department_id: int | None = None,
    is_active: bool | None = None,
    page: int = 1,
    page_size: int = 20,
    order_by: str = "id_desc",  # 支持：id_asc/id_desc/created_at_asc/created_at_desc
) -> Sequence[Employee]:
    stmt = select(Employee)

    if department_id is not None:
        stmt = stmt.where(col(Employee.department_id) == department_id)

    if is_active is not None:
        stmt = stmt.where(col(Employee.is_active) == is_active)

    # 排序
    order_map = {
        "id_asc": col(Employee.id).asc(),
        "id_desc": col(Employee.id).desc(),
        "created_at_asc": col(Employee.created_at).asc(),
        "created_at_desc": col(Employee.created_at).desc(),
    }
    stmt = stmt.order_by(order_map[order_by])

    # 分页
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)

    return session.exec(stmt).all()

# 多参数组合
@pytest.mark.parametrize(
    "department_id,is_active,expected_count",
    [
        (1, True, 3),
        (1, False, 1),
        (2, None, 5),   # 不限制 is_active
        (None, True, 8),  # 所有在职
    ],
)
def test_query_employees_conditions(db_session: Session, department_id, is_active, expected_count):
    result = query_employees(
        session=db_session,
        department_id=department_id,
        is_active=is_active,
    )
    assert len(result) == expected_count


# 分页参数化
@pytest.mark.parametrize(
    "page,page_size,expected_len",
    [
        (1, 5, 5),
        (2, 5, 5),
        (3, 5, 0),  # 共10条数据
    ],
)
def test_query_employees_pagination(db_session, page, page_size, expected_len):
    result = query_employees(
        session=db_session,
        page=page,
        page_size=page_size,
    )
    assert len(result) == expected_len

@pytest.mark.parametrize(
    "order_by,first_id,last_id",
    [
        ("id_asc", 1, 10),
        ("id_desc", 10, 1),
        ("created_at_asc", 1, 10),     # 假定插入顺序 = id 顺序
        ("created_at_desc", 10, 1),
    ],
)
def test_query_employees_ordering(db_session, order_by, first_id, last_id):
    result = query_employees(
        session=db_session,
        order_by=order_by,
        page=1,
        page_size=10,
    )
    assert result[0].id == first_id
    assert result[-1].id == last_id


# 已知：department_id=None 且 is_active=None 意味着“全表扫描”，在真实 DB 中会很慢
@pytest.mark.xfail(reason="全表扫描，已知慢查询，后续需要索引或拆分API")
def test_query_employees_full_scan_slow(db_session: Session):
    result = query_employees(
        session=db_session,
        department_id=None,
        is_active=None,
        page=1,
        page_size=1000,
    )
    # 这里随便断言点什么，只是为了让它跑起来
    assert len(result) >= 0

# 假设未来才会实现：department_ids 列表过滤
@pytest.mark.xfail(reason="暂未支持多个部门组合过滤，等待实现", strict=True)
def test_query_employees_multi_department_not_supported(db_session):
    # 理想状态下，我们希望 repository 支持这样调用：
    result = query_employees(  # type: ignore[call-arg]  # 先用 type: ignore 顶着
        session=db_session,
        # department_ids=[1, 2, 3],
    )
    assert len(result) == 0  # 现在一定会失败，因为函数签名里没有 department_ids




