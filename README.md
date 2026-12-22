# pushikoo-adapter-testgetter

Example [Pushikoo](https://github.com/Pushikoo/Pushikoo) getter. It generates posts locally, without network access, and is meant for trying out flows and as a template for new getters.

## Configuration

Plugin:

| Field | Default | Meaning |
|---|---|---|
| `get_list_option.count` | `2` | Number of listed posts, `post-1` to `post-N` |
| `get_list_option.ids` | unset | Exact list of IDs. Overrides `count`; an empty array lists nothing |
| `mockapi_delay` | `0.1` | Delay of each `list` and `fetch` call in seconds |

Instance:

| Field | Default | Meaning |
|---|---|---|
| `userid` | `"123456"` | Example field |
| `token` | `""` | Example of a secret field. The value `expired` makes every call return `action_required` |

## Behavior

`fetch` accepts any ID. All IDs without a special meaning are combined into one message with a PNG image and a text attachment.

| ID | Result |
|---|---|
| `gone` | `gone` |
| `retry` | Retryable error |
| `error` | Non-retryable error |
| `drop` | Message whose body starts with `DONOT`, which `testprocesser` drops |
| Others | Combined message covering all of them |

The plugin UI at `/plugins/pushikoo-adapter-testgetter/ui/` shows how pages and per-instance pages work.

## Trying a flow

Connect testgetter → testprocesser → testpusher.

1. The first run records the baseline and pushes nothing.
2. Set `get_list_option.count` to 4 and run again. `post-3` and `post-4` arrive as one message, with `A` replaced by `B` in the first paragraph.
3. Set `get_list_option.ids` to `["drop"]`. The message is dropped. `["gone", "retry", "error"]` shows partial failures.

The host remembers IDs per flow. Use new IDs or a new flow to repeat a step.

## Deployment

Add the service to the Compose project of the [Pushikoo](https://github.com/Pushikoo/Pushikoo) host:

```yaml
services:
  testgetter:
    image: ghcr.io/pushikoo/pushikoo-adapter-testgetter:<version>
    restart: unless-stopped
    environment:
      PUSHIKOO_URL: http://pushikoo:8000
      PUSHIKOO_PLUGIN_URL: http://testgetter:8000
      PUSHIKOO_JOIN_SECRET: ${PUSHIKOO_JOIN_SECRET}
```

`PUSHIKOO_JOIN_SECRET` is the registration secret of the host. The plugin registers itself; do not publish its port. The plugin keeps no state and needs no volume.

## Development

```sh
uv sync --locked
uv run ruff check && uv run ruff format --check
uv run pytest -q
docker build -t pushikoo-adapter-testgetter:local .
```

The tests run offline. CI also runs the [conformance checker](https://github.com/Pushikoo/Pushikoo/blob/main/protocol/README.md#conformance-checker) against the image. A `vX.Y.Z` tag publishes the image and creates a GitHub release.
