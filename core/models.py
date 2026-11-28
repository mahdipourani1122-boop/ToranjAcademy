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

# --- TORANJ 10-FEATURE WEBSITE ENHANCEMENT MODELS ---
from django.utils.text import slugify as _slugify

CEFR_LEVEL_CHOICES = [
    ('A1', 'A1 — مبتدی پایه'),
    ('A2', 'A2 — مقدماتی'),
    ('B1', 'B1 — متوسط'),
    ('B2', 'B2 — فرامتوسط'),
    ('C1', 'C1 — پیشرفته'),
    ('C2', 'C2 — تسلط کامل'),
]


class AcademyInfo(_models.Model):
    """۱. معرفی حرفه‌ای آموزشگاه زبان تُرَنج (درباره ما)"""
    title = _models.CharField(max_length=160, default='آموزشگاه زبان تُرَنج')
    subtitle = _models.CharField(max_length=240, blank=True, default='آموزش تخصصی زبان‌های بین‌المللی بر پایه استاندارد CEFR')
    introduction = _models.TextField(blank=True, default='')
    history = _models.TextField(blank=True, default='')
    mission = _models.TextField(blank=True, default='')
    vision = _models.TextField(blank=True, default='')
    educational_goals = _models.TextField(blank=True, default='')
    official_licenses = _models.TextField(blank=True, default='', help_text='تنها مجوزها و گواهینامه‌های رسمی ارائه‌شده توسط آموزشگاه')
    facilities_and_advantages = _models.TextField(blank=True, default='', help_text='هر مزیت یا امکان را در یک خط بنویسید')
    hero_image = _models.FileField(upload_to='academy/', blank=True, null=True, validators=[validate_toranj_image_file])
    is_active = _models.BooleanField(default=True)
    updated_at = _models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'معرفی آموزشگاه (درباره ما)'
        verbose_name_plural = 'معرفی آموزشگاه (درباره ما)'

    def __str__(self):
        return self.title


class PlacementQuestion(_models.Model):
    """۲. بانک سؤالات آزمون تعیین سطح آنلاین برای ۴ زبان"""
    DIFFICULTY_CHOICES = [
        ('A1', 'سطح پایه (A1)'),
        ('A2', 'سطح مقدماتی (A2)'),
        ('B1', 'سطح متوسط (B1)'),
        ('B2', 'سطح فرامتوسط (B2)'),
        ('C1', 'سطح پیشرفته (C1)'),
    ]
    OPTION_CHOICES = [('A', 'گزینه A'), ('B', 'گزینه B'), ('C', 'گزینه C'), ('D', 'گزینه D')]

    language = _models.CharField(max_length=20, choices=TORANJ_DEPARTMENT_CHOICES, db_index=True)
    difficulty = _models.CharField(max_length=5, choices=DIFFICULTY_CHOICES, default='A1', db_index=True)
    question_text = _models.TextField()
    option_a = _models.CharField(max_length=255)
    option_b = _models.CharField(max_length=255)
    option_c = _models.CharField(max_length=255)
    option_d = _models.CharField(max_length=255)
    correct_option = _models.CharField(max_length=1, choices=OPTION_CHOICES)
    is_active = _models.BooleanField(default=True, db_index=True)
    order = _models.PositiveIntegerField(default=0)
    created_at = _models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'سؤال تعیین سطح'
        verbose_name_plural = 'بانک سؤالات تعیین سطح آنلاین'
        ordering = ['language', 'difficulty', 'order', 'id']

    def __str__(self):
        return f"[{self.get_language_display()} - {self.difficulty}] {self.question_text[:50]}"


