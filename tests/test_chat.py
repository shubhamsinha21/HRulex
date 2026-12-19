
def mock_result():
    return {
        "answer": "Annual leave policy answer.",
        "source_used": "kb",
        "trace": ["Retrieved HR policy"],
        "citations": [],
        "rewritten_query": "Annual leave policy",
    }


def login(client, email, password):
    return client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )


def test_chat_preserves_conversation_context(client, employee_user, monkeypatch):
    from app.api import routes

    captured_calls = []

    def fake_ask(**kwargs):
        captured_calls.append(kwargs)
        return mock_result()

    monkeypatch.setattr(routes, "ask", fake_ask)
    monkeypatch.setattr(routes, "write_audit", lambda *args: None)

    login(client, "employee@test.com", "EmployeePass123!")

    first = client.post(
        "/api/chat",
        json={"question": "How many annual leave days do I get?"},
    )
    assert first.status_code == 200

    session_id = first.json()["session_id"]

    second = client.post(
        "/api/chat",
        json={
            "question": "Can I carry them forward?",
            "session_id": session_id,
        },
    )

    assert second.status_code == 200

    history = captured_calls[1]["conversation_history"]

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[0]["content"] == "How many annual leave days do I get?"
    assert history[1]["role"] == "assistant"
    assert history[1]["content"] == "Annual leave policy answer."


def test_new_chat_does_not_inherit_previous_context(
    client, employee_user, monkeypatch
):
    from app.api import routes

    captured_calls = []

    def fake_ask(**kwargs):
        captured_calls.append(kwargs)
        return mock_result()

    monkeypatch.setattr(routes, "ask", fake_ask)
    monkeypatch.setattr(routes, "write_audit", lambda *args: None)

    login(client, "employee@test.com", "EmployeePass123!")

    first = client.post(
        "/api/chat",
        json={"question": "Tell me about annual leave."},
    )
    assert first.status_code == 200

    second = client.post(
        "/api/chat",
        json={"question": "Can I carry them forward?"},
    )
    assert second.status_code == 200

    assert first.json()["session_id"] != second.json()["session_id"]
    assert captured_calls[1]["conversation_history"] == []


def test_user_cannot_access_another_users_chat(
    client, employee_user, admin_user, db_session
):
    from app.models import ChatSession

    employee_chat = ChatSession(
        user_id=employee_user.id,
        title="Employee private chat",
    )
    db_session.add(employee_chat)
    db_session.commit()
    db_session.refresh(employee_chat)

    login(client, "admin@test.com", "AdminPassword123!")

    response = client.get(
        f"/api/chat/sessions/{employee_chat.id}"
    )

    assert response.status_code == 404


def test_user_cannot_send_message_to_another_users_session(
    client, employee_user, admin_user, db_session, monkeypatch
):
    from app.api import routes
    from app.models import ChatSession

    monkeypatch.setattr(routes, "ask", lambda **kwargs: mock_result())
    monkeypatch.setattr(routes, "write_audit", lambda *args: None)

    employee_chat = ChatSession(
        user_id=employee_user.id,
        title="Employee private chat",
    )
    db_session.add(employee_chat)
    db_session.commit()
    db_session.refresh(employee_chat)

    login(client, "admin@test.com", "AdminPassword123!")

    response = client.post(
        "/api/chat",
        json={
            "question": "Show me this chat",
            "session_id": employee_chat.id,
        },
    )

    assert response.status_code == 404


def test_chat_session_list_only_shows_current_users_chats(
    client, employee_user, admin_user, db_session
):
    from app.models import ChatSession

    db_session.add_all([
        ChatSession(user_id=employee_user.id, title="Employee chat"),
        ChatSession(user_id=admin_user.id, title="Admin chat"),
    ])
    db_session.commit()

    login(client, "employee@test.com", "EmployeePass123!")

    response = client.get("/api/chat/sessions")

    assert response.status_code == 200

    titles = [session["title"] for session in response.json()]

    assert "Employee chat" in titles
    assert "Admin chat" not in titles
