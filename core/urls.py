from django.urls import path
from . import views
from . import feature_views

app_name = 'core'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('about/', feature_views.about_academy_view, name='about'),
    path('placement-test/', feature_views.placement_hub_view, name='placement_hub'),
    path('placement-test/<slug:language>/', feature_views.placement_test_view, name='placement_test'),
    path('courses/', feature_views.course_catalog_view, name='courses_catalog'),
    path('courses/<str:slug>/', feature_views.course_detail_view, name='course_detail'),
    path('teachers/', feature_views.teachers_list_view, name='teachers_list'),
    path('news/', feature_views.news_archive_view, name='news_list'),
    path('news/<str:slug>/', feature_views.news_detail_view, name='news_detail'),
    path('magazine/', feature_views.magazine_list_view, name='magazine_list'),
    path('magazine/<str:slug>/', feature_views.magazine_detail_view, name='magazine_detail'),
    path('consultation/', feature_views.consultation_request_view, name='consultation_request'),
    path('guest-explore/', views.guest_explore_view, name='guest_explore'),
    path('departments/<slug:slug>/', views.department_detail_view, name='department_detail'),
    path('languages/<slug:slug>/', views.department_detail_view, name='language_landing'),
]
