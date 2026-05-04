from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    PLAN_CHOICES = [
        ('free', 'Free'),
        ('basic', 'Basic'),
        ('advanced', 'Advanced'),
        ('business', 'Business'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    credits = models.IntegerField(default=5)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default='free')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.credits} credits"


class GeneratedImage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='images')
    prompt = models.TextField()
    image = models.ImageField(upload_to='generated/', null=True, blank=True)
    image_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.prompt[:50]}"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()


class Transaction(models.Model):
    # Django by default 'id' field banata hai, but table schema se match karne ke liye hum explicit transaction_id bana rahe hain
    transaction_id = models.AutoField(primary_key=True)
    
    # User se link karne ke liye Foreign Key
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    
    # Plan ka naam (e.g., Basic, Advanced, Business)
    plan = models.CharField(max_length=50)
    
    # Payment amount store karne ke liye (10 digits total, 2 decimal places)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Kitne credits user ko mile is plan se
    credits = models.IntegerField()
    
    # Payment ka status (True = Successful, False = Pending/Failed)
    payment_status = models.BooleanField(default=False)
    
    # Transaction kab hui uska timestamp
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date'] # Isse latest transactions sabse upar dikhengi

    def __str__(self):
        status = "Success" if self.payment_status else "Failed/Pending"
        return f"Txn #{self.transaction_id} | {self.user.username} | {self.plan} | {status}"