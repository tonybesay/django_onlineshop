from django import template

register = template.Library()

@register.filter(name="add_class")
def add_class(field, css):
    return field.as_widget(attrs={"class": css})

@register.filter(name="add_attrs")
def add_attrs(field, attrs):
    """
    Permite añadir múltiples atributos HTML a un campo de formulario desde la plantilla.
    Ejemplo: {{ form.username|add_attrs:"placeholder:Usuario, id:username-input" }}
    """
    attr_dict = {}
    for pair in attrs.split(","):
        key, value = pair.split(":")
        attr_dict[key.strip()] = value.strip()
    return field.as_widget(attrs=attr_dict)