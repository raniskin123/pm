from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('profile/', views.profile_view, name='profile'),
    path('applications/create/', views.application_create_view, name='application_create'),

    # СОВМЕСТИМОСТЬ / БЫСТРАЯ АДАПТАЦИЯ:
    # Если в шаблонах новой темы случайно осталась старая ссылка /booking/new/,
    # Django всё равно откроет ту же форму создания заявки.
    # Можно добавлять сюда похожие алиасы под ТЗ: order/new/, request/new/, record/new/.
    path('booking/new/', views.application_create_view, name='booking_new'),

    path('applications/<int:application_id>/review/', views.review_create_view, name='review_create'),

    path('admin-panel/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin-panel/items/', views.item_list_view, name='item_list'),
    path('admin-panel/items/create/', views.item_create_view, name='item_create'),
    path('admin-panel/items/<int:pk>/edit/', views.item_update_view, name='item_update'),
    path('admin-panel/items/<int:pk>/delete/', views.item_delete_view, name='item_delete'),
]
