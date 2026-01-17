from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Avg, Max, Min, Count, Q
from django.core.paginator import Paginator
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import Country, EducationRecord
from .forms import EducationRecordForm, CountryForm


def index(request):
    """Главная страница со статистикой"""

    # Базовая статистика
    total_countries = Country.objects.count()
    total_records = EducationRecord.objects.count()

    # Получаем последние годы
    years = EducationRecord.objects.values_list('year', flat=True).distinct().order_by('-year')
    years_available = years.count()

    # Регионы (группированные данные)
    regions = [
        'East Asia (OECD)',
        'Eastern Europe (OECD)',
        'Latin America and Caribbean (OECD)',
        'Middle East and North Africa (OECD)',
        'South and South-East Asia (OECD)',
        'Sub-Sahara Africa (OECD)',
        'Western Europe (OECD)',
        'Western Offshoots (OECD)',
        'World'
    ]

    region_stats = []
    for region_name in regions:
        region_record = EducationRecord.objects.filter(
            country__name=region_name,
            year=2020
        ).first()
        if region_record:
            region_stats.append({
                'name': region_name,
                'education': region_record.some_education,
                'no_education': region_record.no_education
            })

    # Топ стран по образованию в 2020
    top_countries_2020 = EducationRecord.objects.filter(
        year=2020,
        some_education__isnull=False
    ).exclude(
        country__name__in=regions
    ).select_related('country').order_by('-some_education')[:10]

    # Худшие страны по образованию в 2020
    bottom_countries_2020 = EducationRecord.objects.filter(
        year=2020,
        some_education__isnull=False
    ).exclude(
        country__name__in=regions
    ).select_related('country').order_by('some_education')[:10]

    context = {
        'total_countries': total_countries,
        'total_records': total_records,
        'years_available': years_available,
        'region_stats': region_stats,
        'top_countries_2020': top_countries_2020,
        'bottom_countries_2020': bottom_countries_2020,
    }

    return render(request, 'index.html', context)


def country_list(request):
    """Список всех стран с пагинацией"""
    search_query = request.GET.get('search', '')

    if search_query:
        countries = Country.objects.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query)
        ).order_by('name')
    else:
        countries = Country.objects.all().order_by('name')

    # Получаем статистику по образованию для каждой страны
    country_stats = []
    for country in countries:
        latest_record = EducationRecord.objects.filter(
            country=country
        ).order_by('-year').first()

        if latest_record:
            stats = EducationRecord.objects.filter(
                country=country
            ).aggregate(
                avg_education=Avg('some_education'),
                records_count=Count('id')
            )

            country_stats.append({
                'country': country,
                'latest': latest_record,
                'stats': stats
            })
        else:
            country_stats.append({
                'country': country,
                'latest': None,
                'stats': None
            })

    # Пагинация
    paginator = Paginator(country_stats, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'search_query': search_query,
    }

    return render(request, 'country_list.html', context)


def country_detail(request, country_id):
    """Детальная информация о стране"""
    country = get_object_or_404(Country, id=country_id)
    records = EducationRecord.objects.filter(country=country).order_by('year')

    if not records.exists():
        context = {
            'country': country,
            'error': 'Нет данных об образовании для этой страны'
        }
        return render(request, 'country_detail.html', context)

    # Базовая статистика
    stats = records.aggregate(
        avg_education=Avg('some_education'),
        max_education=Max('some_education'),
        min_education=Min('some_education'),
        first_year=Min('year'),
        last_year=Max('year')
    )

    # Последние 5 лет
    recent_records = records.order_by('-year')[:5]

    context = {
        'country': country,
        'records': records,
        'recent_records': recent_records,
        'stats': stats,
        'years_span': f"{stats['first_year']} - {stats['last_year']}",
    }

    return render(request, 'country_detail.html', context)


