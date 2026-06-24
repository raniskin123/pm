from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from .site_settings import EXAM_CONFIG


class UserProfile(models.Model):
    """
    Дополнительные данные пользователя.
    МЕНЯТЬ МОЖНО: если в новом ТЗ нужны другие персональные поля,
    добавь их здесь и потом добавь в RegistrationForm в forms.py.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    surname = models.CharField('Фамилия', max_length=80)
    name_patronymic = models.CharField('Имя и отчество', max_length=120)
    phone = models.CharField('Контактный телефон', max_length=30)

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

    def __str__(self):
        return f'{self.surname} {self.name_patronymic}'


class CatalogItem(models.Model):
    """
    Универсальная сущность каталога.

    МЕНЯТЬ СМЫСЛ:
    - для конференций это помещение;
    - для автосервиса это услуга;
    - для гостиницы это номер;
    - для магазина это товар;
    - для клиники это врач или услуга.

    Код специально называется нейтрально CatalogItem, чтобы быстро подходить под разные темы.
    """
    title = models.CharField('Название', max_length=120)
    category = models.CharField('Категория', max_length=80, blank=True)
    short_description = models.CharField('Краткое описание', max_length=255, blank=True)
    full_description = models.TextField('Полное описание', blank=True)
    price = models.DecimalField('Стоимость', max_digits=10, decimal_places=2, default=0)
    capacity = models.PositiveIntegerField('Вместимость / количество / лимит', default=1)
    is_active = models.BooleanField('Активно', default=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Объект каталога'
        verbose_name_plural = 'Объекты каталога'
        ordering = ['title']

    def __str__(self):
        return self.title


class Application(models.Model):
    """
    Универсальная заявка пользователя.

    МЕНЯТЬ СМЫСЛ:
    - конференции: заявка на бронирование помещения;
    - автосервис: заявка на ремонт;
    - клиника: запись на приём;
    - магазин: заказ.
    """
    STATUS_NEW = 'new'
    STATUS_APPROVED = 'approved'
    STATUS_DONE = 'done'

    STATUS_CHOICES = [
        (STATUS_NEW, EXAM_CONFIG['status_new']),
        (STATUS_APPROVED, EXAM_CONFIG['status_approved']),
        (STATUS_DONE, EXAM_CONFIG['status_done']),
    ]

    PAYMENT_CHOICES = [(method, method) for method in EXAM_CONFIG['payment_methods']]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications', verbose_name='Пользователь')
    item = models.ForeignKey(CatalogItem, on_delete=models.PROTECT, related_name='applications', verbose_name='Выбранный объект')
    date = models.DateField('Дата')
    time = models.TimeField('Время', null=True, blank=True)
    payment_method = models.CharField('Способ оплаты', max_length=60, choices=PAYMENT_CHOICES)
    user_comment = models.TextField('Комментарий пользователя', blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']

    def __str__(self):
        return f'#{self.pk} — {self.user.username} — {self.item.title}'

    @property
    def can_review(self):
        """Отзыв доступен после изменения статуса администратором и только один раз."""
        return self.status != self.STATUS_NEW and not hasattr(self, 'review')


class Review(models.Model):
    """
    Отзыв пользователя.
    МЕНЯТЬ МОЖНО: добавить поле «достоинства», «недостатки», «фото» и т.д.
    """
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='review', verbose_name='Заявка')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', verbose_name='Пользователь')
    rating = models.PositiveSmallIntegerField('Оценка', default=5, validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField('Текст отзыва')
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f'Отзыв к заявке #{self.application_id}'


class ApplicationLog(models.Model):
    """
    Журнал действий по заявкам.
    Нужен, чтобы показать логирование: создание заявки, смена статуса, добавление отзыва.
    """
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='logs', verbose_name='Заявка')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Кто выполнил')
    action = models.CharField('Действие', max_length=255)
    old_status = models.CharField('Старый статус', max_length=60, blank=True)
    new_status = models.CharField('Новый статус', max_length=60, blank=True)
    ip_address = models.GenericIPAddressField('IP-адрес', null=True, blank=True)
    created_at = models.DateTimeField('Дата действия', auto_now_add=True)

    class Meta:
        verbose_name = 'Лог заявки'
        verbose_name_plural = 'Логи заявок'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.created_at:%d.%m.%Y %H:%M} — {self.action}'
