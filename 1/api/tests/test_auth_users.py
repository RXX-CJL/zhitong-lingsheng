# -*- coding: utf-8 -*-
r"""用户管理接口契约测试（隔离内存库，不碰生产库、不加载 YOLO）。

背景：管理端「系统设置 → 用户管理」长期是前端硬编码数组，
新增/编辑/删除/启停只改内存，刷新即消失。本测试锁定后端真实契约，
供前端改为直接调用这些接口。

运行：
    cd E:/output/1/api && ..\.venv\Scripts\python.exe -m pytest tests/test_auth_users.py -q
"""
import os
import sys

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

API_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if API_DIR not in sys.path:
    sys.path.insert(0, API_DIR)

from database import get_db  # noqa: E402
from models import Base  # noqa: E402
from routers import auth  # noqa: E402


@pytest.fixture()
def client():
    """每个测试一个独立内存库，避免写生产库/互相污染。"""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    seed = SessionLocal()
    auth.init_default_user(seed)
    seed.close()

    def override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app = FastAPI()
    app.include_router(auth.router)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c


def _login(client, username, password):
    return client.post(
        "/api/auth/login",
        data={"username": username, "password": password},
    )


def _admin_headers(client):
    res = _login(client, "admin", "admin123")
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def _list_users(client, headers):
    res = client.get("/api/auth/users", headers=headers)
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["success"] is True
    return body["data"]["users"]


def _find(users, username):
    return next(u for u in users if u["username"] == username)


def test_list_users_returns_real_seed_accounts(client):
    users = _list_users(client, _admin_headers(client))
    names = {u["username"] for u in users}
    assert {"admin", "operator"} <= names
    assert _find(users, "operator")["role"] == "operator"
    assert _find(users, "operator")["is_active"] is True


def test_create_user_with_requested_role_and_login(client):
    headers = _admin_headers(client)
    res = client.post(
        "/api/auth/register",
        json={
            "username": "tester",
            "password": "tester123",
            "name": "测试员",
            "email": "tester@example.com",
            "role": "operator",
        },
        headers=headers,
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["success"] is True, body

    user = _find(_list_users(client, headers), "tester")
    assert user["role"] == "operator"
    assert user["name"] == "测试员"
    assert user["is_active"] is True

    # 关键闭环：新建的账号必须真的能登录
    login = _login(client, "tester", "tester123")
    assert login.status_code == 200, login.text


def test_update_user_password_role_and_profile(client):
    headers = _admin_headers(client)
    client.post(
        "/api/auth/register",
        json={
            "username": "editme",
            "password": "oldpass1",
            "name": "旧名字",
            "email": "old@example.com",
            "role": "operator",
        },
        headers=headers,
    )
    user_id = _find(_list_users(client, headers), "editme")["id"]

    res = client.put(
        f"/api/auth/users/{user_id}",
        json={
            "name": "新名字",
            "email": "new@example.com",
            "role": "admin",
            "password": "newpass1",
        },
        headers=headers,
    )
    assert res.status_code == 200, res.text
    assert res.json()["success"] is True, res.json()

    updated = _find(_list_users(client, headers), "editme")
    assert updated["name"] == "新名字"
    assert updated["email"] == "new@example.com"
    assert updated["role"] == "admin"

    # 旧密码失效，新密码可登录
    assert _login(client, "editme", "oldpass1").status_code == 401
    assert _login(client, "editme", "newpass1").status_code == 200


def test_disable_user_blocks_login_and_reenable_restores(client):
    headers = _admin_headers(client)
    client.post(
        "/api/auth/register",
        json={"username": "toggled", "password": "toggle123", "role": "operator"},
        headers=headers,
    )
    user_id = _find(_list_users(client, headers), "toggled")["id"]

    res = client.put(
        f"/api/auth/users/{user_id}", json={"is_active": False}, headers=headers
    )
    assert res.status_code == 200, res.text
    assert res.json()["success"] is True, res.json()
    assert _login(client, "toggled", "toggle123").status_code == 400

    res = client.put(
        f"/api/auth/users/{user_id}", json={"is_active": True}, headers=headers
    )
    assert res.status_code == 200, res.text
    assert res.json()["success"] is True, res.json()
    assert _login(client, "toggled", "toggle123").status_code == 200


def test_delete_user_revokes_login(client):
    headers = _admin_headers(client)
    client.post(
        "/api/auth/register",
        json={"username": "gone", "password": "gone1234", "role": "operator"},
        headers=headers,
    )
    user_id = _find(_list_users(client, headers), "gone")["id"]

    res = client.delete(f"/api/auth/users/{user_id}", headers=headers)
    assert res.status_code == 200, res.text
    assert res.json()["success"] is True, res.json()

    assert "gone" not in {u["username"] for u in _list_users(client, headers)}
    assert _login(client, "gone", "gone1234").status_code == 401


def test_non_admin_cannot_manage_users(client):
    login = _login(client, "operator", "operator123")
    assert login.status_code == 200, login.text
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    res = client.get("/api/auth/users", headers=headers)
    assert res.status_code == 403


def test_invalid_role_is_rejected(client):
    headers = _admin_headers(client)
    res = client.post(
        "/api/auth/register",
        json={"username": "badrole", "password": "badrole1", "role": "root"},
        headers=headers,
    )
    assert res.status_code == 200, res.text
    assert res.json()["success"] is False
    assert "角色" in res.json()["message"]


def test_admin_cannot_deactivate_self(client):
    headers = _admin_headers(client)
    me = client.get("/api/auth/me", headers=headers).json()["data"]
    res = client.put(
        f"/api/auth/users/{me['id']}", json={"is_active": False}, headers=headers
    )
    assert res.status_code == 200, res.text
    assert res.json()["success"] is False
    assert "自己" in res.json()["message"]
