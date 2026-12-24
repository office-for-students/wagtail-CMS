def _build_subject_course_list_json_ld(courses, page_url):
    course_items = []

    for position, course in enumerate(courses, start=1):
        course_url = course.url
        course_name = course.title

        course_items.append({
            "@type": "ListItem",
            "position": position,
            "item": {
                "@type": "Course",
                "@id": f"{course_url.rstrip('/')}#course",
                "url": course_url,
                "name": course_name,
                "provider": course.institution,
                "courseMode": course.mode,
            },
        })

    if not course_items:
        return None

    return {
        "@type": "ItemList",
        "@id": f"{page_url.rstrip('/')}#course-list",
        "name": "Courses in this subject",
        "numberOfItems": len(course_items),
        "itemListElement": course_items,
    }


def build_subject_json_ld(subject_code, subject_name, courses, page_url):
    """
    Build JSON-LD describing a subject and its associated courses.
    """
    subject_id = f"{page_url.rstrip('/')}#subject"

    subject_data = {
        "@type": "DefinedTerm",
        "@id": subject_id,
        "url": page_url,
        "name": subject_name,
        "termCode": subject_code,
    }

    course_list_data = _build_subject_course_list_json_ld(
        courses,
        page_url,
    )

    entities = []

    if course_list_data:
        entities.append(course_list_data)

    return {
        "main_entity": subject_data,
        "entities": entities,
    }
