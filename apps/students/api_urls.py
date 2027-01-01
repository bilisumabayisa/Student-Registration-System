from django.urls import path
from .api_views import (
    DepartmentListAPIView, ProgramListAPIView,
    StudentProfileListAPIView, StudentProfileDetailAPIView,
    DocumentUploadAPIView, review_document_api,
    HoldListAPIView, lift_hold_api,
    ProfileChangeRequestListAPIView, review_change_request_api,
)

urlpatterns = [
    path('departments/',                      DepartmentListAPIView.as_view(),           name='api_departments'),
    path('programs/',                         ProgramListAPIView.as_view(),              name='api_programs'),
    path('profiles/',                         StudentProfileListAPIView.as_view(),       name='api_profiles'),
    path('profiles/<str:student_id>/',        StudentProfileDetailAPIView.as_view(),     name='api_profile_detail'),
    path('documents/',                        DocumentUploadAPIView.as_view(),           name='api_documents'),
    path('documents/<int:pk>/review/',        review_document_api,                      name='api_review_doc'),
    path('holds/<str:student_id>/',           HoldListAPIView.as_view(),                name='api_holds'),
    path('holds/<int:pk>/lift/',              lift_hold_api,                            name='api_lift_hold'),
    path('change-requests/',                  ProfileChangeRequestListAPIView.as_view(), name='api_change_requests'),
    path('change-requests/<int:pk>/review/',  review_change_request_api,                name='api_review_change'),
]
