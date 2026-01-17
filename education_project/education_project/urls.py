from django.contrib import admin
from django.urls import path, include
from education_data import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('countries/', views.country_list, name='country_list'),
    path('countries/<int:country_id>/', views.country_detail, name='country_detail'),

    # Новые URL для форм
    path('education/', views.education_record_list, name='education_record_list'),

    # Два отдельных URL для создания записей
    path('education/add/', views.education_record_create, name='education_record_create'),
    path('education/add/country/<int:country_id>/',
         views.education_record_create,
         name='education_record_create_for_country'),

    path('education/<int:record_id>/edit/',
         views.education_record_update,
         name='education_record_update'),
    path('education/<int:record_id>/delete/',
         views.education_record_delete,
         name='education_record_delete'),

    # URL для операций со странами
    path('countries/add/', views.country_create, name='country_create'),
    path('countries/<int:country_id>/edit/',
         views.country_update,
         name='country_update'),
    path('countries/<int:country_id>/delete/',
         views.country_delete,
         name='country_delete'),
]