from django import template

register = template.Library()

@register.filter(name='add_class')
def add_class(value, arg):
    """Adds the given CSS class to a form field."""
    attrs = value.field.widget.attrs
    current_class = attrs.get('class', '')
    # Avoid adding the same class multiple times
    if arg not in current_class.split():
        attrs['class'] = f'{current_class} {arg}'.strip()
    return value.as_widget(attrs=attrs)

@register.filter(name='add_placeholder')
def add_placeholder(value, arg):
    """Adds a placeholder to a form field."""
    attrs = value.field.widget.attrs
    attrs['placeholder'] = arg
    return value.as_widget(attrs=attrs)
