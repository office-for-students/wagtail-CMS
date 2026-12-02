def build_course_json_ld(course, institution_id, page_url):
    """
    Build JSON-LD describing a course and its provider.
    """

    course_id = f"{page_url.rstrip('/')}#course"

    course_data = {
        "@type": "Course",
        "@id": course_id,
        "url": page_url,
        "name": course.display_title(),
    }

    # Provider
    if institution_id:
        course_data["provider"] = {
            "@id": institution_id
        }

    # Qualification awarded
    qualification = getattr(course, "qualification", None)

    qualification_label = getattr(qualification, "label", None)

    if qualification_label:
        course_data["educationalCredentialAwarded"] = qualification_label

    # Subjects
    subjects = []

    for subject in getattr(course, "subject_names", []) or []:
        subject_name = subject.display_subject_name()

        if not subject_name:
            continue

        subject_data = {
            "@type": "DefinedTerm",
            "name": subject_name,
        }

        if subject.code:
            subject_data["termCode"] = subject.code

        subjects.append(subject_data)

    if subjects:
        course_data["about"] = subjects

    # Relevant course pages
    related_pages = []

    course_links = getattr(course, "course_links", {}) or {}

    for link_group in course_links.values():
        for link in link_group:
            if link.link:
                related_pages.append({
                    "@type": "WebPage",
                    "name": link.label,
                    "url": link.link,
                })

    if related_pages:
        course_data["subjectOf"] = related_pages

    # Course instances
    course_instances = []

    mode = getattr(course, "mode", None)
    mode_label = getattr(mode, "label", None)

    distance_learning = getattr(course, "distance_learning", None)
    distance_learning_code = getattr(distance_learning, "code", None)

    # Map distance learning codes
    if str(distance_learning_code) == "0":
        delivery_mode = "On-campus"
    elif str(distance_learning_code) == "1":
        delivery_mode = "Distance learning"
    else:
        delivery_mode = None

    course_modes = []

    if mode_label:
        course_modes.append(mode_label)

    if delivery_mode:
        course_modes.append(delivery_mode)

    # Location
    locations = getattr(course, "locations", []) or []

    for location in locations:
        instance = {
            "@type": "CourseInstance",
        }

        location_name = location.display_name()

        if location_name:
            place = {
                "@type": "Place",
                "name": location_name,
            }

            if (
                    location.latitude is not None
                    and location.longitude is not None
            ):
                place["geo"] = {
                    "@type": "GeoCoordinates",
                    "latitude": float(location.latitude),
                    "longitude": float(location.longitude),
                }

            instance["location"] = place

        if course_modes:
            instance["courseMode"] = course_modes

        course_instances.append(instance)

    # Include a CourseInstance even when no location is available
    if not locations and course_modes:
        course_instances.append({
            "@type": "CourseInstance",
            "courseMode": course_modes,
        })

    if course_instances:
        course_data["hasCourseInstance"] = course_instances

    # Additional course information
    additional_properties = []

    # Course duration
    course_length = getattr(course, "length", None)
    length_code = getattr(course_length, "code", None)

    if length_code is not None:
        try:
            duration_years = int(length_code)

            if duration_years > 0:
                course_data["timeRequired"] = f"P{duration_years}Y"

        except (TypeError, ValueError):
            pass

    # Year abroad / Sandwich year / Foundation year
    attributes = [
        ("Year abroad", "year_abroad"),
        ("Sandwich year", "sandwich_year"),
        ("Foundation year", "foundation_year"),
    ]

    for property_name, attribute_name in attributes:
        attribute = getattr(course, attribute_name, None)

        if not attribute:
            continue

        attribute_label = getattr(attribute, "label", None)
        attribute_code = getattr(attribute, "code", None)

        if attribute_label and str(attribute_code) != "0":
            additional_properties.append({
                "@type": "PropertyValue",
                "name": property_name,
                "value": attribute_label,
            })

    if additional_properties:
        course_data["additionalProperty"] = additional_properties

    return course_data
