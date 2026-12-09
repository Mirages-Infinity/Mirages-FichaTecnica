from django import template

register = template.Library()


@register.filter
def get_item(diccionario, clave):
    if not diccionario:
        return None
    return diccionario.get(str(clave))
