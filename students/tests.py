from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Subject, Grade, Schedule
from django.core.exceptions import ValidationError
from datetime import date,time
class CoreTests(TestCase):
    def setUp(self):
        U=get_user_model(); self.a=U.objects.create_user(username='alice',password='test-password-123'); self.b=U.objects.create_user(username='bob',password='test-password-123'); self.s=Subject.objects.create(user=self.b,name='Private'); self.client.force_login(self.a)
    def test_isolation(self):
        self.assertEqual(self.client.get(reverse('edit',args=['subjects',self.s.pk])).status_code,404)
        self.assertNotContains(self.client.get(reverse('section',args=['subjects'])),'Private')
    def test_foreign_subject(self):
        self.client.post(reverse('section',args=['grades']),{'subject':self.s.pk,'value':90,'date':'2026-12-01'})
        self.assertFalse(Grade.objects.exists())
    def test_grade_validation(self):
        with self.assertRaises(ValidationError): Grade(subject=self.s,value=101,date=date.today()).full_clean()
    def test_schedule_validation(self):
        with self.assertRaises(ValidationError): Schedule(subject=self.s,date=date.today(),start_time=time(12),end_time=time(11)).full_clean()
    def test_create_subject(self):
        self.assertEqual(self.client.post(reverse('section',args=['subjects']),{'name':'Python'}).status_code,302)
        self.assertTrue(Subject.objects.filter(user=self.a,name='Python').exists())

    def test_duplicate_subject(self):
        Subject.objects.create(user=self.a,name='Python')
        response=self.client.post(reverse('section',args=['subjects']),{'name':'Python'})
        self.assertContains(response,'Така дисципліна вже існує.')
        self.assertContains(response,'Python')
        self.assertEqual(Subject.objects.filter(user=self.a,name='Python').count(),1)
    def test_anonymous_redirect(self):
        self.client.logout()
        self.assertRedirects(self.client.get(reverse('dashboard')),reverse('login')+'?next=/')
    def test_zero_grade(self):
        subject=Subject.objects.create(user=self.a,name='Python')
        Grade.objects.create(subject=subject,value=0,date=date.today())
        response=self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['average'],0)
        self.assertNotContains(response,'Немає оцінок')
    def test_foreign_delete(self):
        response=self.client.post(reverse('edit',args=['subjects',self.s.pk]),{'delete':'1'})
        self.assertEqual(response.status_code,404)
        self.assertTrue(Subject.objects.filter(pk=self.s.pk).exists())
