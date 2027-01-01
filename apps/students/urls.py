from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    # Dashboard dispatchers
    path('student/',              views.student_dashboard,     name='student_dashboard'),
    path('admin/',                views.admin_dashboard,       name='admin_dashboard'),
    path('registrar/',            views.registrar_dashboard,   name='registrar_dashboard'),
    path('instructor/',           views.instructor_dashboard,  name='instructor_dashboard'),

    # Student directory
    path('students/',             views.student_list,          name='student_list'),

    # Profile
    path('profile/',                              views.profile_detail,         name='profile_detail'),
    path('profile/<str:student_id>/',             views.profile_detail,         name='profile_detail_admin'),
    path('profile/edit/',                         views.profile_edit,           name='profile_edit'),
    path('profile/change-request/',               views.request_critical_change,name='request_critical_change'),
    path('profile/change-request/<int:pk>/review/', views.review_change_request,  name='review_change_request'),

    # Documents
    path('documents/upload/',          views.upload_document,  name='upload_document'),
    path('documents/<int:pk>/review/', views.review_document,  name='review_document'),

    # Holds
    path('students/<str:student_id>/holds/', views.manage_holds, name='manage_holds'),
]
