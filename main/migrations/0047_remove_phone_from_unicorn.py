# Generated manually

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0046_simplify_unicorn_fields'),
    ]

    operations = [
        # Remove phone field from UnicornEscortProfile (it should be in UnicornContactInfo only)
        migrations.RunSQL(
            sql="ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS phone;",
            reverse_sql="ALTER TABLE main_unicornescortprofile ADD COLUMN phone VARCHAR(20);"
        ),
    ]

