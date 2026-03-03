# Generated migration - Simplify Services

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0040_add_world_class_services_only'),
    ]

    operations = [
        # Remove roleplay specific services
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_wife_experience',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_escort_experience',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_maid_roleplay',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_teacher_student',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_nurse_roleplay',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_cheerleader_roleplay',
        ),
        
        # Add generic roleplay service
        migrations.AddField(
            model_name='unicornservices',
            name='service_roleplay',
            field=models.BooleanField(default=False, help_text='Role play services'),
        ),
        
        # Remove specific toy services
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_vibrators',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_dildos',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_plugs',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_handcuffs',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_blindfolds',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_whips',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_candles',
        ),
        
        # Add generic sex toys service
        migrations.AddField(
            model_name='unicornservices',
            name='service_sex_toys',
            field=models.BooleanField(default=False, help_text='Sex toys'),
        ),
        
        # Remove duration services
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_quick_meeting',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_standard_meeting',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_extended_meeting',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_overnight',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_weekend',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_travel_companion',
        ),
        
        # Remove premium services
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_photo_shoot',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_video_shoot',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_webcam',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_phone_sex',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_text_services',
        ),
        
        # Remove limitations
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_no_kissing',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_no_anal',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_no_oral',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_condoms_only',
        ),
        migrations.RemoveField(
            model_name='unicornservices',
            name='service_gentle_only',
        ),
    ]
