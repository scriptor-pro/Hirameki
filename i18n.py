"""
Internationalization (i18n) module for Hirameki.

Supports English (en) and French (fr) locales.
Language is determined by:
1. HIRAMEKI_LANG environment variable (e.g., 'en' or 'fr')
2. System locale (e.g., fr_FR -> 'fr', en_US -> 'en')
3. Default fallback to English
"""

import os
import locale

# Available languages
LANGUAGES = ["en", "fr"]
DEFAULT_LANGUAGE = "en"

# Translation dictionaries
TRANSLATIONS = {
    "en": {
        # Window title
        "window_title": "Hirameki",

        # Form view
        "textarea_label": "I just had this idea:",
        "counter_format": "{count} / {max}",
        "submit_button": "Save",
        "show_list_button": "See my ideas",
        "shortcut_keys": "Ctrl+Enter",
        "tagline": "— a sudden flash of inspiration",
        "saved_message": "Idea saved.",
        "form_error": "Unable to save this idea.",

        # List view
        "list_title": "My ideas",
        "new_idea_button": "New idea",
        "empty_state": "No ideas yet.",
        "delete_label": "delete",
        "delete_confirm": "Delete this idea?",
        "delete_yes": "Delete",
        "delete_cancel": "Cancel",
        "empty_action": "Write down my first idea",

        # HTML meta
        "html_lang": "en",
    },
    "fr": {
        # Window title
        "window_title": "Hirameki",

        # Form view (French typography: narrow no-break space before : and ?)
        "textarea_label": "Je viens d’avoir l’idée suivante\u202f:",
        "counter_format": "{count} / {max}",
        "submit_button": "Enregistrer",
        "show_list_button": "Consulter mes idées",
        "shortcut_keys": "Ctrl+Entrée",
        "tagline": "— l’éclair d’une idée soudaine",
        "saved_message": "Idée enregistrée.",
        "form_error": "Impossible d'enregistrer cette idée.",

        # List view
        "list_title": "Mes idées",
        "new_idea_button": "Nouvelle idée",
        "empty_state": "Aucune idée pour le moment.",
        "delete_label": "effacer",
        "delete_confirm": "Effacer cette idée\u202f?",
        "delete_yes": "Effacer",
        "delete_cancel": "Annuler",
        "empty_action": "Noter ma première idée",

        # HTML meta
        "html_lang": "fr",
    }
}


def detect_language():
    """
    Detect the user's preferred language.
    
    Returns:
        str: Language code ('en' or 'fr')
    """
    # Check environment variable first
    env_lang = os.environ.get("HIRAMEKI_LANG", "").lower().strip()
    if env_lang in LANGUAGES:
        return env_lang
    
    for code in _system_languages():
        if code in LANGUAGES:
            return code

    # Fallback to default
    return DEFAULT_LANGUAGE


# Windows reports locale names such as "French_France".
_WINDOWS_NAMES = {"french": "fr", "english": "en"}


def _language_code(name):
    """'fr_BE.UTF-8' -> 'fr'; 'French_France' -> 'fr'; 'C' or '' -> None."""
    code = name.split(".")[0].split("@")[0].split("_")[0].strip().lower()
    code = _WINDOWS_NAMES.get(code, code)
    return code if code and code not in ("c", "posix") else None


def _system_languages():
    """The user's preferred language codes, most preferred first.

    Reads the variables gettext uses, in its order: LANGUAGE (a ':'-separated
    priority list), then the first set of LC_ALL, LC_MESSAGES, LANG. Without
    them (common for Windows and macOS apps), falls back to the locale Python
    set up at start-up. Replaces locale.getdefaultlocale(), removed in 3.15.
    """
    names = os.environ.get("LANGUAGE", "").split(":")
    for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
        if os.environ.get(var):
            names.append(os.environ[var])
            break
    else:
        try:
            names.append(locale.getlocale(locale.LC_CTYPE)[0] or "")
        except ValueError:
            pass
    codes = [_language_code(name) for name in names]
    return [code for code in codes if code]


def get_translations(lang=None):
    """
    Get translations for the specified language.
    
    Args:
        lang (str, optional): Language code. If None, auto-detect.
    
    Returns:
        dict: Translation dictionary
    """
    if lang is None:
        lang = detect_language()
    
    return TRANSLATIONS.get(lang, TRANSLATIONS[DEFAULT_LANGUAGE])


def translate(key, lang=None, **kwargs):
    """
    Translate a single key.
    
    Args:
        key (str): Translation key
        lang (str, optional): Language code. If None, auto-detect.
        **kwargs: Format parameters for the translation string
    
    Returns:
        str: Translated string
    """
    translations = get_translations(lang)
    text = translations.get(key, key)
    
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    
    return text


# Convenience alias
t = translate
