def querystring_without_page(request):
    """Paramètres GET sans « page » : permet de garder les filtres en changeant de page."""
    params = request.GET.copy()
    params.pop("page", None)
    return params.urlencode()
