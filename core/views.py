import json
from django.shortcuts import render
from django.http import Http404
from django.apps import apps
from django.contrib.auth import get_user_model

from .models import DepartmentStory, DepartmentSlide, DepartmentSliderConfig

DEFAULT_DEPARTMENT_SLIDES = {
    'english': [
        {'url': 'https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?auto=format&fit=crop&w=1000&q=80', 'caption': 'لندن و استاندارد آکادمیک بریتانیا', 'alt': 'London and British landmarks'},
        {'url': 'https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&w=1000&q=80', 'caption': 'آمادگی ورود به دانشگاه‌های بین‌المللی و آیلتس', 'alt': 'English-speaking university campus'},
        {'url': 'https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=1000&q=80', 'caption': 'محیط تعاملی و مکالمه‌محور یادگیری انگلیسی', 'alt': 'English language learning environment'},
    ],
    'german': [
        {'url': 'https://images.unsplash.com/photo-1467269204594-9661b134dd2b?auto=format&fit=crop&w=1000&q=80', 'caption': 'معماری و فرهنگ شهرهای آلمان', 'alt': 'German cities and landmarks'},
        {'url': 'https://images.unsplash.com/photo-1560969184-10fe8719e047?auto=format&fit=crop&w=1000&q=80', 'caption': 'برلین و آمادگی آزمون‌های Goethe و TestDaF', 'alt': 'Berlin Germany landmark'},
        {'url': 'https://images.unsplash.com/photo-1522202176988-66273c2fd55f?auto=format&fit=crop&w=1000&q=80', 'caption': 'کلاس‌های ساختارمند برای تحصیل و کار در آلمان', 'alt': 'German academic learning environment'},
    ],
    'french': [
        {'url': 'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=1000&q=80', 'caption': 'پاریس، فرهنگ و ظرافت زبان فرانسوی', 'alt': 'Paris and French landmarks'},
        {'url': 'https://images.unsplash.com/photo-1499856871958-5b9627545d1a?auto=format&fit=crop&w=1000&q=80', 'caption': 'آمادگی کامل آزمون‌های DELF / DALF و TCF', 'alt': 'French culture and architecture'},
        {'url': 'https://images.unsplash.com/photo-1524178232363-1fb2b075b652?auto=format&fit=crop&w=1000&q=80', 'caption': 'دوره‌های تخصصی مکالمه و تحصیل در فرانسه و کانادا', 'alt': 'French language learning'},
    ],
    'turkish': [
        {'url': 'https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?auto=format&fit=crop&w=1000&q=80', 'caption': 'استانبول و یادگیری لهجه معیار ترکی', 'alt': 'Istanbul and Turkish landmarks'},
        {'url': 'https://images.unsplash.com/photo-1541432901042-2d8bd64b4a9b?auto=format&fit=crop&w=1000&q=80', 'caption': 'آمادگی آزمون رسمی TÖMER دانشگاه‌های ترکیه', 'alt': 'Turkish culture and landmarks'},
        {'url': 'https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=1000&q=80', 'caption': 'مسیر سریع مکالمه روزمره، تجارت و تحصیل', 'alt': 'Turkish university and learning'},
    ],
}

