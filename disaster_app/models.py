from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class HelpRequest(models.Model):
    CATEGORY_CHOICES = [
        ('Rescue', 'Rescue'),
        ('Food', 'Food'),
        ('Medical', 'Medical'),
        ('Shelter', 'Shelter'),
    ]
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Completed', 'Completed'),
    ]
    PRIORITY_CHOICES = [
        ('High', 'High'),
        ('Medium', 'Medium'),
        ('Low', 'Low'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='victim_requests')
    accepted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='volunteer_requests')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField()
    phone_number = models.CharField(max_length=15, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='Medium')
    latitude = models.CharField(max_length=50)
    longitude = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    
    # NEW - seen by volunteer feature
    is_seen = models.BooleanField(default=False)
    seen_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.category} - {self.status}"

    def get_maps_url(self):
        return f"https://maps.google.com/?q={self.latitude},{self.longitude}"

    # BOT MESSAGE function - automatically returns message based on status
    def get_bot_message(self):
        if self.status == 'Pending' and not self.is_seen:
            return {
                'icon': '🤖',
                'color': 'warning',
                'message': 'Your request has been received. We are searching for available volunteers in your area. Please stay calm and stay safe.'
            }
        elif self.status == 'Pending' and self.is_seen:
            return {
                'icon': '👁️',
                'color': 'info',
                'message': 'A volunteer has viewed your request and is considering it. You will be notified once they accept.'
            }
        elif self.status == 'Accepted':
            return {
                'icon': '🚀',
                'color': 'primary',
                'message': f'Great news! A volunteer has accepted your request and is on the way to help you. Please stay at your location.'
            }
        elif self.status == 'Completed':
            return {
                'icon': '✅',
                'color': 'success',
                'message': 'Your request has been successfully completed. Thank you for using our system. Stay safe!'
            }