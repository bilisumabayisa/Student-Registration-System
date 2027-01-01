from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('',                     views.course_catalog,  name='catalog'),
    path('<int:pk>/',            views.course_detail,   name='course_detail'),
    path('create/',              views.course_create,   name='course_create'),
    path('<int:pk>/edit/',       views.course_edit,     name='course_edit'),

    path('terms/',               views.term_list,       name='term_list'),
    path('terms/create/',        views.term_create,     name='term_create'),
    path('terms/<int:pk>/edit/', views.term_edit,       name='term_edit'),

    path('sections/',                  views.section_list,   name='section_list'),
    path('sections/create/',           views.section_create, name='section_create'),
    path('sections/<int:pk>/',         views.section_detail, name='section_detail'),
    path('sections/<int:pk>/edit/',    views.section_edit,   name='section_edit'),

    path('classrooms/',          views.classroom_list,  name='classroom_list'),
]
