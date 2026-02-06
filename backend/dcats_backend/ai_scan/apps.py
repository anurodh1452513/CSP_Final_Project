from django.apps import AppConfig
import logging
import threading

logger = logging.getLogger(__name__)

# Flag to ensure enforcement only runs once per server instance
_enforcement_executed = False
_enforcement_lock = threading.Lock()


class AiScanConfig(AppConfig):
    name = "ai_scan"
    
    def ready(self):
        """
        Called when Django app is fully loaded.
        
        CRITICAL: This runs startup enforcement to ensure binary verdicts
        are maintained in the database. Any legacy verdicts are automatically
        converted to AI_GENERATED (error fallback).
        
        Enforcement runs:
        1. On every server start (deferred to first request)
        2. After any migration
        """
        global _enforcement_executed
        
        # Import here to avoid circular imports
        try:
            import sys
            
            # Skip during migrations
            if 'migrate' in sys.argv or 'makemigrations' in sys.argv:
                return
            
            # Register signal for post-migrate enforcement
            from django.db.models.signals import post_migrate
            from django.dispatch import receiver
            
            @receiver(post_migrate)
            def enforce_after_migrate(sender, **kwargs):
                """Run enforcement after migrations complete."""
                if sender.name == 'scans':
                    from ai_scan.startup_enforcement import enforce_binary_verdicts_on_startup
                    logger.info("🔒 Running binary verdict enforcement after migration...")
                    enforce_binary_verdicts_on_startup()
                    logger.info("✅ Post-migration enforcement complete.")
            
            # Register for first request enforcement (catches restarts without migrations)
            from django.core.signals import request_started
            
            @receiver(request_started)
            def enforce_on_first_request(sender, **kwargs):
                """Run enforcement on first request after server start."""
                global _enforcement_executed
                
                with _enforcement_lock:
                    if _enforcement_executed:
                        return
                    _enforcement_executed = True
                
                try:
                    from ai_scan.startup_enforcement import enforce_binary_verdicts_on_startup
                    logger.info("🔒 First request - running binary verdict enforcement...")
                    enforce_binary_verdicts_on_startup()
                    logger.info("✅ Startup enforcement complete.")
                except Exception as e:
                    logger.warning(f"Startup enforcement error: {e}")
            
            logger.info("🔒 Binary verdict startup enforcement registered (will run on first request).")
            
        except ImportError as e:
            logger.debug(f"Startup enforcement not available: {e}")
        except Exception as e:
            logger.warning(f"Startup enforcement registration skipped: {e}")



