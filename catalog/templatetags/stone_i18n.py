import importlib.util
from pathlib import Path
from django import template
from django.conf import settings
from django.utils.translation import get_language

register = template.Library()


def _load_dict(filename: str) -> dict:
    path = Path(settings.BASE_DIR) / "locale" / filename
    if not path.exists():
        return {}
    spec = importlib.util.spec_from_file_location(filename.removesuffix(".py"), str(path))
    if not spec or not spec.loader:
        return {}
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, "TRANSLATIONS", {}) or {}


EN_MAP = _load_dict("en_translations.py")
LT_MAP = _load_dict("lt_translations.py")


@register.filter(name="tr")
def translate_text(text: str) -> str:
    if not text:
        return text
    lang = (get_language() or "ru").lower()
    if lang.startswith("en"):
        return EN_MAP.get(text, text)
    if lang.startswith("lt"):
        return LT_MAP.get(text, text)
    return text
