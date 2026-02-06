"""
Maltego Integration Module for Entity Relationship Mapping

Generates graph data for visualizing relationships between:
- Domains
- IP addresses
- Social media accounts
- Content instances
- Servers/Infrastructure
"""

import json
from collections import defaultdict


class MaltegoGraph:
    """Generate entity relationship graphs for OSINT investigations"""
    
    def __init__(self):
        self.nodes = []
        self.edges = []
        self.node_id_counter = 0
    
    def add_node(self, node_type, label, properties=None):
        """
        Add a node to the graph
        
        Args:
            node_type: Type of entity (domain, ip, account, content, server)
            label: Display label for the node
            properties: Additional properties dict
            
        Returns:
            str: Node ID
        """
        node_id = f"{node_type}_{self.node_id_counter}"
        self.node_id_counter += 1
        
        node = {
            'id': node_id,
            'type': node_type,
            'label': label,
            'properties': properties or {}
        }
        
        self.nodes.append(node)
        return node_id
    
    def add_edge(self, source_id, target_id, relationship, properties=None):
        """
        Add an edge between two nodes
        
        Args:
            source_id: Source node ID
            target_id: Target node ID
            relationship: Type of relationship (hosts, owns, shares, links_to)
            properties: Additional properties dict
        """
        edge = {
            'source': source_id,
            'target': target_id,
            'relationship': relationship,
            'properties': properties or {}
        }
        
        self.edges.append(edge)
    
    def to_dict(self):
        """Export graph as dictionary"""
        return {
            'nodes': self.nodes,
            'edges': self.edges,
            'metadata': {
                'node_count': len(self.nodes),
                'edge_count': len(self.edges)
            }
        }
    
    def to_json(self):
        """Export graph as JSON string"""
        return json.dumps(self.to_dict(), indent=2)


