"""
Database Cleanup Migration: Convert all old verdicts to AUTHENTIC

This migration ensures the database only contains binary verdicts:
- AI_GENERATED
- AUTHENTIC

All old verdicts (INCONCLUSIVE, UNVERIFIED, AUTHENTIC_PROVENANCE_LOST, etc.)
are converted to AUTHENTIC (safe default).
"""

from django.db import migrations

def cleanup_verdicts(apps, schema_editor):
    """
    Convert all non-binary verdicts to AUTHENTIC (safe default).
    
    Rules:
    - AI_GENERATED → AI_GENERATED (unchanged)
    - AUTHENTIC → AUTHENTIC (unchanged)
    - Everything else → AUTHENTIC (safe default)
    """
    Scan = apps.get_model('scans', 'Scan')
    
    # Binary verdicts (allowed)
    VALID_VERDICTS = {'AI_GENERATED', 'AUTHENTIC'}
    
    # Count affected rows
    invalid_verdicts = Scan.objects.exclude(
        status__in=VALID_VERDICTS
    ).count()
    invalid_origin = Scan.objects.exclude(
        origin_verdict__in=VALID_VERDICTS
    ).count()
    
    print(f"\n🧹 CLEANUP: Converting {invalid_verdicts} invalid status verdicts to AUTHENTIC")
    print(f"🧹 CLEANUP: Converting {invalid_origin} invalid origin_verdict verdicts to AUTHENTIC")
    
    # Convert all invalid verdicts to AUTHENTIC
    Scan.objects.exclude(
        status__in=VALID_VERDICTS
    ).update(status='AUTHENTIC')
    
    Scan.objects.exclude(
        origin_verdict__in=VALID_VERDICTS
    ).update(origin_verdict='AUTHENTIC')
    
    print(f"✅ Database cleanup complete!")
    print(f"✅ All scans now have binary verdicts only")


def reverse_cleanup(apps, schema_editor):
    """
    This migration cannot be reversed (verdicts cannot be reconstructed).
    """
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('scans', '0006_convert_provenance_lost_to_authentic'),
    ]

    operations = [
        migrations.RunPython(cleanup_verdicts, reverse_cleanup),
    ]



