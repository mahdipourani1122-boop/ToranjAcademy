from datetime import timedelta
from django.test import TestCase, Client, RequestFactory
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.middleware import SessionMiddleware
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from core.models import (
    AcademyInfo, PlacementQuestion, CatalogCourse, TeacherProfile, NewsAnnouncement, MagazineArticle, ConsultationRequest, LearnerTestimonial,
    DepartmentStory,
    DepartmentSlide,
    DepartmentSliderConfig,
    validate_toranj_story_media,
    validate_safe_cta_url,
)
from dashboards.content_views import admin_content_hub_view

User = get_user_model()


class ToranjStoriesAndSlidersTests(TestCase):
    def _make_user(self, phone, role='student', is_staff=False, is_superuser=False):
        u = User.objects.create_user(phone=phone, password='StrongPassword123!', first_name='Test', last_name=role)
        u.is_active = True
        u.is_staff = is_staff
        u.is_superuser = is_superuser
        if hasattr(u, 'role'):
            u.role = role
        u.save()
        return u

    def _call_content_view(self, user=None, method='GET', data=None):
        req = self.factory.post('/dashboard/admin/content/', data=data or {}) if method == 'POST' else self.factory.get('/dashboard/admin/content/', data=data or {})
        SessionMiddleware(lambda r: None).process_request(req)
        req.session.save()
        setattr(req, '_messages', FallbackStorage(req))
        req.user = user if user is not None else AnonymousUser()
        return admin_content_hub_view(req)

    def setUp(self):
        self.client = Client()
        self.factory = RequestFactory()
        self.admin_user = self._make_user('09120001122', role='admin', is_staff=True, is_superuser=True)
        self.student_user = self._make_user('09120003344', role='student')
        self.dummy_jpg = SimpleUploadedFile('test_slide.jpg', b'\xff\xd8\xff\xe0fakejpg', content_type='image/jpeg')
        self.dummy_mp4 = SimpleUploadedFile('test_story.mp4', b'\x00\x00\x00\x18ftypmp42', content_type='video/mp4')

    def test_01_stories_for_all_four_departments_and_ordering(self):
        for idx, dept in enumerate(['english', 'german', 'french', 'turkish']):
            DepartmentStory.objects.create(
                department=dept,
                media_file=SimpleUploadedFile(f'{dept}.jpg', b'imgbytes', content_type='image/jpeg'),
                title=f'استوری {dept}',
                cta_text='مشاهده دوره‌ها',
                cta_url=f'/departments/{dept}/',
                duration_seconds=6,
                order=idx,
                is_active=True,
            )
        self.assertEqual(DepartmentStory.active_public().count(), 4)
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'toranj-stories-data')

    def test_02_video_story_detection_and_file_security_validation(self):
        st = DepartmentStory.objects.create(
            department='german',
            media_file=self.dummy_mp4,
            title='ویدیو معرفی آلمانی',
            is_active=True,
        )
        self.assertEqual(st.media_type, 'video')

        bad_file = SimpleUploadedFile('evil.exe', b'MZ...', content_type='application/octet-stream')
        with self.assertRaises(ValidationError):
            validate_toranj_story_media(bad_file)

        with self.assertRaises(ValidationError):
            validate_safe_cta_url('javascript:alert(1)')

    def test_03_story_expiration_and_activation_filtering(self):
        DepartmentStory.objects.create(
            department='english',
            media_file=SimpleUploadedFile('active.jpg', b'123', content_type='image/jpeg'),
            title='استوری فعال',
            is_active=True,
            expires_at=timezone.now() + timedelta(hours=5),
        )
        DepartmentStory.objects.create(
            department='english',
            media_file=SimpleUploadedFile('expired.jpg', b'123', content_type='image/jpeg'),
            title='استوری منقضی',
            is_active=True,
            expires_at=timezone.now() - timedelta(minutes=10),
        )
        DepartmentStory.objects.create(
            department='english',
            media_file=SimpleUploadedFile('inactive.jpg', b'123', content_type='image/jpeg'),
            title='استوری غیرفعال',
            is_active=False,
        )
        visible = list(DepartmentStory.active_public(department='english'))
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0].title, 'استوری فعال')

    def test_04_department_sliders_ordering_and_interval_config(self):
        DepartmentSliderConfig.objects.create(department='french', interval_ms=5000)
        DepartmentSlide.objects.create(
            department='french',
            image=SimpleUploadedFile('s2.jpg', b'img2', content_type='image/jpeg'),
            caption='اسلاید دوم',
            order=2,
            is_active=True,
        )
        DepartmentSlide.objects.create(
            department='french',
            image=SimpleUploadedFile('s1.jpg', b'img1', content_type='image/jpeg'),
            caption='اسلاید اول',
            order=1,
            is_active=True,
        )
        slides = list(DepartmentSlide.objects.filter(department='french', is_active=True))
        self.assertEqual(slides[0].caption, 'اسلاید اول')
        res = self.client.get('/departments/french/')
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'data-trj-slider')

    def test_05_admin_content_permissions_and_crud(self):
        # مهمان -> 302، زبان‌آموز -> 403، مدیر -> 200
        self.assertEqual(self._call_content_view(user=None).status_code, 302)
        self.assertEqual(self._call_content_view(user=self.student_user).status_code, 403)
        self.assertEqual(self._call_content_view(user=self.admin_user).status_code, 200)

        # تغییر بازه زمانی اسلایدر توسط مدیر
        post_res = self._call_content_view(
            user=self.admin_user,
            method='POST',
            data={'form_action': 'update_slider_config', 'department': 'turkish', 'interval_ms': '4000'},
        )
        self.assertEqual(post_res.status_code, 302)
        self.assertEqual(DepartmentSliderConfig.objects.get(department='turkish').interval_ms, 4000)

