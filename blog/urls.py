from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('story/<slug:slug>/', views.post_detail, name='post_detail'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/write/', views.post_create, name='post_create'),
    path('dashboard/edit/<slug:slug>/', views.post_edit, name='post_edit'),
    path('dashboard/delete/<slug:slug>/', views.post_delete, name='post_delete'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('register/', views.register, name='register'),
]
