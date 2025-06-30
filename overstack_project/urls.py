"""
URL configuration for overstack_project project.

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
from django.urls import path, include # Import include
from qa_app import views as qa_views  # Import views from qa_app
from qa_app import urls as qa_app_urls # Import qa_app.urls to access qa_urlpatterns

urlpatterns = [
    path("", qa_views.home, name="home"), # Root URL for the site
    path("admin/", admin.site.urls),
    path("accounts/", include(qa_app_urls.auth_urlpatterns)), # Auth URLs (login, logout, register)
    path("questions/", include(qa_app_urls.qa_urlpatterns)),   # Q&A specific URLs
]

