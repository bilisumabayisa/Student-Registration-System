from django.urls import path
from .api_views import (
    MyEnrollmentsAPIView, AllEnrollmentsAPIView,
    enroll_api, submit_cart_api, drop_api, class_roster_api,
)

urlpatterns = [
    path('mine/',                      MyEnrollmentsAPIView.as_view(),  name='api_my_enrollments'),
    path('all/',                       AllEnrollmentsAPIView.as_view(),  name='api_all_enrollments'),
    path('enroll/',                    enroll_api,                       name='api_enroll'),
    path('cart/submit/',               submit_cart_api,                  name='api_submit_cart'),
    path('<int:enrollment_id>/drop/',  drop_api,                         name='api_drop'),
    path('roster/<int:section_id>/',   class_roster_api,                 name='api_roster'),
]
