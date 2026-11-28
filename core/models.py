from django.db import models

# Create your models here.

# --- TORANJ STORIES & DYNAMIC DEPARTMENT SLIDERS MODELS ---
import os as _os
from django.conf import settings as _settings
from django.core.exceptions import ValidationError as _ValidationError
from django.core.validators import MinValueValidator as _MinVal, MaxValueValidator as _MaxVal
from django.db import models as _models
from django.db.models import Q as _Q
from django.utils import timezone as _timezone

TORANJ_DEPARTMENT_CHOICES = [
    ('english', 'دپارتمان زبان انگلیسی 🇬🇧'),
    ('german', 'دپارتمان زبان آلمانی 🇩🇪'),
    ('french', 'دپارتمان زبان فرانسوی 🇫🇷'),
    ('turkish', 'دپارتمان ترکی استانبولی 🇹🇷'),
]

ALLOWED_IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_VIDEO_EXTS = {'.mp4', '.webm', '.mov'}
MAX_IMAGE_BYTES = 6 * 1024 * 1024    # 6 MB
MAX_VIDEO_BYTES = 25 * 1024 * 1024   # 25 MB


def validate_toranj_image_file(file_obj):
    if not file_obj:
        return
    ext = _os.path.splitext(file_obj.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        raise _ValidationError(f"فرمت تصویر ({ext}) مجاز نیست. فرمت‌های مجاز: JPG, PNG, WEBP")
    if getattr(file_obj, 'size', 0) > MAX_IMAGE_BYTES:
        raise _ValidationError("حجم تصویر نباید بیشتر از ۶ مگابایت باشد.")


def validate_toranj_story_media(file_obj):
    if not file_obj:
        return
    ext = _os.path.splitext(file_obj.name)[1].lower()
    if ext in ALLOWED_IMAGE_EXTS:
        if getattr(file_obj, 'size', 0) > MAX_IMAGE_BYTES:
            raise _ValidationError("حجم تصویر استوری نباید بیشتر از ۶ مگابایت باشد.")
    elif ext in ALLOWED_VIDEO_EXTS:
        if getattr(file_obj, 'size', 0) > MAX_VIDEO_BYTES:
            raise _ValidationError("حجم ویدیوی استوری نباید بیشتر از ۲۵ مگابایت باشد.")
    else:
        raise _ValidationError(f"فرمت فایل ({ext}) مجاز نیست. فرمت‌های مجاز: JPG, PNG, WEBP, MP4, WEBM, MOV")


def validate_safe_cta_url(value):
    if not value:
        return
    clean = value.strip().lower()
    if clean.startswith(('javascript:', 'data:', 'vbscript:')):
        raise _ValidationError("لینک مقصد نامعتبر و ناامن است.")
    if not (clean.startswith('/') or clean.startswith('http://') or clean.startswith('https://') or clean.startswith('#')):
        raise _ValidationError("لینک مقصد باید با / یا https:// شروع شود.")


class DepartmentStory(_models.Model):
    """استوری‌های اینستاگرامی مستقل برای هر ۴ دپارتمان زبان تُرَنج"""
    MEDIA_TYPE_CHOICES = [
        ('image', 'تصویر (Image)'),
        ('video', 'ویدیو (Video)'),
    ]

    department = _models.CharField(max_length=20, choices=TORANJ_DEPARTMENT_CHOICES, db_index=True)
    media_type = _models.CharField(max_length=10, choices=MEDIA_TYPE_CHOICES, default='image')
    media_file = _models.FileField(upload_to='stories/%Y/%m/', validators=[validate_toranj_story_media])
    cover_image = _models.FileField(
        upload_to='stories/covers/%Y/%m/',
        blank=True,
        null=True,
        validators=[validate_toranj_image_file],
        help_text='تصویر کاور دایره استوری (اختیاری)',
    )
    title = _models.CharField(max_length=120, blank=True, default='')
    description = _models.TextField(max_length=400, blank=True, default='')
    cta_text = _models.CharField(max_length=60, blank=True, default='', help_text='مثلاً: مشاهده دوره‌ها، اطلاعات بیشتر')
    cta_url = _models.CharField(max_length=300, blank=True, default='', validators=[validate_safe_cta_url])
    duration_seconds = _models.PositiveIntegerField(
        default=5,
        validators=[_MinVal(2), _MaxVal(60)],
        help_text='مدت نمایش استوری تصویری بر حسب ثانیه (ویدیوها از مدت واقعی خود استفاده می‌کنند)',
    )
    publish_at = _models.DateTimeField(default=_timezone.now, db_index=True)
    expires_at = _models.DateTimeField(null=True, blank=True, db_index=True)
    is_active = _models.BooleanField(default=True, db_index=True)
    order = _models.PositiveIntegerField(default=0, db_index=True)
    created_by = _models.ForeignKey(
        _settings.AUTH_USER_MODEL,
        on_delete=_models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_department_stories',
    )
    created_at = _models.DateTimeField(auto_now_add=True)
    updated_at = _models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'استوری دپارتمان'
        verbose_name_plural = 'استوری‌های دپارتمان‌ها'
        ordering = ['order', '-created_at']
        indexes = [
            _models.Index(fields=['department', 'is_active', 'order']),
        ]

    def __str__(self):
        return f"{self.get_department_display()} — {self.title or f'Story #{self.pk}'}"

    def clean(self):
        super().clean()
        if self.cta_url:
            validate_safe_cta_url(self.cta_url)
        if self.media_file and self.media_file.name:
            ext = _os.path.splitext(self.media_file.name)[1].lower()
            if ext in ALLOWED_VIDEO_EXTS:
                self.media_type = 'video'
            elif ext in ALLOWED_IMAGE_EXTS:
                self.media_type = 'image'

    def save(self, *args, **kwargs):
        if self.media_file and self.media_file.name:
            ext = _os.path.splitext(self.media_file.name)[1].lower()
            if ext in ALLOWED_VIDEO_EXTS:
                self.media_type = 'video'
            elif ext in ALLOWED_IMAGE_EXTS:
                self.media_type = 'image'
        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        return bool(self.expires_at and self.expires_at <= _timezone.now())

    @property
    def is_currently_visible(self):
        now = _timezone.now()
        if not self.is_active:
            return False
        if self.publish_at and self.publish_at > now:
            return False
        if self.expires_at and self.expires_at <= now:
            return False
        return True

    @classmethod
    def active_public(cls, department=None):
        now = _timezone.now()
        qs = cls.objects.filter(
            is_active=True,
            publish_at__lte=now,
        ).filter(
            _Q(expires_at__isnull=True) | _Q(expires_at__gt=now)
        )
        if department:
            qs = qs.filter(department=department)
        return qs.order_by('order', '-created_at')


class DepartmentSliderConfig(_models.Model):
    """تنظیمات سرعت تغییر خودکار اسلایدر برای هر دپارتمان"""
    department = _models.CharField(max_length=20, choices=TORANJ_DEPARTMENT_CHOICES, unique=True)
    interval_ms = _models.PositiveIntegerField(
        default=4500,
        validators=[_MinVal(2000), _MaxVal(15000)],
        help_text='بازه تغییر خودکار اسلایدها به میلی‌ثانیه (پیشنهادی: 4000 تا 5000)',
    )
    updated_at = _models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'تنظیمات اسلایدر دپارتمان'
        verbose_name_plural = 'تنظیمات اسلایدر دپارتمان‌ها'

    def __str__(self):
        return f"{self.get_department_display()} ({self.interval_ms}ms)"


class DepartmentSlide(_models.Model):
    """تصاویر اسلایدر پویا برای هر یک از ۴ دپارتمان زبان"""
    department = _models.CharField(max_length=20, choices=TORANJ_DEPARTMENT_CHOICES, db_index=True)
    image = _models.FileField(upload_to='department_sliders/%Y/%m/', validators=[validate_toranj_image_file])
    caption = _models.CharField(max_length=160, blank=True, default='')
    alt_text = _models.CharField(max_length=160, blank=True, default='')
    is_active = _models.BooleanField(default=True, db_index=True)
    order = _models.PositiveIntegerField(default=0, db_index=True)
    created_at = _models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'اسلاید دپارتمان'
        verbose_name_plural = 'اسلایدهای دپارتمان‌ها'
        ordering = ['order', '-created_at']
        indexes = [
            _models.Index(fields=['department', 'is_active', 'order']),
        ]

    def __str__(self):
        return f"{self.get_department_display()} — {self.caption or f'Slide #{self.pk}'}"
