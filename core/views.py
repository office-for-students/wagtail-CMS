import json

from django.http import (
    HttpResponse,
    JsonResponse,
)
from django.shortcuts import render
from django.urls import reverse

from CMS.settings.base import (
    ROOT_DOMAIN,
    SITEMAP_COURSES_FILENAME,
    SITEMAP_INSTITUTIONS_FILENAME,
    SITEMAP_PROVIDER_TYPE,
    SITEMAPS_STORAGE_LOCATION,
)
from core.request_handler import (
    get_json_file,
    send_feedback,
)
from core.sitemap_provider import (
    create_sitemap_provider,
)
from institutions.utils import load_institution_json


def submit_feedback(request):
    post_body = request.POST

    # Always returns is_useful True as this field is required by the API but no longer in the form
    feedback_obj = {
        'is_useful': True,
        'questions': [],
    }
    for key, value in post_body.items():
        if key == 'page':
            feedback_obj[key] = value
        elif key == 'user_feedback':
            feedback_obj.get('questions').append(
                {
                    'title': 'howwasthisuseful',
                    'feedback': value,
                },
            )
            # Always returns title howwasthisuseful as this field is expected by the API and the  current one isn't

    response = send_feedback(json.dumps(feedback_obj))

    response_body = {} if response.ok else response.json()
    return JsonResponse(response_body, status=response.status_code)


def get_subjects_json(request):
    response = get_json_file("subjects.json")

    response_body = response.json() if response.ok else {}

    return JsonResponse(response_body, status=response.status_code, safe=False)


def not_already_in_list(name, existing):
    if name not in existing:
        existing.append(name)
        return True
    return False


def get_institutions_json(request, language):
    return JsonResponse(load_institution_json()[language], status=200, safe=False)


def robots(request, **kwargs):
    sitemap_url = f"{ROOT_DOMAIN}{reverse('sitemap')}"
    context = {
        "sitemap_url": sitemap_url,
    }
    return render(
        request=request,
        template_name="robots.txt",
        context=context,
        content_type="text/plain",
    )


def llms(request, **kwargs):
    context = {
        "root_domain": ROOT_DOMAIN,
        "course_search_url": f"{ROOT_DOMAIN}{reverse('course_finder_results')}",
    }
    return render(
        request=request,
        template_name="llms.txt",
        context=context,
        content_type="text/plain",
    )


def sitemap_primary(request, **kwargs):
    context = {
        "root_domain": ROOT_DOMAIN,
    }
    return render(
        request=request,
        template_name='sitemap_primary.xml',
        context=context,
        content_type='application/xml',
    )


def institutions_sitemap(request, **kwargs):
    institutions_sitemap_file_path = f"{SITEMAPS_STORAGE_LOCATION}/{SITEMAP_INSTITUTIONS_FILENAME}"
    sitemap_provider = create_sitemap_provider(
        provider_type=SITEMAP_PROVIDER_TYPE,
        file_location=institutions_sitemap_file_path,
    )
    sitemap_content = sitemap_provider.get_sitemap_content()

    return HttpResponse(
        content=sitemap_content,
        content_type='application/xml',
    )


def courses_sitemap_index(request, **kwargs):
    courses_sitemap_index_file_path = f"{SITEMAPS_STORAGE_LOCATION}/{SITEMAP_COURSES_FILENAME}"
    sitemap_provider = create_sitemap_provider(
        provider_type=SITEMAP_PROVIDER_TYPE,
        file_location=courses_sitemap_index_file_path,
    )
    sitemap_content = sitemap_provider.get_sitemap_content()

    return HttpResponse(
        content=sitemap_content,
        content_type='text/xml',
    )


def courses_sitemap_paginated(request, index, **kwargs):
    courses_sitemap_index_file_path = f"{SITEMAPS_STORAGE_LOCATION}/{SITEMAP_COURSES_FILENAME}"
    courses_sitemap_paginated_file_path = courses_sitemap_index_file_path.replace(".xml", f"_{index}.xml")

    sitemap_provider = create_sitemap_provider(
        provider_type=SITEMAP_PROVIDER_TYPE,
        file_location=courses_sitemap_paginated_file_path,
    )
    sitemap_content = sitemap_provider.get_sitemap_content()

    return HttpResponse(
        content=sitemap_content,
        content_type='application/xml',
    )