DEPARTMENTS_DATA = {
    'english': {
        'slug': 'english',
        'name_short': 'زبان انگلیسی',
        'title_fa': 'دپارتمان زبان انگلیسی',
        'title_en': 'British & International Academic English',
        'flag_code': 'english',
        'flag_emoji': '🇬🇧',
        'code_label': 'UK • A1–C2',
        'exam_focus': 'IELTS • Cambridge • Academic English',
        'image': DEFAULT_DEPARTMENT_SLIDES['english'][0]['url'],
        'short_desc': 'آموزش آکادمیک و بین‌المللی زبان انگلیسی با تمرکز بر مهارت‌های چهارگانه، مکالمه پیشرفته و آمادگی آزمون‌های IELTS و کمبریج.',
        'hero_heading': 'تسلط آکادمیک و بین‌المللی بر زبان انگلیسی',
        'full_intro': 'دپارتمان زبان انگلیسی آموزشگاه تُرَنج با تکیه بر استانداردهای آموزشی بریتانیا و چارچوب CEFR، زبان‌آموزان را از سطح پایه تا تسلط کامل آکادمیک و حرفه‌ای همراهی می‌کند.',
        'levels': ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'],
        'methodology': 'بهره‌گیری از متد Communicative و Task-Based Learning با تمرکز بر لهجه استاندارد، نگارش آکادمیک و شبیه‌سازی آزمون‌های بین‌المللی.',
        'benefits': [
            'آمادگی کامل برای آزمون‌های بین‌المللی IELTS و مدارک کمبریج',
            'تقویت مهارت Speaking و مکالمه روان در محیط‌های علمی و کاری',
            'پیگیری دقیق نمرات و تحلیل ۶ مهارت در پورتال اختصاصی تُرَنج',
        ],
        'cefr_details': [
            {'code': 'A1', 'title_en': 'Beginner', 'title_fa': 'مبتدی پایه', 'desc': 'آشنایی با ساختارهای پایه، معرفی خود و مکالمات روزمره ساده.'},
            {'code': 'A2', 'title_en': 'Elementary', 'title_fa': 'مقدماتی', 'desc': 'برقراری ارتباط در موقعیت‌های روزمره، خرید، سفر و توصیف محیط.'},
            {'code': 'B1', 'title_en': 'Intermediate', 'title_fa': 'متوسط', 'desc': 'ورود به مرحله استقلال زبانی، بیان تجربیات، اهداف و نگارش متون منسجم.'},
            {'code': 'B2', 'title_en': 'Upper-Intermediate', 'title_fa': 'فرامتوسط', 'desc': 'درک متون پیچیده، بحث‌های تخصصی و مکالمه روان بدون مکث طولانی.'},
            {'code': 'C1', 'title_en': 'Advanced', 'title_fa': 'پیشرفته آکادمیک', 'desc': 'تسلط بالا برای تحصیل در دانشگاه‌های بین‌المللی و محیط‌های حرفه‌ای.'},
            {'code': 'C2', 'title_en': 'Mastery', 'title_fa': 'تسلط کامل', 'desc': 'بالاترین سطح استاندارد جهانی معادل گویشوران تحصیل‌کرده زبان انگلیسی.'},
        ],
        'faqs': [
            {'q': 'منابع آموزشی دپارتمان انگلیسی بر چه استانداردی است؟', 'a': 'سرفصل‌ها بر اساس استاندارد British و بین‌المللی منطبق بر CEFR طراحی شده‌اند.'},
            {'q': 'آیا کلاس‌های آمادگی آیلتس هم برگزار می‌شود؟', 'a': 'بله، پس از تعیین سطح و رسیدن به سطح B1/B2 می‌توانید وارد دوره‌های تخصصی IELTS شوید.'},
        ],
    },
    'german': {
        'slug': 'german',
        'name_short': 'زبان آلمانی',
        'title_fa': 'دپارتمان زبان آلمانی',
        'title_en': 'German Department • Goethe & TestDaF',
        'flag_code': 'german',
        'flag_emoji': '🇩🇪',
        'code_label': 'DE • A1–C1',
        'exam_focus': 'Goethe-Zertifikat • ÖSD • TestDaF',
        'image': DEFAULT_DEPARTMENT_SLIDES['german'][0]['url'],
        'short_desc': 'برنامه‌ریزی دقیق و ساختارمند ویژه متقاضیان تحصیل، کار و مهاجرت به آلمان، اتریش و سوئیس با تمرکز بر آزمون‌های گوته و ÖSD.',
        'hero_heading': 'آموزش دقیق و ساختارمند زبان آلمانی',
        'full_intro': 'دپارتمان آلمانی تُرَنج با ساختاری منظم و گام‌به‌گام، زبان‌آموزان را برای کسب مدارک رسمی سفارت (Goethe، ÖSD و TestDaF) و زندگی تحصیلی و کاری در کشورهای آلمانی‌زبان آماده می‌سازد.',
        'levels': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'methodology': 'آموزش سیستماتیک گرامر و واژگان کاربردی همراه با تمرین مستمر ماک‌های امتحانی گوته (Lesen, Hören, Schreiben, Sprechen).',
        'benefits': [
            'پوشش کامل سرفصل‌های آزمون‌های Goethe و ÖSD از سطح A1 تا C1',
            'آموزش ساختارمند گرامر آلمانی به زبان ساده و کاربردی',
            'شبیه‌سازی بخش شفاهی (Sprechen) و نگارش نامه‌های رسمی و آکادمیک',
        ],
        'cefr_details': [
            {'code': 'A1', 'title_en': 'Start Deutsch 1', 'title_fa': 'سطح پایه A1', 'desc': 'شروع یادگیری آلمانی، جمله‌سازی پایه و مکالمات اولیه روزمره.'},
            {'code': 'A2', 'title_en': 'Goethe-Zertifikat A2', 'title_fa': 'سطح مقدماتی A2', 'desc': 'گسترش دایره واژگان و درک مکالمات روزمره و محیط کار.'},
            {'code': 'B1', 'title_en': 'Zertifikat Deutsch B1', 'title_fa': 'سطح متوسط B1', 'desc': 'سطح کلیدی مورد نیاز برای بسیاری از ویزاهای کاری، آوسبیلدونگ و پیوست.'},
            {'code': 'B2', 'title_en': 'Goethe / ÖSD B2', 'title_fa': 'سطح فرامتوسط B2', 'desc': 'مکالمه تخصصی و پیش‌نیاز اصلی ورود به کالج‌ها و محیط‌های حرفه‌ای آلمان.'},
            {'code': 'C1', 'title_en': 'Hochschulzugang C1', 'title_fa': 'سطح پیشرفته دانشگاهی C1', 'desc': 'تسلط آکادمیک برای تحصیل مستقیم در دانشگاه‌های آلمان و اتریش.'},
        ],
        'faqs': [
            {'q': 'برای مهاجرت تحصیلی یا کاری به چه سطحی از آلمانی نیاز است؟', 'a': 'بسته به رشته و نوع ویزا، معمولاً سطح B1 یا B2 (و برای برخی رشته‌های دانشگاهی C1) مورد نیاز است.'},
        ],
    },
    'french': {
        'slug': 'french',
        'name_short': 'زبان فرانسوی',
        'title_fa': 'دپارتمان زبان فرانسوی',
        'title_en': 'French Department • DELF / DALF & TCF',
        'flag_code': 'french',
        'flag_emoji': '🇫🇷',
        'code_label': 'FR • A1–C1',
        'exam_focus': 'DELF • DALF • TCF / TEF',
        'image': DEFAULT_DEPARTMENT_SLIDES['french'][0]['url'],
        'short_desc': 'یادگیری اصولی زبان فرانسوی با تلفظ استاندارد، درک فرهنگی و آمادگی آزمون‌های بین‌المللی DELF، DALF و TCF.',
        'hero_heading': 'ظرافت زبانی و تسلط آکادمیک در دپارتمان فرانسوی',
        'full_intro': 'در دپارتمان زبان فرانسوی آموزشگاه تُرَنج، زیبایی و ساختار دقیق زبان فرانسه با متدهای روز اروپا آموزش داده می‌شود تا زبان‌آموزان برای تحصیل در فرانسه، کانادا و سوئیس آماده شوند.',
        'levels': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'methodology': 'تمرکز ویژه بر آواشناسی (Phonétique)، درک شنیداری سریع و نگارش ساختارمند فرانسوی مطابق استانداردهای DELF/DALF.',
        'benefits': [
            'آمادگی هدفمند برای آزمون‌های DELF، DALF، TCF و TEF',
            'آموزش دقیق قواعد تلفظ و گفتار روان فرانسوی از سطح A1',
            'مناسب برای متقاضیان تحصیل در دانشگاه‌های فرانسه و مهاجرت به کانادا',
        ],
        'cefr_details': [
            {'code': 'A1', 'title_en': 'DELF A1', 'title_fa': 'سطح پایه A1', 'desc': 'آشنایی با آواها، تلفظ صحیح و مکالمات مقدماتی روزمره.'},
            {'code': 'A2', 'title_en': 'DELF A2', 'title_fa': 'سطح مقدماتی A2', 'desc': 'توانایی بیان نیازهای روزمره و درک متون کوتاه فرانسوی.'},
            {'code': 'B1', 'title_en': 'DELF B1', 'title_fa': 'سطح متوسط B1', 'desc': 'بیان دیدگاه‌ها، روایت رویدادها و مکالمه مستقل در سفر و کار.'},
            {'code': 'B2', 'title_en': 'DELF B2', 'title_fa': 'سطح فرامتوسط B2', 'desc': 'سطح استاندارد پذیرش در دانشگاه‌های فرانسه و استدلال حرفه‌ای.'},
            {'code': 'C1', 'title_en': 'DALF C1', 'title_fa': 'سطح پیشرفته C1', 'desc': 'تسلط کامل بر متون آکادمیک، ادبی و سخنرانی حرفه‌ای.'},
        ],
        'faqs': [
            {'q': 'آیا دوره‌ها برای آزمون TCF و مهاجرت کانادا نیز مناسب است؟', 'a': 'بله، تمامی مهارت‌های چهارگانه مورد نیاز آزمون‌های TCF، TEF و DELF پوشش داده می‌شوند.'},
        ],
    },
    'turkish': {
        'slug': 'turkish',
        'name_short': 'ترکی استانبولی',
        'title_fa': 'دپارتمان ترکی استانبولی',
        'title_en': 'Istanbul Turkish • TÖMER Standard',
        'flag_code': 'turkish',
        'flag_emoji': '🇹🇷',
        'code_label': 'TR • A1–C1',
        'exam_focus': 'Istanbul Turkish • TÖMER & YÖS',
        'image': DEFAULT_DEPARTMENT_SLIDES['turkish'][0]['url'],
        'short_desc': 'آموزش کاربردی و معیار زبان ترکی استانبولی ویژه مکالمه روزمره، تجارت، زندگی و دریافت مدرک معتبر TÖMER دانشگاه‌های ترکیه.',
        'hero_heading': 'مکالمه روان و تسلط کاربردی بر ترکی استانبولی',
        'full_intro': 'دپارتمان ترکی استانبولی آموزشگاه تُرَنج بر پایه استاندارد دانشگاه استانبول طراحی شده و زبان‌آموزان را برای مکالمه روان، محیط‌های تجاری و آزمون بین‌المللی TÖMER آماده می‌کند.',
        'levels': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'methodology': 'تدریس بر اساس سیستم آموزشی دانشگاه استانبول با تمرکز بر لهجه معیار استانبولی، اصطلاحات روزمره و مهارت‌های آزمون تومر.',
        'benefits': [
            'تمرکز کامل بر لهجه معیار ترکی استانبولی (Istanbul Turkish)',
            'آمادگی کامل جهت کسب مدرک TÖMER برای پذیرش دانشگاه‌های ترکیه',
            'پیشرفت سریع در مکالمات روزمره، سفر و مذاکرات کاری',
        ],
        'cefr_details': [
            {'code': 'A1', 'title_en': 'Temel A1', 'title_fa': 'سطح پایه A1', 'desc': 'الفبا، قواعد هماهنگی مصوت‌ها و مکالمات ضروری روزمره در استانبول.'},
            {'code': 'A2', 'title_en': 'Temel A2', 'title_fa': 'سطح مقدماتی A2', 'desc': 'گسترش جمله‌سازی در زمان‌های مختلف و ارتباط راحت در سفر و خرید.'},
            {'code': 'B1', 'title_en': 'Orta B1', 'title_fa': 'سطح متوسط B1', 'desc': 'مکالمه روان درباره موضوعات اجتماعی، کاری و درک رسانه‌های ترکی.'},
            {'code': 'B2', 'title_en': 'Orta B2', 'title_fa': 'سطح فرامتوسط B2', 'desc': 'سطح مورد نیاز اکثر دانشگاه‌های ترکیه و ارتباطات رسمی و تجاری.'},
            {'code': 'C1', 'title_en': 'İleri C1', 'title_fa': 'سطح پیشرفته TÖMER C1', 'desc': 'تسلط کامل آکادمیک و دریافت بالاترین سطح مدرک رسمی TÖMER.'},
        ],
        'faqs': [
            {'q': 'چه منبعی در دپارتمان ترکی استانبولی تدریس می‌شود؟', 'a': 'سری کتاب‌های استاندارد دانشگاه استانبول (Yeni İstanbul) به همراه منابع تکمیلی آزمون TÖMER.'},
        ],
    },
}


