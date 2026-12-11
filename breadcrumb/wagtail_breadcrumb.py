from breadcrumbs import build_breadcrumbs

class WagtailBreadcrumbProvider:
    def get_breadcrumbs(self, request, *, page):
        ancestors = page.get_breadcrumbs()

        items = []

        for ancestor in ancestors:
            url = ancestor.get_url(request)

            if url:
                items.append({
                    "name": ancestor.title,
                    "url": url,
                    "is_current": False,
                })

        current_url = page.get_url(request)

        if current_url:
            items.append({
                "name": page.title,
                "url": current_url,
                "is_current": True,
            })

        return build_breadcrumbs(items)