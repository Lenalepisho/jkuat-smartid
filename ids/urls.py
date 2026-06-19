from django.urls import path
from . import views
urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('my-id/',     views.my_id,     name='my_id'),
    path('scanner/',   views.scanner,   name='scanner'),

    path('students/',                 views.students_list,    name='students_list'),
    path('students/new/',             views.student_create,   name='student_create'),
    path('students/<int:pk>/edit/',   views.student_update,   name='student_update'),
    path('students/<int:pk>/delete/', views.student_delete,   name='student_delete'),

    path('staff/',                 views.staff_list,    name='staff_list'),
    path('staff/new/',             views.staff_create,  name='staff_create'),
    path('staff/<int:pk>/edit/',   views.staff_update,  name='staff_update'),
    path('staff/<int:pk>/delete/', views.staff_delete,  name='staff_delete'),
]
