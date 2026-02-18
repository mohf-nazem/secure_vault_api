from django.core.cache import cache
from django.contrib.auth.models import User
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from .models import SecureNote
from rest_framework_simplejwt.tokens import RefreshToken

class SecureNoteAPITest(APITestCase):
    
    def setUp(self):
        self.user1 = User.objects.create_user(username='testuser1', password='testpass123')
        self.user2 = User.objects.create_user(username='testuser2', password='testpass123')
        
        self.note1 = SecureNote.objects.create(
            user=self.user1,
            title='Test Note 1',
            content='This is a test content'
        )
        
        self.client = APIClient()
        
    def get_token_for_user(self, user):
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token)
    
    def test_authentication_required(self):
        response = self.client.get('/api/vault/notes/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_user_can_create_note(self):
        token = self.get_token_for_user(self.user1)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        data = {
            'title': 'New Secure Note',
            'content': 'Secret content here'
        }
        response = self.client.post('/api/vault/notes/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(SecureNote.objects.count(), 2)
    
    def test_user_can_only_see_own_notes(self):
        token = self.get_token_for_user(self.user2)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/vault/notes/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    
    def test_user_cannot_access_other_user_note(self):
        token = self.get_token_for_user(self.user2)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get(f'/api/vault/notes/{self.note1.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_input_validation(self):
        token = self.get_token_for_user(self.user1)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        data = {
            'title': '',  # empyt should not be accepted
            'content': 'Some content'
        }
        response = self.client.post('/api/vault/notes/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class SecurityFeaturesTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='securitytest', password='SecurePass123')

    def test_rate_limiting_anonymous(self):
        # Clear cache so throttle works fine
        cache.clear()

        for i in range(12):
            response = self.client.post('/api/vault/register/', {
                'username': f'ratelimituser{i}',
                'email': f'ratelimit{i}@example.com',
                'password': 'SecurePass123',
                'password_confirm': 'SecurePass123'
            }, format='json')

            if i < 10:
                self.assertNotEqual(response.status_code, 429,
                                    f"Request {i + 1} should not be throttled yet. Got: {response.status_code}")
            else:
                self.assertEqual(response.status_code, 429,
                                 f"Rate limiting should kick in after 10 requests. Request {i + 1} got: {response.status_code}")

    def test_security_headers(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        response = self.client.get('/api/vault/notes/')

        self.assertIn('Content-Type', response)
        self.assertEqual(response['Content-Type'], 'application/json')

    def test_authentication_required_for_vault(self):
        response = self.client.get('/api/vault/notes/')

        self.assertEqual(response.status_code, 401)
        self.assertIn('WWW-Authenticate', response)

    def test_user_isolation_idor_prevention(self):
        user1 = User.objects.create_user(username='user1', password='pass123')
        user2 = User.objects.create_user(username='user2', password='pass123')

        note = SecureNote.objects.create(user=user1, title='Private Note', content='Secret')

        refresh = RefreshToken.for_user(user2)
        client2 = APIClient()
        client2.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        response = client2.get(f'/api/vault/notes/{note.id}/')

        self.assertEqual(response.status_code, 404)
