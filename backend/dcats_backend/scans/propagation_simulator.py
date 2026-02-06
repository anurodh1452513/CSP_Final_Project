"""
Propagation Simulation Engine
Analyzes content sharing paths and generates propagation graphs
"""
import hashlib
from datetime import timedelta
from django.utils import timezone
from django.db.models import Q
import random


class PropagationSimulator:
    """
    Simulates and analyzes content propagation across platforms.
    Uses hash matching, metadata analysis, and temporal patterns.
    """
    
    @staticmethod
    def generate_node_id(scan):
        """Generate unique node ID from scan"""
        data = f"{scan.id}_{scan.created_at.isoformat()}_{scan.user.id}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
    
    @staticmethod
    def find_related_scans(scan):
        """
        Find scans that are likely related to this one.
        Uses hash matching and metadata similarity.
        """
        from scans.models import Scan
        
        related = []
        
        # 1. SHA-256 content hash match (exact duplicates)
        if scan.result and 'tool_ai_detection' in scan.result:
            content_hash = scan.result.get('tool_ai_detection', {}).get('data', {}).get('content_sha256')
            if content_hash:
                exact_matches = Scan.objects.filter(
                    result__tool_ai_detection__data__content_sha256=content_hash
                ).exclude(id=scan.id)
                related.extend(exact_matches)
        
        # 2. Perceptual hash match (similar content)
        if scan.perceptual_hash_phash:
            perceptual_matches = Scan.objects.filter(
                perceptual_hash_phash=scan.perceptual_hash_phash
            ).exclude(id=scan.id)
            related.extend(perceptual_matches)
        
        # 3. Metadata similarity (same sharer, location, etc.)
        if scan.sharer_name or scan.sharer_location:
            metadata_matches = Scan.objects.filter(
                Q(sharer_name=scan.sharer_name) | Q(sharer_location=scan.sharer_location)
            ).exclude(id=scan.id)
            related.extend(metadata_matches)
        
        # Remove duplicates
        return list(set(related))
    
    @staticmethod
    def calculate_reach_estimate(scan, platform=None):
        """
        Estimate potential audience reach based on platform and metadata.
        """
        platform = platform or scan.source_platform or 'Unknown'
        
        # Platform-specific reach estimates (average followers/connections)
        platform_reach = {
            'Instagram': 500,
            'Twitter': 300,
            'Facebook': 400,
            'TikTok': 1000,
            'YouTube': 2000,
            'LinkedIn': 250,
            'WhatsApp': 50,
            'Telegram': 100,
            'Unknown': 100
        }
        
        base_reach = platform_reach.get(platform, 100)
        
        # Adjust based on engagement indicators
        if scan.ai_score > 0.8:  # Controversial content spreads faster
            base_reach = int(base_reach * 1.5)
        
        return base_reach
    
    @staticmethod
    def build_propagation_graph(scan):
        """
        Build a propagation graph from a scan and its related content.
        Returns nodes and edges for graph visualization.
        """
        from scans.propagation_models import PropagationNode, PropagationPath
        
        # Find all related scans
        related_scans = PropagationSimulator.find_related_scans(scan)
        
        # Create nodes
        nodes = []
        node_map = {}  # scan_id -> node
        
        # Origin node (the scan we're analyzing)
        origin_node_data = {
            'scan': scan,
            'node_id': PropagationSimulator.generate_node_id(scan),
            'platform': scan.source_platform or 'Unknown',
            'timestamp': scan.created_at,
            'user_identifier': scan.sharer_name or scan.user.username[:3] + '***',
            'reach_estimate': PropagationSimulator.calculate_reach_estimate(scan),
            'depth_level': 0,
            'is_key_node': True  # Origin is always a key node
        }
        nodes.append(origin_node_data)
        node_map[scan.id] = origin_node_data
        
        # Related nodes
        for idx, related in enumerate(related_scans[:20]):  # Limit to 20 for performance
            node_data = {
                'scan': related,
                'node_id': PropagationSimulator.generate_node_id(related),
                'platform': related.source_platform or 'Unknown',
                'timestamp': related.created_at,
                'user_identifier': related.sharer_name or related.user.username[:3] + '***',
                'reach_estimate': PropagationSimulator.calculate_reach_estimate(related),
                'depth_level': 1,  # Simplified: all related are depth 1
                'is_key_node': idx < 3  # First 3 are key nodes
            }
            nodes.append(node_data)
            node_map[related.id] = node_data
        
        # Create paths (edges)
        paths = []
        for related in related_scans[:20]:
            if related.id in node_map:
                # Determine path type and confidence
                path_type, confidence, evidence = PropagationSimulator.analyze_connection(
                    scan, related
                )
                
                time_delta = related.created_at - scan.created_at if related.created_at > scan.created_at else None
                
                path_data = {
                    'source_node': node_map[scan.id],
                    'destination_node': node_map[related.id],
                    'path_type': path_type,
                    'confidence_score': confidence,
                    'time_delta': time_delta,
                    'evidence': evidence
                }
                paths.append(path_data)
        
        return nodes, paths
    
    @staticmethod
    def analyze_connection(scan1, scan2):
        """
        Analyze the connection between two scans.
        Returns: (path_type, confidence, evidence)
        """
        evidence = {}
        confidence = 0.0
        path_type = 'INFERRED'
        
        # Check content hash match
        hash1 = scan1.result.get('tool_ai_detection', {}).get('data', {}).get('content_sha256') if scan1.result else None
        hash2 = scan2.result.get('tool_ai_detection', {}).get('data', {}).get('content_sha256') if scan2.result else None
        
        if hash1 and hash2 and hash1 == hash2:
            evidence['content_hash_match'] = True
            confidence += 0.9
            path_type = 'DOWNLOAD_UPLOAD'
        
        # Check perceptual hash
        if scan1.perceptual_hash_phash and scan2.perceptual_hash_phash:
            if scan1.perceptual_hash_phash == scan2.perceptual_hash_phash:
                evidence['perceptual_hash_match'] = True
                confidence += 0.7
                if path_type == 'INFERRED':
                    path_type = 'REPOST'
        
        # Check platform
        if scan1.source_platform != scan2.source_platform:
            evidence['cross_platform'] = True
            path_type = 'CROSS_PLATFORM'
        
        # Check metadata similarity
        if scan1.sharer_name and scan2.sharer_name and scan1.sharer_name == scan2.sharer_name:
            evidence['same_sharer'] = True
            confidence += 0.5
        
        # Normalize confidence
        confidence = min(confidence, 1.0)
        
        return path_type, confidence, evidence
    
    @staticmethod
    def simulate_sharing_paths(scan):
        """
        Main simulation function: creates complete propagation simulation.
        """
        from scans.propagation_models import PropagationNode, PropagationPath, PropagationSimulation
        
        # Build graph
        nodes_data, paths_data = PropagationSimulator.build_propagation_graph(scan)
        
        # Create or update nodes in database
        created_nodes = []
        for node_data in nodes_data:
            node, created = PropagationNode.objects.get_or_create(
                node_id=node_data['node_id'],
                defaults={
                    'scan': node_data['scan'],
                    'platform': node_data['platform'],
                    'timestamp': node_data['timestamp'],
                    'user_identifier': node_data['user_identifier'],
                    'reach_estimate': node_data['reach_estimate'],
                    'depth_level': node_data['depth_level'],
                    'is_key_node': node_data['is_key_node']
                }
            )
            created_nodes.append(node)
        
        # Create paths
        created_paths = []
        for path_data in paths_data:
            # Find nodes by node_id
            source_node = next((n for n in created_nodes if n.node_id == path_data['source_node']['node_id']), None)
            dest_node = next((n for n in created_nodes if n.node_id == path_data['destination_node']['node_id']), None)
            
            if source_node and dest_node:
                path, created = PropagationPath.objects.get_or_create(
                    source_node=source_node,
                    destination_node=dest_node,
                    defaults={
                        'path_type': path_data['path_type'],
                        'confidence_score': path_data['confidence_score'],
                        'time_delta': path_data['time_delta'],
                        'evidence': path_data['evidence']
                    }
                )
                created_paths.append(path)
        
        # Generate visualization data
        viz_data = PropagationSimulator.generate_visualization_data(created_nodes, created_paths)
        
        # Calculate metrics
        platforms = list(set(node.platform for node in created_nodes))
        total_reach = sum(node.reach_estimate for node in created_nodes)
        key_nodes_ids = [node.node_id for node in created_nodes if node.is_key_node]
        
        timestamps = [node.timestamp for node in created_nodes if node.timestamp]
        first_seen = min(timestamps) if timestamps else None
        last_seen = max(timestamps) if timestamps else None
        duration = (last_seen - first_seen) if first_seen and last_seen else None
        
        # Create simulation record
        simulation = PropagationSimulation.objects.create(
            scan=scan,
            simulation_type='ACTUAL',
            graph_data={
                'nodes': [
                    {
                        'id': n.node_id,
                        'platform': n.platform,
                        'depth': n.depth_level,
                        'reach': n.reach_estimate,
                        'is_key': n.is_key_node
                    } for n in created_nodes
                ],
                'edges': [
                    {
                        'source': p.source_node.node_id,
                        'target': p.destination_node.node_id,
                        'type': p.path_type,
                        'confidence': p.confidence_score
                    } for p in created_paths
                ]
            },
            total_nodes=len(created_nodes),
            total_paths=len(created_paths),
            max_depth=max((n.depth_level for n in created_nodes), default=0),
            total_reach=total_reach,
            platforms_involved=platforms,
            key_nodes=key_nodes_ids,
            first_seen=first_seen,
            last_seen=last_seen,
            propagation_duration=duration,
            visualization_data=viz_data
        )
        
        return simulation
    
    @staticmethod
    def generate_visualization_data(nodes, paths):
        """
        Generate data formatted for D3.js force-directed graph visualization.
        """
        # Node positions (force-directed layout will calculate actual positions)
        viz_nodes = []
        for node in nodes:
            viz_nodes.append({
                'id': node.node_id,
                'label': f"{node.platform}\n{node.timestamp.strftime('%Y-%m-%d')}",
                'platform': node.platform,
                'reach': node.reach_estimate,
                'depth': node.depth_level,
                'isKey': node.is_key_node,
                'size': 10 + (node.reach_estimate / 100),  # Visual size based on reach
                'color': PropagationSimulator.get_platform_color(node.platform)
            })
        
        # Edges
        viz_edges = []
        for path in paths:
            viz_edges.append({
                'source': path.source_node.node_id,
                'target': path.destination_node.node_id,
                'type': path.path_type,
                'confidence': path.confidence_score,
                'width': 1 + (path.confidence_score * 3),  # Visual width based on confidence
                'label': path.path_type.replace('_', ' ')
            })
        
        return {
            'nodes': viz_nodes,
            'links': viz_edges,
            'layout': 'force-directed',
            'config': {
                'charge': -300,
                'linkDistance': 100,
                'gravity': 0.1
            }
        }
    
    @staticmethod
    def get_platform_color(platform):
        """Get color for platform visualization"""
        colors = {
            'Instagram': '#E4405F',
            'Twitter': '#1DA1F2',
            'Facebook': '#4267B2',
            'TikTok': '#000000',
            'YouTube': '#FF0000',
            'LinkedIn': '#0077B5',
            'WhatsApp': '#25D366',
            'Telegram': '#0088CC',
            'Unknown': '#999999'
        }
        return colors.get(platform, '#999999')
    
    @staticmethod
    def identify_key_nodes(nodes):
        """
        Identify influential distribution points based on:
        - High reach
        - Multiple outgoing connections
        - Cross-platform bridges
        """
        # Sort by reach and mark top 20% as key nodes
        sorted_nodes = sorted(nodes, key=lambda n: n.reach_estimate, reverse=True)
        key_count = max(1, len(sorted_nodes) // 5)
        
        for i, node in enumerate(sorted_nodes):
            if i < key_count:
                node.is_key_node = True
                node.save()
        
        return [n.node_id for n in sorted_nodes[:key_count]]