class CatalogCourse(_models.Model):
    """۳. کاتالوگ معرفی دوره‌های آموزشی"""
    title = _models.CharField(max_length=160)
    slug = _models.SlugField(max_length=180, unique=True, allow_unicode=True)
    department = _models.CharField(max_length=20, choices=TORANJ_DEPARTMENT_CHOICES, db_index=True)
    level = _models.CharField(max_length=5, choices=CEFR_LEVEL_CHOICES, default='A1', db_index=True)
    available_levels = _models.CharField(max_length=100, blank=True, default='A1 تا C1')
    short_description = _models.TextField(max_length=400)
    curriculum_topics = _models.TextField(blank=True, default='', help_text='سرفصل‌ها و موضوعات دوره')
    duration = _models.CharField(max_length=100, blank=True, default='')
    learning_objectives = _models.TextField(blank=True, default='')
    registration_requirements = _models.TextField(blank=True, default='')
    tuition_fee = _models.CharField(max_length=100, blank=True, default='', help_text='در صورت ارائه توسط آموزشگاه')
    image = _models.FileField(upload_to='catalog_courses/%Y/%m/', blank=True, null=True, validators=[validate_toranj_image_file])
    is_active = _models.BooleanField(default=True, db_index=True)
    order = _models.PositiveIntegerField(default=0)
    created_at = _models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'دوره آموزشی (کاتالوگ)'
        verbose_name_plural = 'کاتالوگ دوره‌های آموزشی'
        ordering = ['order', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_department_display()})"


class TeacherProfile(_models.Model):
    """۴. پروفایل معرفی اساتید آموزشگاه"""
    full_name = _models.CharField(max_length=140)
    photo = _models.FileField(upload_to='teachers/%Y/%m/', blank=True, null=True, validators=[validate_toranj_image_file])
    biography = _models.TextField(blank=True, default='')
    academic_qualifications = _models.CharField(max_length=255, blank=True, default='')
    teaching_certificates = _models.CharField(max_length=255, blank=True, default='')
    areas_of_expertise = _models.CharField(max_length=255, blank=True, default='')
    languages_taught = _models.CharField(max_length=160, default='انگلیسی')
    professional_experience = _models.TextField(blank=True, default='')
    is_approved = _models.BooleanField(default=True, db_index=True, help_text='تأییدشده توسط آموزشگاه جهت نمایش عمومی')
    order = _models.PositiveIntegerField(default=0)
    created_at = _models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'پروفایل استاد'
        verbose_name_plural = 'معرفی اساتید آموزشگاه'
        ordering = ['order', 'full_name']

    def __str__(self):
        return self.full_name


class NewsAnnouncement(_models.Model):
    """۵. اخبار و اطلاعیه‌های رسمی آموزشگاه تُرَنج"""
    CATEGORY_CHOICES = [
        ('academy_news', 'اخبار آموزشگاه'),
        ('new_course', 'دوره‌های جدید'),
        ('registration', 'اطلاعیه ثبت‌نام'),
        ('offers', 'تخفیف‌ها و پیشنهادهای ویژه'),
        ('events', 'رویدادها و جشن‌ها'),
        ('important', 'اطلاعیه مهم'),
    ]
    title = _models.CharField(max_length=180)
    slug = _models.SlugField(max_length=200, unique=True, allow_unicode=True)
    category = _models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='academy_news', db_index=True)
    summary = _models.TextField(max_length=400)
    content = _models.TextField()
    image = _models.FileField(upload_to='news/%Y/%m/', blank=True, null=True, validators=[validate_toranj_image_file])
    is_featured = _models.BooleanField(default=False, db_index=True)
    is_published = _models.BooleanField(default=True, db_index=True)
    published_at = _models.DateTimeField(default=_timezone.now, db_index=True)
    created_at = _models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'خبر و اطلاعیه'
        verbose_name_plural = 'اخبار و اطلاعیه‌های تُرَنج'
        ordering = ['-is_featured', '-published_at']

    def __str__(self):
        return self.title


