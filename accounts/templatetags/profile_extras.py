from django import template
from accounts.models import UserProfile

register = template.Library()

@register.filter
def get_user_role(user):
    """Safely get user role, return 'Unknown' if no profile exists"""
    try:
        return user.profile.role
    except UserProfile.DoesNotExist:
        return 'Unknown'
