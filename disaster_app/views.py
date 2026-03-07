from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth.models import User
from .models import HelpRequest, UserProfile

def home(request):
    if request.user.is_authenticated:
        try:
            profile = UserProfile.objects.get(user=request.user)
            if profile.role == 'volunteer':
                return redirect('volunteer_dashboard')
            else:
                return redirect('my_requests')
        except UserProfile.DoesNotExist:
            return redirect('submit_request')
    return render(request, 'disaster_app/home.html')

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password1 = request.POST['password1']
        password2 = request.POST['password2']
        role = request.POST['role']
        organization = request.POST.get('organization', '')

        if password1 != password2:
            return render(request, 'disaster_app/register.html', {'error': 'Passwords do not match'})

        if User.objects.filter(username=username).exists():
            return render(request, 'disaster_app/register.html', {'error': 'Username already taken'})

        if len(password1) < 8:
            return render(request, 'disaster_app/register.html', {'error': 'Password must be at least 8 characters'})

        user = User.objects.create_user(username=username, password=password1)

        # Generate volunteer ID if registering as volunteer
        volunteer_id = None
        if role == 'volunteer':
            import datetime
            year = datetime.date.today().year
            count = UserProfile.objects.filter(role='volunteer').count() + 1
            volunteer_id = f"VOL-{year}-{str(count).zfill(3)}"

        UserProfile.objects.create(
            user=user,
            role=role,
            organization=organization,
            volunteer_id=volunteer_id,
            is_verified=False if role == 'volunteer' else True,
        )

        login(request, user)

        if role == 'volunteer':
            return redirect('volunteer_pending')
        else:
            return redirect('submit_request')

    return render(request, 'disaster_app/register.html')


def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            try:
                profile = UserProfile.objects.get(user=user)
                if profile.role == 'volunteer':
                    return redirect('volunteer_dashboard')
                else:
                    return redirect('my_requests')
            except UserProfile.DoesNotExist:
                return redirect('submit_request')
        else:
            return render(request, 'disaster_app/login.html', {
                'error': 'Invalid username or password. Please try again.',
                'username': username
            })
    return render(request, 'disaster_app/login.html')

def user_logout(request):
    logout(request)
    return redirect('login')

@login_required
def submit_request(request):
    # Block volunteers from accessing victim page
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role == 'volunteer':
            return redirect('volunteer_dashboard')
    except UserProfile.DoesNotExist:
        pass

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
    # Block volunteers from accessing victim page
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role == 'volunteer':
            return redirect('volunteer_dashboard')
    except UserProfile.DoesNotExist:
        pass

    requests = HelpRequest.objects.filter(user=request.user).order_by('-created_at')
    for req in requests:
        req.bot = req.get_bot_message()
    return render(request, 'disaster_app/my_requests.html', {'requests': requests})

@login_required
def volunteer_dashboard(request):
    # Block victims
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role == 'victim':
            return redirect('submit_request')
    except UserProfile.DoesNotExist:
        return redirect('home')

    # Update badge based on completed requests
    profile.update_badge()

    # If not verified, show pending page
    if not profile.is_verified:
        return redirect('volunteer_pending')

    pending_requests = HelpRequest.objects.filter(status='Pending')
    for req in pending_requests:
        if not req.is_seen:
            req.is_seen = True
            req.seen_at = timezone.now()
            req.save()

    accepted_requests = HelpRequest.objects.filter(
        accepted_by=request.user,
        status='Accepted'
    )

    # Volunteer personal stats
    total_completed = HelpRequest.objects.filter(
        accepted_by=request.user,
        status='Completed'
    ).count()

    total_accepted = HelpRequest.objects.filter(
        accepted_by=request.user
    ).count()

    total_pending = HelpRequest.objects.filter(status='Pending').count()

    return render(request, 'disaster_app/volunteer_dashboard.html', {
        'pending_requests': pending_requests,
        'accepted_requests': accepted_requests,
        'total_pending': total_pending,
        'total_completed': total_completed,
        'total_accepted': total_accepted,
        'profile': profile,
    })

@login_required
def accept_request(request, request_id):
    # Block victims
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role == 'victim':
            return redirect('submit_request')
    except UserProfile.DoesNotExist:
        pass

    help_request = HelpRequest.objects.get(id=request_id)
    help_request.status = 'Accepted'
    help_request.accepted_by = request.user
    help_request.save()
    return redirect('volunteer_dashboard')

