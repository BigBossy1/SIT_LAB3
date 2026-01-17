from django import template
from jinja2 import pass_context
from markupsafe import Markup

register = template.Library()


@pass_context
@register.simple_tag
def render_education_table(context, records, title="Данные об образовании"):
    """Макрос для отображения таблицы с данными об образовании"""
    if not records:
        return Markup('<p class="info">Нет данных для отображения</p>')

    html = f'''
    <div class="table-container">
        <h3>{title}</h3>
        <table>
            <thead>
                <tr>
                    <th>Страна</th>
                    <th>Год</th>
                    <th>Без образования (%)</th>
                    <th>С образованием (%)</th>
                    <th>Изменение</th>
                </tr>
            </thead>
            <tbody>
    '''

    for record in records:
        # Определяем стиль для строки
        row_class = ""
        if record.some_education == 100:
            row_class = "highlight"

        # Определяем направление изменения (если есть предыдущие данные)
        change_indicator = ""
        if record.some_education > 95:
            change_indicator = "📈"
        elif record.some_education < 50:
            change_indicator = "📉"

        html += f'''
                <tr class="{row_class}">
                    <td>{record.country.name}</td>
                    <td>{record.year}</td>
                    <td>{record.no_education or 0}</td>
                    <td class="{get_education_class(record.some_education)}">
                        {record.some_education or 0}
                    </td>
                    <td>{change_indicator}</td>
                </tr>
        '''

    html += '''
            </tbody>
        </table>
    </div>
    '''

    return Markup(html)


def get_education_class(value):
    """Определяет CSS класс на основе процента образования"""
    if not value:
        return ""
    if value >= 90:
        return "success"
    elif value >= 70:
        return "info"
    elif value >= 50:
        return "warning"
    else:
        return "danger"