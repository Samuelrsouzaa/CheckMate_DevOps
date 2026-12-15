"""Testes de validacao de prioridade de tarefas (inclui falha controlada para CI)."""


def test_create_task_accepts_valid_priorities(client, auth_headers):
    checklist = client.post(
        "/api/checklists/",
        json={"name": "Estudos DevOps"},
        headers=auth_headers,
    ).json()

    for priority in ("HIGH", "MED", "LOW"):
        response = client.post(
            "/api/tasks/",
            json={
                "checklistId": checklist["id"],
                "title": f"Tarefa prioridade {priority}",
                "priority": priority,
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        assert response.json()["priority"] == priority


def test_create_task_rejects_invalid_priority(client, auth_headers):
    checklist = client.post(
        "/api/checklists/",
        json={"name": "Validacao de Schema"},
        headers=auth_headers,
    ).json()

    response = client.post(
        "/api/tasks/",
        json={
            "checklistId": checklist["id"],
            "title": "Tarefa com prioridade invalida",
            "priority": "INVALIDA",
        },
        headers=auth_headers,
    )
    assert response.status_code == 422
