from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ApplicationForm, CatalogItemForm, LoginForm, RegistrationForm, ReviewForm, StatusUpdateForm
from .models import Application, ApplicationLog, CatalogItem, Review
from .site_settings import EXAM_CONFIG
from .utils import admin_required, create_log


def home_view(request):
    """Главная страница. МЕНЯТЬ ТЕКСТЫ лучше в core/site_settings.py."""
    items = CatalogItem.objects.filter(is_active=True)[:3]
    return render(request, 'home.html', {'items': items})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Регистрация выполнена успешно.')
        return redirect('profile')

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.user)
        messages.success(request, 'Вы вошли в систему.')
        if form.user.username == EXAM_CONFIG['admin_login']:
            return redirect('admin_dashboard')
        return redirect('profile')

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'Вы вышли из системы.')
    return redirect('login')


@login_required
def profile_view(request):
    """Личный кабинет: история заявок + отзывы + журнал конкретных заявок."""
    applications = (
        Application.objects
        .filter(user=request.user)
        .select_related('item')
        .prefetch_related('logs', 'review')
    )
    return render(request, 'applications/profile.html', {'applications': applications})


@login_required
def application_create_view(request):
    form = ApplicationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        application = form.save(commit=False)
        application.user = request.user
        application.save()
        create_log(application, 'Пользователь создал заявку', request.user, request)
        messages.success(request, f'{EXAM_CONFIG["application_singular"].capitalize()} успешно создана.')
        return redirect('profile')
    return render(request, 'applications/application_form.html', {'form': form})


@login_required
def review_create_view(request, application_id):
    application = get_object_or_404(Application, pk=application_id, user=request.user)
    if not application.can_review:
        messages.error(request, 'Отзыв пока недоступен или уже оставлен.')
        return redirect('profile')

    form = ReviewForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        review = form.save(commit=False)
        review.application = application
        review.user = request.user
        review.save()
        create_log(application, 'Пользователь оставил отзыв', request.user, request)
        messages.success(request, 'Отзыв сохранён.')
        return redirect('profile')
    return render(request, 'applications/review_form.html', {'form': form, 'application': application})


@admin_required
def admin_dashboard_view(request):
    """
    Панель администратора:
    - список заявок;
    - фильтр по статусу;
    - поиск;
    - сортировка;
    - пагинация;
    - смена статуса;
    - общий журнал действий.
    """
    if request.method == 'POST':
        application = get_object_or_404(Application, pk=request.POST.get('application_id'))
        old_status = application.get_status_display()
        form = StatusUpdateForm(request.POST, instance=application)
        if form.is_valid():
            updated = form.save()
            new_status = updated.get_status_display()
            create_log(updated, 'Администратор изменил статус заявки', request.user, request, old_status, new_status)
            messages.success(request, f'Статус заявки #{updated.id} изменён.')
        else:
            messages.error(request, 'Не удалось изменить статус.')
        return redirect('admin_dashboard')

    applications = Application.objects.select_related('user', 'item').all()

    status = request.GET.get('status', '')
    query = request.GET.get('q', '')
    sort = request.GET.get('sort', '-created_at')

    if status:
        applications = applications.filter(status=status)
    if query:
        applications = applications.filter(
            Q(user__username__icontains=query)
            | Q(item__title__icontains=query)
            | Q(user__email__icontains=query)
        )

    allowed_sort = ['created_at', '-created_at', 'date', '-date', 'status', '-status']
    if sort not in allowed_sort:
        sort = '-created_at'
    applications = applications.order_by(sort)

    paginator = Paginator(applications, 8)
    page_obj = paginator.get_page(request.GET.get('page'))

    logs = ApplicationLog.objects.select_related('application', 'user')[:12]
    items_count = CatalogItem.objects.count()

    return render(request, 'admin_panel/dashboard.html', {
        'page_obj': page_obj,
        'logs': logs,
        'items_count': items_count,
        'current_status': status,
        'query': query,
        'sort': sort,
        'status_choices': Application.STATUS_CHOICES,
    })


@admin_required
def item_list_view(request):
    """CRUD: чтение списка объектов каталога."""
    items = CatalogItem.objects.all()
    return render(request, 'items/item_list.html', {'items': items})


@admin_required
def item_create_view(request):
    """CRUD: создание объекта каталога."""
    form = CatalogItemForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Объект каталога создан.')
        return redirect('item_list')
    return render(request, 'items/item_form.html', {'form': form, 'title': 'Добавление объекта'})


@admin_required
def item_update_view(request, pk):
    """CRUD: изменение объекта каталога."""
    item = get_object_or_404(CatalogItem, pk=pk)
    form = CatalogItemForm(request.POST or None, instance=item)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Объект каталога обновлён.')
        return redirect('item_list')
    return render(request, 'items/item_form.html', {'form': form, 'title': 'Редактирование объекта'})


@admin_required
def item_delete_view(request, pk):
    """CRUD: удаление объекта каталога."""
    item = get_object_or_404(CatalogItem, pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Объект каталога удалён.')
        return redirect('item_list')
    return render(request, 'items/item_confirm_delete.html', {'item': item})
