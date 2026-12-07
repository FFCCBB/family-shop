"""全局配置。

为什么用 pydantic-settings 而不是直接 os.getenv？
  - 环境变量自动映射成有类型的字段（端口是 int，不是字符串）
  - 缺必填项时启动即报错，不会跑半天才发现配置错了
  - .env 文件本地开发方便，生产用环境变量覆盖，规则一致

用法：from app.config import settings
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# 项目根目录（本文件的上两级：app/config.py -> app -> 项目根）
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """从 .env 或环境变量读取的配置。"""

    # 数据库文件位置。默认放在项目根的 data/ 下，跟代码分开，备份时只拷这个目录。
    db_path: Path = BASE_DIR / "data" / "family_shop.db"

    # 服务监听地址。设计文档要求"别裸奔公网"，默认只绑本机。
    # 家里人从手机访问时改成 0.0.0.0，并确保在路由器内网、不要端口映射到公网。
    host: str = "127.0.0.1"
    port: int = 8000

    # 应用标题，直接显示在 Swagger 文档页上
    app_name: str = "家里购 API"

    # pydantic-settings 的配置：读 .env 文件，忽略未知字段（避免环境变量多了就崩）
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


# 全局单例：整个应用共享一份配置，不要到处重新实例化
settings = Settings()
