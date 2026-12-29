from django.contrib import admin
from .models import Comment, Post, PostLike


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('author', 'created_at')
    search_fields = ('author__username', 'content')
    ordering = ('-created_at',)


admin.site.register(Comment)
admin.site.register(PostLike)
