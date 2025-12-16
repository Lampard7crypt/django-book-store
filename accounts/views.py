import uuid
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import User
from .forms import SignUpForm, LoginForm, EditProfileForm
from books.models import Book


# ── Sign Up ──────────────────────────────────────────────────────────────

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('core:home')

    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Welcome to Biblioverse, {user.username}!')
        return redirect('profile', username=user.username)

    return render(request, 'accounts/signup.html', {'form': form})


# ── Sign In ──────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('core:home')

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'Welcome back, {user.username}!')
        next_url = request.GET.get('next') or request.POST.get('next') or '/'
        return redirect(next_url)

    return render(request, 'accounts/login.html', {'form': form})


# ── Log Out ──────────────────────────────────────────────────────────────

@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been signed out.')
    return redirect('core:home')


# ── Public Profile ───────────────────────────────────────────────────────

def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    books = (
        Book.objects
        .filter(author=profile_user)
        .prefetch_related('genres')
        .order_by('-created_at')
    )
    context = {
        'profile_user': profile_user,
        'books': books,
        'is_own_profile': request.user == profile_user,
    }
    return render(request, 'accounts/profile.html', context)


# ── Edit Profile ─────────────────────────────────────────────────────────

@login_required
def edit_profile_view(request, username):
    if request.user.username != username:
        messages.error(request, 'You can only edit your own profile.')
        return redirect('profile', username=username)

    form = EditProfileForm(request.POST or None, request.FILES or None, instance=request.user)

    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)

        avatar_file = request.FILES.get('avatar')
        if avatar_file:
            _handle_avatar_upload(user, avatar_file)

        user.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('profile', username=user.username)

    return render(request, 'accounts/edit_profile.html', {'form': form})


# ── Internal helpers ─────────────────────────────────────────────────────

def _handle_avatar_upload(user, avatar_file):
    """Upload a new avatar to Firebase Storage, replacing the old one."""
    try:
        from bookstore.firebase_utils import upload_file, delete_file

        # Delete the previous avatar if it exists
        if user.avatar_firebase_path:
            try:
                delete_file(user.avatar_firebase_path)
            except Exception:
                pass  # Non-fatal — continue with upload

        ext = avatar_file.name.rsplit('.', 1)[-1].lower()
        path = f'avatars/{user.pk}/{uuid.uuid4().hex}.{ext}'
        url = upload_file(avatar_file, path)
        user.avatar_url = url
        user.avatar_firebase_path = path

    except Exception as exc:
        # Firebase not configured yet — skip silently in development
        import warnings
        warnings.warn(f'Avatar upload skipped: {exc}')
