"""Jinja2 environment and the shared context every page template needs."""

import hashlib
from typing import Any, Dict

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from . import config

TEMPLATE_DIR = config.ROOT_DIR / "templates"

FAVICON = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Crect width='32' height='32' rx='7' fill='%23141a24'/%3E"
    "%3Ccircle cx='25' cy='7' r='2.4' fill='%23c2412d'/%3E"
    "%3Ctext x='16' y='21' font-size='13' font-family='Georgia,serif' "
    "font-weight='bold' fill='%23faf9f5' text-anchor='middle'%3EAI%3C/text%3E%3C/svg%3E"
)

_ENV = Environment(
    loader=FileSystemLoader(str(TEMPLATE_DIR)),
    autoescape=select_autoescape(["html"]),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=True,
)


def site_context() -> Dict[str, Any]:
    """Values shared by every template, derived from builder/config.py."""
    return {
        "title": config.SITE_TITLE,
        "subtitle": config.SITE_SUBTITLE,
        "description": config.SITE_DESCRIPTION,
        "base_url": config.SITE_BASE_URL,
        "github_repo": config.GITHUB_REPO,
    }


def _asset_version() -> str:
    """Short hash of client assets so browsers never serve a stale app.js."""
    sha = hashlib.sha256()
    for path in sorted(config.ASSETS_SRC.glob("*")):
        if path.is_file() and path.suffix in (".js", ".css"):
            sha.update(path.read_bytes())
    return sha.hexdigest()[:8]


def render(template_name: str, **context: Any) -> str:
    """Render a template with the shared defaults filled in."""
    defaults: Dict[str, Any] = {
        "site": site_context(),
        "asset_v": _asset_version(),
        "favicon": FAVICON,
        "description": config.SITE_DESCRIPTION,
        "active": "syllabus",
        "with_toc": False,
        "headings": [],
        "current_nb": None,
        "canonical": "",
        "nb_solution": None,
        "current_slug": "",
        "modules": [],
        "previous": None,
        "following": None,
        "p": "",
    }
    defaults.update(context)
    return _ENV.get_template(template_name).render(**defaults)
