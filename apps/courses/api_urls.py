from django.urls import path
from .api_views import (
    TermListAPIView, TermDetailAPIView,
    CourseListAPIView, CourseDetailAPIView,
    SectionListAPIView, SectionDetailAPIView,
    ClassroomListAPIView,
)

urlpatterns = [
    path('terms/',               TermListAPIView.as_view(),      name='api_terms'),
    path('terms/<int:pk>/',      TermDetailAPIView.as_view(),    name='api_term_detail'),
    path('',                     CourseListAPIView.as_view(),    name='api_courses'),
    path('<int:pk>/',            CourseDetailAPIView.as_view(),  name='api_course_detail'),
    path('sections/',            SectionListAPIView.as_view(),   name='api_sections'),
    path('sections/<int:pk>/',   SectionDetailAPIView.as_view(), name='api_section_detail'),
    path('classrooms/',          ClassroomListAPIView.as_view(), name='api_classrooms'),
]
