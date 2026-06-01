from django.urls import path
from . import views

urlpatterns = [
    path('', views.exam_list, name='exam_list'),
    path('add/', views.exam_add, name='exam_add'),
    path('exam/<int:exam_id>/entry/', views.marks_entry, name='marks_entry'),
    path('report/', views.marks_report, name='marks_report'),
]
