"""Top-level package marker for the repository `api` package.

This file makes the `api` directory a proper Python package so local
imports like `import api.price_service` resolve to the project's code
instead of any similarly-named package installed in the environment.
"""

__all__ = [
    # allow `from api import price_service` style imports
]
