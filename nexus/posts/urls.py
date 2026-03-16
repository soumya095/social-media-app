from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.post_create_view, name='post_create'),
    path('api/create/', views.create_post, name='api_create_post'),
    path('api/<uuid:post_id>/like/', views.toggle_like, name='toggle_like'),
    path('api/<uuid:post_id>/save/', views.toggle_save, name='toggle_save'),
    path('api/<uuid:post_id>/comment/', views.add_comment, name='add_comment'),
    path('api/<uuid:post_id>/comments/', views.get_comments, name='get_comments'),
    path('<uuid:post_id>/', views.post_detail_view, name='post_detail'),
]