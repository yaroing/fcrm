from rest_framework.pagination import PageNumberPagination


class DefaultPagination(PageNumberPagination):
    """Pagination obligatoire sur toutes les listes (BNF sécurité)."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
