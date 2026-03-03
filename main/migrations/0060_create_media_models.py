# Generated manually

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0059_add_hair_height_weight_fields'),
    ]

    operations = [
        migrations.CreateModel(
            name='MediaUploadSession',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('session_id', models.UUIDField(help_text='ID unique de la session', unique=True)),
                ('file_name', models.CharField(help_text='Nom du fichier en cours d upload', max_length=255)),
                ('file_size', models.IntegerField(help_text='Taille du fichier')),
                ('mime_type', models.CharField(help_text='Type MIME', max_length=100)),
                ('media_type', models.CharField(choices=[('photo', 'Photo'), ('video', 'Video')], help_text='Type de média', max_length=10)),
                ('photo_type', models.CharField(blank=True, choices=[('profile', 'Profile Photo'), ('gallery', 'Gallery Photo'), ('verification', 'Verification Photo')], help_text='Type de photo', max_length=20, null=True)),
                ('video_type', models.CharField(blank=True, choices=[('intro', 'Introduction Video'), ('gallery', 'Gallery Video')], help_text='Type de vidéo', max_length=20, null=True)),
                ('is_primary', models.BooleanField(default=False)),
                ('is_private', models.BooleanField(default=False)),
                ('status', models.CharField(choices=[('pending', 'En attente'), ('uploading', 'Upload en cours'), ('processing', 'Traitement'), ('completed', 'Terminé'), ('failed', 'Échec')], default='pending', max_length=20)),
                ('progress', models.IntegerField(default=0, help_text='Progression de l upload (0-100)')),
                ('error_message', models.TextField(blank=True, help_text='Message d erreur en cas d échec')),
                ('supabase_path', models.CharField(blank=True, help_text='Chemin dans Supabase une fois uploadé', max_length=500)),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('expires_at', models.DateTimeField(help_text='Date d expiration de la session')),
                ('profile', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='upload_sessions', to='main.unicornescortprofile')),
            ],
            options={
                'verbose_name': 'Media Upload Session',
                'verbose_name_plural': 'Media Upload Sessions',
                'db_table': 'main_mediauploadsession',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='UnicornMedia',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('media_type', models.CharField(choices=[('photo', 'Photo'), ('video', 'Video')], help_text='Type de média (photo/video)', max_length=10)),
                ('photo_type', models.CharField(blank=True, choices=[('profile', 'Profile Photo'), ('gallery', 'Gallery Photo'), ('verification', 'Verification Photo')], help_text='Type de photo', max_length=20, null=True)),
                ('video_type', models.CharField(blank=True, choices=[('intro', 'Introduction Video'), ('gallery', 'Gallery Video')], help_text='Type de vidéo', max_length=20, null=True)),
                ('supabase_path', models.CharField(help_text='Chemin du fichier dans Supabase Storage', max_length=500)),
                ('supabase_url', models.URLField(help_text='URL publique du fichier Supabase', max_length=500)),
                ('file_name', models.CharField(help_text='Nom original du fichier', max_length=255)),
                ('file_size', models.IntegerField(help_text='Taille du fichier en bytes')),
                ('mime_type', models.CharField(help_text='Type MIME du fichier', max_length=100)),
                ('width', models.IntegerField(blank=True, help_text='Largeur en pixels', null=True)),
                ('height', models.IntegerField(blank=True, help_text='Hauteur en pixels', null=True)),
                ('duration', models.IntegerField(blank=True, help_text='Durée en secondes', null=True)),
                ('is_primary', models.BooleanField(default=False, help_text='Photo principale du profil')),
                ('is_private', models.BooleanField(default=False, help_text='Média privé (visible uniquement pour les clients VIP)')),
                ('is_verified', models.BooleanField(default=False, help_text='Média vérifié par l administration')),
                ('is_active', models.BooleanField(default=True, help_text='Média actif et visible')),
                ('display_order', models.IntegerField(default=0, help_text='Ordre d affichage dans la galerie')),
                ('title', models.CharField(blank=True, help_text='Titre du média', max_length=200)),
                ('description', models.TextField(blank=True, help_text='Description du média')),
                ('tags', models.JSONField(blank=True, default=list, help_text='Tags associés au média')),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now, help_text='Date de création')),
                ('updated_at', models.DateTimeField(auto_now=True, help_text='Date de dernière modification')),
                ('profile', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='media_files', to='main.unicornescortprofile')),
                ('uploaded_by', models.ForeignKey(help_text='Utilisateur qui a uploadé le média', on_delete=django.db.models.deletion.CASCADE, to='auth.user')),
            ],
            options={
                'verbose_name': 'Unicorn Media',
                'verbose_name_plural': 'Unicorn Media',
                'db_table': 'main_unicornmedia',
                'ordering': ['display_order', '-created_at'],
            },
        ),
        migrations.AddIndex(
            model_name='unicornmedia',
            index=models.Index(fields=['profile', 'media_type'], name='main_unicor_profile_fdfb2c_idx'),
        ),
        migrations.AddIndex(
            model_name='unicornmedia',
            index=models.Index(fields=['profile', 'is_primary'], name='main_unicor_profile_9fed1b_idx'),
        ),
        migrations.AddIndex(
            model_name='unicornmedia',
            index=models.Index(fields=['profile', 'is_active'], name='main_unicor_profile_26ae6a_idx'),
        ),
        migrations.AddIndex(
            model_name='unicornmedia',
            index=models.Index(fields=['media_type', 'photo_type'], name='main_unicor_media_t_8ba7a5_idx'),
        ),
        migrations.AddIndex(
            model_name='unicornmedia',
            index=models.Index(fields=['media_type', 'video_type'], name='main_unicor_media_t_abda01_idx'),
        ),
    ]
