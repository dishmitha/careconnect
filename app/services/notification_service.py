
from sqlalchemy.orm import Session

from app.models.notification import Notification


def create_notification(
    db: Session,
    user_id: int,
    appointment_id: int,
    message: str,
    notification_type: str
):
    notification = Notification(
        user_id=user_id,
        appointment_id=appointment_id,
        message=message,
        notification_type=notification_type,
        status="pending"
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return notification