class EntityMapper:
    """Map entities and relationships from OSINT data"""
    
    @staticmethod
    def map_from_scan_results(scan_data, url=None):
        """
        Generate entity graph from scan results
        
        Args:
            scan_data: Complete scan result dictionary
            url: Optional URL being analyzed
            
        Returns:
            dict: Graph data
        """
        graph = MaltegoGraph()
        
        # Central content node
        content_id = graph.add_node(
            'content',
            scan_data.get('scan_title', 'Unknown Content'),
            {
                'status': scan_data.get('status', 'PENDING'),
                'ai_score': scan_data.get('ai_score', 0.0),
                'file_type': scan_data.get('file_type', 'unknown')
            }
        )
        
        # Extract domain/URL information
        # Predefine domain_id so it's always bound for static analysis
        domain_id = None
        
        if url:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            domain = parsed.netloc

            if domain:
                domain_id = graph.add_node(
                    'domain',
                    domain,
                    {'url': url}
                )
                graph.add_edge(content_id, domain_id, 'hosted_on')
                
                # Add WHOIS data if available
                osint_forensics = scan_data.get('scan_metadata', {}).get('osint_forensics', {})
                domain_intel = osint_forensics.get('domain_intelligence', {})
                whois_data = domain_intel.get('whois', {})
                
                if whois_data and isinstance(whois_data, dict):
                    # Extract registrar
                    registrar = whois_data.get('registrar', whois_data.get('Registrar'))
                    if registrar:
                        registrar_id = graph.add_node(
                            'organization',
                            registrar,
                            {'type': 'registrar'}
                        )
                        graph.add_edge(domain_id, registrar_id, 'registered_with')
                    
                    # Extract name servers
                    name_servers = whois_data.get('name_servers', whois_data.get('Name Server', []))
                    if isinstance(name_servers, list):
                        for ns in name_servers[:3]:  # Limit to 3
                            ns_id = graph.add_node('server', str(ns), {'type': 'nameserver'})
                            graph.add_edge(domain_id, ns_id, 'uses_nameserver')
        
        # Extract platform/social media information
        source_attr = scan_data.get('source_attribution', {})
        platform = source_attr.get('platform') or source_attr.get('origin_platform')
        shared_by = source_attr.get('shared_by')
        
        if platform and platform != 'Other':
            platform_id = graph.add_node(
                'platform',
                platform,
                {'type': 'social_media'}
            )
            graph.add_edge(content_id, platform_id, 'published_on')
            
            if shared_by and shared_by != 'Unknown User':
                account_id = graph.add_node(
                    'account',
                    shared_by,
                    {'platform': platform}
                )
                graph.add_edge(account_id, content_id, 'shared')
                graph.add_edge(account_id, platform_id, 'account_on')
        
        # Extract metadata extracted information (for URLs)
        tracing = scan_data.get('result', {}).get('tool_platform_tracing', {}).get('data', {})
        metadata_extracted = tracing.get('metadata_extracted', {})
        
        if metadata_extracted:
            author = metadata_extracted.get('author')
            publisher = metadata_extracted.get('publisher')
            
            if author and author != shared_by:
                author_id = graph.add_node(
                    'account',
                    author,
                    {'role': 'author'}
                )
                graph.add_edge(author_id, content_id, 'authored')
            
            if publisher:
                publisher_id = graph.add_node(
                    'organization',
                    publisher,
                    {'type': 'publisher'}
                )
                graph.add_edge(content_id, publisher_id, 'published_by')
        
        # Extract IP/Server information from Shodan
        shodan_data = scan_data.get('scan_metadata', {}).get('osint_forensics', {}).get('domain_intelligence', {}).get('shodan', {})
        if isinstance(shodan_data, dict) and shodan_data.get('ip_str'):
            ip = shodan_data.get('ip_str')
            ip_id = graph.add_node(
                'ip',
                ip,
                {
                    'country': shodan_data.get('country_name'),
                    'org': shodan_data.get('org'),
                    'isp': shodan_data.get('isp')
                }
            )
            
            if url and domain_id:
                graph.add_edge(domain_id, ip_id, 'resolves_to')
            else:
                graph.add_edge(content_id, ip_id, 'hosted_on_ip')
            
            # Add organization if available
            org = shodan_data.get('org')
            if org:
                org_id = graph.add_node(
                    'organization',
                    org,
                    {'type': 'hosting_provider'}
                )
                graph.add_edge(ip_id, org_id, 'owned_by')
        
        return graph.to_dict()
    
    @staticmethod
    def map_propagation_network(content_id, propagation_data):
        """
        Map content propagation across platforms
        
        Args:
            content_id: Central content identifier
            propagation_data: Propagation tracking data
            
        Returns:
            dict: Propagation graph
        """
        graph = MaltegoGraph()
        
        # Central content
        content_node_id = graph.add_node(
            'content',
            f"Content #{content_id}",
            {'id': content_id}
        )
        
        # Add distribution nodes
        distribution_nodes = propagation_data.get('distribution_nodes', [])
        for node in distribution_nodes:
            platform = node.get('platform', 'Unknown')
            account = node.get('account', 'Unknown')
            timestamp = node.get('timestamp', 'Unknown')
            
            node_id = graph.add_node(
                'reshare',
                f"{platform}: {account}",
                {
                    'platform': platform,
                    'account': account,
                    'timestamp': timestamp
                }
            )
            graph.add_edge(content_node_id, node_id, 'reshared_to')
        
        return graph.to_dict()


def generate_investigation_graph(scan_results, url=None):
    """
    Main entry point for generating investigation graphs
    
    Args:
        scan_results: Complete scan result data
        url: Optional URL being analyzed
        
    Returns:
        dict: Complete graph data for visualization
    """
    try:
        graph_data = EntityMapper.map_from_scan_results(scan_results, url)
        
        return {
            'status': 'success',
            'graph': graph_data,
            'message': 'Entity relationship graph generated'
        }
    except Exception as e:
        return {
            'status': 'error',
            'message': f'Graph generation error: {str(e)}'
        }


# ==========================================
# OSINT STUB FUNCTIONS (Academic Prototype)
# ==========================================

def get_domain_info(domain):
    """
    OSINT Stub: Maltego Domain Information
    This function simulates domain entity relationship mapping.
    Real implementation requires Maltego Enterprise license.
    
    Args:
        domain: Domain name to investigate
        
    Returns:
        dict: Domain information with entities and relationships
    """
    return {
        "domain": domain,
        "entities_found": [],
        "relationships": [],
        "status": "stub",
        "note": "Maltego API requires enterprise license - not included in academic prototype"
    }



