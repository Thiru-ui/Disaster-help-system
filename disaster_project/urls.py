"""
URL configuration for disaster_project project.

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
from django.urls import path
from disaster_app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('submit/', views.submit_request, name='submit_request'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('volunteer/', views.volunteer_dashboard, name='volunteer_dashboard'),
    path('volunteer/login/', views.volunteer_login, name='volunteer_login'),
    path('volunteer/pending/', views.volunteer_pending, name='volunteer_pending'),
    path('volunteer/profile/', views.volunteer_profile, name='volunteer_profile'),
    path('accept/<int:request_id>/', views.accept_request, name='accept_request'),
    path('complete/<int:request_id>/', views.complete_request, name='complete_request'),
    path('statistics/', views.statistics, name='statistics'),
    path('helpline/', views.helpline, name='helpline'),
]