"""Settings read from the environment (.env at the root of the repository)."""

import os

MODEL = os.getenv("LC_MODEL", "google_genai:gemini-3.5-flash")
