from django.urls import reverse

from CMS.enums import enums


def get_course_search_url(request, language):
    if language == enums.languages.WELSH:
        url = reverse(
            "course_finder_results",
            kwargs={"language": language},
        )
    else:
        url = reverse("course_finder_results")

    return request.build_absolute_uri(url)