from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import ProfileForm, RegistrationForm
from .models import Follow, Profile


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                Profile.objects.create(user=user)

            login(request, user)
            return redirect('home')
    else:
        form = RegistrationForm()

    return render(request, 'register.html', {'form': form})


@login_required
def profile(request):
    return _render_profile(request, request.user)


def public_profile(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    return _render_profile(request, user)


def _render_profile(request, user):
    profile, _ = Profile.objects.get_or_create(user=user)
    is_own_profile = request.user.is_authenticated and request.user.pk == user.pk
    is_following = (
        request.user.is_authenticated
        and Follow.objects.filter(follower=request.user, following=user).exists()
    )
    return render(request, 'profile.html', {
        'profile': profile,
        'is_own_profile': is_own_profile,
        'is_following': is_following,
        'follower_count': Follow.objects.filter(following=user).count(),
        'following_count': Follow.objects.filter(follower=user).count(),
    })


@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'edit_profile.html', {'form': form})


@login_required
@require_POST
def toggle_follow(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if user.pk != request.user.pk:
        follow, created = Follow.objects.get_or_create(
            follower=request.user,
            following=user,
        )
        if not created:
            follow.delete()
    return redirect('user_profile', user_id=user.pk)


@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect('home')
