from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import Profile
from .models import Message, SendLog
from .forms import AskForm


def home(request):
    """Landing page."""
    return render(request, "home.html")


def profile_detail(request, slug):
    """Public wall — shows only APPROVED messages."""
    profile = get_object_or_404(
        Profile.objects.select_related("user"), slug=slug
    )
    approved_messages = profile.messages.filter(
        status=Message.Status.APPROVED
    )

    is_owner = request.user.is_authenticated and request.user == profile.user
    already_sent_today = False
    if request.user.is_authenticated and not is_owner:
        already_sent_today = SendLog.objects.filter(
            sender=request.user,
            recipient=profile,
            date=timezone.localdate(),
        ).exists()

    return render(request, "board/profile.html", {
        "profile": profile,
        "approved_messages": approved_messages,
        "is_owner": is_owner,
        "already_sent_today": already_sent_today,
    })


@login_required
def send_message(request, slug):
    profile = get_object_or_404(Profile, slug=slug)

    if request.user == profile.user:
        messages.error(request, "You can't send a message to yourself.")
        return redirect("board:profile", slug=slug)

    if not profile.allow_messages:
        messages.error(request, "This user is not accepting messages right now.")
        return redirect("board:profile", slug=slug)

    already_today = SendLog.objects.filter(
        sender=request.user, recipient=profile, date=timezone.localdate()
    ).exists()
    if already_today:
        messages.warning(request, "You already sent a message to this person today.")
        return redirect("board:profile", slug=slug)

    if request.method == "POST":
        form = AskForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    Message.objects.create(
                        recipient=profile, body=form.cleaned_data["body"]
                    )
                    SendLog.objects.create(
                        sender=request.user,
                        recipient=profile,
                        date=timezone.localdate(),
                    )
            except IntegrityError:
                messages.warning(request, "You already sent a message to this person today.")
                return redirect("board:profile", slug=slug)
            messages.success(
                request,
                "Your message was sent anonymously. "
                "It'll appear once the recipient approves it.",
            )
            return redirect("board:profile", slug=slug)
    else:
        form = AskForm()

    return render(request, "board/ask.html", {"profile": profile, "form": form})


# ============================================================
# INBOX — owner's view of incoming messages
# ============================================================

@login_required
def inbox(request):
    """Owner-only dashboard showing all incoming messages by status."""
    profile = request.user.profile

    pending  = profile.messages.filter(status=Message.Status.PENDING)
    approved = profile.messages.filter(status=Message.Status.APPROVED)
    rejected = profile.messages.filter(status=Message.Status.REJECTED)

    return render(request, "board/inbox.html", {
        "profile": profile,
        "pending": pending,
        "approved": approved,
        "rejected": rejected,
        "counts": {
            "pending": pending.count(),
            "approved": approved.count(),
            "rejected": rejected.count(),
        },
    })


@login_required
@require_POST
def approve_message(request, message_id):
    """
    POST-only. Ownership is enforced by the recipient= filter:
    a user can only approve messages addressed to THEM.
    """
    message = get_object_or_404(
        Message, id=message_id, recipient=request.user.profile
    )
    message.status = Message.Status.APPROVED
    message.save(update_fields=["status"])
    messages.success(request, "Message approved — it's now on your wall.")
    return redirect("board:inbox")


@login_required
@require_POST
def reject_message(request, message_id):
    message = get_object_or_404(
        Message, id=message_id, recipient=request.user.profile
    )
    message.status = Message.Status.REJECTED
    message.save(update_fields=["status"])
    messages.info(request, "Message rejected — it stays hidden.")
    return redirect("board:inbox")