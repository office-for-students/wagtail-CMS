def build_institution_reference_json_ld(institution, page_url):
    """
    Build a lightweight institution entity for use
    in another page's JSON-LD graph.
    """
    return {
        "@type": "CollegeOrUniversity",
        "@id": f"{page_url.rstrip('/')}#institution",
        "name": institution.pub_ukprn_name,
        "url": page_url,
    }


def build_institution_json_ld(institution, page_url):
    """
    Build JSON-LD describing an educational institution.
    """

    institution_data = {
        "@type": "CollegeOrUniversity",
        "@id": f"{page_url.rstrip('/')}#institution",
        "name": institution.pub_ukprn_name,
        "url": page_url,
    }

    # Official institution website
    if institution.website:
        institution_data["sameAs"] = institution.website

    # Public UKPRN
    if institution.pub_ukprn:
        institution_data["identifier"] = {
            "@type": "PropertyValue",
            "propertyID": "UKPRN",
            "value": institution.pub_ukprn,
        }

    # Contact details
    contact_details = getattr(institution, "contact_details", None)

    if contact_details:
        if contact_details.address:
            institution_data["address"] = contact_details.address

        if contact_details.phone_number:
            institution_data["telephone"] = contact_details.phone_number

    # Additional properties
    additional_properties = []

    # Number of courses
    total_number_of_courses = getattr(institution, "total_number_of_courses", None)

    if total_number_of_courses is not None:
        additional_properties.append({
            "@type": "PropertyValue",
            "name": "Number of courses",
            "value": total_number_of_courses,
        })

    # Teaching Excellence Framework (TEF)
    tef_outcome = getattr(institution, "tef_outcome", None)

    if isinstance(tef_outcome, dict):
        tef_ratings = [
            ("TEF overall rating", "overall_rating"),
            ("TEF student experience rating", "student_experience_rating"),
            ("TEF student outcomes rating", "student_outcomes_rating"),
        ]

        for property_name, rating_field in tef_ratings:
            rating = tef_outcome.get(rating_field)

            if rating:
                additional_properties.append({
                    "@type": "PropertyValue",
                    "name": property_name,
                    "value": rating,
                })

        # Link to the official TEF outcome
        outcome_url = tef_outcome.get("outcome_url")

        if outcome_url:
            institution_data["subjectOf"] = {
                "@type": "WebPage",
                "name": "Teaching Excellence Framework (TEF) outcome",
                "url": outcome_url,
            }

    if additional_properties:
        institution_data["additionalProperty"] = additional_properties

    return institution_data
