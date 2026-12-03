import pytest

from utils.data_loader import load_json

pytestmark = pytest.mark.api
POST_DATA = load_json("data/posts.json")


def assert_post_schema(post):
    assert isinstance(post, dict)
    expected_types = {"id": int, "userId": int, "title": str, "body": str}
    assert expected_types.keys() <= post.keys()
    for field, expected_type in expected_types.items():
        assert type(post[field]) is expected_type, f"Unexpected type for {field}: {post[field]!r}"


def test_api_001_get_posts(api_client):
    response = api_client.get("/posts")
    assert response.status_code == 200, response.text
    posts = response.json()
    assert isinstance(posts, list)
    assert posts
    for post in posts:
        assert_post_schema(post)
    assert any(post["id"] == 1 for post in posts)


def test_api_002_get_existing_post(api_client):
    response = api_client.get("/posts/1")
    assert response.status_code == 200, response.text
    post = response.json()
    assert_post_schema(post)
    assert post["id"] == 1
    assert post["userId"] == 1
    assert post["title"] == "sunt aut facere repellat provident occaecati excepturi optio reprehenderit"
    assert post["body"]


def test_api_003_get_missing_post(api_client):
    response = api_client.get("/posts/99999")
    assert response.status_code == 404, response.text
    assert isinstance(response.json(), dict)
    assert response.json() == {}


@pytest.mark.parametrize("payload", POST_DATA, ids=lambda payload: f"user-{payload['userId']}")
def test_api_004_create_post(api_client, payload):
    response = api_client.post("/posts", payload)
    assert response.status_code == 201, response.text
    post = response.json()
    assert_post_schema(post)
    assert post["id"] > 0
    for field, value in payload.items():
        assert post[field] == value


def test_api_005_delete_post(api_client):
    response = api_client.delete("/posts/1")
    assert response.status_code == 200, response.text
    assert isinstance(response.json(), dict)
    assert response.json() == {}
