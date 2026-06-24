from django.db import migrations
from django.contrib.auth.hashers import make_password


def seed_data(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    CatalogItem = apps.get_model('core', 'CatalogItem')
    UserProfile = apps.get_model('core', 'UserProfile')

    admin, created = User.objects.get_or_create(
        username='Admin26',
        defaults={
            'email': 'admin@example.com',
            'is_staff': True,
            'is_superuser': True,
        }
    )
    admin.is_staff = True
    admin.is_superuser = True
    admin.password = make_password('Demo20')
    admin.save()

    UserProfile.objects.get_or_create(
        user=admin,
        defaults={
            'surname': 'Администратор',
            'name_patronymic': 'Демонстрационный',
            'phone': '+7 999 000-00-00',
        }
    )

    demo_items = [
        {
            'title': 'Базовый объект',
            'category': 'Стандарт',
            'short_description': 'Универсальный вариант для демонстрации заявки.',
            'full_description': 'Этот объект можно переименовать под помещение, услугу, товар, номер, врача или курс.',
            'price': '1500.00',
            'capacity': 20,
            'is_active': True,
        },
        {
            'title': 'Расширенный объект',
            'category': 'Комфорт',
            'short_description': 'Подходит для второго варианта выбора в форме.',
            'full_description': 'Используется как демонстрационная запись каталога.',
            'price': '3000.00',
            'capacity': 50,
            'is_active': True,
        },
        {
            'title': 'Премиум объект',
            'category': 'Премиум',
            'short_description': 'Третий вариант для полноценного вида каталога.',
            'full_description': 'Можно заменить на нужную предметную область.',
            'price': '5000.00',
            'capacity': 100,
            'is_active': True,
        },
    ]

    for item in demo_items:
        CatalogItem.objects.get_or_create(title=item['title'], defaults=item)


def remove_seed_data(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    CatalogItem = apps.get_model('core', 'CatalogItem')
    User.objects.filter(username='Admin26').delete()
    CatalogItem.objects.filter(title__in=['Базовый объект', 'Расширенный объект', 'Премиум объект']).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_data, remove_seed_data),
    ]
