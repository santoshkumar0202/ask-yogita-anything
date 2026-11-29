from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.views.decorators.http import require_POST

from .forms import SignupForm


def signup_view(request):
    """
    GET  -> show signup form
    POST -> validate, create user, auto-login, redirect home
    """
    if request.user.is_authenticated:
        return redirect("board:home")

    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f"Welcome, {user.username}! Your link is ready at /u/{user.profile.slug}",
            )
            return redirect("board:home")
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = SignupForm()

    return render(request, "accounts/signup.html", {"form": form})


def login_view(request):
    """
    GET  -> show login form
    POST -> authenticate, log in, redirect home
    """
    if request.user.is_authenticated:
        return redirect("board:home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect("board:home")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "accounts/login.html")


@require_POST
def logout_view(request):
    """
    Logout must be POST-only (Django 5 security rule).
    The navbar uses a small form to call this.
    """
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("board:home")