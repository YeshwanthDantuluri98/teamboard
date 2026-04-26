from django.test import TestCase
from django.contrib.auth.models import User

from rest_framework.test import APIClient

from .models import Company, KBEntry, QueryLog


class TeamBoardAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

        KBEntry.objects.create(
            question='What is select_related in Django ORM?',
            answer='select_related performs a SQL JOIN and fetches related objects.',
            category=KBEntry.Category.DATABASE,
        )

        KBEntry.objects.create(
            question='How does transaction.atomic work?',
            answer='transaction.atomic keeps operations in one transaction.',
            category=KBEntry.Category.DATABASE,
        )

    def register_company(self, username='acmecorp'):
        return self.client.post(
            '/api/auth/register/',
            {
                'username': username,
                'password': 'securepass123',
                'company_name': 'Acme Corp',
                'email': f'{username}@example.com',
            },
            format='json'
        )

    def auth_headers(self, token):
        return {
            'HTTP_AUTHORIZATION': f'Bearer {token}'
        }

    def test_register_success_returns_token_and_api_key(self):
        response = self.register_company()

        self.assertEqual(response.status_code, 201)
        self.assertIn('access', response.data)
        self.assertIn('api_key', response.data)
        self.assertEqual(response.data['company_name'], 'Acme Corp')
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(Company.objects.count(), 1)

    def test_register_duplicate_username_returns_400(self):
        self.register_company()
        response = self.register_company()

        self.assertEqual(response.status_code, 400)

    def test_login_success_returns_token_company_and_api_key(self):
        self.register_company()

        response = self.client.post(
            '/api/auth/login/',
            {
                'username': 'acmecorp',
                'password': 'securepass123',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)
        self.assertEqual(response.data['company_name'], 'Acme Corp')
        self.assertIn('api_key', response.data)

    def test_login_invalid_credentials_returns_401(self):
        response = self.client.post(
            '/api/auth/login/',
            {
                'username': 'missing',
                'password': 'wrong',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 401)

    def test_kb_query_without_token_returns_401(self):
        response = self.client.post(
            '/api/kb/query/',
            {
                'search': 'select_related'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 401)

    def test_kb_query_missing_search_returns_400(self):
        token = self.register_company().data['access']

        response = self.client.post(
            '/api/kb/query/',
            {},
            format='json',
            **self.auth_headers(token)
        )

        self.assertEqual(response.status_code, 400)

    def test_kb_query_blank_search_returns_400(self):
        token = self.register_company().data['access']

        response = self.client.post(
            '/api/kb/query/',
            {
                'search': '   '
            },
            format='json',
            **self.auth_headers(token)
        )

        self.assertEqual(response.status_code, 400)

    def test_kb_query_success_returns_results_and_logs(self):
        token = self.register_company().data['access']

        response = self.client.post(
            '/api/kb/query/',
            {
                'search': 'select_related'
            },
            format='json',
            **self.auth_headers(token)
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(QueryLog.objects.count(), 1)
        self.assertEqual(QueryLog.objects.first().results_count, 1)

    def test_kb_query_no_results_returns_0_and_still_logs(self):
        token = self.register_company().data['access']

        response = self.client.post(
            '/api/kb/query/',
            {
                'search': 'no-match-term'
            },
            format='json',
            **self.auth_headers(token)
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 0)
        self.assertEqual(response.data['results'], [])
        self.assertEqual(QueryLog.objects.count(), 1)
        self.assertEqual(QueryLog.objects.first().results_count, 0)

    def test_usage_summary_client_returns_403(self):
        token = self.register_company().data['access']

        response = self.client.get(
            '/api/admin/usage-summary/',
            **self.auth_headers(token)
        )

        self.assertEqual(response.status_code, 403)

    def test_usage_summary_admin_returns_200(self):
        token = self.register_company().data['access']

        company = User.objects.get(username='acmecorp').company
        company.role = Company.Role.ADMIN
        company.save(update_fields=['role'])

        self.client.post(
            '/api/kb/query/',
            {
                'search': 'select_related'
            },
            format='json',
            **self.auth_headers(token)
        )

        response = self.client.get(
            '/api/admin/usage-summary/',
            **self.auth_headers(token)
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['total_queries'], 1)
        self.assertEqual(response.data['active_companies'], 1)
        self.assertEqual(
            response.data['top_search_terms'][0]['search_term'],
            'select_related'
        )