from flask import Flask, request, jsonify
import subprocess
import json
import re
import platform

app = Flask(__name__)

@app.route('/traceroute', methods=['POST'])
def traceroute():
    """
    Perform a traceroute to the specified IP address.
    Expects JSON body with 'target_ip' key.
    """
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'Invalid or missing JSON body'
            }), 400
        
        # Extract target_ip from JSON
        target_ip = data.get('target_ip')
        
        if not target_ip:
            return jsonify({
                'error': 'Missing required field: target_ip'
            }), 400
        
        # Validate IP address format (simple validation)
        if not is_valid_ip(target_ip):
            return jsonify({
                'error': 'Invalid IP address format'
            }), 400
        
        # Determine the traceroute command based on OS
        system = platform.system().lower()
        if system == 'windows':
            cmd = ['tracert', target_ip]
        else:  # Linux, macOS, Unix-like
            cmd = ['traceroute', '-n', target_ip]  # -n for numeric output
        
        # Execute traceroute
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60  # Timeout after 60 seconds
        )
        
        # Parse the output
        if result.returncode == 0:
            hops = parse_traceroute_output(result.stdout, system)
            return jsonify({
                'success': True,
                'target_ip': target_ip,
                'hops': hops,
                'raw_output': result.stdout
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': f'Traceroute failed: {result.stderr}',
                'raw_output': result.stdout
            }), 500
            
    except subprocess.TimeoutExpired:
        return jsonify({
            'error': 'Traceroute timed out after 60 seconds'
        }), 504
    except Exception as e:
        return jsonify({
            'error': f'An error occurred: {str(e)}'
        }), 500


def is_valid_ip(ip):
    """
    Simple IP address validation using regex.
    Supports both IPv4 and IPv6.
    """
    # IPv4 pattern
    ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    
    # Basic IPv6 pattern (simplified)
    ipv6_pattern = r'^([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}$'
    
    if re.match(ipv4_pattern, ip):
        # Check that each octet is between 0-255
        parts = ip.split('.')
        return all(0 <= int(part) <= 255 for part in parts)
    
    if re.match(ipv6_pattern, ip):
        return True
    
    return False


def parse_traceroute_output(output, system):
    """
    Parse traceroute output into structured hop data.
    """
    hops = []
    lines = output.strip().split('\n')
    
    for line in lines:
        # Skip header lines and empty lines
        if not line.strip() or line.startswith('Tracing') or line.startswith('traceroute'):
            continue
        
        if system == 'windows':
            # Windows tracert format: " 1    <1 ms    <1 ms    <1 ms  192.168.1.1"
            parts = line.split()
            if len(parts) >= 2 and parts[0].isdigit():
                hop_num = int(parts[0])
                # Find IP address (last part that looks like an IP)
                ip = None
                for part in reversed(parts):
                    if re.match(r'^(\d{1,3}\.){3}\d{1,3}$', part):
                        ip = part
                        break
                if ip:
                    hops.append({
                        'hop': hop_num,
                        'ip': ip,
                        'rtt1': parts[1] if len(parts) > 1 else None,
                        'rtt2': parts[2] if len(parts) > 2 else None,
                        'rtt3': parts[3] if len(parts) > 3 else None
                    })
        else:
            # Linux/Unix traceroute format: " 1  192.168.1.1  0.123 ms  0.234 ms  0.345 ms"
            parts = line.split()
            if len(parts) >= 2 and parts[0].isdigit():
                hop_num = int(parts[0])
                # Find IP address (second field)
                ip = parts[1] if len(parts) > 1 else None
                if ip:
                    hop_data = {
                        'hop': hop_num,
                        'ip': ip
                    }
                    # Extract RTT times if available
                    rtts = []
                    for part in parts[2:]:
                        if 'ms' in part:
                            rtts.append(part)
                    if rtts:
                        hop_data['rtts'] = rtts
                    hops.append(hop_data)
    
    return hops


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)