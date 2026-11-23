from app.models.civic_issue import CivicIssue, IssueCategory, IssueStatus
from app.services.duplicate_detection_service import compute_image_phash, find_likely_duplicate
from tests.conftest import make_test_image_bytes


def _make_existing_issue(db_session, reporter_id, phash, latitude=17.4285, longitude=78.4134, category=IssueCategory.POTHOLE):
    issue = CivicIssue(
        title="Existing pothole report",
        description="A pothole already reported nearby, used as the duplicate-detection baseline.",
        category=category,
        latitude=latitude,
        longitude=longitude,
        image_url="http://example.com/photo.jpg",
        image_phash=phash,
        reported_by=reporter_id,
        status=IssueStatus.ASSIGNED,
    )
    db_session.add(issue)
    db_session.commit()
    db_session.refresh(issue)
    return issue


def test_identical_photo_and_nearby_location_is_flagged_as_duplicate(db_session, make_user):
    reporter = make_user()
    phash = compute_image_phash(make_test_image_bytes(seed=0))
    existing = _make_existing_issue(db_session, reporter.id, phash)

    candidate = find_likely_duplicate(
        db_session,
        category=IssueCategory.POTHOLE,
        latitude=17.42851,  # a few meters away
        longitude=78.41341,
        image_phash=phash,  # identical photo
    )

    assert candidate is not None
    assert candidate.issue.id == existing.id


def test_different_category_at_same_spot_is_not_flagged(db_session, make_user):
    reporter = make_user()
    phash = compute_image_phash(make_test_image_bytes(seed=0))
    _make_existing_issue(db_session, reporter.id, phash, category=IssueCategory.POTHOLE)

    candidate = find_likely_duplicate(
        db_session,
        category=IssueCategory.GARBAGE,  # different category, same spot and photo
        latitude=17.4285,
        longitude=78.4134,
        image_phash=phash,
    )

    assert candidate is None


def test_far_away_report_is_not_flagged(db_session, make_user):
    reporter = make_user()
    phash = compute_image_phash(make_test_image_bytes(seed=0))
    _make_existing_issue(db_session, reporter.id, phash)

    candidate = find_likely_duplicate(
        db_session,
        category=IssueCategory.POTHOLE,
        latitude=17.5000,  # roughly 8km+ away — well outside the duplicate radius
        longitude=78.5000,
        image_phash=phash,
    )

    assert candidate is None


def test_visually_different_photo_at_nearby_spot_is_not_flagged(db_session, make_user):
    reporter = make_user()
    existing_phash = compute_image_phash(make_test_image_bytes(seed=0))
    _make_existing_issue(db_session, reporter.id, existing_phash)

    new_phash = compute_image_phash(make_test_image_bytes(seed=1))  # exact tonal inverse

    candidate = find_likely_duplicate(
        db_session,
        category=IssueCategory.POTHOLE,
        latitude=17.42895,  # ~50m away — not close enough for geo+category alone to trigger
        longitude=78.4134,
        image_phash=new_phash,
    )

    assert candidate is None
