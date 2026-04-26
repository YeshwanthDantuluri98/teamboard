from django.core.management.base import BaseCommand

from api.models import KBEntry


SEED_DATA = [
    (
        'What is select_related in Django ORM?',
        'select_related performs a SQL JOIN and fetches related objects in the same query.',
        'database'
    ),
    (
        'When should I use prefetch_related?',
        'Use prefetch_related for many-to-many or reverse foreign key relationships to reduce query count.',
        'database'
    ),
    (
        'How does transaction.atomic() work?',
        'transaction.atomic wraps database operations in a single transaction so all succeed or all roll back.',
        'database'
    ),
    (
        'What is a JWT token?',
        'A JWT token is a signed credential used to authenticate API requests without server-side sessions.',
        'api'
    ),
    (
        'How do Q objects work in Django?',
        'Q objects let you build complex OR and AND filters in Django ORM queries.',
        'framework'
    ),
    (
        'What is API rate limiting?',
        'Rate limiting restricts how many API calls a client can make in a period to protect platform resources.',
        'api'
    ),
    (
        'What is a cloud load balancer?',
        'A load balancer distributes incoming traffic across multiple servers for reliability and scale.',
        'cloud'
    ),
    (
        'What is an environment variable?',
        'Environment variables keep configuration like database credentials outside source code.',
        'general'
    ),
    (
        'Why use database migrations?',
        'Migrations version and apply database schema changes safely across environments.',
        'database'
    ),
    (
        'What are Django signals?',
        'Signals let Django apps react to model events such as creating a profile after a User is saved.',
        'framework'
    ),
    (
        'What is PostgreSQL indexing?',
        'Indexes speed up searches and filters by creating lookup structures for selected columns.',
        'database'
    ),
    (
        'How does REST authentication work?',
        'REST APIs authenticate requests using credentials such as JWT bearer tokens or API keys.',
        'api'
    ),
]


class Command(BaseCommand):
    help = 'Seed TeamBoard knowledge base entries.'

    def handle(self, *args, **options):
        created = 0

        for question, answer, category in SEED_DATA:
            _, was_created = KBEntry.objects.get_or_create(
                question=question,
                defaults={
                    'answer': answer,
                    'category': category
                }
            )

            if was_created:
                created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed complete. Created {created} KB entries.'
            )
        )