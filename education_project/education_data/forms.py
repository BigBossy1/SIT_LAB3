# education_data/forms.py
from django import forms
from .models import Country, EducationRecord


class EducationRecordForm(forms.ModelForm):
    """Форма для создания и редактирования записей об образовании"""

    # Добавляем поле для выбора страны с поиском
    country = forms.ModelChoiceField(
        queryset=Country.objects.all().order_by('name'),
        label="Страна",
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Выберите страну..."
    )

    class Meta:
        model = EducationRecord
        fields = ['country', 'year', 'no_education', 'some_education']
        widgets = {
            'year': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1820,
                'max': 2020,
                'step': 1
            }),
            'no_education': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 100,
                'step': 0.1,
                'placeholder': '0-100%'
            }),
            'some_education': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 100,
                'step': 0.1,
                'placeholder': '0-100%'
            }),
        }
        labels = {
            'year': 'Год',
            'no_education': 'Без образования (%)',
            'some_education': 'С образованием (%)',
        }

    def clean(self):
        """Валидация формы"""
        cleaned_data = super().clean()

        # Проверяем, что сумма не превышает 100%
        no_edu = cleaned_data.get('no_education')
        some_edu = cleaned_data.get('some_education')

        if no_edu is not None and some_edu is not None:
            if no_edu + some_edu > 100:
                raise forms.ValidationError(
                    "Сумма процентов не может превышать 100%"
                )

        # Проверяем уникальность записи (страна + год)
        country = cleaned_data.get('country')
        year = cleaned_data.get('year')

        if country and year:
            # Проверяем, не существует ли уже такая запись
            existing = EducationRecord.objects.filter(
                country=country,
                year=year
            )

            # Если редактируем существующую запись, исключаем её из проверки
            if self.instance and self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)

            if existing.exists():
                raise forms.ValidationError(
                    f"Запись для {country} за {year} год уже существует"
                )

        return cleaned_data


class CountryForm(forms.ModelForm):
    """Форма для создания и редактирования стран"""

    class Meta:
        model = Country
        fields = ['name', 'code']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Название страны'
            }),
            'code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Код страны (например, USA)',
                'maxlength': 10
            }),
        }
        labels = {
            'name': 'Название страны',
            'code': 'Код страны',
        }

    def clean_code(self):
        """Валидация кода страны"""
        code = self.cleaned_data.get('code')
        if code:
            # Приводим к верхнему регистру
            code = code.upper()

            # Проверяем уникальность кода
            if Country.objects.filter(code=code).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError("Код страны должен быть уникальным")

        return code