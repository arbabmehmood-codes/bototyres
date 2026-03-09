# Generated manually - populate default service zones

from django.db import migrations


def create_default_zones(apps, schema_editor):
    ServiceZone = apps.get_model('products', 'ServiceZone')
    zones = [
        ('DHA & Cantonment Zone', 'dha_cantonment', 15),
        ('Gulberg Zone', 'gulberg', 15),
        ('Johar Town Zone', 'johar_town', 15),
        ('Faisal Town / Model Town Zone', 'faisal_model_town', 15),
        ('Bahria Town & Canal Road Zone', 'bahria_canal', 15),
        ('Wapda Town & Valencia Zone', 'wapda_valencia', 15),
        ('Raiwind Road Zone', 'raiwind', 15),
        ('Lahore City Old Areas Zone', 'old_city', 15),
        ('Allama Iqbal Town Zone', 'allama_iqbal', 15),
        ('Cantt – Airport & Ring Road Zone', 'cantt_airport', 15),
        ('Shahdara Zone (North Lahore)', 'shahdara', 15),
        ('Ferozepur Road Zone', 'ferozepur', 15),
        ('Other', 'other', 15),
    ]
    for order, (name, slug, price) in enumerate(zones):
        ServiceZone.objects.get_or_create(slug=slug, defaults={'name': name, 'price_per_tyre': price, 'order': order})


def reverse_func(apps, schema_editor):
    ServiceZone = apps.get_model('products', 'ServiceZone')
    ServiceZone.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('products', '0013_add_service_zone'),
    ]

    operations = [
        migrations.RunPython(create_default_zones, reverse_func),
    ]
