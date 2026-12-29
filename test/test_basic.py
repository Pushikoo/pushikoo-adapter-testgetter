from datetime import datetime

import pytest
from pushikoo_sdk.markdown import parser
from pushikoo_sdk.testing import plugin_client

from pushikoo_adapter_testgetter import TestGetter as Plugin
from pushikoo_adapter_testgetter.api import SWATCH


async def test_list_and_baseline():
    async with plugin_client(Plugin()) as test:
        manifest = (await test.client.get("/manifest")).json()
        assert manifest["name"] == "pushikoo-adapter-testgetter"
        assert manifest["ui"] and manifest["role"] == "getter"
        token = manifest["instance_config_schema"]["properties"]["token"]
        assert token["writeOnly"] and "default" not in token
        for opts, expected in [
            ({}, ["post-1", "post-2"]),
            ({"count": 0}, []),
            ({"count": 3}, ["post-1", "post-2", "post-3"]),
            ({"ids": ["gone", "retry"]}, ["gone", "retry"]),
        ]:
            ctx = {"config": {"get_list_option": opts, "mockapi_delay": 0}}
            response = await test.call("/getter/list", context=ctx)
            assert response.json() == expected
        assert not test.host.files


async def test_cold_fetch_and_uploads():
    async with plugin_client(Plugin()) as test:
        ctx = {"instance_config": {"userid": "person"}, "call_id": "cold"}
        result = await test.call("/getter/fetch", context=ctx, ids=["**a**"])
        (item,) = result.json()["results"]
        assert item["status"] == "message" and item["covers"] == ["**a**"]
        msg = item["message"]
        assert msg["source_id"] == item["id"] == "**a**"
        assert msg["author"]["id"] == "person"
        assert datetime.fromisoformat(msg["ts"]).tzinfo is not None
        assert msg["urls"] == ["https://example.org/posts/%2A%2Aa%2A%2A"]
        assert msg["title"] not in msg["body"]
        assert "**a** *literal*" in parser().render(msg["body"])
        assert len(test.host.files) == 2
        for key, (data, mime, call_id) in test.host.files.items():
            assert call_id == "cold"
            assert f"pushikoo://files/{key}" in msg["body"]
            if mime == "image/png":
                assert data == SWATCH and data.startswith(b"\x89PNG")
            else:
                assert mime == "text/plain" and data == b"**a**"


async def test_aggregate_and_partial_errors():
    async with plugin_client(Plugin()) as test:
        result = await test.call(
            "/getter/fetch", ids=["gone", "a", "retry", "b", "error"]
        )
        article, gone, retry, error = result.json()["results"]
        assert article["covers"] == ["a", "b"]
        assert article["message"]["source_id"] == article["id"] == "a"
        assert len(article["message"]["urls"]) == 2
        assert gone == {"id": "gone", "status": "gone"}
        assert retry["status"] == error["status"] == "error"
        assert retry["id"] == "retry" and retry["error"]["retryable"]
        assert error["id"] == "error" and not error["error"]["retryable"]
        assert len(test.host.files) == 2
        await test.call("/getter/fetch", ids=["gone", "retry"])
        assert len(test.host.files) == 2


@pytest.mark.parametrize("base", [None, "https://host/plugins/test/ui/"])
async def test_action_required(base):
    async with plugin_client(Plugin()) as test:
        ctx = {
            "public_ui_url": base,
            "instance_id": "a b",
            "instance_config": {"token": "expired"},
        }
        for path, payload in [("/getter/list", {}), ("/getter/fetch", {"ids": ["a"]})]:
            result = await test.call(path, context=ctx, **payload)
            assert result.status_code == 502
            error = result.json()
            assert error["code"] == "action_required" and error["retryable"]
            assert error.get("action_url") == (
                base + "instances/a%20b/" if base else None
            )
        assert not test.host.files


async def test_pages_behind_proxy():
    async with plugin_client(Plugin()) as test:
        client = test.client
        client.headers["X-Forwarded-Prefix"] = "/plugins/pushikoo-adapter-testgetter"
        for page in ["/ui/", "/ui/instances/demo/"]:
            for path in [page, page + "protected"]:
                assert (
                    await client.get(path, headers={"Authorization": ""})
                ).status_code == 401
            assert (await client.get(page + "protected")).status_code == 200
            assert 'href="protected"' in (await client.get(page)).text
        assert 'href="instances/demo/"' in (await client.get("/ui/")).text
        assert "&lt;i&gt;" in (await client.get("/ui/instances/%3Ci%3E/")).text
