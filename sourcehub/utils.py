class DataMixin:
    # общие настройки для классовых представлений проекта
    title_page = None
    paginate_by = 5
    extra_context = {}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)  # type: ignore[misc]
        context.update(self.extra_context or {})
        if self.title_page:
            context["title"] = self.title_page
        # параметры запроса без номера страницы, для ссылок пагинации
        params = self.request.GET.copy()  # type: ignore[attr-defined]
        params.pop("page", None)
        context["query_string"] = params.urlencode()
        return context

    def get_mixin_context(self, context, **kwargs):
        if self.title_page:
            context["title"] = self.title_page
        context.update(kwargs)
        return context
