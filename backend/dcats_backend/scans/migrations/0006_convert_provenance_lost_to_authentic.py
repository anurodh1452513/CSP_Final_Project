# Generated migration to convert AUTHENTIC_PROVENANCE_LOST to AUTHENTIC

from django.db import migrations


def convert_verdicts(apps, schema_editor):
    """Convert all AUTHENTIC_PROVENANCE_LOST values to AUTHENTIC"""
    Scan = apps.get_model('scans', 'Scan')
    
    # Convert status field
    Scan.objects.filter(status='AUTHENTIC_PROVENANCE_LOST').update(status='AUTHENTIC')
    
    # Convert origin_verdict field
    Scan.objects.filter(origin_verdict='AUTHENTIC_PROVENANCE_LOST').update(origin_verdict='AUTHENTIC')
    
    # Convert verdict field
    Scan.objects.filter(verdict='AUTHENTIC_PROVENANCE_LOST').update(verdict='AUTHENTIC')
    
    # Convert tutor_verdict field
    Scan.objects.filter(tutor_verdict='AUTHENTIC_PROVENANCE_LOST').update(tutor_verdict='AUTHENTIC')
    
    # Convert tutor_color field (yellow -> green)
    Scan.objects.filter(tutor_color='yellow').update(tutor_color='green')


def reverse_verdicts(apps, schema_editor):
    """Reverse operation - this is a one-way conversion, so reverse does nothing"""
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("scans", "0005_convert_verdicts_to_binary"),
    ]

    operations = [
        migrations.RunPython(convert_verdicts, reverse_verdicts),
    ]



