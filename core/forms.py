import re
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Application, CatalogItem, Review, UserProfile
from .site_settings import EXAM_CONFIG


class RegistrationForm(forms.Form):
    """
    Универсальная форма регистрации.

    МЕНЯТЬ ТУТ: если в ТЗ потребуют дополнительные поля пользователя,
    добавь поле здесь, затем сохрани его в методе save().
    """
    username = forms.CharField(label='Логин', min_length=6, max_length=30)
    surname = forms.CharField(label='Фамилия', max_length=80)
    name_patronymic = forms.CharField(label='Имя и отчество', max_length=120)
    email = forms.EmailField(label='E-mail')
    password = forms.CharField(label='Пароль', min_length=8, widget=forms.PasswordInput)
    password_repeat = forms.CharField(label='Повтор пароля', widget=forms.PasswordInput)
    phone = forms.CharField(label='Контактный номер телефона', max_length=30)

    def clean_username(self):
        username = self.cleaned_data['username']
        if not re.fullmatch(r'[A-Za-z0-9]+', username):
            raise forms.ValidationError('Логин должен содержать только латинские буквы и цифры.')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Такой логин уже занят.')
        return username

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password')
        password_repeat = cleaned.get('password_repeat')
        if password and password_repeat and password != password_repeat:
            self.add_error('password_repeat', 'Пароли не совпадают.')
        return cleaned

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
        )
        UserProfile.objects.create(
            user=user,
            surname=self.cleaned_data['surname'],
            name_patronymic=self.cleaned_data['name_patronymic'],
            phone=self.cleaned_data['phone'],
        )
        return user


class LoginForm(forms.Form):
    username = forms.CharField(label='Логин')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        username = cleaned.get('username')
        password = cleaned.get('password')
        if username and password:
            self.user = authenticate(self.request, username=username, password=password)
            if self.user is None:
                raise forms.ValidationError('Неверный логин или пароль.')
        return cleaned


class CatalogItemForm(forms.ModelForm):
    """
    CRUD-форма объекта каталога.
    МЕНЯТЬ ТУТ: если в ТЗ нужны другие характеристики объекта — добавь поля в model и fields.
    """
    class Meta:
        model = CatalogItem
        fields = ['title', 'category', 'short_description', 'full_description', 'price', 'capacity', 'is_active']
        widgets = {
            'full_description': forms.Textarea(attrs={'rows': 4}),
        }


class ApplicationForm(forms.ModelForm):
    """
    Форма создания заявки.
    МЕНЯТЬ ТУТ: если в ТЗ вместо даты нужно количество, адрес, тип услуги и т.д.
    """
    class Meta:
        model = Application
        fields = ['item', 'date', 'time', 'payment_method', 'user_comment']
        labels = {
            'item': EXAM_CONFIG['item_select_label'],
            'date': EXAM_CONFIG['date_label'],
        }
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
            'user_comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Дополнительная информация по заявке'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['item'].queryset = CatalogItem.objects.filter(is_active=True)

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.localdate():
            raise forms.ValidationError('Нельзя создать заявку на прошедшую дату.')
        return date


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Напишите отзыв о полученной услуге'}),
        }


class StatusUpdateForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['status']
