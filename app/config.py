from pathlib import Path

from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).parent.parent


class Settings(BaseSettings):
    app_name: str = "yield-innovations"
    debug: bool = False

    database_url: str = ""
    redis_url: str = ""

    llm_provider: str = "anthropic"
    llm_api_key: str = ""

    spaces_bucket: str = ""
    spaces_region: str = ""
    spaces_key: str = ""
    spaces_secret: str = ""

    # Knowledge base paths
    knowledge_base_dir: Path = PROJECT_ROOT / "data" / "knowledge"
    products_json_path: Path = PROJECT_ROOT / "data" / "knowledge" / "products.json"
    product_lookup_path: Path = PROJECT_ROOT / "data" / "knowledge" / "product-lookup.json"
    educational_content_path: Path = PROJECT_ROOT / "json" / "yi-educational-content.json"

    # Output paths
    generated_dir: Path = PROJECT_ROOT / "generated"
    assets_dir: Path = PROJECT_ROOT / "assets"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
