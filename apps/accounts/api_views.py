"""
Accounts REST API Views
"""
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import PasswordResetToken, MFACode
from .permissions import IsAdmin, IsAdminOrRegistrar
from .serializers import (
    UserSerializer, LoginSerializer, MFAVerifySerializer,
    PasswordResetRequestSerializer, PasswordResetConfirmSerializer,
)

User = get_user_model()


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']

        if user.mfa_enabled:
            code = MFACode.objects.create(user=user)
            send_mail(
                'SRS – Verification Code',
                f'Your OTP: {code.code}  (expires in 10 min)',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=True,
            )
            return Response({'mfa_required': True, 'user_id': user.pk}, status=status.HTTP_200_OK)

        refresh = RefreshToken.for_user(user)
        User.objects.filter(pk=user.pk).update(last_activity=timezone.now())
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data,
        })


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            token = RefreshToken(request.data.get('refresh'))
            token.blacklist()
        except Exception:
            pass
        return Response({'detail': 'Logged out.'}, status=status.HTTP_205_RESET_CONTENT)


class MFAVerifyAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = MFAVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = get_object_or_404(User, pk=serializer.validated_data['user_id'])
        mfa_code = MFACode.objects.filter(user=user, verified=False).order_by('-created_at').first()
        if mfa_code and mfa_code.is_valid() and mfa_code.code == serializer.validated_data['code']:
            mfa_code.verified = True
            mfa_code.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data,
            })
        return Response({'detail': 'Invalid or expired code.'}, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetRequestAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = User.objects.get(email=serializer.validated_data['email'])
            token = PasswordResetToken.objects.create(user=user)
            reset_url = request.build_absolute_uri(f'/auth/reset-password/{token.token}/')
            send_mail(
                'SRS – Password Reset',
                f'Reset your password: {reset_url}\n\nExpires in 2 hours.',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=True,
            )
        except User.DoesNotExist:
            pass
        return Response({'detail': 'If the email exists, reset instructions have been sent.'})


class PasswordResetConfirmAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_obj = get_object_or_404(PasswordResetToken, token=serializer.validated_data['token'])
        if not token_obj.is_valid():
            return Response({'detail': 'Token expired or already used.'}, status=status.HTTP_400_BAD_REQUEST)
        user = token_obj.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        token_obj.used = True
        token_obj.save()
        return Response({'detail': 'Password has been reset successfully.'})


class UserListAPIView(generics.ListCreateAPIView):
    queryset = User.objects.all().order_by('last_name', 'first_name')
    serializer_class = UserSerializer
    permission_classes = [IsAdminOrRegistrar]


class UserDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]
