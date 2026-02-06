from django.contrib import admin
from .models import Scan, SystemLog, SystemSettings, ForensicEvent, VerdictOverride
from .propagation_models import PropagationNode, PropagationPath, PropagationSimulation


@admin.register(Scan)
class ScanAdmin(admin.ModelAdmin):
    list_display = ('id', 'scan_title', 'user', 'status', 'ai_score', 'source_platform', 'created_at')
    list_filter = ('status', 'source_platform', 'scan_type', 'created_at')
    search_fields = ('scan_title', 'user__username', 'sharer_name')
    readonly_fields = ('created_at', 'ai_score', 'result')
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'scan_title', 'file', 'scan_type', 'target_url')
        }),
        ('Analysis Results', {
            'fields': ('status', 'ai_score', 'neural_confidence', 'manipulation_indicators', 'result')
        }),
        ('Forensic Signal Intelligence', {
            'fields': (
                'has_camera_metadata', 'has_cryptographic_proof', 'is_screenshot',
                'is_social_reupload', 'is_downloaded_or_renamed', 
                'ai_structural_signals', 'attribution_hint'
            ),
            'description': 'Intrinsic and extrinsic forensic indicators captured during analysis.'
        }),
        ('Source Information', {
            'fields': ('source_platform', 'sharer_name', 'sharer_location', 'source_attribution')
        }),
        ('Metadata', {
            'fields': ('scan_metadata', 'file_type'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(SystemLog)
class SystemLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'action', 'user', 'level', 'ip_address', 'timestamp')
    list_filter = ('level', 'timestamp')
    search_fields = ('action', 'details', 'user__username')
    readonly_fields = ('timestamp', 'previous_hash', 'current_hash')
    date_hierarchy = 'timestamp'
    
    fieldsets = (
        ('Log Information', {
            'fields': ('user', 'action', 'details', 'level', 'ip_address')
        }),
        ('Forensic Integrity', {
            'fields': ('previous_hash', 'current_hash'),
            'classes': ('collapse',)
        }),
        ('Timestamp', {
            'fields': ('timestamp',)
        }),
    )


@admin.register(SystemSettings)
class SystemSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        # Only allow one instance (singleton)
        return not SystemSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Prevent deletion of system settings
        return False
    
    fieldsets = (
        ('Security Settings', {
            'fields': ('enable_2fa', 'enforce_2fa_user', 'enforce_2fa_investigator', 
                      'password_reset_90_days', 'session_timeout'),
            'description': 'Configure system security and authentication policies'
        }),
        ('Performance Optimization', {
            'fields': ('ai_model_cache', 'db_optimization', 'api_rate_limiting'),
            'description': 'System performance and optimization settings'
        }),
        ('API Integration Toggles', {
            'fields': ('maltego_api', 'shodan_api', 'virustotal_api', 'exif_api', 'ai_api_enabled'),
            'description': 'Enable or disable external API integrations'
        }),
        ('API Keys & Credentials', {
            'fields': ('maltego_api_key', 'shodan_api_key', 'virustotal_api_key', 
                      'exif_api_key', 'ai_api_key', 'ipinfo_api_key'),
            'description': 'Configure API keys for external forensic services. EXIF_API_KEY enables enhanced metadata extraction. IPINFO_API_KEY enables advanced geolocation.',
            'classes': ('wide',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        # Make singleton_id readonly
        return ['singleton_id'] if obj else []


@admin.register(PropagationNode)
class PropagationNodeAdmin(admin.ModelAdmin):
    list_display = ('node_id', 'scan', 'platform', 'depth_level', 'reach_estimate', 'is_key_node', 'timestamp')
    list_filter = ('platform', 'depth_level', 'is_key_node', 'timestamp')
    search_fields = ('node_id', 'scan__scan_title', 'user_identifier')
    readonly_fields = ('created_at',)
    date_hierarchy = 'timestamp'


@admin.register(PropagationPath)
class PropagationPathAdmin(admin.ModelAdmin):
    list_display = ('source_node', 'destination_node', 'path_type', 'confidence_score', 'created_at')
    list_filter = ('path_type', 'created_at')
    search_fields = ('source_node__node_id', 'destination_node__node_id')
    readonly_fields = ('created_at',)


@admin.register(PropagationSimulation)
class PropagationSimulationAdmin(admin.ModelAdmin):
    list_display = ('id', 'scan', 'simulation_type', 'total_nodes', 'total_paths', 'total_reach', 'created_at')
    list_filter = ('simulation_type', 'created_at')
    search_fields = ('scan__scan_title',)
    readonly_fields = ('created_at', 'updated_at', 'graph_data', 'visualization_data')
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Simulation Info', {
            'fields': ('scan', 'simulation_type')
        }),
        ('Metrics', {
            'fields': ('total_nodes', 'total_paths', 'max_depth', 'total_reach', 'platforms_involved', 'key_nodes')
        }),
        ('Timeline', {
            'fields': ('first_seen', 'last_seen', 'propagation_duration')
        }),
        ('Graph Data', {
            'fields': ('graph_data', 'visualization_data'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
@admin.register(ForensicEvent)
class ForensicEventAdmin(admin.ModelAdmin):
    list_display = ('id', 'scan', 'event_type', 'created_at')
    list_filter = ('event_type', 'created_at')
    search_fields = ('scan__scan_title', 'event_type')
    readonly_fields = ('created_at',)

@admin.register(VerdictOverride)
class VerdictOverrideAdmin(admin.ModelAdmin):
    list_display = ('id', 'scan', 'overridden_by', 'previous_verdict', 'new_verdict', 'created_at')
    list_filter = ('new_verdict', 'created_at')
    search_fields = ('scan__scan_title', 'overridden_by__username', 'reason')
    readonly_fields = ('created_at',)



