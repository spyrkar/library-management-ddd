def _make_single_copy_book(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    author = client.post("/api/v1/authors", json={"name": "Sole Author"}, headers=headers).json()
    category = client.post("/api/v1/categories", json={"name": "Sole Category"}, headers=headers).json()
    book = client.post(
        "/api/v1/books",
        json={
            "title": "Scarce Book",
            "isbn": "9780132350884",
            "author_id": author["id"],
            "category_id": category["id"],
            "total_copies": 1,
        },
        headers=headers,
    ).json()
    return book


def _register_and_login(client, email):
    resp = client.post(
        "/api/v1/auth/register", json={"name": "Someone", "email": email, "password": "SomePass123"}
    )
    return resp.json()["access_token"]


def test_borrow_and_return_flow(client, admin_token):
    book = _make_single_copy_book(client, admin_token)
    borrower_token = _register_and_login(client, "borrower@example.com")
    headers = {"Authorization": f"Bearer {borrower_token}"}

    borrow_resp = client.post("/api/v1/loans", json={"book_id": book["id"]}, headers=headers)
    assert borrow_resp.status_code == 201
    loan = borrow_resp.json()
    assert loan["status"] == "ACTIVE"

    book_after = client.get(f"/api/v1/books/{book['id']}").json()
    assert book_after["available_copies"] == 0

    my_loans = client.get("/api/v1/loans/me", headers=headers).json()
    assert len(my_loans) == 1

    return_resp = client.post(f"/api/v1/loans/{loan['id']}/return", headers=headers)
    assert return_resp.status_code == 200
    assert return_resp.json()["status"] == "RETURNED"

    book_after_return = client.get(f"/api/v1/books/{book['id']}").json()
    assert book_after_return["available_copies"] == 1


def test_cannot_borrow_when_no_copies_available(client, admin_token):
    book = _make_single_copy_book(client, admin_token)
    first_borrower = _register_and_login(client, "first@example.com")
    second_borrower = _register_and_login(client, "second@example.com")

    client.post(
        "/api/v1/loans",
        json={"book_id": book["id"]},
        headers={"Authorization": f"Bearer {first_borrower}"},
    )

    resp = client.post(
        "/api/v1/loans",
        json={"book_id": book["id"]},
        headers={"Authorization": f"Bearer {second_borrower}"},
    )
    assert resp.status_code == 409


def test_reservation_blocked_while_copy_available(client, admin_token):
    book = _make_single_copy_book(client, admin_token)
    token = _register_and_login(client, "reserver@example.com")

    resp = client.post(
        "/api/v1/reservations",
        json={"book_id": book["id"]},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_reservation_fulfilled_automatically_on_return(client, admin_token):
    book = _make_single_copy_book(client, admin_token)
    borrower_token = _register_and_login(client, "borrower2@example.com")
    reserver_token = _register_and_login(client, "reserver2@example.com")

    borrow_resp = client.post(
        "/api/v1/loans",
        json={"book_id": book["id"]},
        headers={"Authorization": f"Bearer {borrower_token}"},
    )
    loan_id = borrow_resp.json()["id"]

    reserve_resp = client.post(
        "/api/v1/reservations",
        json={"book_id": book["id"]},
        headers={"Authorization": f"Bearer {reserver_token}"},
    )
    assert reserve_resp.status_code == 201

    client.post(
        f"/api/v1/loans/{loan_id}/return", headers={"Authorization": f"Bearer {borrower_token}"}
    )

    reserver_loans = client.get(
        "/api/v1/loans/me", headers={"Authorization": f"Bearer {reserver_token}"}
    ).json()
    assert len(reserver_loans) == 1
    assert reserver_loans[0]["status"] == "ACTIVE"

    reserver_reservations = client.get(
        "/api/v1/reservations/me", headers={"Authorization": f"Bearer {reserver_token}"}
    ).json()
    assert reserver_reservations[0]["status"] == "FULFILLED"


def test_cannot_return_someone_elses_loan(client, admin_token):
    book = _make_single_copy_book(client, admin_token)
    owner_token = _register_and_login(client, "owner@example.com")
    other_token = _register_and_login(client, "other@example.com")

    loan = client.post(
        "/api/v1/loans",
        json={"book_id": book["id"]},
        headers={"Authorization": f"Bearer {owner_token}"},
    ).json()

    resp = client.post(
        f"/api/v1/loans/{loan['id']}/return", headers={"Authorization": f"Bearer {other_token}"}
    )
    assert resp.status_code == 403
