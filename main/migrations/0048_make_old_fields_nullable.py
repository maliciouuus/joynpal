# Generated manually
# Makes all old fields nullable since they're now in separate tables

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0047_remove_phone_from_unicorn'),
    ]

    operations = [
        # Make all old denormalized fields nullable
        migrations.RunSQL(
            sql="""
            -- Make appearance fields nullable
            ALTER TABLE main_unicornescortprofile ALTER COLUMN build DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN bust_size DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN hair_color DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN hair_length DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN height DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN weight DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN smoker DROP NOT NULL;
            
            -- Make service fields nullable
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_69 DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_alevel DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_anal_rimming DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_cim DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_cob DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_cof DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_couples DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_dfk DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_domination DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_erotic_massage DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_extraball DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_foot_fetish DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_gfe DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_golden_shower DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_lt DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_olevel DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_owo DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_sex_toys DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_striptease DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_swallow DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN service_threesome DROP NOT NULL;
            
            -- Make pricing/availability fields nullable
            ALTER TABLE main_unicornescortprofile ALTER COLUMN currency DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN incall DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN outcall DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN language_1 DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN language_1_level DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN language_2 DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN language_2_level DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN language_3 DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN language_3_level DROP NOT NULL;
            
            -- Make other optional fields nullable
            ALTER TABLE main_unicornescortprofile ALTER COLUMN about_me DROP NOT NULL;
            ALTER TABLE main_unicornescortprofile ALTER COLUMN photo DROP NOT NULL;
            """,
            reverse_sql="-- No reverse"
        ),
    ]

