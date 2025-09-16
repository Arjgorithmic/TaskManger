"""
URL configuration for task_manager project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from tasks import api_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # API endpoints (JWT-based)
    path('api/token/', api_views.token_obtain_pair, name='token_obtain'),
    path('api/tasks/', api_views.api_tasks_list, name='api_tasks_list'),
    path('api/tasks/<int:pk>/', api_views.api_task_update, name='api_task_update'),
    path('api/tasks/<int:pk>/report/', api_views.api_task_report, name='api_task_report'),

    # panel (web app for admin/superadmin)
    path('panel/', include('panel.urls')),
]