def education_record_create(request, country_id=None):
    """Создание новой записи об образовании"""

    # Если передан country_id, предзаполняем форму
    initial_data = {}
    if country_id:
        country = get_object_or_404(Country, id=country_id)
        initial_data['country'] = country

    if request.method == 'POST':
        form = EducationRecordForm(request.POST)
        if form.is_valid():
            record = form.save()
            messages.success(
                request,
                f'Запись для {record.country.name} за {record.year} год успешно создана!'
            )
            return redirect('education_record_list')
    else:
        form = EducationRecordForm(initial=initial_data)

    context = {
        'form': form,
        'title': 'Добавить запись об образовании',
        'submit_text': 'Создать запись',
    }
    return render(request, 'education_data/form_template.html', context)


def education_record_update(request, record_id):
    """Редактирование записи об образовании"""
    record = get_object_or_404(EducationRecord, id=record_id)

    if request.method == 'POST':
        form = EducationRecordForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, f'Запись для {record.country.name} за {record.year} год успешно обновлена!')
            return redirect('education_record_list')
    else:
        form = EducationRecordForm(instance=record)

    context = {
        'form': form,
        'title': f'Редактировать запись: {record.country.name} - {record.year}',
        'submit_text': 'Сохранить изменения',
    }
    return render(request, 'education_data/form_template.html', context)


def education_record_delete(request, record_id):
    """Удаление записи об образовании"""
    record = get_object_or_404(EducationRecord, id=record_id)

    if request.method == 'POST':
        country_name = record.country.name
        year = record.year
        record.delete()
        messages.success(request, f'Запись для {country_name} за {year} год успешно удалена!')
        return redirect('education_record_list')

    context = {
        'record': record,
        'title': 'Удаление записи',
    }
    return render(request, 'education_data/confirm_delete.html', context)


def education_record_list(request):
    """Список всех записей об образовании с возможностью фильтрации"""

    # Фильтрация
    search_query = request.GET.get('search', '')
    country_filter = request.GET.get('country', '')
    year_filter = request.GET.get('year', '')

    records = EducationRecord.objects.all().select_related('country').order_by('-year', 'country__name')

    # Применяем фильтры
    if search_query:
        records = records.filter(
            Q(country__name__icontains=search_query) |
            Q(country__code__icontains=search_query)
        )

    if country_filter:
        records = records.filter(country_id=country_filter)

    if year_filter:
        records = records.filter(year=year_filter)

    # Пагинация
    paginator = Paginator(records, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Список стран для фильтра
    countries = Country.objects.all().order_by('name')

    # Годы для фильтра
    years = EducationRecord.objects.values_list('year', flat=True).distinct().order_by('-year')

    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'countries': countries,
        'years': years,
        'selected_country': country_filter,
        'selected_year': year_filter,
        'total_records': records.count(),
    }

    return render(request, 'education_data/education_record_list.html', context)


def country_create(request):
    """Создание новой страны"""
    if request.method == 'POST':
        form = CountryForm(request.POST)
        if form.is_valid():
            country = form.save()
            messages.success(request, f'Страна {country.name} успешно создана!')
            return redirect('country_list')
    else:
        form = CountryForm()

    context = {
        'form': form,
        'title': 'Добавить страну',
        'submit_text': 'Создать страну',
    }
    return render(request, 'education_data/form_template.html', context)


def country_update(request, country_id):
    """Редактирование страны"""
    country = get_object_or_404(Country, id=country_id)

    if request.method == 'POST':
        form = CountryForm(request.POST, instance=country)
        if form.is_valid():
            form.save()
            messages.success(request, f'Страна {country.name} успешно обновлена!')
            return redirect('country_list')
    else:
        form = CountryForm(instance=country)

    context = {
        'form': form,
        'title': f'Редактировать страну: {country.name}',
        'submit_text': 'Сохранить изменения',
    }
    return render(request, 'education_data/form_template.html', context)


def country_delete(request, country_id):
    """Удаление страны"""
    country = get_object_or_404(Country, id=country_id)

    if request.method == 'POST':
        country_name = country.name
        country.delete()
        messages.success(request, f'Страна {country_name} успешно удалена!')
        return redirect('country_list')

    context = {
        'country': country,
        'title': 'Удаление страны',
        'warning': f'Внимание: удаление страны приведет к удалению всех связанных записей об образовании ({country.educationrecord_set.count()} записей).',
    }
    return render(request, 'education_data/confirm_delete.html', context)