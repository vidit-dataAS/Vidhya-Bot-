"""Test configuration.

Online-only: tests run against the real providers configured in `.env`
(live Groq inference, real sentence-transformers embeddings, persistent
Chroma). There is no mock provider in the codebase; if the environment is
misconfigured the suite fails loudly, exactly like the app itself would.
"""
import os
import sys

# Ensure the backend root (containing the `app` package and `.env`) is the
# working directory, so pydantic-settings finds `.env` regardless of where
# pytest is invoked from.
_BACKEND_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(_BACKEND_ROOT)
sys.path.insert(0, _BACKEND_ROOT)