def _build_stories_context(only_department=None):
    stories_payload = {'english': [], 'german': [], 'french': [], 'turkish': []}
    story_departments = []
    has_any = False

    try:
        active_qs = DepartmentStory.active_public(department=only_department)
        for st in active_qs:
            if st.department not in stories_payload:
                continue
            dept_meta = DEPARTMENTS_DATA.get(st.department, {})
            cover_url = st.cover_image.url if st.cover_image else (st.media_file.url if st.media_type == 'image' else dept_meta.get('image', ''))
            stories_payload[st.department].append({
                'id': st.pk,
                'department': st.department,
                'dept_label': dept_meta.get('title_fa', st.get_department_display()),
                'media_type': st.media_type,
                'media_url': st.media_file.url if st.media_file else '',
                'cover_url': cover_url,
                'title': st.title,
                'description': st.description,
                'cta_text': st.cta_text,
                'cta_url': st.cta_url,
                'duration_seconds': st.duration_seconds,
            })
            has_any = True
    except Exception:
        pass

    target_slugs = [only_department] if only_department else ['english', 'german', 'french', 'turkish']
    for slug in target_slugs:
        meta = DEPARTMENTS_DATA[slug]
        dept_stories = stories_payload.get(slug, [])
        cover_url = dept_stories[0]['cover_url'] if dept_stories else meta['image']
        story_departments.append({
            'slug': slug,
            'name_short': meta['name_short'],
            'title_fa': meta['title_fa'],
            'cover_url': cover_url,
            'count': len(dept_stories),
        })

    return {
        'story_departments': story_departments,
        'has_any_stories': has_any,
        'stories_json': json.dumps(stories_payload, ensure_ascii=False),
    }


