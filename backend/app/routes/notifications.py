import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.repositories.notification_repository import NotificationRepository
from app.schemas.notification import NotificationOut, PaginatedNotifications

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@router.get("", response_model=PaginatedNotifications)
def list_notifications(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedNotifications:
    """List the current user's notifications, newest first, paginated."""
    repo = NotificationRepository(db)
    items, total = repo.list_for_user(current_user.id, page, page_size)
    return PaginatedNotifications(
        items=[NotificationOut.model_validate(n) for n in items],
        total=total,
        unread_count=repo.count_unread(current_user.id),
        page=page,
        page_size=page_size,
    )


@router.patch("/{notification_id}/read", response_model=NotificationOut)
def mark_notification_read(
    notification_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NotificationOut:
    """Mark a single notification as read. Users may only mark their own."""
    repo = NotificationRepository(db)
    notification = repo.mark_read(notification_id, current_user.id)
    if notification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {"code": "NOTIFICATION_NOT_FOUND", "message": "Notification not found."},
            },
        )
    return NotificationOut.model_validate(notification)
