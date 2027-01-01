from django.urls import path
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Notification
from .serializers import NotificationSerializer


class MyNotificationsAPIView(generics.ListAPIView):
    serializer_class   = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


urlpatterns = [
    path('', MyNotificationsAPIView.as_view(), name='api_notifications'),
]
