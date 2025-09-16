# panel/urls.py
from django.urls import path
from . import views

app_name = 'panel'
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.panel_login, name='login'),
    path('logout/', views.panel_logout, name='logout'),

    # user management (superadmin only)
    path('users/', views.user_list, name='user_list'),
    path('users/create/', views.user_create, name='user_create'),
    path('users/<int:pk>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:pk>/delete/', views.user_delete, name='user_delete'),

    # tasks
    path('tasks/', views.task_list, name='task_list'),
    path('tasks/create/', views.task_create, name='task_create'),
    path('tasks/<int:pk>/view/', views.task_view, name='task_view'),
]
