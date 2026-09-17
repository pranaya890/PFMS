from rest_framework.pagination import PageNumberPagination


class MaxPageSizePagination(PageNumberPagination):
    """
    PageNumberPagination that honors an optional `page_size` query
    parameter (capped, e.g. for filter dropdowns).
    """

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 200