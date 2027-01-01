"""
SRS Project – Root URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Auth (login, logout, password reset, MFA)
    path('auth/', include('apps.accounts.urls', namespace='accounts')),

    # Dashboard redirect
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),

    # Student portal
    path('dashboard/', include('apps.students.urls', namespace='students')),

    # Course catalog & section management
    path('courses/', include('apps.courses.urls', namespace='courses')),

    # Enrollment / Registration
    path('enrollment/', include('apps.enrollment.urls', namespace='enrollment')),

    # Notifications
    path('notifications/', include('apps.notifications.urls', namespace='notifications')),

    # REST API (v1)
    path('api/v1/auth/', include('apps.accounts.api_urls')),
    path('api/v1/students/', include('apps.students.api_urls')),
    path('api/v1/courses/', include('apps.courses.api_urls')),
    path('api/v1/enrollment/', include('apps.enrollment.api_urls')),
    path('api/v1/notifications/', include('apps.notifications.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
