from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('api/feed/', views.feed_api, name='feed_api'),
]