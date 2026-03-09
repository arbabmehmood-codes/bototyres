from django.db import models


class FooterInfo(models.Model):
    """Singleton model for footer content - editable from admin panel"""
    about_title = models.CharField(
        max_length=100,
        default='About Experts',
        help_text="Footer about section title"
    )
    about_text = models.TextField(
        default='The Tyre Experts - Your trusted partner in tyre care and expertise.',
        help_text="Footer about section description"
    )
    facebook_url = models.URLField(
        blank=True,
        null=True,
        default='https://www.facebook.com/thetyrexperts/',
        help_text="Facebook page URL"
    )
    tiktok_url = models.URLField(
        blank=True,
        null=True,
        default='https://www.tiktok.com/@curiouskhan1?_r=1&_t=ZS-92NKOJTn94G',
        help_text="TikTok profile URL"
    )
    instagram_url = models.URLField(
        blank=True,
        null=True,
        default='https://www.instagram.com/thetyreexperts?igsh=MWZsd2QzY2ljNndpYw==',
        help_text="Instagram profile URL"
    )
    email = models.EmailField(
        default='mudasserkhan@hotmail.com',
        help_text="Contact email"
    )
    phone = models.CharField(
        max_length=50,
        default='+92-336-4242406',
        help_text="Contact phone (display format)"
    )
    phone_link = models.CharField(
        max_length=50,
        default='03364242406',
        help_text="Phone for tel: link (numbers only)"
    )
    address = models.TextField(
        default='217C Broadway Commercial, D.H.A. Commercial Broadway DHA Phase 8, Lahore, 54940',
        help_text="Business address"
    )
    copyright_text = models.CharField(
        max_length=200,
        default='The Tyre Experts. All rights reserved.',
        help_text="Copyright text (year is added automatically)"
    )
    whatsapp_number = models.CharField(
        max_length=20,
        default='923364242406',
        help_text="WhatsApp number for float button (with country code, no +)"
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Footer Info"
        verbose_name_plural = "Footer Info"

    def __str__(self):
        return "Footer Information"

    @classmethod
    def get_singleton(cls):
        """Get or create the single FooterInfo instance"""
        obj, _ = cls.objects.get_or_create(pk=1, defaults={
            'about_title': 'About Experts',
            'about_text': 'The Tyre Experts - Your trusted partner in tyre care and expertise.',
            'facebook_url': 'https://www.facebook.com/thetyrexperts/',
            'tiktok_url': 'https://www.tiktok.com/@curiouskhan1?_r=1&_t=ZS-92NKOJTn94G',
            'instagram_url': 'https://www.instagram.com/thetyreexperts?igsh=MWZsd2QzY2ljNndpYw==',
            'email': 'mudasserkhan@hotmail.com',
            'phone': '+92-336-4242406',
            'phone_link': '03364242406',
            'address': '217C Broadway Commercial, D.H.A. Commercial Broadway DHA Phase 8, Lahore, 54940',
            'copyright_text': 'The Tyre Experts. All rights reserved.',
            'whatsapp_number': '923364242406',
        })
        return obj
