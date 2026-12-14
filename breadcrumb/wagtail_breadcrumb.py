from CMS import translations

from breadcrumb.breadcrumbs import build_breadcrumbs


class WagtailBreadcrumbProvider:

    def get_breadcrumbs(self, request, *, page, language):

        get_page_ancestors = getattr(page, 'get_breadcrumbs', None)

        if not callable(get_page_ancestors):
            return []

        ancestors = get_page_ancestors()
        items = []

        for ancestor in ancestors:
            url = ancestor.get_url(request)

            if not url:
                continue

            if ancestor.slug == 'home':
                name = translations.term_for_key(
                    key='Home',
                    language=language,
                )
            else:
                name = ancestor.title

            items.append({
                'name': name,
                'url': url,
                'is_current': False,
            })

        current_url = page.get_url(request)

        if current_url:
            items.append({
                'name': page.title,
                'url': current_url,
                'is_current': True,
            })

        return build_breadcrumbs(items)
