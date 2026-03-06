from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import HelpRequest

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('submit_request')
    else:
        form = UserCreationForm()
    return render(request, 'disaster_app/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('submit_request')
    else:
        form = AuthenticationForm()
    return render(request, 'disaster_app/login.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('login')

@login_required
def submit_request(request):
    if request.method == 'POST':
        HelpRequest.objects.create(
            user=request.user,
            category=request.POST['category'],
            description=request.POST['description'],
            phone_number=request.POST['phone_number'],
            priority=request.POST['priority'],
            latitude=request.POST['latitude'],
            longitude=request.POST['longitude'],
        )
        return redirect('my_requests')
    return render(request, 'disaster_app/submit_request.html')

@login_required
def my_requests(request):
    # Get all requests by this victim
    requests = HelpRequest.objects.filter(user=request.user).order_by('-created_at')
    
    # Attach bot message to each request
    for req in requests:
        req.bot = req.get_bot_message()
    
    return render(request, 'disaster_app/my_requests.html', {'requests': requests})

@login_required
def volunteer_dashboard(request):
    # When volunteer views requests, mark them as seen
    pending_requests = HelpRequest.objects.filter(status='Pending')
    
    # Mark all pending requests as seen
    for req in pending_requests:
        if not req.is_seen:
            req.is_seen = True
            req.seen_at = timezone.now()
            req.save()
    
    # Also get accepted requests by this volunteer
    accepted_requests = HelpRequest.objects.filter(
        accepted_by=request.user,
        status='Accepted'
    )
    
    return render(request, 'disaster_app/volunteer_dashboard.html', {
        'pending_requests': pending_requests,
        'accepted_requests': accepted_requests
    })

@login_required
def accept_request(request, request_id):
    help_request = HelpRequest.objects.get(id=request_id)
    help_request.status = 'Accepted'
    help_request.accepted_by = request.user
    help_request.save()
    return redirect('volunteer_dashboard')

@login_required
def complete_request(request, request_id):
    help_request = HelpRequest.objects.get(id=request_id)
    help_request.status = 'Completed'
    help_request.save()
    return redirect('volunteer_dashboard')