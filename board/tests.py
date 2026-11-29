from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import Message, SendLog, Report


class HomePageTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse("board:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ask Yogita Anything")


class ProfilePageTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="x")

    def test_profile_page_loads(self):
        response = self.client.get(reverse("board:profile", args=["alice"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "alice")

    def test_404_for_unknown_slug(self):
        response = self.client.get(reverse("board:profile", args=["nobody"]))
        self.assertEqual(response.status_code, 404)

    def test_wall_shows_only_approved(self):
        Message.objects.create(recipient=self.alice.profile,
                               body="pending-msg", status="pending")
        Message.objects.create(recipient=self.alice.profile,
                               body="approved-msg", status="approved")
        Message.objects.create(recipient=self.alice.profile,
                               body="rejected-msg", status="rejected")

        response = self.client.get(reverse("board:profile", args=["alice"]))
        self.assertContains(response, "approved-msg")
        self.assertNotContains(response, "pending-msg")
        self.assertNotContains(response, "rejected-msg")


class AnonymityDesignTests(TestCase):
    """
    The core design guarantee, proven at the schema level.
    If anyone ever adds a sender field, these tests break loudly.
    """

    def test_message_has_no_sender_field(self):
        field_names = [f.name for f in Message._meta.get_fields()]
        self.assertNotIn("sender", field_names)
        self.assertNotIn("sender_id", field_names)

    def test_sendlog_has_no_message_pointer(self):
        field_names = [f.name for f in SendLog._meta.get_fields()]
        self.assertNotIn("message", field_names)
        self.assertNotIn("message_id", field_names)


class SendMessageTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="x")
        self.bob   = User.objects.create_user(username="bob",   password="x")

    def test_anonymous_send_creates_message_and_sendlog(self):
        self.client.login(username="bob", password="x")
        response = self.client.post(
            reverse("board:ask", args=["alice"]),
            {"body": "What's your favourite book? 📚"},
        )
        self.assertEqual(response.status_code, 302)

        # One Message, one SendLog
        self.assertEqual(Message.objects.count(), 1)
        self.assertEqual(SendLog.objects.count(), 1)

        # Message knows recipient, not sender
        msg = Message.objects.first()
        self.assertEqual(msg.recipient, self.alice.profile)
        self.assertEqual(msg.status, "pending")
        self.assertIn("favourite book", msg.body)

        # SendLog knows sender, not content
        log = SendLog.objects.first()
        self.assertEqual(log.sender, self.bob)
        self.assertEqual(log.recipient, self.alice.profile)

    def test_requires_login(self):
        response = self.client.get(reverse("board:ask", args=["alice"]))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_cannot_send_to_self(self):
        self.client.login(username="alice", password="x")
        response = self.client.post(
            reverse("board:ask", args=["alice"]),
            {"body": "hello me"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Message.objects.count(), 0)

    def test_rate_limit_blocks_second_send_same_day(self):
        self.client.login(username="bob", password="x")
        self.client.post(reverse("board:ask", args=["alice"]), {"body": "first"})
        self.assertEqual(Message.objects.count(), 1)

        # Try again — should be blocked
        self.client.post(reverse("board:ask", args=["alice"]), {"body": "second"})
        self.assertEqual(Message.objects.count(), 1)
        self.assertEqual(SendLog.objects.count(), 1)

    def test_empty_body_rejected(self):
        self.client.login(username="bob", password="x")
        response = self.client.post(reverse("board:ask", args=["alice"]), {"body": ""})
        self.assertEqual(response.status_code, 200)  # form re-rendered
        self.assertEqual(Message.objects.count(), 0)

    def test_one_char_body_rejected(self):
        self.client.login(username="bob", password="x")
        response = self.client.post(reverse("board:ask", args=["alice"]), {"body": "x"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Message.objects.count(), 0)

    def test_owner_paused_messages_blocks_send(self):
        self.alice.profile.allow_messages = False
        self.alice.profile.save()
        self.client.login(username="bob", password="x")
        response = self.client.post(reverse("board:ask", args=["alice"]), {"body": "hi"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Message.objects.count(), 0)


class RateLimitConstraintTests(TestCase):
    """The DB-level unique constraint — the real guard against races."""

    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="x")
        self.bob   = User.objects.create_user(username="bob",   password="x")

    def test_duplicate_sendlog_raises_integrity_error(self):
        SendLog.objects.create(
            sender=self.bob, recipient=self.alice.profile,
            date=timezone.localdate(),
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                SendLog.objects.create(
                    sender=self.bob, recipient=self.alice.profile,
                    date=timezone.localdate(),
                )


class ModerationFlowTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="x")
        self.msg = Message.objects.create(
            recipient=self.alice.profile, body="hello", status="pending",
        )

    def test_approve_shows_on_wall(self):
        self.msg.status = "approved"
        self.msg.save()
        response = self.client.get(reverse("board:profile", args=["alice"]))
        self.assertContains(response, "hello")

    def test_reject_hides_from_wall(self):
        self.msg.status = "rejected"
        self.msg.save()
        response = self.client.get(reverse("board:profile", args=["alice"]))
        self.assertNotContains(response, "hello")


class ReportTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="x")
        self.bob   = User.objects.create_user(username="bob",   password="x")
        self.msg = Message.objects.create(
            recipient=self.alice.profile, body="bad message", status="approved",
        )

    def test_cannot_report_same_message_twice(self):
        Report.objects.create(message=self.msg, reporter=self.bob, reason="spam")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Report.objects.create(
                    message=self.msg, reporter=self.bob, reason="harassment",
                )


# ============================================================
# STEP 6 — Inbox / Moderation tests
# ============================================================

class InboxTests(TestCase):
    """Owner moderation: view, approve, reject, ownership enforcement."""

    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="x")
        self.bob   = User.objects.create_user(username="bob",   password="x")
        self.alice_msg = Message.objects.create(
            recipient=self.alice.profile, body="hi alice", status="pending",
        )
        self.bob_msg = Message.objects.create(
            recipient=self.bob.profile, body="hi bob", status="pending",
        )

    def test_requires_login(self):
        response = self.client.get(reverse("board:inbox"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_inbox_shows_only_own_messages(self):
        self.client.login(username="alice", password="x")
        response = self.client.get(reverse("board:inbox"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "hi alice")
        self.assertNotContains(response, "hi bob")

    def test_approve_changes_status(self):
        self.client.login(username="alice", password="x")
        response = self.client.post(
            reverse("board:approve", args=[self.alice_msg.id])
        )
        self.assertEqual(response.status_code, 302)
        self.alice_msg.refresh_from_db()
        self.assertEqual(self.alice_msg.status, "approved")

    def test_reject_changes_status(self):
        self.client.login(username="alice", password="x")
        response = self.client.post(
            reverse("board:reject", args=[self.alice_msg.id])
        )
        self.assertEqual(response.status_code, 302)
        self.alice_msg.refresh_from_db()
        self.assertEqual(self.alice_msg.status, "rejected")

    def test_cannot_approve_others_message(self):
        # bob tries to approve alice's message → must get 404
        self.client.login(username="bob", password="x")
        response = self.client.post(
            reverse("board:approve", args=[self.alice_msg.id])
        )
        self.assertEqual(response.status_code, 404)
        self.alice_msg.refresh_from_db()
        self.assertEqual(self.alice_msg.status, "pending")

    def test_approve_requires_post(self):
        self.client.login(username="alice", password="x")
        response = self.client.get(
            reverse("board:approve", args=[self.alice_msg.id])
        )
        self.assertEqual(response.status_code, 405)  # Method Not Allowed

    def test_context_processor_badge_count(self):
        # Logged in as alice → nav badge should reflect her pending count (1)
        self.client.login(username="alice", password="x")
        response = self.client.get(reverse("board:home"))
        self.assertEqual(response.context["inbox_pending_count"], 1)