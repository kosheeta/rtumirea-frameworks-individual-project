def navigation_context(request):
    # признак модератора нужен в шаблонах на всех страницах
    user = request.user
    return {
        "is_moderator": user.is_authenticated
        and user.has_perm("sources.moderate_source"),
    }
