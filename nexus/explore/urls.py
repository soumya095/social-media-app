from django.urls import path
from . import views

urlpatterns = [
    path('', views.explore_view, name='explore'),
    path('api/', views.explore_api, name='explore_api'),
]