from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('phase1/', views.phase1_data, name='phase1'),
    path('phase2/', views.phase2_cleaning, name='phase2'),
    path('phase3/', views.phase3_analysis, name='phase3'),
    path('phase4/', views.phase4_report, name='phase4'),
    path('api/filter/', views.api_filter, name='api_filter'),
]
