# Generated manually
# Makes ALL optional fields nullable in main_unicornescortprofile

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0048_make_old_fields_nullable'),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
            -- Get all columns that are NOT NULL except essential ones
            -- We'll make everything nullable except: id, user_id, created_at, updated_at
            
            DO $$
            DECLARE
                col RECORD;
            BEGIN
                FOR col IN 
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'main_unicornescortprofile' 
                    AND is_nullable = 'NO'
                    AND column_name NOT IN ('id', 'user_id', 'created_at', 'updated_at')
                LOOP
                    EXECUTE format('ALTER TABLE main_unicornescortprofile ALTER COLUMN %I DROP NOT NULL', col.column_name);
                END LOOP;
            END $$;
            """,
            reverse_sql="-- No reverse"
        ),
    ]

