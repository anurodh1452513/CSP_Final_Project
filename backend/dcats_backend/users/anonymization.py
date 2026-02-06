"""
User Data Anonymization Utilities for Ethical Compliance
Implements role-based data masking for sensitive information
"""


class DataAnonymizer:
    """
    Provides anonymization functions for sensitive user data.
    Anonymization level depends on the requester's role and permissions.
    """
    
    @staticmethod
    def anonymize_email(email):
        """
        Anonymize email address: user@example.com -> u***@***.com
        
        Args:
            email: Email address string
            
        Returns:
            str: Anonymized email
        """
        if not email or '@' not in email:
            return email
        
        username, domain = email.split('@', 1)
        
        # Keep first letter of username
        if len(username) > 1:
            anon_username = username[0] + '***'
        else:
            anon_username = '***'
        
        # Anonymize domain but keep TLD
        domain_parts = domain.split('.')
        if len(domain_parts) > 1:
            anon_domain = '***.' + domain_parts[-1]
        else:
            anon_domain = '***'
        
        return f"{anon_username}@{anon_domain}"
    
    @staticmethod
    def anonymize_ip(ip_address):
        """
        Anonymize IP address by masking last octet: 192.168.1.100 -> 192.168.1.xxx
        
        Args:
            ip_address: IP address string
            
        Returns:
            str: Anonymized IP
        """
        if not ip_address:
            return ip_address
        
        # Handle IPv4
        if '.' in ip_address and ':' not in ip_address:
            parts = ip_address.split('.')
            if len(parts) == 4:
                return f"{parts[0]}.{parts[1]}.{parts[2]}.xxx"
        
        # Handle IPv6 (mask last segment)
        elif ':' in ip_address:
            parts = ip_address.split(':')
            if len(parts) > 1:
                return ':'.join(parts[:-1]) + ':xxxx'
        
        return 'xxx.xxx.xxx.xxx'
    
    @staticmethod
    def anonymize_name(name):
        """
        Anonymize name to initials: John Doe -> J.D.
        
        Args:
            name: Full name string
            
        Returns:
            str: Anonymized name (initials)
        """
        if not name or not name.strip():
            return 'Anonymous'
        
        parts = name.strip().split()
        if len(parts) == 0:
            return 'Anonymous'
        elif len(parts) == 1:
            return parts[0][0].upper() + '.'
        else:
            # First and last name initials
            return f"{parts[0][0].upper()}.{parts[-1][0].upper()}."
    
    @staticmethod
    def anonymize_location(location):
        """
        Anonymize location to city/country level: 123 Main St, Springfield, IL -> Springfield, IL
        
        Args:
            location: Location string
            
        Returns:
            str: Anonymized location
        """
        if not location or not location.strip():
            return 'Location Undisclosed'
        
        # Simple heuristic: keep last 2 comma-separated parts (usually city, state/country)
        parts = [p.strip() for p in location.split(',')]
        if len(parts) >= 2:
            return ', '.join(parts[-2:])
        elif len(parts) == 1:
            return parts[0]
        
        return 'Location Undisclosed'
    
    @staticmethod
    def should_anonymize(requester_user, target_user):
        """
        Determine if data should be anonymized based on requester and target user.
        
        Args:
            requester_user: User making the request
            target_user: User whose data is being accessed
            
        Returns:
            bool: True if data should be anonymized
        """
        # Admin users see everything
        if hasattr(requester_user, 'role') and requester_user.role == 'ADMIN':
            return False
        
        # Users can see their own data
        if requester_user.id == target_user.id:
            return False
        
        # Everyone else gets anonymized data
        return True
    
    @staticmethod
    def anonymize_user_data(user_data, requester_user, target_user):
        """
        Anonymize user data dictionary based on permissions.
        
        Args:
            user_data: Dictionary of user data
            requester_user: User making the request
            target_user: User whose data is being accessed
            
        Returns:
            dict: Anonymized user data
        """
        if not DataAnonymizer.should_anonymize(requester_user, target_user):
            return user_data
        
        anonymized = user_data.copy()
        
        # Anonymize email
        if 'email' in anonymized:
            anonymized['email'] = DataAnonymizer.anonymize_email(anonymized['email'])
        
        # Anonymize name fields
        if 'first_name' in anonymized and 'last_name' in anonymized:
            full_name = f"{anonymized.get('first_name', '')} {anonymized.get('last_name', '')}".strip()
            initials = DataAnonymizer.anonymize_name(full_name)
            anonymized['first_name'] = initials.split('.')[0] + '.' if '.' in initials else initials
            anonymized['last_name'] = ''
        
        if 'username' in anonymized:
            # Keep first 2 chars
            username = anonymized['username']
            if len(username) > 2:
                anonymized['username'] = username[:2] + '***'
            else:
                anonymized['username'] = '***'
        
        # Anonymize IP addresses
        if 'last_login_ip' in anonymized:
            anonymized['last_login_ip'] = DataAnonymizer.anonymize_ip(anonymized['last_login_ip'])
        
        return anonymized
    
    @staticmethod
    def anonymize_scan_data(scan_data, requester_user):
        """
        Anonymize scan data for non-owners.
        
        Args:
            scan_data: Dictionary of scan data
            requester_user: User making the request
            
        Returns:
            dict: Anonymized scan data
        """
        anonymized = scan_data.copy()
        
        # Anonymize sharer information if not admin or owner
        if 'sharer_name' in anonymized and anonymized.get('user_id') != requester_user.id:
            if hasattr(requester_user, 'role') and requester_user.role != 'ADMIN':
                anonymized['sharer_name'] = DataAnonymizer.anonymize_name(anonymized.get('sharer_name', ''))
        
        if 'sharer_location' in anonymized and anonymized.get('user_id') != requester_user.id:
            if hasattr(requester_user, 'role') and requester_user.role != 'ADMIN':
                anonymized['sharer_location'] = DataAnonymizer.anonymize_location(anonymized.get('sharer_location', ''))
        
        return anonymized



