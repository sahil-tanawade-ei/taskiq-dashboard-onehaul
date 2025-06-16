import sys
from pathlib import Path

# Add the root directory to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from app.core.config import settings

import uvicorn

if __name__ == "__main__" and not settings.is_production:
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8001,
        reload=True,
        log_level="debug"
    )
