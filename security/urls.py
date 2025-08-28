from django.urls import path
from rest_framework_simplejwt.views import (
    TokenRefreshView,
)

from . import views

urlpatterns = [
    path('login', views.UserLoginView.as_view(), name='login'),
    path('token/verify', views.VerifyView.as_view(), name='token_verify'),
    path('register', views.UserRegister.as_view(), name='register'),
    # path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
] 
