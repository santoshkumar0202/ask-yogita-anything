from .models import Message


def inbox_pending_count(request):
    """
    Adds `inbox_pending_count` to EVERY template's context.
    Used by the navbar badge so the count is always fresh.
    Returns {} for logged-out users (no query runs).
    """
    if not request.user.is_authenticated:
        return {}
    count = Message.objects.filter(
        recipient__user=request.user,
        status=Message.Status.PENDING,
    ).count()
    return {"inbox_pending_count": count}