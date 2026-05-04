from django.contrib import admin
from .models import UserProfile, GeneratedImage, Transaction

# ======= 1. Customizing Admin Site Headers =======
admin.site.site_header = "VisionGPT Admin"
admin.site.site_title = "VisionGPT Portal"
admin.site.index_title = "Welcome to VisionGPT Management"


# ======= 2. Advanced ModelAdmin Setup =======

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'credits', 'plan', 'created_at']
    list_filter = ['plan', 'created_at']
    search_fields = ['user__username', 'user__email']
    
    # Admin table view se hi direct credits aur plan change karne ke liye
    list_editable = ['credits', 'plan'] 
    
    # Created date ko koi galti se edit na kar de isliye readonly banayein
    readonly_fields = ['created_at']
    list_per_page = 20

@admin.register(GeneratedImage)
class GeneratedImageAdmin(admin.ModelAdmin):
    list_display = ['user', 'prompt', 'created_at']
    search_fields = ['user__username', 'prompt']
    
    #
    date_hierarchy = 'created_at'
    
    readonly_fields = ['created_at']
    list_per_page = 50

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'user', 'plan', 'amount', 'credits', 'payment_status', 'date']
    list_filter = ['payment_status', 'plan', 'date']
    search_fields = ['user__username', 'transaction_id']
    readonly_fields = ['date']
    list_per_page = 50