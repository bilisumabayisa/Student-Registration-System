from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .api_views import (
    LoginAPIView, LogoutAPIView, MFAVerifyAPIView,
    PasswordResetRequestAPIView, PasswordResetConfirmAPIView,
    UserListAPIView, UserDetailAPIView,
)

urlpatterns = [
    path('login/',          LoginAPIView.as_view(),                name='api_login'),
    path('logout/',         LogoutAPIView.as_view(),               name='api_logout'),
    path('token/refresh/',  TokenRefreshView.as_view(),            name='api_token_refresh'),
    path('mfa/verify/',     MFAVerifyAPIView.as_view(),            name='api_mfa_verify'),
    path('password-reset/', PasswordResetRequestAPIView.as_view(), name='api_password_reset'),
    path('password-reset/confirm/', PasswordResetConfirmAPIView.as_view(), name='api_password_reset_confirm'),
    path('users/',          UserListAPIView.as_view(),             name='api_users'),
    path('users/<int:pk>/', UserDetailAPIView.as_view(),           name='api_user_detail'),
]
