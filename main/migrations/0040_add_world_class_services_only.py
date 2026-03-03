# Generated migration

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0039_remove_communication_preferences_only'),
    ]

    operations = [
        # Remove old service fields
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_69',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_alevel',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_anal_rimming',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_cim',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_cob',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_cof',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_couples',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_dfk',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_domination',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_erotic_massage',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_extraball',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_foot_fetish',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_gfe',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_golden_shower',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_lt',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_olevel',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_owo',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_sex_toys',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_striptease',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_swallow',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_threesome',
        ),
        
        # Add new world-class service fields
        # 💋 ORAL SERVICES
        migrations.AddField(
            model_name='unicornservices',
            name='service_oral_with_condom',
            field=models.BooleanField(default=False, help_text='Oral with condom'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_oral_without_condom',
            field=models.BooleanField(default=False, help_text='Oral without condom (OWO)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_deep_throat',
            field=models.BooleanField(default=False, help_text='Deep throat'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_cum_in_mouth',
            field=models.BooleanField(default=False, help_text='Cum in mouth (CIM)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_cum_on_face',
            field=models.BooleanField(default=False, help_text='Cum on face (COF)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_cum_on_body',
            field=models.BooleanField(default=False, help_text='Cum on body (COB)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_french_kissing',
            field=models.BooleanField(default=False, help_text='French kissing (DFK)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_69_position',
            field=models.BooleanField(default=False, help_text='69 position'),
        ),
        
        # 🍑 ANAL SERVICES
        migrations.AddField(
            model_name='unicornservices',
            name='service_anal_with_condom',
            field=models.BooleanField(default=False, help_text='Anal with condom'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_anal_without_condom',
            field=models.BooleanField(default=False, help_text='Anal without condom'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_finger_ass',
            field=models.BooleanField(default=False, help_text='Finger in ass'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_toys_ass',
            field=models.BooleanField(default=False, help_text='Toys in ass'),
        ),
        
        # 🎭 ROLE PLAY & EXPERIENCES
        migrations.AddField(
            model_name='unicornservices',
            name='service_girlfriend_experience',
            field=models.BooleanField(default=False, help_text='Girlfriend Experience (GFE)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_wife_experience',
            field=models.BooleanField(default=False, help_text='Wife Experience (WFE)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_pornstar_experience',
            field=models.BooleanField(default=False, help_text='Pornstar Experience (PSE)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_escort_experience',
            field=models.BooleanField(default=False, help_text='Escort Experience (ESE)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_maid_roleplay',
            field=models.BooleanField(default=False, help_text='Maid roleplay'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_teacher_student',
            field=models.BooleanField(default=False, help_text='Teacher/Student roleplay'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_nurse_roleplay',
            field=models.BooleanField(default=False, help_text='Nurse roleplay'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_cheerleader_roleplay',
            field=models.BooleanField(default=False, help_text='Cheerleader roleplay'),
        ),
        
        # 🔞 SPECIALTY SERVICES
        migrations.AddField(
            model_name='unicornservices',
            name='service_submission',
            field=models.BooleanField(default=False, help_text='Submission (Sub)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_bondage',
            field=models.BooleanField(default=False, help_text='Bondage'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_spanking',
            field=models.BooleanField(default=False, help_text='Spanking'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_rough_sex',
            field=models.BooleanField(default=False, help_text='Rough sex'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_gentle_lovemaking',
            field=models.BooleanField(default=False, help_text='Gentle lovemaking'),
        ),
        
        # 👥 GROUP SERVICES
        migrations.AddField(
            model_name='unicornservices',
            name='service_threesome_ffm',
            field=models.BooleanField(default=False, help_text='Threesome (FFM)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_threesome_mfm',
            field=models.BooleanField(default=False, help_text='Threesome (MFM)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_group_sex',
            field=models.BooleanField(default=False, help_text='Group sex (4+)'),
        ),
        
        # 🎨 FETISH & SPECIAL INTERESTS
        migrations.AddField(
            model_name='unicornservices',
            name='service_lingerie_fetish',
            field=models.BooleanField(default=False, help_text='Lingerie fetish'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_high_heels',
            field=models.BooleanField(default=False, help_text='High heels'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_stockings',
            field=models.BooleanField(default=False, help_text='Stockings'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_leather',
            field=models.BooleanField(default=False, help_text='Leather'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_latex',
            field=models.BooleanField(default=False, help_text='Latex'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_uniform_fetish',
            field=models.BooleanField(default=False, help_text='Uniform fetish'),
        ),
        
        # 💦 WATER SPORTS
        migrations.AddField(
            model_name='unicornservices',
            name='service_golden_shower_give',
            field=models.BooleanField(default=False, help_text='Golden shower (give)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_golden_shower_receive',
            field=models.BooleanField(default=False, help_text='Golden shower (receive)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_squirting',
            field=models.BooleanField(default=False, help_text='Squirting'),
        ),
        
        # 🎪 SHOW & PERFORMANCE
        migrations.AddField(
            model_name='unicornservices',
            name='service_lapdance',
            field=models.BooleanField(default=False, help_text='Lap dance'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_sensual_massage',
            field=models.BooleanField(default=False, help_text='Sensual massage'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_dancing',
            field=models.BooleanField(default=False, help_text='Dancing'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_singing',
            field=models.BooleanField(default=False, help_text='Singing'),
        ),
        
        # 🔧 TOYS & ACCESSORIES
        migrations.AddField(
            model_name='unicornservices',
            name='service_vibrators',
            field=models.BooleanField(default=False, help_text='Vibrators'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_dildos',
            field=models.BooleanField(default=False, help_text='Dildos'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_plugs',
            field=models.BooleanField(default=False, help_text='Butt plugs'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_handcuffs',
            field=models.BooleanField(default=False, help_text='Handcuffs'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_blindfolds',
            field=models.BooleanField(default=False, help_text='Blindfolds'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_whips',
            field=models.BooleanField(default=False, help_text='Whips'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_candles',
            field=models.BooleanField(default=False, help_text='Hot wax'),
        ),
        
        # ⏰ DURATION SERVICES
        migrations.AddField(
            model_name='unicornservices',
            name='service_quick_meeting',
            field=models.BooleanField(default=False, help_text='Quick meeting (15-30 min)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_standard_meeting',
            field=models.BooleanField(default=False, help_text='Standard meeting (1 hour)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_extended_meeting',
            field=models.BooleanField(default=False, help_text='Extended meeting (2-3 hours)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_overnight',
            field=models.BooleanField(default=False, help_text='Overnight'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_weekend',
            field=models.BooleanField(default=False, help_text='Weekend'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_travel_companion',
            field=models.BooleanField(default=False, help_text='Travel companion'),
        ),
        
        # 🌟 PREMIUM SERVICES
        migrations.AddField(
            model_name='unicornservices',
            name='service_photo_shoot',
            field=models.BooleanField(default=False, help_text='Photo shoot'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_video_shoot',
            field=models.BooleanField(default=False, help_text='Video shoot'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_webcam',
            field=models.BooleanField(default=False, help_text='Webcam'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_phone_sex',
            field=models.BooleanField(default=False, help_text='Phone sex'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_text_services',
            field=models.BooleanField(default=False, help_text='Text services'),
        ),
        
        # 🚫 LIMITATIONS
        migrations.AddField(
            model_name='unicornservices',
            name='service_no_kissing',
            field=models.BooleanField(default=False, help_text='No kissing'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_no_anal',
            field=models.BooleanField(default=False, help_text='No anal'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_no_oral',
            field=models.BooleanField(default=False, help_text='No oral'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_condoms_only',
            field=models.BooleanField(default=False, help_text='Condoms only'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_gentle_only',
            field=models.BooleanField(default=False, help_text='Gentle only'),
        ),
    ]