def _get_department_slides_and_interval(slug):
    slides = []
    interval_ms = 4500
    try:
        cfg = DepartmentSliderConfig.objects.filter(department=slug).first()
        if cfg:
            interval_ms = cfg.interval_ms
        db_slides = DepartmentSlide.objects.filter(department=slug, is_active=True).order_by('order', '-created_at')
        for s in db_slides:
            if s.image:
                slides.append({
                    'url': s.image.url,
                    'caption': s.caption,
                    'alt': s.alt_text or s.caption or DEPARTMENTS_DATA[slug]['title_fa'],
                })
    except Exception:
        pass

    if not slides:
        slides = DEFAULT_DEPARTMENT_SLIDES.get(slug, [])
    return slides, interval_ms


def _get_enriched_departments():
    enriched = []
    for slug, base_data in DEPARTMENTS_DATA.items():
        d = dict(base_data)
        slides, interval_ms = _get_department_slides_and_interval(slug)
        d['slides'] = slides
        d['slider_interval_ms'] = interval_ms
        enriched.append(d)
    return enriched


def _get_real_courses(language_slug=None):
    courses_list = []
    try:
        CourseModel = apps.get_model('courses', 'Course')
        qs = CourseModel.objects.all()
        if hasattr(CourseModel, 'is_active'):
            qs = qs.filter(is_active=True)

        for c in qs[:12]:
            title = getattr(c, 'title', getattr(c, 'name', str(c)))
            desc = getattr(c, 'description', '')
            level = getattr(c, 'level', '')
            lang = str(getattr(c, 'language', '')).lower()

            if language_slug:
                lang_keywords = {
                    'english': ['en', 'eng', 'english', 'انگلیسی'],
                    'german': ['de', 'ger', 'german', 'آلمانی'],
                    'french': ['fr', 'fre', 'french', 'فرانسوی', 'فرانسه'],
                    'turkish': ['tr', 'tur', 'turkish', 'ترکی'],
                }.get(language_slug, [])
                combined_text = f"{title} {lang}".lower()
                if not any(k in combined_text for k in lang_keywords):
                    continue

            courses_list.append({
                'id': c.pk,
                'title': title,
                'description': desc,
                'level': level,
                'language_label': getattr(c, 'get_language_display', lambda: lang)() if lang else 'دوره آموزشی',
            })
    except Exception:
        pass
    return courses_list


