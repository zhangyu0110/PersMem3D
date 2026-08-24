from persmem3d.client import CompatibleAPIClient


def test_headers_do_not_require_a_key():
    client = CompatibleAPIClient(api_key=None)
    assert client.headers == {"Content-Type": "application/json"}


def test_build_text_message():
    messages = CompatibleAPIClient.build_messages("hello", [])
    assert messages == [{"role": "user", "content": "hello"}]


def test_build_image_message():
    messages = CompatibleAPIClient.build_messages("hello", ["abc"])
    content = messages[0]["content"]
    assert content[0] == {"type": "text", "text": "hello"}
    assert content[1]["image_url"]["url"].endswith("abc")
