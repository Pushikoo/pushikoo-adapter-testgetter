"""Configuration form translations."""

DATA = {
    "plugin.mockapi_delay": {
        "zh": {
            "title": "模拟延迟（秒）",
            "description": "每次模拟 API 调用前等待的秒数，默认 `0.1`；仅用于测试。",
        },
        "en": {
            "title": "Mock delay (seconds)",
            "description": "Seconds to wait before each simulated API call; "
            "defaults to `0.1`. Test use only.",
        },
        "ja": {
            "title": "テスト用遅延（秒）",
            "description": "テスト用 API 呼び出しごとに待つ秒数で、既定は `0.1` です。テスト専用です。",
        },
    },
    "plugin.get_list_option": {
        "zh": {
            "title": "列表选项",
            "description": "控制模拟 getter 的列表长度和固定列表；仅用于测试。",
        },
        "en": {
            "title": "List options",
            "description": "Controls the simulated getter's list length and "
            "fixed IDs. Test use only.",
        },
        "ja": {
            "title": "リスト設定",
            "description": "テスト用 getter のリスト件数と固定 ID を設定します。テスト専用です。",
        },
    },
    "plugin.$defs.GetListOption": {
        "zh": {
            "title": "列表选项",
            "description": "模拟 getter 的列表生成设置；仅用于测试。",
        },
        "en": {
            "title": "List options",
            "description": "Settings for generating the simulated "
            "getter list. Test use only.",
        },
        "ja": {
            "title": "リスト設定",
            "description": "テスト用 getter のリスト生成設定です。テスト専用です。",
        },
    },
    "plugin.get_list_option.count": {
        "zh": {
            "title": "列表数量",
            "description": "未设置固定列表时返回的模拟 ID 数量，默认 `2`，必须不小于 "
            "`0`；仅用于测试。",
        },
        "en": {
            "title": "List count",
            "description": "Number of simulated IDs returned without "
            "a fixed list; defaults to `2`, must be "
            "`0` or greater. Test use only.",
        },
        "ja": {
            "title": "リスト件数",
            "description": "固定リスト未設定時に返すテスト用 ID の数で、既定は `2`、`0` "
            "以上です。テスト専用です。",
        },
    },
    "plugin.get_list_option.ids": {
        "zh": {
            "title": "固定 ID 列表",
            "description": "端到端测试用的固定 ID 列表（如 "
            '`["gone","retry"]`）；设置后覆盖列表数量，仅用于测试。',
        },
        "en": {
            "title": "Fixed IDs",
            "description": "Fixed ID list for end-to-end tests, for "
            'example `["gone","retry"]`. Overrides the '
            "list count when set; empty generates from "
            "the count. Test use only.",
        },
        "ja": {
            "title": "固定 ID リスト",
            "description": "E2E テスト用の固定 ID "
            'リスト（例：`["gone","retry"]`）です。設定するとリスト件数を上書きし、空欄なら件数から生成します。テスト専用です。',
        },
    },
    "instance.token": {
        "zh": {
            "title": "模拟令牌",
            "description": "测试用凭据，值为 `expired` 时列表和抓取都会提示登录过期；请勿填写真实密钥。",
        },
        "en": {
            "title": "Mock token",
            "description": "Credential for tests only; the value `expired` makes "
            "listing and fetching report an expired login. Do not "
            "enter a real secret.",
        },
        "ja": {
            "title": "テスト用トークン",
            "description": "テスト専用の認証情報です。値が `expired` "
            "の場合は一覧・取得ともにログイン期限切れを通知します。本物のシークレットは入力しないでください。",
        },
    },
    "instance.userid": {
        "zh": {
            "title": "用户 ID",
            "description": "模拟消息中显示的用户 ID，默认 `123456`；仅用于测试。",
        },
        "en": {
            "title": "User ID",
            "description": "User ID shown in simulated messages; defaults to "
            "`123456`. Test use only.",
        },
        "ja": {
            "title": "ユーザー ID",
            "description": "テスト用メッセージに表示するユーザー ID で、既定は `123456` です。テスト専用です。",
        },
    },
}


def extra(path: str) -> dict:
    return {"x-i18n": DATA[path]}
