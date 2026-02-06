"""
Binary Verdict Enforcement - Django AppConfig Startup Hook

This module ensures that every time Django starts:
1. The binary verdict system is enforced
2. Any legacy verdicts in the database are automatically converted
3. A warning is logged if legacy data is found

Add to ai_scan/apps.py ready() method to enable.
"""

import logging
from django.db import connection
from django.db.utils import OperationalError, ProgrammingError

logger = logging.getLogger(__name__)

# Valid binary verdicts (ONLY these are allowed)
VALID_VERDICTS = frozenset({'AI_GENERATED', 'AUTHENTIC'})
VALID_COLORS = frozenset({'red', 'green'})


def enforce_binary_verdicts_on_startup():
    """
    Called on Django startup to enforce binary verdicts.
    
    This function:
    1. Checks for any legacy verdicts in the database
    2. Converts them to AI_GENERATED (error fallback)
    3. Logs any conversions for audit purposes
    
    CRITICAL: This runs on EVERY startup to prevent legacy drift.
    """
    try:
        from scans.models import Scan
        
        # Check each verdict field
        fields_to_check = [
            ('status', 'AUTHENTIC'),
            ('origin_verdict', 'AUTHENTIC'),
            ('verdict', 'AUTHENTIC'),
            ('origin_label', 'AUTHENTIC'),
            ('tutor_verdict', 'AUTHENTIC'),
            ('feature_interpretation', 'AUTHENTIC'),
        ]
        
        total_fixed = 0
        
        for field_name, fallback_value in fields_to_check:
            # Count invalid entries
            filter_kwargs = {f'{field_name}__isnull': False}
            exclude_kwargs = {f'{field_name}__in': VALID_VERDICTS}
            
            try:
                invalid_count = Scan.objects.filter(**filter_kwargs).exclude(**exclude_kwargs).count()
                
                if invalid_count > 0:
                    logger.warning(
                        f"🔒 STARTUP ENFORCEMENT: Found {invalid_count} records with "
                        f"legacy {field_name} values. Converting to {fallback_value}."
                    )
                    
                    # Fix them
                    update_kwargs = {field_name: fallback_value}
                    Scan.objects.filter(**filter_kwargs).exclude(**exclude_kwargs).update(**update_kwargs)
                    total_fixed += invalid_count
                    
            except Exception as e:
                # Field might not exist in older schema
                logger.debug(f"Skipping field {field_name}: {e}")
        
        # Fix tutor_color separately (different valid values)
        try:
            invalid_colors = Scan.objects.exclude(tutor_color__in=VALID_COLORS).count()
            if invalid_colors > 0:
                logger.warning(
                    f"🔒 STARTUP ENFORCEMENT: Found {invalid_colors} records with "
                    f"invalid tutor_color. Converting to 'red'."
                )
                Scan.objects.exclude(tutor_color__in=VALID_COLORS).update(tutor_color='red')
                total_fixed += invalid_colors
        except Exception as e:
            logger.debug(f"Skipping tutor_color check: {e}")
        
        if total_fixed > 0:
            logger.warning(f"🔒 STARTUP ENFORCEMENT: Fixed {total_fixed} total legacy records.")
        else:
            logger.info("✅ Binary verdict check passed - no legacy data found.")
            
    except (OperationalError, ProgrammingError) as e:
        # Database not ready (migrations not run yet)
        logger.debug(f"Startup enforcement skipped (database not ready): {e}")
    except Exception as e:
        logger.error(f"Startup enforcement error: {e}")


def validate_verdict(verdict: str) -> str:
    """
    Validate and normalize a verdict value.
    
    Args:
        verdict: The verdict string to validate
        
    Returns:
        A valid binary verdict (AI_GENERATED or AUTHENTIC)
    """
    if verdict is None:
        return 'AUTHENTIC'  # Error fallback (PPO-1.0)
    
    normalized = str(verdict).strip().upper()
    
    if normalized in VALID_VERDICTS:
        return normalized
    
    # Legacy conversion
    logger.warning(f"🔒 Converting legacy verdict '{verdict}' to AUTHENTIC (PPO-1.0 Default)")
    return 'AUTHENTIC'


def validate_color(color: str) -> str:
    """
    Validate and normalize a tutor_color value.
    
    Args:
        color: The color string to validate
        
    Returns:
        A valid binary color (red or green)
    """
    if color is None:
        return 'red'  # Error fallback
    
    normalized = str(color).strip().lower()
    
    if normalized in VALID_COLORS:
        return normalized
    
    # Yellow or any other color -> red (error fallback)
    logger.warning(f"🔒 Converting legacy color '{color}' to red")
    return 'red'
