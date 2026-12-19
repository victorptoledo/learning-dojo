"""Stage 2 contract: other people's notes stay theirs; search and pages treat input as data."""

from app import ORIGIN


def add(world, client, title, body="body"):
    response = client.post(
        "/notes",
        json={"title": title, "body": body},
        headers={"X-CSRF-Token": world.csrf(client), "Origin": ORIGIN},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_a_note_of_someone_else_does_not_exist(world):
    alice = world.logged_in("alice")
    bob = world.logged_in("bob")
    mine = add(world, alice, "alice's diary")
    assert alice.get(f"/notes/{mine}").json()["title"] == "alice's diary"
    assert bob.get(f"/notes/{mine}").status_code == 404, (
        "same answer as a note that does not exist"
    )
    assert bob.get("/notes/9999").status_code == 404
    assert bob.get(f"/notes/{mine}/page").status_code == 404


def test_search_matches_titles_literally(world):
    alice = world.logged_in("alice")
    for title in ["100% done", "1000 tasks", "snake_case", "snakeXcase", "back\\slash"]:
        add(world, alice, title)

    def titles(q):
        return [n["title"] for n in alice.get("/notes", params={"q": q}).json()]

    assert titles("100%") == ["100% done"]
    assert titles("snake_") == ["snake_case"]
    assert titles("k\\s") == ["back\\slash"]
    assert titles("") == [
        "100% done",
        "1000 tasks",
        "snake_case",
        "snakeXcase",
        "back\\slash",
    ]


def test_search_cannot_be_injected(world):
    alice = world.logged_in("alice")
    bob = world.logged_in("bob")
    add(world, bob, "bob's secret plan")
    add(world, alice, "alice's list")
    for attack in [
        "' OR '1'='1",
        "%' OR owner_id <> 0 --",
        "x' UNION SELECT id, password FROM users --",
    ]:
        response = alice.get("/notes", params={"q": attack})
        assert response.status_code == 200, attack
        assert response.json() == [], attack
    assert [n["title"] for n in alice.get("/notes", params={"q": "'"}).json()] == [
        "alice's list"
    ]


def test_the_page_escapes_the_note(world):
    alice = world.logged_in("alice")
    note = add(
        world,
        alice,
        "<img src=x onerror=alert(1)>",
        'line one\n<script>steal(document.cookie)</script>\n"quoted" & done',
    )
    page = alice.get(f"/notes/{note}/page").text
    assert "<img src=x" not in page and "<script>steal" not in page
    assert "<h1>&lt;img src=x onerror=alert(1)&gt;</h1>" in page
    assert (
        "<p>line one<br>&lt;script&gt;steal(document.cookie)&lt;/script&gt;<br>&quot;quoted&quot; &amp; done</p>"
        in page
    )
