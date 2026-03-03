# Generated manually - Add only missing fields to EscortProfile

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0065_add_unicorn_subscription'),
    ]

    operations = [
        # Utiliser RunSQL pour ajouter seulement les colonnes manquantes
        migrations.RunSQL(
            # SQL pour ajouter les colonnes si elles n'existent pas
            sql="""
            DO $$
            BEGIN
                -- Ajouter escort_name si n'existe pas
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                              WHERE table_name='main_escortprofile' AND column_name='escort_name') THEN
                    ALTER TABLE main_escortprofile ADD COLUMN escort_name VARCHAR(100) DEFAULT '';
                END IF;
                
                -- Ajouter age si n'existe pas
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                              WHERE table_name='main_escortprofile' AND column_name='age') THEN
                    ALTER TABLE main_escortprofile ADD COLUMN age INTEGER DEFAULT 25;
                END IF;
                
                -- Ajouter gender si n'existe pas
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                              WHERE table_name='main_escortprofile' AND column_name='gender') THEN
                    ALTER TABLE main_escortprofile ADD COLUMN gender VARCHAR(20) DEFAULT 'female';
                END IF;
                
                -- Ajouter about_me si n'existe pas
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                              WHERE table_name='main_escortprofile' AND column_name='about_me') THEN
                    ALTER TABLE main_escortprofile ADD COLUMN about_me TEXT DEFAULT '';
                END IF;
                
                -- Ajouter phone_number si n'existe pas
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                              WHERE table_name='main_escortprofile' AND column_name='phone_number') THEN
                    ALTER TABLE main_escortprofile ADD COLUMN phone_number VARCHAR(20) DEFAULT '';
                END IF;
            END $$;
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]

