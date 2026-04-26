from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Q, Count

from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status

from rest_framework_simplejwt.tokens import RefreshToken

from .models import KBEntry, QueryLog
from .serializers import KBEntrySerializer
from .permissions import IsAdminUser


def build_access_token(user):
    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token)


@api_view(['POST'])
@authentication_classes([])
@permission_classes([])
def register(request):
    username = (request.data.get('username') or '').strip()
    password = request.data.get('password') or ''
    email = (request.data.get('email') or '').strip()
    company_name = (request.data.get('company_name') or '').strip()

    if not username or not password or not email or not company_name:
        return Response(
            {
                'error': 'username, password, email, and company_name are required.'
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {
                'error': 'Username already exists.'
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    user = User.objects.create_user(
        username=username,
        password=password,
        email=email
    )

    company = user.company
    company.company_name = company_name
    company.save(update_fields=['company_name'])

    return Response(
        {
            'username': user.username,
            'company_name': company.company_name,
            'api_key': company.api_key,
            'access': build_access_token(user),
        },
        status=status.HTTP_201_CREATED
    )


@api_view(['POST'])
@authentication_classes([])
@permission_classes([])
def login(request):
    username = (request.data.get('username') or '').strip()
    password = request.data.get('password') or ''

    user = authenticate(username=username, password=password)

    if user is None:
        return Response(
            {
                'error': 'Invalid username or password.'
            },
            status=status.HTTP_401_UNAUTHORIZED
        )

    company = user.company

    return Response(
        {
            'access': build_access_token(user),
            'company_name': company.company_name,
            'api_key': company.api_key,
        },
        status=status.HTTP_200_OK
    )


@api_view(['POST'])
def query_kb(request):
    search_term = (request.data.get('search') or '').strip()

    if not search_term:
        return Response(
            {
                'error': 'search field is required.'
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    company = request.user.company

    with transaction.atomic():
        entries = list(
            KBEntry.objects.filter(
                Q(question__icontains=search_term) |
                Q(answer__icontains=search_term)
            ).order_by('id')
        )

        results_count = len(entries)

        QueryLog.objects.create(
            company=company,
            search_term=search_term,
            results_count=results_count
        )

    return Response(
        {
            'search': search_term,
            'count': results_count,
            'results': KBEntrySerializer(entries, many=True).data,
        },
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
@permission_classes([IsAdminUser])
def usage_summary(request):
    total_queries = QueryLog.objects.aggregate(
        total=Count('id')
    )['total'] or 0

    active_companies = QueryLog.objects.values(
        'company'
    ).distinct().count()

    top_search_terms = list(
        QueryLog.objects
        .values('search_term')
        .annotate(count=Count('id'))
        .order_by('-count', 'search_term')[:5]
    )

    return Response(
        {
            'total_queries': total_queries,
            'active_companies': active_companies,
            'top_search_terms': top_search_terms,
        },
        status=status.HTTP_200_OK
    )