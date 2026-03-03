# Generated manually - Remove unused fields from Country

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0066_add_missing_escortprofile_fields'),
    ]

    operations = [
        # Utiliser RunSQL pour supprimer seulement les colonnes qui existent
        migrations.RunSQL(
            sql="""
            DO $$
            BEGIN
                -- Supprimer currency si existe
                IF EXISTS (SELECT 1 FROM information_schema.columns 
                          WHERE table_name='main_country' AND column_name='currency') THEN
                    ALTER TABLE main_country DROP COLUMN currency;
                END IF;
                
                -- Supprimer pricing_tier si existe
                IF EXISTS (SELECT 1 FROM information_schema.columns 
                          WHERE table_name='main_country' AND column_name='pricing_tier') THEN
                    ALTER TABLE main_country DROP COLUMN pricing_tier;
                END IF;
            END $$;
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]

