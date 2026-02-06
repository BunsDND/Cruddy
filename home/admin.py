from django.contrib import admin
from .models import Item

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'upvotes', 'downvotes', 'score', 'created_at']
    list_filter = ['created_at']
    search_fields = ['title', 'body']