class MagazineArticle(_models.Model):
    """۶. مجله آموزشی تُرَنج (وبلاگ تخصصی یادگیری زبان)"""
    CATEGORY_CHOICES = [
        ('grammar', 'گرامر (Grammar)'),
        ('vocabulary', 'واژگان (Vocabulary)'),
        ('speaking', 'مکالمه (Speaking)'),
        ('listening', 'شنیداری (Listening)'),
        ('reading', 'درک مطلب (Reading)'),
        ('writing', 'نگارش (Writing)'),
        ('techniques', 'تکنیک‌های یادگیری زبان'),
        ('ielts', 'آمادگی آیلتس (IELTS)'),
        ('exams', 'آزمون‌های بین‌المللی'),
    ]
    title = _models.CharField(max_length=200)
    slug = _models.SlugField(max_length=220, unique=True, allow_unicode=True)
    category = _models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='techniques', db_index=True)
    tags = _models.CharField(max_length=255, blank=True, default='', help_text='برچسب‌ها را با ویرگول (،) جدا کنید')
    summary = _models.TextField(max_length=400)
    content = _models.TextField()
    image = _models.FileField(upload_to='magazine/%Y/%m/', blank=True, null=True, validators=[validate_toranj_image_file])
    meta_title = _models.CharField(max_length=160, blank=True, default='')
    meta_description = _models.CharField(max_length=300, blank=True, default='')
    is_published = _models.BooleanField(default=True, db_index=True)
    published_at = _models.DateTimeField(default=_timezone.now, db_index=True)
    created_at = _models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'مقاله مجله آموزشی'
        verbose_name_plural = 'مجله آموزشی تُرَنج'
        ordering = ['-published_at']

    def __str__(self):
        return self.title

    def get_tags_list(self):
        return [t.strip() for t in self.tags.replace('،', ',').split(',') if t.strip()]


class ConsultationRequest(_models.Model):
    """۷. درخواست‌های مشاوره و ثبت‌نام (بدون ایجاد حساب کاربری یا ثبت‌نام خودکار)"""
    STATUS_CHOICES = [
        ('new', 'جدید (New)'),
        ('under_review', 'در حال بررسی (Under Review)'),
        ('contacted', 'تماس گرفته شد (Contacted)'),
        ('completed', 'تکمیل‌شده (Completed)'),
        ('rejected', 'ردشده (Rejected)'),
    ]
    full_name = _models.CharField(max_length=120)
    phone = _models.CharField(max_length=20)
    language = _models.CharField(max_length=20, choices=TORANJ_DEPARTMENT_CHOICES, db_index=True)
    course_or_level = _models.CharField(max_length=140, blank=True, default='')
    message = _models.TextField(max_length=1000, blank=True, default='')
    status = _models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', db_index=True)
    staff_note = _models.TextField(blank=True, default='')
    created_at = _models.DateTimeField(auto_now_add=True)
    updated_at = _models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'درخواست مشاوره و ثبت‌نام'
        verbose_name_plural = 'درخواست‌های مشاوره و ثبت‌نام'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} — {self.get_language_display()} ({self.get_status_display()})"


class LearnerTestimonial(_models.Model):
    """۸. دیدگاه‌ها و نظرات تأییدشده زبان‌آموزان"""
    author_name = _models.CharField(max_length=100)
    photo = _models.FileField(upload_to='testimonials/%Y/%m/', blank=True, null=True, validators=[validate_toranj_image_file])
    has_photo_permission = _models.BooleanField(default=False, help_text='آیا زبان‌آموز اجازه نمایش تصویر خود را داده است؟')
    course_reference = _models.CharField(max_length=140, blank=True, default='', help_text='نام دوره یا زبان (اختیاری)')
    testimonial_text = _models.TextField(max_length=800)
    rating = _models.PositiveSmallIntegerField(default=5, validators=[_MinVal(1), _MaxVal(5)])
    is_approved = _models.BooleanField(default=False, db_index=True, help_text='تأیید مدیریت پیش از انتشار عمومی')
    created_at = _models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'دیدگاه زبان‌آموز'
        verbose_name_plural = 'دیدگاه‌های زبان‌آموزان'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author_name} ({self.rating}/5)"