def _get_real_teachers():
    teachers_list = []
    try:
        User = get_user_model()
        for u in User.objects.all():
            role = str(getattr(u, 'role', '')).lower()
            is_teacher = getattr(u, 'is_teacher', False) or role in ['teacher', 'instructor', 'استاد']
            if is_teacher:
                full_name = u.get_full_name().strip() if hasattr(u, 'get_full_name') else ''
                teachers_list.append({
                    'display_name': full_name or getattr(u, 'phone', str(u)),
                    'role_label': 'عضو هیئت علمی و مدرس تُرَنج',
                })
    except Exception:
        pass
    return teachers_list[:8]


def _get_real_news():
    news_items = []
    for app_label, model_name in [('core', 'Announcement'), ('core', 'News'), ('dashboards', 'AttendanceNotification')]:
        try:
            Model = apps.get_model(app_label, model_name)
            qs = Model.objects.all().order_by('-id')
            if model_name == 'AttendanceNotification':
                qs = qs.filter(recipient__isnull=True)
            for item in qs[:6]:
                news_items.append({
                    'title': getattr(item, 'title', str(item)),
                    'summary': getattr(item, 'summary', getattr(item, 'message', getattr(item, 'content', ''))),
                    'category': getattr(item, 'category', 'اطلاعیه آموزشی'),
                    'is_pinned': getattr(item, 'is_pinned', False),
                    'created_at': getattr(item, 'created_at', getattr(item, 'published_at', None)),
                })
            if news_items:
                break
        except Exception:
            continue
    return news_items


