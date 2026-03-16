from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('edit/', views.edit_profile_view, name='edit_profile'),
    path('api/follow/<str:username>/', views.toggle_follow, name='toggle_follow'),
    path('api/search/', views.search_users, name='search_users'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
]