class ToranjTenFeaturesTests(TestCase):
    def setUp(self):
        self.client = Client()
        AcademyInfo.objects.create(title='آموزشگاه زبان تُرَنج', introduction='معرفی رسمی', is_active=True)
        PlacementQuestion.objects.create(
            language='english', difficulty='A1', question_text='Choose correct:',
            option_a='am', option_b='is', option_c='are', option_d='be', correct_option='A', is_active=True
        )
        CatalogCourse.objects.create(
            title='دوره مکالمه انگلیسی', slug='english-speaking', department='english',
            level='B1', short_description='تقویت مکالمه', is_active=True
        )
        TeacherProfile.objects.create(full_name='استاد نمونه', languages_taught='انگلیسی', is_approved=True)
        NewsAnnouncement.objects.create(
            title='شروع ترم جدید', slug='new-term', category='registration',
            summary='خلاصه خبر', content='متن کامل خبر', is_published=True
        )
        MagazineArticle.objects.create(
            title='نکات طلایی آیلتس', slug='ielts-tips', category='ielts',
            tags='آیلتس,مکالمه', summary='خلاصه مقاله', content='متن مقاله', is_published=True
        )
        LearnerTestimonial.objects.create(author_name='زبان‌آموز نمونه', testimonial_text='عالی بود', rating=5, is_approved=True)

    def test_all_public_feature_pages_load(self):
        for url in [
            '/about/', '/placement-test/', '/placement-test/english/',
            '/catalog/', '/catalog/english-speaking/', '/teachers/',
            '/news/', '/news/new-term/', '/magazine/', '/magazine/ielts-tips/',
            '/consultation/',
        ]:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, f"Failed URL: {url}")

    def test_placement_test_evaluation(self):
        q = PlacementQuestion.objects.first()
        res = self.client.post('/placement-test/english/', {f'q_{q.pk}': 'A'})
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'C1')

    def test_consultation_request_submission(self):
        res = self.client.post('/consultation/', {
            'full_name': 'علی رضایی',
            'phone': '09123456789',
            'language': 'german',
            'course_or_level': 'A1',
            'message': 'درخواست مشاوره',
        }, follow=True)
        self.assertEqual(res.status_code, 200)
        self.assertTrue(ConsultationRequest.objects.filter(phone='09123456789', status='new').exists())
