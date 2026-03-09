from django.db import models

class CEOVision(models.Model):
    """CEO Vision and Message"""
    title = models.CharField(max_length=200, default="Our CEO Vision")
    description = models.TextField(help_text="CEO vision and message text")
    image = models.ImageField(upload_to='about/ceo/', help_text="CEO image")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "CEO Vision"
        verbose_name_plural = "CEO Vision"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class TeamMember(models.Model):
    """Team Members"""
    name = models.CharField(max_length=200)
    position = models.CharField(max_length=200)
    image = models.ImageField(upload_to='about/team/', help_text="Team member image")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0, help_text="Display order (lower numbers appear first)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Team Member"
        verbose_name_plural = "Team Members"
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.name} - {self.position}"


class WelfareAssociation(models.Model):
    """Welfare Associations We Sponsor"""
    name = models.CharField(max_length=200)
    image = models.ImageField(upload_to='about/welfare/', help_text="Welfare association image/logo")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0, help_text="Display order (lower numbers appear first)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Welfare Association"
        verbose_name_plural = "Welfare Associations"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name
