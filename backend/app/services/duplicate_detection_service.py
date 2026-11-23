import io
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import imagehash
from PIL import Image
from sqlalchemy.orm import Session

from app.models.civic_issue import CivicIssue, IssueCategory, IssueStatus
from app.utils.geo import bounding_box, haversine_distance_meters

DUPLICATE_RADIUS_METERS = 100
DUPLICATE_TIME_WINDOW_DAYS = 30
DUPLICATE_SCORE_THRESHOLD = 0.6
EXCLUDED_STATUSES = (IssueStatus.CLOSED, IssueStatus.VERIFIED)

PHASH_BITS = 64  # 8x8 average hash


@dataclass
class DuplicateCandidate:
    issue: CivicIssue
    score: float
    reason: str


def compute_image_phash(image_bytes: bytes) -> str | None:
    try:
        image = Image.open(io.BytesIO(image_bytes))
        return str(imagehash.average_hash(image))
    except Exception:
        return None


def _image_similarity(hash_a: str | None, hash_b: str | None) -> float:
    if not hash_a or not hash_b:
        return 0.0
    try:
        distance = imagehash.hex_to_hash(hash_a) - imagehash.hex_to_hash(hash_b)
    except ValueError:
        return 0.0
    return max(0.0, 1 - distance / PHASH_BITS)


def find_likely_duplicate(
    db: Session,
    category: IssueCategory,
    latitude: float,
    longitude: float,
    image_phash: str | None,
) -> DuplicateCandidate | None:
    """Search nearby recent issues of the same category and score them against the
    spec's formula: geo_similarity*0.4 + image_similarity*0.4 + category_similarity*0.2.
    Category is already an exact filter, so category_similarity is always 1.0 here.
    """
    min_lat, max_lat, min_lon, max_lon = bounding_box(latitude, longitude, DUPLICATE_RADIUS_METERS)
    cutoff = datetime.now(timezone.utc) - timedelta(days=DUPLICATE_TIME_WINDOW_DAYS)

    candidates = (
        db.query(CivicIssue)
        .filter(CivicIssue.category == category)
        .filter(CivicIssue.latitude.between(min_lat, max_lat))
        .filter(CivicIssue.longitude.between(min_lon, max_lon))
        .filter(CivicIssue.created_at >= cutoff)
        .filter(CivicIssue.status.notin_(EXCLUDED_STATUSES))
        .all()
    )

    best: DuplicateCandidate | None = None

    for candidate in candidates:
        distance = haversine_distance_meters(latitude, longitude, candidate.latitude, candidate.longitude)
        if distance > DUPLICATE_RADIUS_METERS:
            continue

        geo_similarity = max(0.0, 1 - distance / DUPLICATE_RADIUS_METERS)
        image_similarity = _image_similarity(image_phash, candidate.image_phash)
        category_similarity = 1.0

        score = geo_similarity * 0.4 + image_similarity * 0.4 + category_similarity * 0.2

        if score >= DUPLICATE_SCORE_THRESHOLD and (best is None or score > best.score):
            best = DuplicateCandidate(
                issue=candidate,
                score=round(score, 3),
                reason=f"A report of the same category was already made about {round(distance)}m away with a visually similar photo.",
            )

    return best
