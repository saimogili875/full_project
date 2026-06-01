from django.urls import path
from . import views

urlpatterns = [
    path('', views.fee_list, name='fee_list'),
    path('student/<int:pk>/', views.fee_detail, name='fee_detail'),
    path('student/<int:pk>/assign/', views.fee_assign, name='fee_assign'),
    path('student/<int:pk>/collect/', views.fee_collect, name='fee_collect'),
]
