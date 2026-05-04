from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('pricing/', views.pricing, name='pricing'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('generate/', views.generate_image, name='generate_image'),
    path('buy/<str:plan_slug>/', views.buy_credits, name='buy_credits'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    path('login/otp/', views.request_login_otp, name='request_login_otp'),
    path('login/otp/verify/', views.verify_login_otp, name='verify_login_otp'),
]
