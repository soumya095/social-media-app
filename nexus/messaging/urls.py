from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_view, name='chat'),
    path('<uuid:conversation_id>/', views.chat_view, name='chat_detail'),
    path('api/conversations/', views.conversation_list, name='conversation_list'),
    path('api/start/', views.start_conversation, name='start_conversation'),
    path('api/<uuid:conversation_id>/messages/', views.get_messages, name='get_messages'),
    path('api/<uuid:conversation_id>/send/', views.send_message, name='send_message'),
]