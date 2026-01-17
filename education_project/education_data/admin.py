from django.contrib import admin
from .models import Country, EducationRecord

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']

@admin.register(EducationRecord)
class EducationRecordAdmin(admin.ModelAdmin):
    list_display = ['country', 'year', 'no_education', 'some_education']
    list_filter = ['country', 'year']
    search_fields = ['country__name']