from functools import wraps
from pathlib import Path
from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect
from .models import ApplicationLog
from .site_settings import EXAM_CONFIG


def get_client_ip(request):
    """Получаем IP для журнала. Для экзамена достаточно такой простой реализации."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')


def create_log(application, action, user=None, request=None, old_status='', new_status=''):
    """
    ГОТОВЫЙ РЕАЛИЗАТОР ЛОГИРОВАНИЯ.

    Используй везде, где надо записать действие:
    create_log(application, 'Пользователь создал заявку', request.user, request)
    """
    ip = get_client_ip(request) if request else None
    ApplicationLog.objects.create(
        application=application,
        user=user if getattr(user, 'is_authenticated', False) else None,
        action=action,
        old_status=old_status,
        new_status=new_status,
        ip_address=ip,
    )

    # Дополнительно пишем в обычный файл logs/applications.log.
    log_path = Path(settings.BOOKING_LOG_FILE)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open('a', encoding='utf-8') as file:
        username = user.username if getattr(user, 'is_authenticated', False) else 'anonymous'
        file.write(f'application_id={application.id}; user={username}; action={action}; old={old_status}; new={new_status}; ip={ip}\n')


def admin_required(view_func):
    """
    ГОТОВЫЙ РЕАЛИЗАТОР ЗАЩИТЫ АДМИН-ПАНЕЛИ.

    По ТЗ можно оставить Admin26 / Demo20.
    Если на экзамене дадут другой логин — поменяй core/site_settings.py.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Сначала войдите в систему.')
            return redirect('login')
        if request.user.username != EXAM_CONFIG['admin_login']:
            messages.error(request, 'У вас нет доступа к панели администратора.')
            return redirect('profile')
        return view_func(request, *args, **kwargs)
    return wrapper
