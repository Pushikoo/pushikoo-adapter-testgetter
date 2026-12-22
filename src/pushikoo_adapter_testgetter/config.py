from pushikoo_sdk.models import Ids
from pydantic import BaseModel, ConfigDict, Field

from .i18n import extra


class GetListOption(BaseModel):
    model_config = ConfigDict(json_schema_extra=extra("plugin.$defs.GetListOption"))
    count: int = Field(
        2,
        ge=0,
        description="模拟列表长度；增加此值可产生新 ID",
        json_schema_extra=extra("plugin.get_list_option.count"),
    )
    ids: Ids | None = Field(
        None,
        description="端到端测试用固定列表；设置后覆盖 count",
        json_schema_extra=extra("plugin.get_list_option.ids"),
    )


class AdapterConfig(BaseModel):
    get_list_option: GetListOption = Field(
        default_factory=GetListOption,
        json_schema_extra=extra("plugin.get_list_option"),
    )
    mockapi_delay: float = Field(
        0.1,
        ge=0,
        description="每次模拟 API 调用的延迟（秒）",
        json_schema_extra=extra("plugin.mockapi_delay"),
    )


class InstanceConfig(BaseModel):
    token: str = Field(
        "",
        repr=False,
        json_schema_extra={**extra("instance.token"), "writeOnly": True},
        description="模拟凭据，expired 表示已过期",
    )
    userid: str = Field("123456", json_schema_extra=extra("instance.userid"))
