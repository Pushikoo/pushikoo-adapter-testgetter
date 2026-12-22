# pushikoo-adapter-testgetter

Python 3.12 · [Pushikoo SDK](https://github.com/Pushikoo/pushikoo-sdk-python/tree/v0.3.0) · HTTP 协议 1.0.0 · AGPL-3.0-only

这是一个完全离线的 Getter：模拟接口没有列表缓存，任意 ID 可以直接冷 fetch。响应只带 Markdown、元数据和逻辑文件引用。插件不向外站发请求，也不保存实例配置。

## 配置与行为

- 插件级：`{"get_list_option":{"count":2},"mockapi_delay":0.1}`。`count` 是非负整数；延迟单位为秒，每次 list 或 fetch 等待一次。
- 可选 `get_list_option.ids`：不重复的非空字符串数组，给定时覆盖 `count`，空数组表示空列表。省略或 null 时依次返回 `post-1` 到 `post-N`。
- 实例级：`{"userid":"123456"}`；可选 `token` 是 writeOnly 字符串，默认空，仅作演示，不要填真实密钥。值为 `expired` 时，list 和 fetch 都返回 `action_required`；有公网页面时指向当前实例的说明页，否则省略链接。

| 请求 ID | fetch 结果 |
|---|---|
| `gone` | 内容不存在，返回 gone |
| `retry` | 模拟上游繁忙，error，retryable=true |
| `error` | 内容无效，error，retryable=false |
| `drop` | 正文以 DONOT 开头，供 testprocesser 测试 |
| 其他 | 由 ID 构造模拟文章，原文链接只是示例，不下载 |

成功 ID 按请求顺序合并成一个 message，首个为主 ID，`covers` 包含全部成功 ID；没有成功 ID 就不上传文件。每条消息随当前调用上传一张 2×2 PNG 和一份 posts.txt，正文只引用 `pushikoo://files/<uuid>`。标题、作者、时间、链接放在元数据中。

## 页面与端到端测试

经主程序访问 `/plugins/pushikoo-adapter-testgetter/ui/`。内部路由在 [ui.py](src/pushikoo_adapter_testgetter/ui.py)，包括 `/ui/`、`/ui/protected`、`/ui/instances/{instance_id}/` 和相应的 `protected` 子路由。页面链接均为相对路径，SDK 负责全路由会话鉴权。实例页仅展示传入的 ID 和恢复步骤，不读取宿主配置。

1. 使用默认配置串联 testgetter → testprocesser → testpusher。第一次执行建立基线，不推送。
2. 把 `get_list_option.count` 改成 4 再执行。预期 `post-3`、`post-4` 合并为一条，首段 A 变为 B，推送记录含两个文件。再次执行没有新 ID。
3. 把 `get_list_option.ids` 设为 `["drop"]`，再次执行应丢弃且不推送。改为 `["gone","retry","error"]` 可独立测试部分失败。主程序按流程和 getter 实例去重；重复演示请换新 ID 或新建测试流程。

## 启动

与主程序共用 compose 内网，在已有的 `services` 下添加以下服务。示例无持久状态，不需要数据卷，不向宿主机暴露端口。注册密钥使用主程序的同一环境变量，不要提交到仓库。

```yaml
services:
  testgetter:
    image: ghcr.io/pushikoo/pushikoo-adapter-testgetter:rewrite
    restart: unless-stopped
    environment:
      PUSHIKOO_URL: http://pushikoo:8000
      PUSHIKOO_PLUGIN_URL: http://testgetter:8000
      PUSHIKOO_JOIN_SECRET: ${PUSHIKOO_JOIN_SECRET}
```

SDK 在注册后提供受保护的 `/manifest`、`/health` 和 `POST /getter/list`、`POST /getter/fetch`。每个容器只运行一个 worker。

## 开发与发布

```bash
uv sync --locked
uv run ruff check
uv run ruff format --check
uv run pytest -q
docker build --pull -t testgetter:local .
```

[测试](test/test_basic.py) 用 SDK 的假宿主调用插件，不依赖线上环境。推送 `rewrite` 后 [GitHub Actions](.github/workflows/image.yml) 先跑测试，再构建镜像、运行独立协议 1.0.0 一致性检查。通过后发布 `:rewrite` 和 `:sha-<7 位提交哈希>`；固定版本测试建议用后者。正式版标签 `vX.Y.Z` 对应镜像 `:X.Y.Z`。不再发布到 PyPI。
