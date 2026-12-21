"""All routes, including the two protected examples, use SDK session auth."""

from html import escape

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

pages = APIRouter()


@pages.get("/", response_class=HTMLResponse)
def home() -> str:
    return """<!doctype html><html lang="zh"><meta charset="utf-8">
    <title>TestGetter</title><h1>示例插件 TestGetter</h1>
    <a href="protected">插件鉴权检查</a> · <a href="instances/demo/">实例页面示例</a></html>"""


@pages.get("/protected")
def protected() -> dict[str, str]:
    return {"message": "This is protected content."}


@pages.get("/instances/{instance_id}/", response_class=HTMLResponse)
def instance(instance_id: str) -> str:
    return f"""<!doctype html><html lang="zh"><meta charset="utf-8">
    <title>TestGetter 实例</title><h1>实例 {escape(instance_id)}</h1>
    <p>如遇模拟登录过期，请在主程序的实例设置中将 token 改为非 expired 的值。</p>
    <a href="protected">实例鉴权检查</a> · <a href="../../">返回插件页面</a></html>"""


@pages.get("/instances/{instance_id}/protected")
def instance_protected(instance_id: str) -> dict[str, str]:
    return {"message": "This is protected content.", "instance_id": instance_id}
