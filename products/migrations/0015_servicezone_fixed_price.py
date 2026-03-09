# Rename price_per_tyre to fixed_price - fitting is a fixed charge per order, not per tyre

import django.core.validators
from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('products', '0014_populate_service_zones'),
    ]

    operations = [
        migrations.RenameField(
            model_name='servicezone',
            old_name='price_per_tyre',
            new_name='fixed_price',
        ),
        migrations.AlterField(
            model_name='servicezone',
            name='fixed_price',
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal('500.00'),
                help_text='Fixed fitting charge for this zone (PKR) - applied once per order regardless of tyre count',
                max_digits=10,
                validators=[django.core.validators.MinValueValidator(Decimal('0.00'))],
            ),
        ),
    ]
