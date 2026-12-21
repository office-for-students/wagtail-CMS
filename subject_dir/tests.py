from django.test import SimpleTestCase
from django.urls import reverse

from CMS.settings.base import BASE_URL
from subject_dir import views
from subject_dir.models import SubjectDirCourseMin

KEYS = {
    "identifier_c": "i",
    "course_level": "l",
    "length_of_course": "n",
    "country": "g",
    "distance_learning": "d",
    "foundation_year_availability": "f",
    "sandwich_year": "y",
    "title_en": "e",
    "title_cy": "w",
    "institution_name_en": "ix",
    "institution_name_cy": "iw",
    "subject_codes": "s",
}


def make_course_data(**overrides):
    data = {
        "i": "10007795/ABC123/Full-time",
        "l": 1,
        "n": 3,
        "g": "g",
        "d": 1,
        "f": 1,
        "y": 1,
        "e": "English Title",
        "w": "Welsh Title",
        "ix": "English Institution",
        "iw": "Welsh Institution",
        "s": [],
    }
    data.update(overrides)
    return SubjectDirCourseMin.model_validate(data)


class BuildDuLinkForCourseTests(SimpleTestCase):
    def setUp(self):
        self.path = reverse(
            "courses_detail",
            kwargs={
                "institution_id": "10007795",
                "course_id": "ABC123",
                "kis_mode": "Full-time",
            },
        )

    def test_english_link(self):
        url = views.build_du_link_for_course("10007795", "ABC123", "Full-time", "en")
        self.assertEqual(url, f"{BASE_URL}{self.path}")

    def test_welsh_link_has_cy_prefix(self):
        url = views.build_du_link_for_course("10007795", "ABC123", "Full-time", "cy")
        self.assertEqual(url, f"{BASE_URL}/cy{self.path}")


class BuildSubjectDirectoryCoursesTests(SimpleTestCase):
    def test_english_course(self):
        courses = views.build_subject_directory_courses(
            [make_course_data()],
            KEYS,
            "en",
        )

        self.assertEqual(len(courses), 1)
        self.assertEqual(courses[0].title, "English Title")
        self.assertEqual(courses[0].institution, "English Institution")
        self.assertEqual(courses[0].length, 3)
        self.assertEqual(courses[0].mode, "Full-time")
        self.assertEqual(
            courses[0].url,
            views.build_du_link_for_course("10007795", "ABC123", "Full-time", "en"),
        )

    def test_welsh_course(self):
        courses = views.build_subject_directory_courses(
            [make_course_data()],
            KEYS,
            "cy",
        )

        self.assertEqual(courses[0].title, "Welsh Title")
        self.assertEqual(courses[0].institution, "Welsh Institution")
        self.assertIn("/cy", courses[0].url)

    def test_falls_back_to_english_when_welsh_missing(self):
        data = make_course_data(w=None, iw=None)
        courses = views.build_subject_directory_courses([data], KEYS, "cy")

        self.assertEqual(courses[0].title, "English Title")
        self.assertEqual(courses[0].institution, "English Institution")

    def test_empty_data_returns_empty_list(self):
        self.assertEqual(views.build_subject_directory_courses([], KEYS, "en"), [])

    def test_multiple_courses_preserve_order(self):
        data = [make_course_data(e="First"), make_course_data(e="Second")]
        courses = views.build_subject_directory_courses(data, KEYS, "en")

        self.assertEqual([c.title for c in courses], ["First", "Second"])
