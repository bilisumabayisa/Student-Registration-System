from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/',                      views.login_view,               name='login'),
    path('logout/',                     views.logout_view,              name='logout'),
    path('mfa/verify/',                 views.mfa_verify_view,          name='mfa_verify'),
    path('mfa/resend/',                 views.mfa_resend_view,          name='mfa_resend'),
    path('password-reset/',             views.password_reset_request,   name='password_reset_request'),
    path('reset-password/<str:token>/', views.password_reset_confirm,   name='password_reset_confirm'),
    path('profile/',                    views.profile_view,             name='profile'),
]
