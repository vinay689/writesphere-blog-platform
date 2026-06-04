from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    # Home Page
    path('', views.home, name='home'),
    
    path('index/', views.index, name='index'),
    path('explore/', views.explore, name='explore'),
    
    # Auth
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('fpass/', views.fpass, name='fpass'),
    path('otp/', views.otp, name='otp'),
    path('npass/', views.npass, name='npass'),
    
    # Blog CRUD
    path('post/new/', views.post_create, name='post_create'),
    path('post/<slug:slug>/', views.post_detail, name='post_detail'),
    path('post/<slug:slug>/edit/', views.post_edit, name='post_edit'),
    path('post/<slug:slug>/delete/', views.post_delete, name='post_delete'),
    
    # Interactions
    path('post/<slug:slug>/like/', views.post_like, name='post_like'),
    path('post/<slug:slug>/comment/', views.add_comment, name='add_comment'),
    path('random/', views.random_post, name='random_post'),
]
