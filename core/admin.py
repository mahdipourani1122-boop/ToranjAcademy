from django.contrib import admin
from .models import (
    AcademyInfo,
    PlacementQuestion,
    CatalogCourse,
    TeacherProfile,
    NewsAnnouncement,
    MagazineArticle,
    ConsultationRequest,
    LearnerTestimonial,
    DepartmentStory,
    DepartmentSlide,
    DepartmentSliderConfig,
)


@admin.register(AcademyInfo)
class AcademyInfoAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'updated_at')
    list_editable = ('is_active',)


@admin.register(PlacementQuestion)
class PlacementQuestionAdmin(admin.ModelAdmin):
    list_display = ('language', 'difficulty', 'question_text', 'correct_option', 'is_active', 'order')
    list_filter = ('language', 'difficulty', 'is_active')
    search_fields = ('question_text',)
    list_editable = ('is_active', 'order')


@admin.register(CatalogCourse)
class CatalogCourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'department', 'level', 'duration', 'tuition_fee', 'is_active', 'order')
    list_filter = ('department', 'level', 'is_active')
    search_fields = ('title', 'short_description', 'curriculum_topics')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('is_active', 'order')


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'languages_taught', 'academic_qualifications', 'is_approved', 'order')
    list_filter = ('is_approved',)
    search_fields = ('full_name', 'areas_of_expertise', 'languages_taught')
    list_editable = ('is_approved', 'order')


@admin.register(NewsAnnouncement)
class NewsAnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_featured', 'is_published', 'published_at')
    list_filter = ('category', 'is_featured', 'is_published')
    search_fields = ('title', 'summary', 'content')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('is_featured', 'is_published')


@admin.register(MagazineArticle)
class MagazineArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_published', 'published_at')
    list_filter = ('category', 'is_published')
    search_fields = ('title', 'summary', 'tags', 'content')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('is_published',)


@admin.register(ConsultationRequest)
class ConsultationRequestAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'language', 'course_or_level', 'status', 'created_at')
    list_filter = ('status', 'language', 'created_at')
    search_fields = ('full_name', 'phone', 'course_or_level', 'message')
    list_editable = ('status',)


@admin.register(LearnerTestimonial)
class LearnerTestimonialAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'course_reference', 'rating', 'has_photo_permission', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'rating')
    search_fields = ('author_name', 'testimonial_text', 'course_reference')
    list_editable = ('is_approved',)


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
