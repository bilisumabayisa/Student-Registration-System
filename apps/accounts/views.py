"""
Accounts Views – Login, Logout, Password Reset, MFA, Dashboard Dispatch
"""
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from .forms import LoginForm, PasswordResetRequestForm, PasswordResetConfirmForm, MFAVerifyForm
from .models import User, PasswordResetToken, MFACode

# Brute-force constants
MAX_ATTEMPTS = 5
LOCKOUT_SECONDS = 3600  # 1 hour


def _lockout_key(email):
    return f'login_attempts_{email}'


def _is_locked(email):
    return cache.get(_lockout_key(email) + '_locked', False)


def _record_failure(email):
    key = _lockout_key(email)
    attempts = cache.get(key, 0) + 1
    cache.set(key, attempts, timeout=LOCKOUT_SECONDS)
    if attempts >= MAX_ATTEMPTS:
        cache.set(key + '_locked', True, timeout=LOCKOUT_SECONDS)
    return attempts


def _clear_attempts(email):
    cache.delete(_lockout_key(email))
    cache.delete(_lockout_key(email) + '_locked')


@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    session_expired = request.session.pop('session_expired', False)

    if request.method == 'POST':
        email    = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        if _is_locked(email):
            messages.error(request, 'Account temporarily locked due to too many failed attempts. Try again in 1 hour.')
            return render(request, 'accounts/login.html', {
                'session_expired': session_expired,
            })

        user = authenticate(request, email=email, password=password)

        if user is None:
            _record_failure(email)
            remaining = MAX_ATTEMPTS - cache.get(_lockout_key(email), 0)
            messages.error(request, f'Invalid email or password. {max(remaining,0)} attempt(s) remaining.')
            return render(request, 'accounts/login.html', {'session_expired': session_expired})

        if not user.is_active:
            messages.error(request, 'Your account has been deactivated. Contact the registrar.')
            return render(request, 'accounts/login.html', {'session_expired': session_expired})

        _clear_attempts(email)

        if user.mfa_enabled:
            request.session['mfa_user_id'] = user.pk
            _send_mfa_code(user)
            return redirect('accounts:mfa_verify')

        _perform_login(request, user)
        return _redirect_by_role(user)

    return render(request, 'accounts/login.html', {
        'session_expired': session_expired,
    })


@never_cache
def mfa_verify_view(request):
    user_id = request.session.get('mfa_user_id')
    if not user_id:
        return redirect('accounts:login')

    user = get_object_or_404(User, pk=user_id)
    form = MFAVerifyForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        code_input = form.cleaned_data['code']
        mfa_code   = MFACode.objects.filter(user=user, verified=False).order_by('-created_at').first()
        if mfa_code and mfa_code.is_valid() and mfa_code.code == code_input:
            mfa_code.verified = True
            mfa_code.save()
            del request.session['mfa_user_id']
            _perform_login(request, user)
            return _redirect_by_role(user)
        form.add_error('code', 'Invalid or expired code. Please try again.')

    return render(request, 'accounts/mfa_verify.html', {'form': form, 'email': user.email})


def mfa_resend_view(request):
    user_id = request.session.get('mfa_user_id')
    if user_id:
        user = get_object_or_404(User, pk=user_id)
        _send_mfa_code(user)
        messages.success(request, 'A new verification code has been sent to your email.')
    return redirect('accounts:mfa_verify')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been signed out.')
    return redirect('accounts:login')


def password_reset_request(request):
    form = PasswordResetRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        try:
            user  = User.objects.get(email=email)
            token = PasswordResetToken.objects.create(user=user)
            reset_url = request.build_absolute_uri(f'/auth/reset-password/{token.token}/')
            send_mail(
                subject='SRS – Password Reset Request',
                message=f'Click the link below to reset your password:\n\n{reset_url}\n\nThis link expires in 2 hours.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=True,
            )
        except User.DoesNotExist:
            pass  # Don't reveal whether email exists
        messages.success(request, 'If that email is registered, you will receive reset instructions shortly.')
        return redirect('accounts:login')
    return render(request, 'accounts/password_reset_request.html', {'form': form})


def password_reset_confirm(request, token):
    token_obj = get_object_or_404(PasswordResetToken, token=token)
    if not token_obj.is_valid():
        messages.error(request, 'This reset link has expired or already been used.')
        return redirect('accounts:password_reset_request')

    form = PasswordResetConfirmForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = token_obj.user
        user.set_password(form.cleaned_data['new_password'])
        user.save()
        token_obj.used = True
        token_obj.save()
        messages.success(request, 'Your password has been reset. Please log in.')
        return redirect('accounts:login')

    return render(request, 'accounts/password_reset_confirm.html', {'form': form, 'token': token})


@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html', {'user': request.user})


# ── Helpers ───────────────────────────────────────────────────────────────────

def _perform_login(request, user):
    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    ip = _get_client_ip(request)
    User.objects.filter(pk=user.pk).update(last_login_ip=ip, last_activity=timezone.now())


def _redirect_by_role(user):
    role_urls = {
        User.Role.ADMIN:      '/dashboard/admin/',
        User.Role.REGISTRAR:  '/dashboard/registrar/',
        User.Role.INSTRUCTOR: '/dashboard/instructor/',
        User.Role.STUDENT:    '/dashboard/student/',
    }
    return redirect(role_urls.get(user.role, '/dashboard/'))


def _send_mfa_code(user):
    code = MFACode.objects.create(user=user)
    send_mail(
        subject='SRS – Your Verification Code',
        message=f'Your one-time verification code is: {code.code}\n\nThis code expires in 10 minutes.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=True,
    )


def _get_client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    return xff.split(',')[0].strip() if xff else request.META.get('REMOTE_ADDR')
