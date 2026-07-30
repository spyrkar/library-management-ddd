def _create_author_and_category(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    author = client.post("/api/v1/authors", json={"name": "Author X"}, headers=headers).json()
    category = client.post("/api/v1/categories", json={"name": "Category X"}, headers=headers).json()
    return author, category


def test_non_admin_cannot_create_book(client, member_token):
    headers = {"Authorization": f"Bearer {member_token}"}
    resp = client.post(
        "/api/v1/books",
        json={"title": "X", "isbn": "9780451524935", "author_id": 1, "category_id": 1},
        headers=headers,
    )
    assert resp.status_code == 403


def test_admin_can_create_and_list_book(client, admin_token):
    author, category = _create_author_and_category(client, admin_token)
    headers = {"Authorization": f"Bearer {admin_token}"}

    resp = client.post(
        "/api/v1/books",
        json={
            "title": "Domain-Driven Design",
            "isbn": "9780321125217",
            "author_id": author["id"],
            "category_id": category["id"],
            "total_copies": 2,
        },
        headers=headers,
    )
    assert resp.status_code == 201
    book = resp.json()
    assert book["available_copies"] == 2
    assert book["author_name"] == "Author X"

    listing = client.get("/api/v1/books").json()
    assert any(b["title"] == "Domain-Driven Design" for b in listing)

    search = client.get("/api/v1/books", params={"title": "domain"}).json()
    assert len(search) == 1


def test_get_missing_book_returns_404(client):
    resp = client.get("/api/v1/books/9999")
    assert resp.status_code == 404


def test_update_book_rejects_reducing_copies_below_existing(client, admin_token):
    author, category = _create_author_and_category(client, admin_token)
    headers = {"Authorization": f"Bearer {admin_token}"}
    book = client.post(
        "/api/v1/books",
        json={
            "title": "Some Book",
            "isbn": "9780134685991",
            "author_id": author["id"],
            "category_id": category["id"],
            "total_copies": 3,
        },
        headers=headers,
    ).json()

    resp = client.put(f"/api/v1/books/{book['id']}", json={"total_copies": 1}, headers=headers)
    assert resp.status_code == 422
