from django import template

register = template.Library()


@register.filter
def clp(valor):
    try:
        numero = int(round(float(valor)))
        return f"${numero:,}".replace(",", ".")
    except (ValueError, TypeError):
        return "$0"


@register.filter
def a_usd(valor, tasa_dolar):
    try:
        tasa = float(tasa_dolar)
        if tasa <= 0:
            return "US$0.00"
        return f"US${float(valor) / tasa:,.2f}"
    except (ValueError, TypeError):
        return "US$0.00"


@register.simple_tag(takes_context=True)
def querystring_con_pagina(context, page_number):
    params = context["request"].GET.copy()
    params["page"] = page_number
    return params.urlencode()
