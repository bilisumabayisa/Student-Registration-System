from django.urls import path
from . import views

app_name = 'enrollment'

urlpatterns = [
    path('cart/',                             views.cart_view,       name='cart'),
    path('cart/add/<int:section_id>/',        views.add_to_cart,     name='add_to_cart'),
    path('cart/remove/<int:item_id>/',        views.remove_from_cart,name='remove_from_cart'),
    path('cart/submit/',                      views.submit_cart,     name='submit_cart'),
    path('schedule/',                         views.my_schedule,     name='my_schedule'),
    path('drop/<int:enrollment_id>/',         views.drop_course,     name='drop_course'),
    path('withdraw/<int:enrollment_id>/',     views.withdraw_course, name='withdraw_course'),
    path('all/',                              views.enrollment_list, name='enrollment_list'),
    path('admin-enroll/',                     views.admin_enroll,    name='admin_enroll'),
    path('roster/<int:section_id>/',          views.class_roster,    name='class_roster'),
]
