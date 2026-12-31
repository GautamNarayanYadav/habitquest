from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from accounts.models import Profile


class AuthTests(APITestCase):
    def test_register_creates_user_and_profile(self):
        response = self.client.post('/api/auth/register/', {'username': 'gautam', 'email': 'g@example.com', 'password': 'demo12345'}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Profile.objects.filter(user__username='gautam').exists())

    def test_login_returns_tokens(self):
        User.objects.create_user(username='gautam', password='demo12345')
        response = self.client.post('/api/auth/login/', {'username': 'gautam', 'password': 'demo12345'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_wrong_password_rejected(self):
        User.objects.create_user(username='gautam', password='demo12345')
        response = self.client.post('/api/auth/login/', {'username': 'gautam', 'password': 'wrong-pass'}, format='json')
        self.assertEqual(response.status_code, 401)

    def test_profile_requires_login(self):
        self.assertEqual(self.client.get('/api/profile/').status_code, 401)

    def test_profile_summary_and_settings_patch(self):
        user = User.objects.create_user(username='gautam', password='demo12345')
        Profile.objects.create(user=user, total_xp=2900)
        self.client.force_authenticate(user)
        response = self.client.get('/api/profile/')
        self.assertEqual(response.data['level'], 4)
        self.assertEqual(response.data['level_title'], 'Warrior')
        self.assertEqual(response.data['xp_to_next_level'], 100)
        patched = self.client.patch('/api/profile/', {'reminder_enabled': False}, format='json')
        self.assertFalse(patched.data['reminder_enabled'])
