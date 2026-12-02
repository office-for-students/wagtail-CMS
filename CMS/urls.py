import debug_toolbar
from django.conf import settings
from django.conf.urls import include
from django.contrib import admin
from django.urls import path
from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.contrib.sitemaps.views import sitemap
from wagtail.documents import urls as wagtaildocs_urls

from core import views as core_views
from core.views import (
    courses_sitemap_index,
    courses_sitemap_paginated,
    institutions_sitemap,
    llms,
    robots,
    sitemap_primary,
)
from courses import (
    urls as courses_urls,
    views as course_views,
)
# apw added.
from courses.views import regional_earnings
from institutions import urls as institution_urls
from . import welsh_urls

urlpatterns = [
    path('documents/', include(wagtaildocs_urls)),
    path('robots.txt', robots, name='robots'),
    path('llms.txt', llms, name='llms'),
    path('sitemap.xml', sitemap_primary, name='sitemap'),
    path('sitemaps/cms_pages.xml', sitemap, name='cms_sitemap'),
    path('sitemaps/institutions.xml', institutions_sitemap, name='institutions_sitemap'),
    path('sitemaps/courses.xml', courses_sitemap_index, name='courses_sitemap_index'),
    path('sitemaps/courses_<int:index>.xml', courses_sitemap_paginated, name='courses_sitemap_paginated'),
    path('feedback', core_views.submit_feedback, name='submit_feedback'),
    path('jsonfiles/subjects', core_views.get_subjects_json, name='jsonfiles_subjects'),
    path('jsonfiles/institutions/<str:language>/', core_views.get_institutions_json, name='jsonfiles_institutions'),
    path('v2/widget/', include('v2_widget.urls')),
    path('v2/Widget/', include('v2_widget.urls')),
    path('course-finder/', include('coursesearch.urls')),
    path('subject/', include('subject_dir.urls')),
    path('course-details/', include(courses_urls)),
    path('institution-details/', include(institution_urls)),
    path('course-comparison/', course_views.compare_courses, name="course_comparison"),
    path('ajax/course-comparison/', course_views.compare_courses_body),
    # apw added.
    path('regional_earnings', regional_earnings, name='regional_earnings'),

    path('<str:language>/', include(welsh_urls)),

    path(r'', include(wagtail_urls)),
    # path('api/', api.urls)
]

if not settings.READ_ONLY:
    urlpatterns.insert(0, path('admin/', include(wagtailadmin_urls)))
    urlpatterns.insert(0, path('django-admin/', admin.site.urls))

if settings.DEBUG:
    from django.conf.urls.static import static
    from django.contrib.staticfiles.urls import staticfiles_urlpatterns

    # Serve static and media files from development server
    urlpatterns += staticfiles_urlpatterns()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns.insert(0, path('__debug__/', include(debug_toolbar.urls)))
