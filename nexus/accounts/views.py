from django.shortcuts import render
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import UserProfile, Follow
from .serializers import UserProfileSerializer
from .forms import SignUpForm, ProfileEditForm


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'accounts/login.html', {'error': 'Invalid credentials'})
    return render(request, 'accounts/login.html')


@login_required
def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    profile = user.profile
    posts = user.posts.filter(is_archived=False)
    is_own = request.user == user
    is_following = Follow.objects.filter(
        follower=request.user, following=user
    ).exists() if request.user.is_authenticated else False

    context = {
        'profile_user': user,
        'profile': profile,
        'posts': posts,
        'is_own': is_own,
        'is_following': is_following,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def edit_profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileEditForm(instance=profile)
    return render(request, 'accounts/edit_profile.html', {'form': form})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def toggle_follow(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        return Response({'error': 'Cannot follow yourself'}, status=400)

    follow, created = Follow.objects.get_or_create(
        follower=request.user, following=target_user
    )

    if not created:
        follow.delete()
        return Response({'status': 'unfollowed', 'followers_count': target_user.followers.count()})

    # Create notification
    from notifications.models import Notification
    Notification.objects.create(
        recipient=target_user,
        sender=request.user,
        notification_type='follow',
        text=f'@{request.user.username} started following you',
        link=f'/profile/{request.user.username}/'
    )

    return Response({'status': 'followed', 'followers_count': target_user.followers.count()})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def search_users(request):
    query = request.GET.get('q', '')
    if len(query) < 2:
        return Response([])
    users = User.objects.filter(username__icontains=query)[:10]
    from .serializers import UserMinimalSerializer
    serializer = UserMinimalSerializer(users, many=True)
    return Response(serializer.data)

# Create your views here.
