from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('', views.dashboard_view, name='dashboard'),
    path('fuzzy-lab/', views.fuzzy_lab_view, name='fuzzy_lab'),
    path('data-lab/', views.data_lab_view, name='data_lab'),

    # AJAX APIs
    path('api/calculate-fuzzy/', views.api_calculate_fuzzy, name='api_calculate_fuzzy'),
    path('api/save-history/', views.api_save_history, name='api_save_history'),

    # CRUD Kedai
    path('kedai/create/', views.kedai_create_view, name='kedai_create'),
    path('kedai/update/<str:doc_id>/', views.kedai_update_view, name='kedai_update'),
    path('kedai/delete/<str:doc_id>/', views.kedai_delete_view, name='kedai_delete'),
]
