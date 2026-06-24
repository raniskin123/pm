from .site_settings import EXAM_CONFIG


def exam_config(request):
    """Отдаёт настройки темы во все HTML-шаблоны."""
    return {"EXAM_CONFIG": EXAM_CONFIG}
