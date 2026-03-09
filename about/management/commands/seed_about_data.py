from django.core.management.base import BaseCommand
from about.models import CEOVision, TeamMember, WelfareAssociation


class Command(BaseCommand):
    help = 'Seed initial data for About page (CEO Vision, Team Members, Welfare Associations)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Clearing existing data...'))
            CEOVision.objects.all().delete()
            TeamMember.objects.all().delete()
            WelfareAssociation.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared.'))

        # Seed CEO Vision
        self.stdout.write('Seeding CEO Vision...')
        ceo_vision, created = CEOVision.objects.get_or_create(
            title="Our CEO Vision",
            defaults={
                'description': """At The Tyre Experts, our vision is to be Pakistan's most trusted and leading tyre importers, providing exceptional quality products and unmatched customer service. We believe in building lasting relationships with our customers, partners, and community. Our commitment to excellence drives us to continuously innovate and expand our product range, ensuring we meet the diverse needs of our valued customers across Pakistan. We strive to maintain the highest standards of quality, integrity, and professionalism in everything we do. As we continue to grow, our vision remains clear: to be the preferred choice for quality tyres, backed by exceptional service and a deep understanding of our customers' needs.""",
                'is_active': True,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'✓ Created CEO Vision: {ceo_vision.title}'))
        else:
            self.stdout.write(self.style.WARNING(f'⚠ CEO Vision already exists: {ceo_vision.title}'))

        # Seed Team Members
        self.stdout.write('Seeding Team Members...')
        team_members_data = [
            {
                'name': 'Team Member 1',
                'position': 'Position',
                'order': 1,
            },
            {
                'name': 'Team Member 2',
                'position': 'Position',
                'order': 2,
            },
            {
                'name': 'Team Member 3',
                'position': 'Position',
                'order': 3,
            },
            {
                'name': 'Team Member 4',
                'position': 'Position',
                'order': 4,
            },
        ]

        for member_data in team_members_data:
            member, created = TeamMember.objects.get_or_create(
                name=member_data['name'],
                defaults={
                    'position': member_data['position'],
                    'order': member_data['order'],
                    'is_active': True,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created Team Member: {member.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'⚠ Team Member already exists: {member.name}'))

        # Seed Welfare Associations
        self.stdout.write('Seeding Welfare Associations...')
        welfare_associations_data = [
            {
                'name': 'Association 1',
                'order': 1,
            },
            {
                'name': 'Association 2',
                'order': 2,
            },
            {
                'name': 'Association 3',
                'order': 3,
            },
            {
                'name': 'Association 4',
                'order': 4,
            },
        ]

        for association_data in welfare_associations_data:
            association, created = WelfareAssociation.objects.get_or_create(
                name=association_data['name'],
                defaults={
                    'order': association_data['order'],
                    'is_active': True,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created Welfare Association: {association.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'⚠ Welfare Association already exists: {association.name}'))

        self.stdout.write(self.style.SUCCESS('\n✓ Seeding completed successfully!'))
        self.stdout.write(self.style.SUCCESS('\nNote: You need to add images manually through the admin panel.'))
        self.stdout.write(self.style.SUCCESS('Visit: http://127.0.0.1:8000/admin/about/'))

