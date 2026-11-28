from datetime import datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_http_methods

from core.models import (
    DepartmentStory,
    DepartmentSlide,
    DepartmentSliderConfig,
    TORANJ_DEPARTMENT_CHOICES,
    validate_toranj_story_media,
    validate_toranj_image_file,
    validate_safe_cta_url,
)
from .attendance_service import is_admin_user, get_user_display


def _parse_optional_dt(val):
    if not val or not val.strip():
        return None
    dt = parse_datetime(val.strip())
    if dt and timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.get_current_timezone())
    return dt


@login_required
@require_http_methods(["GET", "POST"])
def admin_content_hub_view(request):
    """
    پنل اختصاصی مدیریت استوری‌ها و اسلایدر تصاویر دپارتمان‌ها در داشبورد مدیریت کل.
    تنها مدیران مجاز (Admin) امکان ایجاد، ویرایش، پیش‌نمایش و حذف محتوا را دارند.
    """
    if not is_admin_user(request.user):
        return HttpResponseForbidden("دسترسی غیرمجاز: این بخش ویژه مدیریت کل آموزشگاه زبان تُرَنج است.")

    valid_depts = {code for code, _ in TORANJ_DEPARTMENT_CHOICES}
    active_section = request.GET.get('section', 'stories').strip()

    if request.method == 'POST':
        action = request.POST.get('form_action', '').strip()

        # --- 1. CREATE STORY ---
        if action == 'create_story':
            dept = request.POST.get('department', 'english').strip()
            media_file = request.FILES.get('media_file')
            cover_image = request.FILES.get('cover_image')
            title = request.POST.get('title', '').strip()[:120]
            description = request.POST.get('description', '').strip()[:400]
            cta_text = request.POST.get('cta_text', '').strip()[:60]
            cta_url = request.POST.get('cta_url', '').strip()[:300]
            duration_raw = request.POST.get('duration_seconds', '5')
            order_raw = request.POST.get('order', '0')
            publish_at = _parse_optional_dt(request.POST.get('publish_at')) or timezone.now()
            expires_at = _parse_optional_dt(request.POST.get('expires_at'))
            is_active = request.POST.get('is_active') == 'on'

            if dept not in valid_depts:
                messages.error(request, "دپارتمان انتخاب‌شده معتبر نیست.")
                return redirect('/dashboard/admin/content/?section=stories')

            if not media_file:
                messages.error(request, "آپلود فایل تصویر یا ویدیوی استوری الزامی است.")
                return redirect('/dashboard/admin/content/?section=stories')

            try:
                validate_toranj_story_media(media_file)
                if cover_image:
                    validate_toranj_image_file(cover_image)
                if cta_url:
                    validate_safe_cta_url(cta_url)
                duration = max(2, min(60, int(duration_raw or 5)))
                order_val = max(0, int(order_raw or 0))

                DepartmentStory.objects.create(
                    department=dept,
                    media_file=media_file,
                    cover_image=cover_image,
                    title=title,
                    description=description,
                    cta_text=cta_text,
                    cta_url=cta_url,
                    duration_seconds=duration,
                    publish_at=publish_at,
                    expires_at=expires_at,
                    is_active=is_active,
                    order=order_val,
                    created_by=request.user,
                )
                messages.success(request, "استوری جدید با موفقیت ایجاد و ذخیره شد.")
            except (ValidationError, ValueError) as exc:
                err_msg = exc.messages[0] if hasattr(exc, 'messages') else str(exc)
                messages.error(request, err_msg)
            return redirect('/dashboard/admin/content/?section=stories')

        # --- 2. UPDATE STORY ---
        elif action == 'update_story':
            story_id = request.POST.get('story_id', '')
            if story_id.isdigit():
                story = get_object_or_404(DepartmentStory, pk=int(story_id))
                try:
                    cta_url = request.POST.get('cta_url', story.cta_url).strip()[:300]
                    if cta_url:
                        validate_safe_cta_url(cta_url)
                    story.title = request.POST.get('title', story.title).strip()[:120]
                    story.description = request.POST.get('description', story.description).strip()[:400]
                    story.cta_text = request.POST.get('cta_text', story.cta_text).strip()[:60]
                    story.cta_url = cta_url
                    story.duration_seconds = max(2, min(60, int(request.POST.get('duration_seconds', story.duration_seconds) or 5)))
                    story.order = max(0, int(request.POST.get('order', story.order) or 0))
                    story.is_active = request.POST.get('is_active') == 'on'
                    exp_raw = request.POST.get('expires_at', '')
                    if exp_raw:
                        story.expires_at = _parse_optional_dt(exp_raw)
                    story.save()
                    messages.success(request, "تغییرات استوری با موفقیت ذخیره شد.")
                except (ValidationError, ValueError) as exc:
                    messages.error(request, exc.messages[0] if hasattr(exc, 'messages') else str(exc))
            return redirect('/dashboard/admin/content/?section=stories')

        # --- 3. TOGGLE / DELETE STORY ---
        elif action == 'toggle_story':
            story_id = request.POST.get('story_id', '')
            if story_id.isdigit():
                story = get_object_or_404(DepartmentStory, pk=int(story_id))
                story.is_active = not story.is_active
                story.save(update_fields=['is_active', 'updated_at'])
                messages.success(request, "وضعیت انتشار استوری تغییر کرد.")
            return redirect('/dashboard/admin/content/?section=stories')

        elif action == 'delete_story':
            story_id = request.POST.get('story_id', '')
            if story_id.isdigit():
                story = get_object_or_404(DepartmentStory, pk=int(story_id))
                story.delete()
                messages.success(request, "استوری با موفقیت حذف شد.")
            return redirect('/dashboard/admin/content/?section=stories')

        # --- 4. CREATE SLIDE (Supports single or multiple images) ---
        elif action == 'create_slide':
            dept = request.POST.get('department', 'english').strip()
            images = request.FILES.getlist('images')
            caption = request.POST.get('caption', '').strip()[:160]
            order_val = max(0, int(request.POST.get('order', '0') or 0))
            is_active = request.POST.get('is_active') == 'on'

            if dept not in valid_depts or not images:
                messages.error(request, "انتخاب دپارتمان و حداقل یک تصویر معتبر الزامی است.")
                return redirect('/dashboard/admin/content/?section=sliders')

            created_cnt = 0
            for idx, img in enumerate(images):
                try:
                    validate_toranj_image_file(img)
                    DepartmentSlide.objects.create(
                        department=dept,
                        image=img,
                        caption=caption,
                        alt_text=caption or dept,
                        order=order_val + idx,
                        is_active=is_active,
                    )
                    created_cnt += 1
                except ValidationError as exc:
                    messages.error(request, f"{img.name}: {exc.messages[0]}")
            if created_cnt:
                messages.success(request, f"{created_cnt} تصویر جدید به اسلایدر دپارتمان اضافه شد.")
            return redirect('/dashboard/admin/content/?section=sliders')

        # --- 5. UPDATE SLIDE / TOGGLE / DELETE ---
        elif action == 'update_slide':
            slide_id = request.POST.get('slide_id', '')
            if slide_id.isdigit():
                slide = get_object_or_404(DepartmentSlide, pk=int(slide_id))
                slide.caption = request.POST.get('caption', slide.caption).strip()[:160]
                slide.order = max(0, int(request.POST.get('order', slide.order) or 0))
                slide.is_active = request.POST.get('is_active') == 'on'
                slide.save()
                messages.success(request, "اطلاعات اسلاید بروزرسانی شد.")
            return redirect('/dashboard/admin/content/?section=sliders')

        elif action == 'delete_slide':
            slide_id = request.POST.get('slide_id', '')
            if slide_id.isdigit():
                slide = get_object_or_404(DepartmentSlide, pk=int(slide_id))
                slide.delete()
                messages.success(request, "اسلاید با موفقیت حذف شد.")
            return redirect('/dashboard/admin/content/?section=sliders')

        # --- 6. CONFIGURE SLIDER INTERVAL ---
        elif action == 'update_slider_config':
            dept = request.POST.get('department', 'english').strip()
            interval_ms = max(2000, min(15000, int(request.POST.get('interval_ms', '4500') or 4500)))
            if dept in valid_depts:
                DepartmentSliderConfig.objects.update_or_create(
                    department=dept,
                    defaults={'interval_ms': interval_ms},
                )
                messages.success(request, f"زمان تغییر خودکار اسلایدر روی {interval_ms / 1000:.1f} ثانیه تنظیم شد.")
            return redirect('/dashboard/admin/content/?section=sliders')

    dept_filter = request.GET.get('department', '').strip()
    stories_qs = DepartmentStory.objects.all().order_by('department', 'order', '-created_at')
    slides_qs = DepartmentSlide.objects.all().order_by('department', 'order', '-created_at')
    if dept_filter in valid_depts:
        stories_qs = stories_qs.filter(department=dept_filter)
        slides_qs = slides_qs.filter(department=dept_filter)

    slider_configs = {
        c.department: c.interval_ms for c in DepartmentSliderConfig.objects.all()
    }
    dept_configs = [
        {'code': code, 'label': label, 'interval_ms': slider_configs.get(code, 4500)}
        for code, label in TORANJ_DEPARTMENT_CHOICES
    ]

    return render(request, 'dashboards/admin_content_hub.html', {
        'admin_name': get_user_display(request.user),
        'active_section': active_section,
        'dept_filter': dept_filter,
        'departments_choices': TORANJ_DEPARTMENT_CHOICES,
        'stories': stories_qs,
        'slides': slides_qs,
        'dept_configs': dept_configs,
    })
