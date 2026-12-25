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

    def __init__(self, data_dir: Path | None = None, seed_sample_project: bool | None = None):
        self.root_dir = ROOT_DIR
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

        static_env = os.environ.get("STATIC_DIR")
        if static_env:
            static = Path(static_env)
            self.static_dir = static if static.is_absolute() else ROOT_DIR / static
        else:
            self.static_dir = ROOT_DIR / "frontend" / "dist"
        self.static_dir = self.static_dir.resolve()

        if seed_sample_project is None:
            self.seed_sample_project = os.environ.get("SEED_SAMPLE_PROJECT", "true").lower() != "false"
        else:
            self.seed_sample_project = seed_sample_project

        self.ai_preview_url = os.environ.get("AI_PREVIEW_URL", "").strip()
        self.ai_preview_api_key = os.environ.get("AI_PREVIEW_API_KEY", "").strip()
        self.ai_preview_prompt = os.environ.get(
            "AI_PREVIEW_PROMPT",
            "Enhance this house exterior renovation preview to look more realistic. "
            "Keep the same composition and materials.",
        )
        self.ai_preview_timeout_seconds = float(os.environ.get("AI_PREVIEW_TIMEOUT_SECONDS", "90"))

        cors = os.environ.get("CORS_ALLOW_ORIGIN_REGEX", "").strip()
        self.cors_allow_origin_regex = cors or r"http://(localhost|127\.0\.0\.1)(:\d+)?|https://.*"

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

    @property
    def ai_preview_configured(self) -> bool:
        return bool(self.ai_preview_url)

    @property
    def serve_frontend(self) -> bool:
        return (self.static_dir / "index.html").is_file()


def get_settings() -> Settings:
    return Settings()
