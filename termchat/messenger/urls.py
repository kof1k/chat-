from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_list_view, name='chat_list'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('chat/<int:room_id>/', views.chat_room_view, name='chat_room'),
    path('chat/<int:room_id>/messages/', views.get_messages, name='get_messages'),
    path('dm/<int:user_id>/', views.start_dm, name='start_dm'),
    path('settings/', views.settings_view, name='settings'),
    path('api/theme/', views.get_theme, name='get_theme'),
]
