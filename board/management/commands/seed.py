"""
Populate the database with realistic demo data.

Usage:
    python manage.py seed           # create demo data (idempotent)
    python manage.py seed --fresh   # wipe demo users first, then recreate
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone

from accounts.models import Profile
from board.models import Message, SendLog


DEMO_PASSWORD = "DemoPass123!"

DEMO_USERS = [
    # (username, display_name, bio)
    ("yogita", "Yogita", "CS final year · book lover · ask me anything 🌸"),
    ("rahul",  "Rahul",  "Here for the tea ☕"),
    ("priya",  "Priya",  "Just vibing ✨"),
    ("arjun",  "Arjun",  "Sports, code, repeat 🏏"),
    ("neha",   "Neha",   "Ambivert. Don't ask too much 😅"),
]

# Each message is sent by `sender` to yogita, `days_ago` days ago.
# The (sender, days_ago) pairs must be unique — the SendLog table
# enforces one-send-per-day-per-person at the DB level.
DEMO_MESSAGES = [
    # (days_ago, sender, body, status)
    (0, "rahul", "What's your favourite book? 📚",                                   "pending"),
    (0, "priya", "Coffee or tea? ☕",                                                  "pending"),
    (1, "arjun", "If you could travel anywhere, where would you go?",                 "pending"),
    (2, "neha",  "You're doing great, keep going! 💪",                                "approved"),
    (3, "rahul", "What's the last song you had on repeat? 🎵",                        "approved"),
    (3, "priya", "Any tips for surviving final year?",                                "approved"),
    (4, "arjun", "Your handwriting is so neat! ✍️",                                   "approved"),
    (5, "neha",  "Spam spam spam",                                                    "rejected"),
    (6, "rahul", "Buy my course at example.com",                                      "rejected"),
]


class Command(BaseCommand):
    help = "Populate the database with demo users and messages."

    def add_arguments(self, parser):
        parser.add_argument(
            "--fresh",
            action="store_true",
            help="Delete existing demo users and their data first.",
        )

    def handle(self, *args, **options):
        if options["fresh"]:
            self._wipe()

        with transaction.atomic():
            profiles = self._create_users()
            self._create_messages(profiles)

        self._summary()

    # --------------------------------------------------------------

    def _wipe(self):
        usernames = [u[0] for u in DEMO_USERS]
        deleted, _ = User.objects.filter(username__in=usernames).delete()
        self.stdout.write(self.style.WARNING(
            f"Wiped demo users: {', '.join(usernames)} ({deleted} rows deleted)"
        ))

    def _create_users(self):
        profiles = {}
        for username, display_name, bio in DEMO_USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@demo.local"},
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()

            profile = user.profile  # auto-created by post_save signal
            profile.display_name = display_name
            profile.bio = bio
            profile.save()
            profiles[username] = profile

            status = "created" if created else "exists"
            self.stdout.write(f"  · user {username} ({status})")

        return profiles

    def _create_messages(self, profiles):
        yogita = profiles["yogita"]

        if yogita.messages.exists():
            self.stdout.write("  · messages already exist — skipping (use --fresh to recreate)")
            return

        now = timezone.now()
        for days_ago, sender_name, body, status in DEMO_MESSAGES:
            msg = Message.objects.create(
                recipient=yogita, body=body, status=status,
            )
            # Backdate created_at so the demo looks lived-in
            if days_ago > 0:
                msg.created_at = now - timedelta(days=days_ago)
                msg.save(update_fields=["created_at"])

            # SendLog records the send (recipient's rate-limit state).
            # It knows the sender, but is NOT linked to the Message —
            # that separation is the whole point of the design.
            sender = User.objects.get(username=sender_name)
            SendLog.objects.update_or_create(
                sender=sender,
                recipient=yogita,
                date=(now - timedelta(days=days_ago)).date(),
            )

        counts = {}
        for status in ("pending", "approved", "rejected"):
            counts[status] = yogita.messages.filter(status=status).count()
        self.stdout.write(
            f"  · created {sum(counts.values())} messages "
            f"({counts['pending']} pending, "
            f"{counts['approved']} approved, "
            f"{counts['rejected']} rejected)"
        )

    def _summary(self):
        total_users = User.objects.count()
        total_msgs  = Message.objects.count()
        total_logs  = SendLog.objects.count()

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("✅ Seed complete"))
        self.stdout.write(f"   Users:    {total_users}")
        self.stdout.write(f"   Messages: {total_msgs}")
        self.stdout.write(f"   SendLogs: {total_logs}")
        self.stdout.write("")
        self.stdout.write("Demo login credentials:")
        self.stdout.write(f"   password: {DEMO_PASSWORD}")
        self.stdout.write("   usernames: yogita, rahul, priya, arjun, neha")
        self.stdout.write("")
        self.stdout.write("Try visiting:")
        self.stdout.write("   http://127.0.0.1:8000/u/yogita/")
        self.stdout.write("   (log in as yogita to see the inbox badge + moderation UI)")