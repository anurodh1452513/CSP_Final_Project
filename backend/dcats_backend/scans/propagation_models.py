"""
Propagation Data Models for Tracking Content Sharing Paths
Implements graph-based propagation tracking across platforms
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class PropagationNode(models.Model):
    """
    Represents a single node in the content propagation graph.
    Each node is a scan/share instance.
    """
    scan = models.ForeignKey(
        'scans.Scan',
        on_delete=models.CASCADE,
        related_name='propagation_nodes'
    )
    
    # Node identification
    node_id = models.CharField(max_length=64, unique=True, db_index=True, 
                               help_text="Unique identifier for this propagation node")
    
    # Platform and timing
    platform = models.CharField(max_length=50, help_text="Platform where content was shared")
    timestamp = models.DateTimeField(help_text="When this node was created/shared")
    
    # Parent relationship (for tree structure)
    parent_node = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='child_nodes',
        help_text="Parent node in propagation chain"
    )
    
    # Metadata
    user_identifier = models.CharField(max_length=255, blank=True, null=True,
                                      help_text="Anonymized user who shared (if known)")
    reach_estimate = models.IntegerField(default=0, 
                                        help_text="Estimated audience reach at this node")
    engagement_score = models.FloatField(default=0.0,
                                        help_text="Engagement metric (likes, shares, etc.)")
    
    # Graph metrics
    depth_level = models.IntegerField(default=0, help_text="Depth in propagation tree (0=origin)")
    is_key_node = models.BooleanField(default=False, 
                                     help_text="Whether this is an influential distribution point")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['timestamp']
        indexes = [
            models.Index(fields=['scan', 'timestamp']),
            models.Index(fields=['platform', 'timestamp']),
            models.Index(fields=['depth_level']),
        ]
    
    def __str__(self):
        return f"Node {self.node_id} - {self.platform} (Depth: {self.depth_level})"


class PropagationPath(models.Model):
    """
    Represents a path between two nodes in the propagation graph.
    Tracks how content flows from one node to another.
    """
    source_node = models.ForeignKey(
        PropagationNode,
        on_delete=models.CASCADE,
        related_name='outgoing_paths'
    )
    destination_node = models.ForeignKey(
        PropagationNode,
        on_delete=models.CASCADE,
        related_name='incoming_paths'
    )
    
    # Path metadata
    path_type = models.CharField(
        max_length=50,
        choices=[
            ('DIRECT_SHARE', 'Direct Share'),
            ('CROSS_PLATFORM', 'Cross-Platform'),
            ('REPOST', 'Repost/Retweet'),
            ('DOWNLOAD_UPLOAD', 'Download and Re-upload'),
            ('INFERRED', 'Inferred Connection'),
        ],
        default='INFERRED'
    )
    
    confidence_score = models.FloatField(
        default=0.5,
        help_text="Confidence that this path exists (0.0-1.0)"
    )
    
    time_delta = models.DurationField(
        null=True,
        blank=True,
        help_text="Time between source and destination"
    )
    
    # Evidence for this path
    evidence = models.JSONField(
        default=dict,
        blank=True,
        help_text="Evidence supporting this connection (hash matches, metadata, etc.)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['source_node', 'destination_node']
        indexes = [
            models.Index(fields=['source_node', 'destination_node']),
            models.Index(fields=['path_type']),
        ]
    
    def __str__(self):
        return f"{self.source_node.node_id} → {self.destination_node.node_id} ({self.path_type})"


class PropagationSimulation(models.Model):
    """
    Stores the results of a propagation simulation for a scan.
    Contains graph data, metrics, and visualization information.
    """
    scan = models.ForeignKey(
        'scans.Scan',
        on_delete=models.CASCADE,
        related_name='propagation_simulations'
    )
    
    # Simulation metadata
    simulation_type = models.CharField(
        max_length=50,
        choices=[
            ('ACTUAL', 'Actual Propagation'),
            ('PREDICTED', 'Predicted Propagation'),
            ('HYBRID', 'Hybrid (Actual + Predicted)'),
        ],
        default='ACTUAL'
    )
    
    # Graph data
    graph_data = models.JSONField(
        help_text="Complete graph structure (nodes, edges, positions)"
    )
    
    # Metrics
    total_nodes = models.IntegerField(default=0)
    total_paths = models.IntegerField(default=0)
    max_depth = models.IntegerField(default=0)
    total_reach = models.IntegerField(default=0, help_text="Cumulative estimated reach")
    platforms_involved = models.JSONField(default=list, help_text="List of platforms in propagation")
    
    # Key nodes (influential distribution points)
    key_nodes = models.JSONField(
        default=list,
        help_text="List of key node IDs with high influence"
    )
    
    # Timeline
    first_seen = models.DateTimeField(null=True, blank=True)
    last_seen = models.DateTimeField(null=True, blank=True)
    propagation_duration = models.DurationField(null=True, blank=True)
    
    # Visualization data
    visualization_data = models.JSONField(
        default=dict,
        help_text="Data formatted for visualization (D3.js, etc.)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Simulation for Scan {self.scan.id} - {self.total_nodes} nodes"



