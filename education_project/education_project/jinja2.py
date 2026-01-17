from django.templatetags.static import static
from django.urls import reverse
from jinja2 import Environment


def environment(**options):
    env = Environment(**options)

    # Добавляем функции Django
    env.globals.update({
        'static': static,
        'url': reverse,
    })

    # Добавляем пользовательские фильтры
    @env.filter
    def subtract(value, arg):
        """Вычитание двух чисел"""
        try:
            return float(value) - float(arg)
        except (ValueError, TypeError):
            return 0

    @env.filter
    def multiply(value, arg):
        """Умножение двух чисел"""
        try:
            return float(value) * float(arg)
        except (ValueError, TypeError):
            return 0

    @env.filter
    def divide(value, arg):
        """Деление двух чисел"""
        try:
            return float(value) / float(arg)
        except (ValueError, TypeError, ZeroDivisionError):
            return 0

    return env