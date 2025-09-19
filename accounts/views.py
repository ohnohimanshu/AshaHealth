from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from .forms import SignupForm
from .models import UserProfile
from django.contrib.auth.models import User


def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password']
            )
            role = form.cleaned_data['role']
            UserProfile.objects.create(user=user, role=role)
            user = authenticate(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            if user:
                login(request, user)
                return redirect(role_redirect_path(role))
            return redirect('login')
    else:
        form = SignupForm()
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Check if user has a profile, create one if not
            try:
                role = user.profile.role
            except UserProfile.DoesNotExist:
                # Create a default profile for users who don't have one
                UserProfile.objects.create(user=user, role='ASHA')  # Default role
                role = 'ASHA'
            
            if role:
                return redirect(role_redirect_path(role))
            return redirect('/')
        messages.error(request, 'Invalid credentials')
    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('/')


def role_redirect_path(role: str) -> str:
    if role in ('ASHA', 'CLINIC'):
        return '/upload/health/'
    if role == 'HEALTH_MINISTER':
        return '/minister/dashboard/'
    return '/'

