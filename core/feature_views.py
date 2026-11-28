from django.contrib import messages
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods

from .models import (
    AcademyInfo,
    PlacementQuestion,
    CatalogCourse,
    TeacherProfile,
    NewsAnnouncement,
    MagazineArticle,
    ConsultationRequest,
    LearnerTestimonial,
    TORANJ_DEPARTMENT_CHOICES,
    CEFR_LEVEL_CHOICES,
)
from .views import DEPARTMENTS_DATA


def about_academy_view(request):
    info = AcademyInfo.objects.filter(is_active=True).first()
    facilities = []
    if info and info.facilities_and_advantages:
        facilities = [line.strip() for line in info.facilities_and_advantages.splitlines() if line.strip()]
    testimonials = LearnerTestimonial.objects.filter(is_approved=True)[:6]
    return render(request, 'core/about.html', {
        'info': info,
        'facilities': facilities,
        'testimonials': testimonials,
    })


def placement_hub_view(request):
    depts = []
    for slug, meta in DEPARTMENTS_DATA.items():
        q_count = PlacementQuestion.objects.filter(language=slug, is_active=True).count()
        depts.append({
            'slug': slug,
            'title_fa': meta['title_fa'],
            'title_en': meta['title_en'],
            'flag_code': meta['flag_code'],
            'questions_count': q_count,
        })
    return render(request, 'core/placement_hub.html', {'departments': depts})


@require_http_methods(["GET", "POST"])
def placement_test_view(request, language):
    lang_clean = language.lower()
    dept = DEPARTMENTS_DATA.get(lang_clean)
    if not dept:
        raise Http404("زبان مورد نظر یافت نشد.")

    questions = list(PlacementQuestion.objects.filter(language=lang_clean, is_active=True).order_by('difficulty', 'order', 'id'))
    result = None

    if request.method == 'POST' and questions:
        correct_count = 0
        total = len(questions)
        for q in questions:
            selected = request.POST.get(f'q_{q.pk}', '').strip().upper()
            if selected == q.correct_option:
                correct_count += 1

        pct = round((correct_count / total) * 100, 1) if total else 0
        if pct < 25:
            rec_level, rec_label = 'A1', 'مبتدی پایه (Beginner A1)'
        elif pct < 45:
            rec_level, rec_label = 'A2', 'مقدماتی (Elementary A2)'
        elif pct < 65:
            rec_level, rec_label = 'B1', 'متوسط (Intermediate B1)'
        elif pct < 85:
            rec_level, rec_label = 'B2', 'فرامتوسط (Upper-Intermediate B2)'
        else:
            rec_level, rec_label = 'C1', 'پیشرفته (Advanced C1)'

        result = {
            'correct': correct_count,
            'total': total,
            'percentage': pct,
            'recommended_level': rec_level,
            'recommended_label': rec_label,
        }

    return render(request, 'core/placement_test.html', {
        'dept': dept,
        'questions': questions,
        'result': result,
    })


def course_catalog_view(request):
    q = request.GET.get('q', '').strip()
    dept_filter = request.GET.get('department', '').strip()
    level_filter = request.GET.get('level', '').strip()

    courses_qs = CatalogCourse.objects.filter(is_active=True)
    if q:
        courses_qs = courses_qs.filter(
            Q(title__icontains=q) | Q(short_description__icontains=q) | Q(curriculum_topics__icontains=q)
        )
    if dept_filter:
        courses_qs = courses_qs.filter(department=dept_filter)
    if level_filter:
        courses_qs = courses_qs.filter(level=level_filter)

    return render(request, 'core/courses_catalog.html', {
        'courses': courses_qs,
        'q': q,
        'dept_filter': dept_filter,
        'level_filter': level_filter,
        'department_choices': TORANJ_DEPARTMENT_CHOICES,
        'level_choices': CEFR_LEVEL_CHOICES,
    })


def course_detail_view(request, slug):
    course = get_object_or_404(CatalogCourse, slug=slug, is_active=True)
    return render(request, 'core/course_detail.html', {'course': course})


def teachers_list_view(request):
    teachers = TeacherProfile.objects.filter(is_approved=True)
    return render(request, 'core/teachers_list.html', {'teachers': teachers})


def news_archive_view(request):
    q = request.GET.get('q', '').strip()
    cat = request.GET.get('category', '').strip()
    qs = NewsAnnouncement.objects.filter(is_published=True)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(summary__icontains=q) | Q(content__icontains=q))
    if cat:
        qs = qs.filter(category=cat)
    featured = qs.filter(is_featured=True)[:3]
    return render(request, 'core/news_list.html', {
        'news_list': qs,
        'featured_news': featured,
        'q': q,
        'cat': cat,
        'category_choices': NewsAnnouncement.CATEGORY_CHOICES,
    })


def news_detail_view(request, slug):
    article = get_object_or_404(NewsAnnouncement, slug=slug, is_published=True)
    return render(request, 'core/news_detail.html', {'article': article})


def magazine_list_view(request):
    q = request.GET.get('q', '').strip()
    cat = request.GET.get('category', '').strip()
    tag = request.GET.get('tag', '').strip()
    qs = MagazineArticle.objects.filter(is_published=True)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(summary__icontains=q) | Q(content__icontains=q) | Q(tags__icontains=q))
    if cat:
        qs = qs.filter(category=cat)
    if tag:
        qs = qs.filter(tags__icontains=tag)
    return render(request, 'core/magazine_list.html', {
        'articles': qs,
        'q': q,
        'cat': cat,
        'tag': tag,
        'category_choices': MagazineArticle.CATEGORY_CHOICES,
    })


def magazine_detail_view(request, slug):
    article = get_object_or_404(MagazineArticle, slug=slug, is_published=True)
    related = MagazineArticle.objects.filter(is_published=True, category=article.category).exclude(pk=article.pk)[:3]
    return render(request, 'core/magazine_detail.html', {
        'article': article,
        'related_articles': related,
    })


@require_http_methods(["GET", "POST"])
def consultation_request_view(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()[:120]
        phone = request.POST.get('phone', '').strip()[:20]
        language = request.POST.get('language', 'english').strip()
        course_or_level = request.POST.get('course_or_level', '').strip()[:140]
        message_txt = request.POST.get('message', '').strip()[:1000]

        valid_langs = {c for c, _ in TORANJ_DEPARTMENT_CHOICES}
        if not full_name or not phone or language not in valid_langs:
            messages.error(request, "لطفاً نام، شماره تماس معتبر و زبان مورد نظر را وارد کنید.")
            return redirect('core:consultation_request')

        ConsultationRequest.objects.create(
            full_name=full_name,
            phone=phone,
            language=language,
            course_or_level=course_or_level,
            message=message_txt,
            status='new',
        )
        messages.success(request, "درخواست مشاوره شما با موفقیت ثبت شد. کارشناسان آموزشگاه تُرَنج در اسرع وقت با شما تماس می‌گیرند.")
        return redirect('core:consultation_request')

    return render(request, 'core/consultation.html', {
        'department_choices': TORANJ_DEPARTMENT_CHOICES,
        'preselected_lang': request.GET.get('language', 'english'),
        'preselected_course': request.GET.get('course', ''),
    })
