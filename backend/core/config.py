from pathlib import Path
from typing import Union

BASE_DIR = Path(__file__).resolve().parents[1]
DOMAINS_DIR = BASE_DIR / "domains"


def domain_config_path(domain: str) -> Path:
    return DOMAINS_DIR / domain / "config.yaml"


def resolve_data_path(path_value: Union[str, Path]) -> Path:
    path = Path(path_value)
    if path.is_absolute():
        return path
    return (BASE_DIR / path).resolve()
