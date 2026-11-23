import uuid

from sqlalchemy.orm import Session

from app.models.notification import Notification, NotificationType


class NotificationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: uuid.UUID,
        issue_id: uuid.UUID | None,
        type_: NotificationType,
        message: str,
    ) -> Notification:
        notification = Notification(user_id=user_id, issue_id=issue_id, type=type_, message=message)
        self.db.add(notification)
        self.db.commit()
        self.db.refresh(notification)
        return notification

    def list_for_user(self, user_id: uuid.UUID, page: int, page_size: int) -> tuple[list[Notification], int]:
        base_query = self.db.query(Notification).filter(Notification.user_id == user_id)
        total = base_query.count()
        items = (
            base_query.order_by(Notification.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def count_unread(self, user_id: uuid.UUID) -> int:
        return (
            self.db.query(Notification)
            .filter(Notification.user_id == user_id, Notification.is_read.is_(False))
            .count()
        )

    def mark_read(self, notification_id: uuid.UUID, user_id: uuid.UUID) -> Notification | None:
        notification = (
            self.db.query(Notification)
            .filter(Notification.id == notification_id, Notification.user_id == user_id)
            .first()
        )
        if notification is None:
            return None
        notification.is_read = True
        self.db.commit()
        self.db.refresh(notification)
        return notification
