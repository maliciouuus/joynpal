# Generated manually
# Clean up main_unicornescortprofile - Remove all fields that belong to modular tables

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0050_add_missing_service_fields'),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
            -- 🧹 CLEANUP: Remove all duplicate fields from main_unicornescortprofile
            -- These fields now live in their respective modular tables
            
            -- Remove APPEARANCE fields (now in main_unicornappearance)
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS build CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS bust_size CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS hair_color CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS hair_length CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS height CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS weight CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS smoker CASCADE;
            
            -- Remove SERVICE fields (now in main_unicornservices)
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_69 CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_alevel CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_anal_rimming CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_cim CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_cob CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_cof CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_couples CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_dfk CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_domination CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_erotic_massage CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_extraball CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_foot_fetish CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_gfe CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_golden_shower CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_lt CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_olevel CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_owo CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_sex_toys CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_striptease CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_swallow CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS service_threesome CASCADE;
            
            -- Remove PRICING fields (now in main_unicornpricing)
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS currency CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS incall_12hours CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS incall_1hour CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS incall_24hours CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS incall_2hours CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS incall_30min CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS incall_3hours CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS incall_6hours CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS outcall_12hours CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS outcall_1hour CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS outcall_24hours CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS outcall_2hours CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS outcall_30min CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS outcall_3hours CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS outcall_6hours CASCADE;
            
            -- Remove AVAILABILITY fields (now in main_unicornavailability)
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS incall CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS outcall CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS language_1 CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS language_1_level CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS language_2 CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS language_2_level CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS language_3 CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS language_3_level CASCADE;
            
            -- Remove CONTACT fields (now in main_unicorncontactinfo)
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS viber CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS website CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS whatsapp CASCADE;
            
            -- Remove old duplicate fields
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS waist CASCADE;
            ALTER TABLE main_unicornescortprofile DROP COLUMN IF EXISTS hips CASCADE;
            
            -- ✅ RESULT: Clean table with only essential fields:
            -- id, user_id, escort_name, gender, age, ethnicity, nationality, eye_color,
            -- bust_type, pubic_hair, has_tattoos, has_piercings, country, city, about_me,
            -- photo, escort_profile_id, is_complete, is_active, created_at, updated_at
            """,
            reverse_sql="-- Cannot reverse this migration"
        ),
    ]

