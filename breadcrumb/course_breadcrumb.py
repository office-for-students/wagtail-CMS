from breadcrumb.breadcrumbs import build_breadcrumbs


class CourseBreadcrumbProvider:

    def get_breadcrumbs(
            self,
            request,
            *,
            course_name,
            course_url,
            home_url,
            course_search_url,
            subjects,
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
        ]

        for subject in subjects:
            items.append({
                "name": subject["name"],
                "url": subject["url"],
                "is_current": False,
            })

        items.append({
            "name": course_name,
            "url": course_url,
            "is_current": True,
        })

        return build_breadcrumbs(items)
