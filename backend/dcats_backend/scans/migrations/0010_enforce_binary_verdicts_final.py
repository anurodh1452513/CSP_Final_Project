"""
FINAL Binary Verdict Enforcement Migration

This migration PERMANENTLY fixes ALL legacy verdict issues:
1. Cleans ALL verdict/status fields to binary only (AI_GENERATED or AUTHENTIC)
2. Fixes tutor_color to binary only (red or green - NO yellow)
3. Ensures origin_label is binary

Run after all previous migrations.
"""

from django.db import migrations, models

def enforce_binary_verdicts(apps, schema_editor):
    """
    Force ALL records to binary verdicts.
    
    VALID VALUES ONLY:
    - Verdicts: AI_GENERATED or AUTHENTIC
    - Colors: red or green (NO yellow)
    """
    Scan = apps.get_model('scans', 'Scan')
    
    VALID_VERDICTS = {'AI_GENERATED', 'AUTHENTIC'}
    VALID_COLORS = {'red', 'green'}
    
    # === PHASE 1: Fix verdict/status fields ===
    invalid_status = Scan.objects.exclude(status__in=VALID_VERDICTS).count()
    invalid_origin_verdict = Scan.objects.exclude(origin_verdict__in=VALID_VERDICTS).count()
    invalid_verdict = Scan.objects.exclude(verdict__in=VALID_VERDICTS).count()
    invalid_origin_label = Scan.objects.exclude(origin_label__in=VALID_VERDICTS).count()
    invalid_tutor_verdict = Scan.objects.exclude(tutor_verdict__in=VALID_VERDICTS).count()
    invalid_tutor_color = Scan.objects.exclude(tutor_color__in=VALID_COLORS).count()
    invalid_feature_interp = Scan.objects.exclude(feature_interpretation__in=VALID_VERDICTS).count()
    
    print("\n" + "="*60)
    print("🔒 FINAL BINARY VERDICT ENFORCEMENT")
    print("="*60)
    print(f"  Invalid status: {invalid_status}")
    print(f"  Invalid origin_verdict: {invalid_origin_verdict}")
    print(f"  Invalid verdict: {invalid_verdict}")
    print(f"  Invalid origin_label: {invalid_origin_label}")
    print(f"  Invalid tutor_verdict: {invalid_tutor_verdict}")
    print(f"  Invalid tutor_color: {invalid_tutor_color}")
    print(f"  Invalid feature_interpretation: {invalid_feature_interp}")
    print("="*60)
    
    # Fix all non-binary verdicts -> AI_GENERATED (safe error fallback)
    Scan.objects.exclude(status__in=VALID_VERDICTS).update(status='AI_GENERATED')
    Scan.objects.exclude(origin_verdict__in=VALID_VERDICTS).update(origin_verdict='AI_GENERATED')
    Scan.objects.exclude(verdict__in=VALID_VERDICTS).update(verdict='AI_GENERATED')
    Scan.objects.exclude(origin_label__in=VALID_VERDICTS).update(origin_label='AI_GENERATED')
    Scan.objects.exclude(tutor_verdict__in=VALID_VERDICTS).update(tutor_verdict='AI_GENERATED')
    Scan.objects.exclude(feature_interpretation__in=VALID_VERDICTS).update(feature_interpretation='AI_GENERATED')
    
    # Fix all non-binary colors -> red (matches AI_GENERATED fallback)
    Scan.objects.exclude(tutor_color__in=VALID_COLORS).update(tutor_color='red')
    
    print("✅ ALL records converted to binary verdicts!")
    print("✅ ALL tutor_color converted to binary (red/green)!")
    print("="*60 + "\n")


def reverse_migration(apps, schema_editor):
    """Cannot reverse - legacy values destroyed."""
    pass


class Migration(migrations.Migration):
    
    dependencies = [
        ('scans', '0009_scan_hash_distances_scan_hash_match_confidence_and_more'),
    ]
    
    operations = [
        # 1. Run data cleanup
        migrations.RunPython(enforce_binary_verdicts, reverse_migration),
        
        # 2. Fix the tutor_color field definition (remove yellow option, fix default)
        migrations.AlterField(
            model_name='scan',
            name='tutor_color',
            field=models.CharField(
                max_length=10,
                choices=[('red', 'Red'), ('green', 'Green')],
                default='green',  # FIXED from yellow
                help_text='Color code: red=AI_GENERATED, green=AUTHENTIC (binary system only)'
            ),
        ),
        
        # 3. Ensure origin_label has correct default
        migrations.AlterField(
            model_name='scan',
            name='origin_label',
            field=models.CharField(default='AUTHENTIC', max_length=32),
        ),
        
        # 4. Ensure verdict has correct default
        migrations.AlterField(
            model_name='scan',
            name='verdict',
            field=models.CharField(default='AUTHENTIC', max_length=32),
        ),
        
        # 5. Ensure feature_interpretation only allows binary choices
        migrations.AlterField(
            model_name='scan',
            name='feature_interpretation',
            field=models.CharField(
                max_length=30,
                default='AUTHENTIC',
                choices=[('AUTHENTIC', 'Authentic'), ('AI_GENERATED', 'AI Generated')]
            ),
        ),
        
        # 6. Ensure detection_confidence doesn't have INCONCLUSIVE
        migrations.AlterField(
            model_name='scan',
            name='detection_confidence',
            field=models.CharField(
                max_length=30,
                default='MEDIUM',
                choices=[('HIGH', 'High'), ('MEDIUM', 'Medium'), ('LOW', 'Low')]
            ),
        ),
    ]
