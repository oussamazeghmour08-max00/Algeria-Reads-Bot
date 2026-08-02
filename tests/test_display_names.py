from app.ui.text import isolate_bidi, normalize_display_name, text_direction


def test_normalize_arabic_and_french_names():
    assert normalize_display_name("  محمد   أمين  ") == "محمد أمين"
    assert normalize_display_name("  Jean   Pierre  ") == "Jean Pierre"
    assert normalize_display_name("Amine أمين") == "Amine أمين"


def test_remove_bidi_override_controls():
    assert normalize_display_name("Jean\u202e123") == "Jean123"


def test_detect_name_direction():
    assert text_direction("محمد أمين") == "rtl"
    assert text_direction("Jean Dupont") == "ltr"
    assert text_direction("Amine أمين") == "ltr"
    assert text_direction("أمين Amine") == "rtl"


def test_bidi_isolate_wraps_name():
    result = isolate_bidi("Jean Dupont")
    assert result.startswith("\u2068")
    assert result.endswith("\u2069")
