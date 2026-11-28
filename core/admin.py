from django.contrib import admin
from .models import DepartmentStory, DepartmentSlide, DepartmentSliderConfig


@admin.register(DepartmentStory)
class DepartmentStoryAdmin(admin.ModelAdmin):
    list_display = ('department', 'title', 'media_type', 'duration_seconds', 'is_active', 'order', 'publish_at', 'expires_at')
    list_filter = ('department', 'media_type', 'is_active')
    search_fields = ('title', 'description', 'cta_text')
    list_editable = ('is_active', 'order', 'duration_seconds')


@admin.register(DepartmentSlide)
class DepartmentSlideAdmin(admin.ModelAdmin):
    list_display = ('department', 'caption', 'is_active', 'order', 'created_at')
    list_filter = ('department', 'is_active')
    search_fields = ('caption', 'alt_text')
    list_editable = ('is_active', 'order')


@admin.register(DepartmentSliderConfig)
class DepartmentSliderConfigAdmin(admin.ModelAdmin):
    list_display = ('department', 'interval_ms', 'updated_at')
    list_editable = ('interval_ms',)
