from django.contrib import admin
from django.utils.html import format_html
from .models import HelpRequest, UserProfile

class VictimFilter(admin.SimpleListFilter):
    title = 'User Role'
    parameter_name = 'role'

    def lookups(self, request, model_admin):
        return (
            ('victim', 'Victims'),
            ('volunteer', 'Volunteers'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'victim':
            return queryset.filter(role='victim')
        if self.value() == 'volunteer':
            return queryset.filter(role='volunteer')

class VerifiedFilter(admin.SimpleListFilter):
    title = 'Verification Status'
    parameter_name = 'is_verified'

    def lookups(self, request, model_admin):
        return (
            ('yes', 'Verified'),
            ('no', 'Pending Approval'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'yes':
            return queryset.filter(is_verified=True)
        if self.value() == 'no':
            return queryset.filter(is_verified=False)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'volunteer_id', 'organization', 'badge', 'verification_status', 'created_at']
    list_filter = [VictimFilter, VerifiedFilter]
    search_fields = ['user__username', 'volunteer_id', 'organization']
    ordering = ['role', 'user__username']
    actions = ['approve_volunteers', 'reject_volunteers']

    def verification_status(self, obj):
        if obj.role != 'volunteer':
            return format_html('<span style="color:gray;">N/A</span>')
        if obj.is_verified:
            return format_html(
                '<span style="background:#27ae60;color:white;padding:3px 10px;border-radius:10px;font-size:12px;">✅ Verified</span>'
            )
        return format_html(
            '<span style="background:#e74c3c;color:white;padding:3px 10px;border-radius:10px;font-size:12px;">⏳ Pending</span>'
        )
    verification_status.short_description = 'Status'

    def approve_volunteers(self, request, queryset):
        updated = queryset.filter(role='volunteer').update(is_verified=True)
        self.message_user(request, f'✅ {updated} volunteer(s) approved successfully.')
    approve_volunteers.short_description = '✅ Approve selected volunteers'

    def reject_volunteers(self, request, queryset):
        updated = queryset.filter(role='volunteer').update(is_verified=False)
        self.message_user(request, f'❌ {updated} volunteer(s) rejected.')
    reject_volunteers.short_description = '❌ Reject selected volunteers'

@admin.register(HelpRequest)
class HelpRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'category', 'priority', 'status', 'is_seen', 'accepted_by', 'created_at', 'view_stats']
    list_filter = ['status', 'category', 'priority']
    search_fields = ['user__username', 'description']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at', 'seen_at']

    def view_stats(self, obj):
        return format_html(
            '<a href="/statistics/" style="background:#f39c12;color:white;padding:4px 10px;border-radius:5px;text-decoration:none;font-size:12px;">📊 Stats</a>'
        )
    view_stats.short_description = 'Statistics'

admin.site.site_header = "🆘 Disaster Help System — Admin"
admin.site.site_title = "Disaster Admin"
admin.site.index_title = "Welcome, Admin. Manage your disaster response system."