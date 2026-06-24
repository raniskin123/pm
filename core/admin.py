from django.contrib import admin
from .models import Application, ApplicationLog, CatalogItem, Review, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'surname', 'name_patronymic', 'phone')
    search_fields = ('user__username', 'surname', 'name_patronymic', 'phone')


@admin.register(CatalogItem)
class CatalogItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'price', 'capacity', 'is_active')
    list_filter = ('is_active', 'category')
    search_fields = ('title', 'category')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'item', 'date', 'time', 'payment_method', 'status', 'created_at')
    list_filter = ('status', 'payment_method', 'date')
    search_fields = ('user__username', 'item__title')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('application', 'user', 'rating', 'created_at')
    search_fields = ('user__username', 'text')


@admin.register(ApplicationLog)
class ApplicationLogAdmin(admin.ModelAdmin):
    list_display = ('application', 'user', 'action', 'old_status', 'new_status', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('action', 'user__username')
