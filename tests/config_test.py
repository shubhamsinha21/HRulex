import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent 
sys.path.insert(0, str(PROJECT_ROOT))

from app.core.config import get_settings

settings = get_settings()

print(f"App name: {settings.app_name}")