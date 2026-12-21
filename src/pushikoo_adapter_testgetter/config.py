from pushikoo_sdk.models import Ids
from pydantic import BaseModel, Field


class GetListOption(BaseModel):
    count: int = Field(2, ge=0, description="模拟列表长度；增加此值可产生新 ID")
    ids: Ids | None = Field(None, description="端到端测试用固定列表；设置后覆盖 count")


class AdapterConfig(BaseModel):
    get_list_option: GetListOption = Field(default_factory=GetListOption)
    mockapi_delay: float = Field(0.1, ge=0, description="每次模拟 API 调用的延迟（秒）")


class InstanceConfig(BaseModel):
    token: str = Field(
        "",
        repr=False,
        json_schema_extra={"writeOnly": True},
        description="模拟凭据，expired 表示已过期",
    )
    userid: str = "123456"
