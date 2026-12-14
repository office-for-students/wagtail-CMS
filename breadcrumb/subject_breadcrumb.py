from breadcrumb.breadcrumbs import build_breadcrumbs


class SubjectBreadcrumbProvider:

    def get_breadcrumbs(
            self,
            request,
            *,
            subject_name,
            subject_url,
            home_url,
            course_search_url,
    ):
        items = [
            {
                "name": "Home",
                "url": home_url,
                "is_current": False,
            },
            {
                "name": "Course search",
                "url": course_search_url,
                "is_current": False,
            },
            {
                "name": subject_name,
                "url": subject_url,
                "is_current": True,
            },
        ]

        return build_breadcrumbs(items)
