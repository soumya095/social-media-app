from django.urls import path
from . import views

urlpatterns = [
    path('api/', views.notification_list, name='notification_list'),
    path('api/read/', views.mark_read, name='mark_notifications_read'),
    path('api/unread-count/', views.unread_count, name='unread_count'),
]