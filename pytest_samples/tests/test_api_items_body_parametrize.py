# 请求体参数化
# tests/test_api_items_body_parametrize.py
import pytest
from fastapi.testclient import TestClient
from .api import app
client = TestClient(app)

@pytest.mark.parametrize(
    "body,expected_status",
    [
        ({"name": "Apple", "price": 1.2}, 200),
        ({"name": "Banana", "price": 0}, 200),           # 边界：价格为 0
        ({"name": "", "price": 1.0}, 200),              # 允许空 name 吗？视业务而定
        ({"price": 1.0}, 422),                          # 缺少 name
        ({"name": "Orange"}, 422),                      # 缺少 price
        ({}, 422),                                      # 全缺
    ],
)
def test_create_item_body_param(body, expected_status):
    resp = client.post(
        "/items",
        json=body,
        headers={"X-Token": "admin-token"},
    )
    assert resp.status_code == expected_status

@pytest.mark.parametrize(
    "token,expected_status",
    [
        ("admin-token", 200),
        ("user-token", 401),
        ("", 401),
        (None, 422),  # Header 缺失时，FastAPI 会给 422
    ],
)
def test_create_item_token_param(token, expected_status):
    headers = {}
    if token is not None:
        headers["X-Token"] = token

    resp = client.post(
        "/items",
        json={"name": "Apple", "price": 1.2},
        headers=headers,
    )
    assert resp.status_code == expected_status

