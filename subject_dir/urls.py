from django.urls import path

from subject_dir.views import subject_directory

urlpatterns = [
    path("<str:subject_code>", subject_directory, name="subject_directory"),
]
