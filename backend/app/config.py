import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = Path(__file__).resolve().parents[1]


def load_dotenv(path: Path) -> None:
    """Read a simple .env file. Existing environment variables win."""
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


class Settings:
    """Paths and photo-quality limits. Change the limits here, not in the UI."""

    def __init__(self, data_dir: Path | None = None):
        if data_dir is not None:
            self.data_dir = Path(data_dir)
        else:
            load_dotenv(ROOT_DIR / ".env")
            env_dir = os.environ.get("DATA_DIR")
            if env_dir:
                candidate = Path(env_dir)
                self.data_dir = candidate if candidate.is_absolute() else ROOT_DIR / candidate
            else:
                self.data_dir = BACKEND_DIR / "data"

        self.data_dir = self.data_dir.resolve()
        self.db_path = self.data_dir / "app.db"

        # Upload rules from the assignment.
        self.max_upload_bytes = 10 * 1024 * 1024
        self.min_width = 640
        self.min_height = 480
        self.max_long_side = 2000
        # Reject images that would expand into a huge bitmap.
        self.max_pixels = 40_000_000

        # Brightness is the average of the grey pixels, 0 (black) to 255 (white).
        self.min_brightness = 40.0
        self.max_brightness = 220.0
        # Variance of the Laplacian. Very flat or smeared photos score low.
        self.min_laplacian_variance = 15.0

    @property
    def database_url(self) -> str:
        return "sqlite:///" + self.db_path.as_posix()


def get_settings() -> Settings:
    return Settings()
