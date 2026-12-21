from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from importlib.metadata import version
from urllib.parse import quote

from pushikoo_sdk import (
    ActionRequired,
    Author,
    Error,
    Fetched,
    FetchError,
    Getter,
    Gone,
    Message,
    create_app,
)
from pushikoo_sdk.context import CallContext
from pushikoo_sdk.markdown import escape
from pushikoo_sdk.plugin import FetchItem

from .api import SWATCH, post_text, post_url
from .config import AdapterConfig, InstanceConfig
from .ui import pages

type Context = CallContext[AdapterConfig, InstanceConfig]


async def begin_request(ctx: Context) -> None:
    if ctx.instance_config.token == "expired":
        page = f"instances/{quote(ctx.instance_id, safe='')}/"
        raise ActionRequired(
            "模拟登录已过期，请更新实例 token",
            ctx.public_ui_url + page if ctx.public_ui_url else None,
        )
    await asyncio.sleep(ctx.config.mockapi_delay)


async def article(ctx: Context, ids: list[str]) -> Fetched:
    # One logical file per upload. Only the URI belongs in Markdown.
    text = "\n\n".join(escape(post_text(i)) for i in ids)
    picture = await ctx.upload("swatch.png", SWATCH, "image/png")
    attachment = await ctx.upload("posts.txt", "\n".join(ids).encode(), "text/plain")
    user = ctx.instance_config.userid
    message = Message(
        source_id=ids[0],
        ts=datetime.now(UTC),
        title=f"Post {ids[0]}" if len(ids) == 1 else "Aggregated Messages",
        author=Author(id=user, name=f"MockUser {user}"),
        urls=[post_url(i) for i in ids],
        body=f"{text}\n\n![A sample]({picture})\n\n[posts.txt]({attachment})",
        extra={"ip_location": "Tokyo", "author_statement": "Mock data"},
    )
    return Fetched(id=ids[0], covers=ids, message=message)


class TestGetter(Getter):
    name = "pushikoo-adapter-testgetter"
    version = version(name)
    config_model = AdapterConfig
    instance_config_model = InstanceConfig
    ui = pages

    async def list(self, ctx: Context) -> list[str]:
        await begin_request(ctx)
        options = ctx.config.get_list_option
        if options.ids is not None:
            return options.ids
        return [f"post-{n + 1}" for n in range(options.count)]

    async def fetch(self, ctx: Context, ids: list[str]) -> list[FetchItem]:
        await begin_request(ctx)
        results: list[FetchItem] = []
        live = []
        for key in ids:
            if key == "gone":
                results.append(Gone(id=key))
            elif key in {"retry", "error"}:
                retry = key == "retry"
                error = Error(
                    code="busy" if retry else "invalid_post",
                    message="稍后重试" if retry else "模拟内容无效",
                    retryable=retry,
                )
                results.append(FetchError(id=key, error=error))
            else:
                live.append(key)
        if live:
            results.insert(0, await article(ctx, live))
        return results


app = create_app(TestGetter())
