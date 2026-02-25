from django.contrib import admin
from .models import Category, Topic, Comment

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'order', 'created_at')
    list_filter = ('parent',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('order',)

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ('author', 'created_at')

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'views', 'is_closed', 'is_pinned', 'created_at')
    list_filter = ('category', 'is_closed', 'is_pinned')
    search_fields = ('title', 'content')
    list_editable = ('is_closed', 'is_pinned')
    inlines = [CommentInline]
    readonly_fields = ('views',)

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'topic', 'created_at', 'is_edited')
    list_filter = ('created_at', 'is_edited')
    search_fields = ('content',)
    readonly_fields = ('created_at', 'updated_at')