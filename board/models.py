from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from accounts.models import Profile


class Message(models.Model):
    """
    An anonymous message on someone's public wall.
    NOTE: there is no FK to the sender — by design.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    recipient = models.ForeignKey(
        Profile, on_delete=models.CASCADE, related_name="messages"
    )
    body = models.TextField(max_length=500)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "status", "-created_at"]),
            models.Index(fields=["status", "-created_at"]),
        ]

    def __str__(self):
        return f"Message for @{self.recipient.slug} ({self.status})"


class SendLog(models.Model):
    """
    Records that user X sent something to profile Y on day Z.
    Deliberately does NOT link to the Message — that's how we enforce
    a 'one message per day' limit without ever unmasking the sender.
    """

    sender = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="send_logs"
    )
    recipient = models.ForeignKey(
        Profile, on_delete=models.CASCADE, related_name="received_logs"
    )
    date = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["sender", "recipient", "date"],
                name="unique_send_per_day",
            )
        ]

    def __str__(self):
        return f"{self.sender.username} -> @{self.recipient.slug} on {self.date}"


class Report(models.Model):
    """
    A user flags a published message for admin review.
    """

    class Reason(models.TextChoices):
        HARASSMENT = "harassment", "Harassment"
        SPAM = "spam", "Spam"
        INAPPROPRIATE = "inappropriate", "Inappropriate"
        OTHER = "other", "Other"

    message = models.ForeignKey(
        Message, on_delete=models.CASCADE, related_name="reports"
    )
    reporter = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="reports_made"
    )
    reason = models.CharField(max_length=20, choices=Reason.choices)
    note = models.TextField(max_length=200, blank=True)
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["message", "reporter"],
                name="unique_report_per_user_per_message",
            )
        ]

    def __str__(self):
        return f"Report on message #{self.message_id} ({self.reason})"