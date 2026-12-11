from abc import ABC


class BreadcrumbProvider(ABC):
    def get_breadcrumbs(self, request, page):
        raise NotImplementedError