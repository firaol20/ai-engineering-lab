import os


def read_positive_int(env_var: str, default: int) -> int:
    """Read a positive integer from an environment variable, falling back to default."""
    raw = os.getenv(env_var)
    if raw is None:
        return default
    try:
        value = int(raw)
        return value if value > 0 else default
    except ValueError:
        return default
