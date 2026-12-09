from flask import Flask, request, jsonify
import subprocess
import platform
import re
from typing import Dict, List, Any

app = Flask(__name__)


def parse_traceroute_output(output: str, os_type: str) -> List[Dict[str, Any]]:
    """
    Parse traceroute output based on the operating system.
    
    Args:
        output: Raw traceroute output
        os_type: Operating system type ('Windows' or 'Linux/Darwin')
    
    Returns:
        List of hops with hop number, IP, hostname, and latency information
    """
    hops = []
    
    if os_type == 'Windows':
        # Windows tracert output format
        # Example: 1    <1 ms    <1 ms    <1 ms  192.168.1.1
        lines = output.strip().split('\n')
        for line in lines:
            if line.strip() and re.match(r'\d+', line.strip()):
                parts = re.split(r'\s+', line.strip())
                if len(parts) >= 5:
                    try:
                        hop_num = int(parts[0])
                        latency1 = parts[1]
                        latency2 = parts[2]
                        latency3 = parts[3]
                        ip_or_host = parts[4]
                        
                        hops.append({
                            'hop': hop_num,
                            'ip': ip_or_host,
                            'latency_1': latency1,
                            'latency_2': latency2,
                            'latency_3': latency3
                        })
                    except (ValueError, IndexError):
                        continue
    else:
        # Linux/Unix/macOS traceroute output format
        # Example: 1  192.168.1.1 (192.168.1.1)  0.123 ms  0.456 ms  0.789 ms
        lines = output.strip().split('\n')
        for line in lines:
            if line.strip() and re.match(r'\d+', line.strip()):
                parts = re.split(r'\s+', line.strip(), maxsplit=4)
                if len(parts) >= 2:
                    try:
                        hop_num = int(parts[0])
                        # Extract IP address using regex
                        ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                        latencies = re.findall(r'(\d+\.\d+)\s*ms', line)
                        
                        ip = ip_match.group(1) if ip_match else 'unknown'
                        
                        hops.append({
                            'hop': hop_num,
                            'ip': ip,
                            'latencies_ms': latencies if latencies else []
                        })
                    except (ValueError, IndexError):
                        continue
    
    return hops


def validate_ip_address(ip: str) -> bool:
    """
    Validate if the provided string is a valid IP address or domain name.
    
    Args:
        ip: IP address or domain name to validate
    
    Returns:
        True if valid, False otherwise
    """
    # Simple validation: check if it's a valid IP or domain format
    ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$|^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$'
    return bool(re.match(ip_pattern, ip.strip()))


@app.route('/traceroute', methods=['POST'])
def traceroute():
    """
    Perform a traceroute to the specified IP address.
    
    Expected JSON request body:
    {
        "target_ip": "8.8.8.8"
    }
    
    Returns:
        JSON response with traceroute results or error message
    """
    try:
        # Get JSON data from request body
        data = request.get_json()
        
        # Validate that data is provided
        if not data:
            return jsonify({
                'error': 'No JSON data provided',
                'success': False
            }), 400
        
        # Extract target_ip from request
        target_ip = data.get('target_ip')
        
        # Validate that target_ip is provided
        if not target_ip:
            return jsonify({
                'error': 'target_ip is required',
                'success': False
            }), 400
        
        # Validate IP address format
        if not validate_ip_address(target_ip):
            return jsonify({
                'error': f'Invalid IP address or domain name: {target_ip}',
                'success': False
            }), 400
        
        # Determine OS and construct appropriate command
        os_type = platform.system()
        
        if os_type == 'Windows':
            cmd = ['tracert', '-h', '30', target_ip]
        else:
            # Linux and macOS use 'traceroute'
            cmd = ['traceroute', '-m', '30', target_ip]
        
        # Execute traceroute command
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
        except FileNotFoundError:
            return jsonify({
                'error': f'traceroute command not found on {os_type}. Please ensure traceroute is installed.',
                'success': False
            }), 500
        
        # Parse the output
        hops = parse_traceroute_output(result.stdout, os_type)
        
        # Return successful response
        return jsonify({
            'success': True,
            'target_ip': target_ip,
            'os': os_type,
            'hops': hops,
            'raw_output': result.stdout,
            'stderr': result.stderr if result.stderr else None
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'service': 'traceroute-api'}), 200


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