def _get_real_stats(courses_count, teachers_count):
    students_count = 0
    try:
        User = get_user_model()
        students_count = User.objects.filter(role='student').count()
    except Exception:
        pass

    return {
        'has_real_stats': True,
        'departments_count': 4,
        'courses_count': courses_count,
        'teachers_count': teachers_count,
        'students_count': students_count,
    }


def home_view(request):
    featured_courses = _get_real_courses()
    teachers = _get_real_teachers()
    news_list = _get_real_news()
    stats = _get_real_stats(len(featured_courses), len(teachers))

    context = {
        'departments': _get_enriched_departments(),
        'featured_courses': featured_courses,
        'teachers': teachers,
        'news_list': news_list,
        'stats': stats,
    }
    context.update(_build_stories_context())
    return render(request, 'core/home.html', context)


def department_detail_view(request, slug):
    slug_clean = slug.lower()
    base_dept = DEPARTMENTS_DATA.get(slug_clean)
    if not base_dept:
        raise Http404("دپارتمان مورد نظر یافت نشد.")

    dept = dict(base_dept)
    slides, interval_ms = _get_department_slides_and_interval(slug_clean)
    dept['slides'] = slides
    dept['slider_interval_ms'] = interval_ms

    department_courses = _get_real_courses(language_slug=slug_clean)
    teachers = _get_real_teachers()

    context = {
        'dept': dept,
        'department_courses': department_courses,
        'teachers': teachers,
    }
    context.update(_build_stories_context(only_department=slug_clean))
    return render(request, 'core/department_detail.html', context)


def news_list_view(request):
    news_list = _get_real_news()
    return render(request, 'core/news_list.html', {
        'news_list': news_list,
        'departments': _get_enriched_departments(),
    })


def guest_explore_view(request):
    featured_courses = _get_real_courses()
    return render(request, 'core/guest_explore.html', {
        'departments': _get_enriched_departments(),
        'featured_courses': featured_courses,
    })


home = home_view
index = home_view
language_landing = department_detail_view
