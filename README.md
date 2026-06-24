# Универсальная Django-заготовка для экзаменационного ТЗ

Проект сделан как универсальный каркас под типовые задания: регистрация, вход, личный кабинет, создание заявок, CRUD, отзывы, логирование, админ-панель, слайдер и светлый адаптивный дизайн.

## Запуск

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Открыть:

```text
http://127.0.0.1:8000/
```

## Администратор

```text
Логин: Admin26
Пароль: Demo20
```

Администратор создаётся автоматически после `python manage.py migrate` через миграцию `core/migrations/0002_seed_demo_data.py`.

## Где быстро поменять тему

Главный файл:

```text
core/site_settings.py
```

Там меняются:

- название сайта;
- описание сайта;
- как называется объект каталога;
- как называется заявка;
- подпись даты;
- статусы;
- способы оплаты;
- логин и пароль администратора.

## Универсальная логика

```text
CatalogItem      — объект, который выбирает пользователь
Application      — заявка / заказ / бронь / запись
Review           — отзыв
ApplicationLog   — журнал действий
UserProfile      — персональные данные пользователя
```

## Основные страницы

```text
/                         главная
/register/                 регистрация
/login/                    вход
/profile/                  личный кабинет
/applications/create/      создание заявки
/admin-panel/              панель администратора
/admin-panel/items/        CRUD объектов каталога
```

## Где смотреть готовые реализаторы

```text
core/models.py    модели базы данных
core/forms.py     формы и валидация
core/views.py     логика страниц
core/utils.py     логирование и защита админки
core/urls.py      маршруты
```

## Что уже есть

- регистрация с проверкой уникального логина;
- логин только латинские буквы и цифры, минимум 6 символов;
- пароль минимум 8 символов;
- авторизация;
- личный кабинет;
- создание заявки;
- запрет заявки на прошедшую дату;
- статус заявки: новая / назначено / завершено;
- отзыв доступен только после изменения статуса администратором;
- логирование в БД `ApplicationLog`;
- логирование в файл `logs/applications.log`;
- CRUD объектов каталога;
- фильтр, поиск, сортировка и пагинация в админ-панели;
- слайдер на JS с переключением каждые 3 секунды;
- светлый дизайн;
- ER-диаграмма: `docs/ER_диаграмма_универсальная.png`.

## Tailwind

В проекте есть:

```text
tailwind.config.js
assets/css/input.css
static/css/tailwind.css
```

`static/css/tailwind.css` уже готов к использованию без интернета. Если на компьютере установлен Tailwind, можно пересобрать стили командой:

```bash
npm run tailwind:build
```

## Быстрая адаптация под новую тему

Пример: тема «Автосервис».

В `core/site_settings.py` меняешь:

```python
"site_name": "АвтоСервис+",
"item_singular": "услуга",
"item_plural": "услуги",
"item_select_label": "Выберите услугу",
"application_singular": "заявка на ремонт",
"application_plural": "заявки на ремонт",
"date_label": "Дата визита",
"status_approved": "Ремонт назначен",
"status_done": "Ремонт завершён",
```

После этого интерфейс уже будет под новую тему.

## Исправление 404 на /booking/new/

Если при отправке формы появляется ошибка:

```text
Page not found (404)
Request URL: http://127.0.0.1:8000/booking/new/
```

это значит, что где-то в старом шаблоне, кэше браузера или адаптированной теме осталась ссылка `/booking/new/`.
В этой версии добавлен алиас в `core/urls.py`:

```python
path('booking/new/', views.application_create_view, name='booking_new')
```

Основной маршрут создания заявки остаётся:

```text
/applications/create/
```

При необходимости под новую тему можно добавить такие же алиасы:

```python
path('order/new/', views.application_create_view, name='order_new')
path('request/new/', views.application_create_view, name='request_new')
path('record/new/', views.application_create_view, name='record_new')
```
