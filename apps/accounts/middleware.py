"""
Session Timeout Middleware – auto-logout after SESSION_IDLE_TIMEOUT seconds.
"""
from django.conf import settings
from django.contrib.auth import logout
from django.utils import timezone
from django.shortcuts import redirect


class SessionTimeoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.timeout = getattr(settings, 'SESSION_IDLE_TIMEOUT', 1800)

    def __call__(self, request):
        if request.user.is_authenticated:
            last_activity_str = request.session.get('last_activity')
            now = timezone.now().timestamp()

            if last_activity_str:
                elapsed = now - float(last_activity_str)
                if elapsed > self.timeout:
                    logout(request)
                    request.session['session_expired'] = True
                    return redirect(settings.LOGIN_URL + '?next=' + request.path)

            request.session['last_activity'] = str(now)

            # Update last_activity on the user record
            user = request.user
            user.last_activity = timezone.now()
            user.__class__.objects.filter(pk=user.pk).update(last_activity=timezone.now())

        response = self.get_response(request)
        return response
