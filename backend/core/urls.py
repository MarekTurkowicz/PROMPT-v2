"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/admin/", include("app.administration.adapter.inbound.django.urls")),
    path("api/access/", include("app.access.adapter.inbound.django.urls")),
    path("api/organization/", include("app.organization.adapter.inbound.django.urls")),
    path("api/task/", include("app.task.adapter.inbound.django.urls")),
    path("api/activity/", include("app.activity.adapter.inbound.django.urls")),
    path("api/project/", include("app.project.adapter.inbound.django.urls")),
    path("api/notification/", include("app.notification.adapter.inbound.django.urls")),
    path("api/annotation/", include("app.annotation.adapter.inbound.django.urls")),
]