@login_required
def complete_request(request, request_id):
    # Block victims
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role == 'victim':
            return redirect('submit_request')
    except UserProfile.DoesNotExist:
        pass

    help_request = HelpRequest.objects.get(id=request_id)
    help_request.status = 'Completed'
    help_request.save()
    return redirect('volunteer_dashboard')

@login_required
def statistics(request):
    from django.db.models import Count
    import datetime

    # Only admin can see this page
    if not request.user.is_staff:
        return redirect('home')

    # Overall counts
    total = HelpRequest.objects.count()
    pending = HelpRequest.objects.filter(status='Pending').count()
    accepted = HelpRequest.objects.filter(status='Accepted').count()
    completed = HelpRequest.objects.filter(status='Completed').count()

    # By category
    by_category = list(HelpRequest.objects.values('category').annotate(count=Count('id')))

    # By priority
    by_priority = list(HelpRequest.objects.values('priority').annotate(count=Count('id')))

    # Top volunteers
    top_volunteers = list(
        HelpRequest.objects.filter(status='Completed', accepted_by__isnull=False)
        .values('accepted_by__username')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )

    # Last 7 days data
    today = datetime.date.today()
    daily_data = []
    for i in range(6, -1, -1):
        day = today - datetime.timedelta(days=i)
        count = HelpRequest.objects.filter(created_at__date=day).count()
        daily_data.append({'day': day.strftime('%d %b'), 'count': count})

    total_victims = UserProfile.objects.filter(role='victim').count()
    total_volunteers = UserProfile.objects.filter(role='volunteer').count()

    return render(request, 'disaster_app/statistics.html', {
        'total': total,
        'pending': pending,
        'accepted': accepted,
        'completed': completed,
        'by_category': by_category,
        'by_priority': by_priority,
        'top_volunteers': top_volunteers,
        'daily_data': daily_data,
        'total_victims': total_victims,
        'total_volunteers': total_volunteers,
    })
    
@login_required
def volunteer_pending(request):
    # If already verified, go to dashboard
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.is_verified:
            return redirect('volunteer_dashboard')
        if profile.role == 'victim':
            return redirect('submit_request')
    except UserProfile.DoesNotExist:
        return redirect('home')
    return render(request, 'disaster_app/volunteer_pending.html', {'profile': profile})


@login_required
def volunteer_profile(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role == 'victim':
            return redirect('submit_request')
    except UserProfile.DoesNotExist:
        return redirect('home')

    profile.update_badge()

    total_completed = HelpRequest.objects.filter(
        accepted_by=request.user, status='Completed'
    ).count()

    total_accepted = HelpRequest.objects.filter(
        accepted_by=request.user
    ).count()

    recent_activity = HelpRequest.objects.filter(
        accepted_by=request.user
    ).order_by('-updated_at')[:5]

    # Badge progress
    next_badge_map = {
        'Bronze': {'name': 'Silver', 'needed': 5},
        'Silver': {'name': 'Gold', 'needed': 10},
        'Gold':   {'name': 'Platinum', 'needed': 20},
        'Platinum': {'name': 'Platinum', 'needed': 20},
    }
    next_badge = next_badge_map.get(profile.badge, {'name': 'Silver', 'needed': 5})
    progress = min(int((total_completed / next_badge['needed']) * 100), 100)

    return render(request, 'disaster_app/volunteer_profile.html', {
        'profile': profile,
        'total_completed': total_completed,
        'total_accepted': total_accepted,
        'recent_activity': recent_activity,
        'next_badge': next_badge,
        'progress': progress,
    })


def volunteer_login(request):
    if request.method == 'POST':
        volunteer_id = request.POST['volunteer_id']
        password = request.POST['password']

        # Find user by volunteer ID
        try:
            profile = UserProfile.objects.get(volunteer_id=volunteer_id, role='volunteer')
            user = authenticate(request, username=profile.user.username, password=password)
            if user is not None:
                login(request, user)
                if not profile.is_verified:
                    return redirect('volunteer_pending')
                return redirect('volunteer_dashboard')
            else:
                return render(request, 'disaster_app/volunteer_login.html', {
                    'error': 'Invalid Volunteer ID or password.'
                })
        except UserProfile.DoesNotExist:
            return render(request, 'disaster_app/volunteer_login.html', {
                'error': 'Volunteer ID not found. Please register first.'
            })

    return render(request, 'disaster_app/volunteer_login.html')

def helpline(request):
    return render(request, 'disaster_app/helpline.html')
