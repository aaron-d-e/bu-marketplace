from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Product(models.Model):
    # many products connected to one user
    user = models.ForeignKey(User, null=True, on_delete=models.CASCADE)
    title = models.CharField(max_length=100, null=False)
    description = models.TextField(null=True)
    category = models.ForeignKey('Category', null=True, on_delete=models.CASCADE)
    price = models.FloatField(null=False)
    image = models.ImageField(upload_to='product-images/', null=True)
    sold = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.title


class Category(models.Model):
    name = models.CharField(max_length=100, null=False)

    def __str__(self) -> str:
        return self.name

# enum for product condition
class ProductCondition(models.TextChoices):
    NEW = 'new'
    LIKE_NEW = 'like new'
    GOOD = 'good'
    FAIR = 'fair'
    POOR = 'poor'

class Inquiry(models.Model):
    user = models.ForeignKey(User, null=True, on_delete=models.CASCADE)
    make = models.CharField(max_length=100, null=False)
    model = models.CharField(max_length=100, null=False)
    category = models.ForeignKey('Category', null=True, on_delete=models.CASCADE)
    uploaded_video = models.BooleanField(default=False)
    condition = models.CharField(max_length=20, choices=ProductCondition.choices, default=ProductCondition.GOOD)
    price = models.IntegerField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)



class UserProfile(models.Model):

    """Extended user profile with profile picture support."""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    profile_image = models.ImageField(
        upload_to='profile-images/',
        null=True,
        blank=True
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

    def get_initials(self):
        """Generate initials for avatar fallback."""
        if self.user.first_name and self.user.last_name:
            return f"{self.user.first_name[0]}{self.user.last_name[0]}".upper()
        elif self.user.first_name:
            return self.user.first_name[:2].upper()
        else:
            return self.user.username[:2].upper()

    def delete_profile_image(self):
        """Delete the profile image from storage and clear the field."""
        if self.profile_image:
            self.profile_image.delete(save=False)
            self.profile_image = None
            self.save()


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, raw, **kwargs):
    """Auto-create UserProfile when User is created."""
    if raw:
        return
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, raw, **kwargs):
    """Ensure profile exists for existing users."""
    if raw:
        return
    if not hasattr(instance, 'profile'):
        UserProfile.objects.create(user=instance)
