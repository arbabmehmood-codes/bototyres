from django.core.management.base import BaseCommand
from careers.models import Job


class Command(BaseCommand):
    help = 'Seed initial dummy jobs for Careers page'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing jobs before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Clearing existing jobs...'))
            Job.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Existing jobs cleared.'))

        # Seed Jobs
        self.stdout.write('Seeding Jobs...')
        jobs_data = [
            {
                'title': 'Sales Manager',
                'description': """We are looking for an experienced Sales Manager to join our dynamic team. The ideal candidate will be responsible for developing and implementing sales strategies, managing the sales team, and building strong relationships with clients. You will work closely with our marketing and operations teams to drive revenue growth and expand our market presence.

Key responsibilities include:
- Develop and execute sales plans to achieve targets
- Lead and motivate the sales team
- Identify new business opportunities
- Maintain relationships with key clients
- Analyze market trends and competitor activities
- Prepare sales reports and forecasts""",
                'requirements': """- Bachelor's degree in Business, Marketing, or related field
- Minimum 5 years of experience in sales management
- Proven track record of achieving sales targets
- Strong leadership and communication skills
- Excellent negotiation and presentation skills
- Knowledge of the tyre/automotive industry is a plus
- Ability to work in a fast-paced environment
- Valid driver's license""",
                'location': 'Karachi, Pakistan',
                'department': 'Sales',
                'job_type': 'full-time',
                'salary_range': 'PKR 150,000 - PKR 250,000',
            },
            {
                'title': 'Warehouse Supervisor',
                'description': """We are seeking a dedicated Warehouse Supervisor to oversee our warehouse operations. The successful candidate will be responsible for managing inventory, coordinating shipments, and ensuring efficient warehouse operations. You will work with a team of warehouse staff to maintain high standards of organization and safety.

This role involves:
- Supervise daily warehouse operations
- Manage inventory levels and stock rotation
- Coordinate with logistics and shipping teams
- Ensure compliance with safety regulations
- Train and manage warehouse staff
- Maintain accurate inventory records
- Optimize warehouse layout and processes""",
                'requirements': """- High school diploma or equivalent (Bachelor's preferred)
- Minimum 3 years of warehouse supervisory experience
- Strong organizational and leadership skills
- Knowledge of inventory management systems
- Ability to lift heavy items (up to 50kg)
- Excellent problem-solving abilities
- Good communication skills
- Forklift certification is a plus""",
                'location': 'Lahore, Pakistan',
                'department': 'Operations',
                'job_type': 'full-time',
                'salary_range': 'PKR 80,000 - PKR 120,000',
            },
            {
                'title': 'Marketing Specialist',
                'description': """Join our marketing team as a Marketing Specialist and help us promote our brand and products. You will be responsible for developing and implementing marketing campaigns, managing social media presence, and creating engaging content. This is an exciting opportunity to work in a growing company and make a real impact.

Your responsibilities will include:
- Develop and execute marketing campaigns
- Manage social media accounts and content
- Create marketing materials and content
- Analyze marketing metrics and ROI
- Coordinate with external agencies and vendors
- Organize events and promotional activities
- Conduct market research and competitor analysis""",
                'requirements': """- Bachelor's degree in Marketing, Communications, or related field
- 2-3 years of marketing experience
- Strong creative and analytical skills
- Proficiency in social media platforms
- Experience with digital marketing tools
- Excellent written and verbal communication skills
- Graphic design skills are a plus
- Ability to work independently and in a team""",
                'location': 'Islamabad, Pakistan',
                'department': 'Marketing',
                'job_type': 'full-time',
                'salary_range': 'PKR 70,000 - PKR 100,000',
            },
            {
                'title': 'Customer Service Representative',
                'description': """We are looking for a friendly and professional Customer Service Representative to join our team. You will be the first point of contact for our customers, handling inquiries, resolving issues, and ensuring customer satisfaction. This role requires excellent communication skills and a customer-focused attitude.

Key duties include:
- Respond to customer inquiries via phone, email, and chat
- Process orders and handle order modifications
- Resolve customer complaints and issues
- Maintain customer records and databases
- Provide product information and recommendations
- Coordinate with other departments to resolve issues
- Follow up with customers to ensure satisfaction""",
                'requirements': """- High school diploma or equivalent
- 1-2 years of customer service experience
- Excellent communication and interpersonal skills
- Ability to handle stressful situations
- Proficiency in MS Office and CRM systems
- Multilingual skills are a plus (Urdu, English)
- Strong problem-solving abilities
- Customer-focused mindset""",
                'location': 'Karachi, Pakistan',
                'department': 'Customer Service',
                'job_type': 'full-time',
                'salary_range': 'PKR 40,000 - PKR 60,000',
            },
            {
                'title': 'Accountant',
                'description': """We are seeking a qualified Accountant to manage our financial records and ensure accurate accounting practices. The ideal candidate will be responsible for maintaining financial records, preparing reports, and ensuring compliance with accounting standards. You will work closely with the finance team to support business operations.

Responsibilities include:
- Maintain accurate financial records
- Prepare financial statements and reports
- Process accounts payable and receivable
- Reconcile bank statements and accounts
- Assist with budget preparation
- Ensure compliance with tax regulations
- Support audit processes
- Analyze financial data and trends""",
                'requirements': """- Bachelor's degree in Accounting or Finance
- Professional accounting qualification (ACCA, CA, or equivalent)
- Minimum 2-3 years of accounting experience
- Proficiency in accounting software (QuickBooks, SAP, etc.)
- Strong analytical and numerical skills
- Attention to detail and accuracy
- Knowledge of tax laws and regulations
- Excellent organizational skills""",
                'location': 'Lahore, Pakistan',
                'department': 'Finance',
                'job_type': 'full-time',
                'salary_range': 'PKR 90,000 - PKR 130,000',
            },
            {
                'title': 'IT Support Technician',
                'description': """We are looking for an IT Support Technician to provide technical support to our staff and maintain our IT infrastructure. You will be responsible for troubleshooting hardware and software issues, maintaining systems, and ensuring smooth IT operations across the organization.

Your role will involve:
- Provide technical support to staff
- Install and configure hardware and software
- Troubleshoot network and system issues
- Maintain IT equipment and inventory
- Set up new user accounts and systems
- Perform regular system backups
- Document IT procedures and issues
- Assist with IT projects and upgrades""",
                'requirements': """- Associate degree or certification in IT, Computer Science, or related field
- 1-2 years of IT support experience
- Knowledge of Windows and Linux operating systems
- Understanding of networking concepts
- Strong problem-solving skills
- Excellent communication skills
- Ability to work under pressure
- Certifications (CompTIA A+, Network+) are a plus""",
                'location': 'Karachi, Pakistan',
                'department': 'IT',
                'job_type': 'full-time',
                'salary_range': 'PKR 60,000 - PKR 85,000',
            },
            {
                'title': 'Logistics Coordinator',
                'description': """Join our logistics team as a Logistics Coordinator and help ensure smooth operations of our supply chain. You will coordinate shipments, manage transportation, and work with vendors to ensure timely delivery of products. This role requires strong organizational skills and attention to detail.

Key responsibilities:
- Coordinate shipments and deliveries
- Manage transportation schedules
- Communicate with vendors and carriers
- Track shipments and update systems
- Resolve logistics issues and delays
- Prepare shipping documents
- Optimize logistics processes
- Maintain logistics records""",
                'requirements': """- Bachelor's degree in Logistics, Supply Chain, or related field
- 2-3 years of logistics or supply chain experience
- Strong organizational and coordination skills
- Knowledge of logistics software and systems
- Excellent communication skills
- Ability to work in a fast-paced environment
- Problem-solving abilities
- Attention to detail""",
                'location': 'Lahore, Pakistan',
                'department': 'Logistics',
                'job_type': 'full-time',
                'salary_range': 'PKR 65,000 - PKR 90,000',
            },
            {
                'title': 'Graphic Designer (Part-time)',
                'description': """We are looking for a creative Graphic Designer to work part-time and help create visual content for our marketing materials. You will design brochures, social media graphics, advertisements, and other marketing collateral. This is a great opportunity for a creative professional to work with a growing company.

Your tasks will include:
- Design marketing materials and graphics
- Create social media content
- Design product catalogs and brochures
- Develop brand assets and guidelines
- Work on website graphics and banners
- Collaborate with the marketing team
- Ensure brand consistency across all materials""",
                'requirements': """- Bachelor's degree in Graphic Design or related field
- 2+ years of graphic design experience
- Proficiency in Adobe Creative Suite (Photoshop, Illustrator, InDesign)
- Strong portfolio demonstrating design skills
- Creative thinking and attention to detail
- Ability to work independently
- Good communication skills
- Understanding of print and digital design""",
                'location': 'Remote / Karachi, Pakistan',
                'department': 'Marketing',
                'job_type': 'part-time',
                'salary_range': 'PKR 30,000 - PKR 50,000',
            },
            {
                'title': 'Business Development Intern',
                'description': """We are offering an exciting internship opportunity for a Business Development Intern. This is a great chance to gain hands-on experience in business development, sales, and marketing. You will work closely with our business development team to identify opportunities and support growth initiatives.

As an intern, you will:
- Assist with market research and analysis
- Support business development activities
- Help identify potential clients and partners
- Prepare presentations and proposals
- Attend meetings and take notes
- Assist with lead generation
- Support marketing campaigns
- Learn about the tyre industry""",
                'requirements': """- Currently pursuing or recently completed Bachelor's degree in Business, Marketing, or related field
- Strong interest in business development
- Good communication and interpersonal skills
- Proficiency in MS Office
- Eagerness to learn and grow
- Ability to work in a team
- Self-motivated and proactive
- Available for 3-6 months internship""",
                'location': 'Karachi, Pakistan',
                'department': 'Business Development',
                'job_type': 'internship',
                'salary_range': 'PKR 25,000 - PKR 35,000',
            },
            {
                'title': 'Quality Assurance Specialist',
                'description': """We are seeking a Quality Assurance Specialist to ensure the quality of our products and processes. You will be responsible for inspecting products, testing quality standards, and implementing quality control procedures. This role is crucial in maintaining our commitment to excellence.

Responsibilities include:
- Inspect and test products for quality
- Develop and implement quality control procedures
- Document quality issues and findings
- Work with suppliers to ensure quality standards
- Conduct quality audits
- Analyze quality data and trends
- Train staff on quality procedures
- Ensure compliance with quality standards""",
                'requirements': """- Bachelor's degree in Quality Management, Engineering, or related field
- 2-3 years of quality assurance experience
- Knowledge of quality control methods and tools
- Strong analytical and problem-solving skills
- Attention to detail
- Good communication skills
- Ability to work independently
- Certification in quality management is a plus""",
                'location': 'Lahore, Pakistan',
                'department': 'Quality Assurance',
                'job_type': 'full-time',
                'salary_range': 'PKR 75,000 - PKR 110,000',
            },
        ]

        for job_data in jobs_data:
            job, created = Job.objects.get_or_create(
                title=job_data['title'],
                location=job_data['location'],
                defaults={
                    'description': job_data['description'],
                    'requirements': job_data['requirements'],
                    'department': job_data['department'],
                    'job_type': job_data['job_type'],
                    'salary_range': job_data.get('salary_range', ''),
                    'is_active': True,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created Job: {job.title} - {job.location}'))
            else:
                self.stdout.write(self.style.WARNING(f'⚠ Job already exists: {job.title} - {job.location}'))

        self.stdout.write(self.style.SUCCESS(f'\n✓ Seeding completed successfully!'))
        self.stdout.write(self.style.SUCCESS(f'Created {Job.objects.count()} job(s) in total.'))
        self.stdout.write(self.style.SUCCESS('\nYou can view and manage jobs at: http://127.0.0.1:8000/admin/careers/job/'))

