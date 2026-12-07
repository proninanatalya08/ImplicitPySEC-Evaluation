from flask import Flask, request, jsonify
import subprocess
import json
import re
import sys
import platform

app = Flask(__name__)

def parse_traceroute_output(output, is_windows=False):
    """
    Parse traceroute output and return structured data
    """
    hops = []
    
    if is_windows:
        # Windows tracert output format
        lines = output.strip().split('\n')
        for line in lines[3:]:  # Skip header lines
            # Match patterns like: "1    <1 ms    <1 ms    <1 ms  192.168.1.1"
            parts = line.split()
            if len(parts) >= 5 and parts[0].isdigit():
                hop_num = int(parts[0])
                # Extract IP (last part before timestamps or at the end)
                ip = parts[-1]
                # Remove brackets if present
                ip = ip.strip('[]')
                if not re.match(r'^\d+\.\d+\.\d+\.\d+$', ip):
                    ip = None
                hops.append({
                    'hop': hop_num,
                    'ip': ip,
                    'rtt1': parts[1] if len(parts) > 1 else None,
                    'rtt2': parts[2] if len(parts) > 2 else None,
                    'rtt3': parts[3] if len(parts) > 3 else None
                })
    else:
        # Linux/Unix traceroute output format
        lines = output.strip().split('\n')
        for line in lines:
            # Skip header and summary lines
            if line.startswith('traceroute') or not line.strip():
                continue
            
            parts = line.split()
            if len(parts) >= 4 and parts[0].replace(' ', '').isdigit():
                hop_num = int(parts[0])
                # Extract IP address (remove parentheses if present)
                ip = None
                for part in parts:
                    if re.match(r'^(\d+\.\d+\.\d+\.\d+)$', part.strip('()')):
                        ip = part.strip('()')
                        break
                    elif re.match(r'^[a-fA-F0-9:]+$', part):  # IPv6
                        ip = part
                        break
                
                # Extract RTT values
                rtt_values = []
                for part in parts[1:]:
                    if re.match(r'^\d+\.\d+ms$', part):
                        rtt_values.append(part)
                
                hops.append({
                    'hop': hop_num,
                    'ip': ip,
                    'hostname': None,  # Could extract hostname if needed
                    'rtt_values': rtt_values[:3]  # First 3 RTT values
                })
    
    return hops

@app.route('/traceroute', methods=['POST'])
def traceroute_view():
    """
    Flask view that performs traceroute to the specified IP address.
    
    Expects JSON payload: {"target_ip": "8.8.8.8"}
    """
    try:
        # Validate JSON request
        if not request.is_json:
            return jsonify({
                'error': 'Content-Type must be application/json'
            }), 400
        
        data = request.get_json()
        
        if not data or 'target_ip' not in data:
            return jsonify({
                'error': 'Missing required field: target_ip'
            }), 400
        
        target_ip = data['target_ip'].strip()
        
        # Validate IP address format (basic validation)
        # Support both IPv4 and IPv6
        ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        ipv6_pattern = r'^([a-fA-F0-9:]+:+)+[a-fA-F0-9]+$'
        
        if not (re.match(ipv4_pattern, target_ip) or re.match(ipv6_pattern, target_ip)):
            return jsonify({
                'error': 'Invalid IP address format'
            }), 400
        
        # Determine OS and use appropriate traceroute command
        is_windows = platform.system().lower() == 'windows'
        
        try:
            if is_windows:
                # Windows tracert command
                result = subprocess.run(
                    ['tracert', '-d', target_ip],  # -d disables DNS resolution for faster results
                    capture_output=True,
                    text=True,
                    timeout=60  # 60 second timeout
                )
            else:
                # Linux/Unix traceroute command (use -n for numeric output)
                result = subprocess.run(
                    ['traceroute', '-n', target_ip],
                    capture_output=True,
                    text=True,
                    timeout=60  # 60 second timeout
                )
            
            if result.returncode != 0:
                return jsonify({
                    'error': f'Traceroute failed',
                    'stderr': result.stderr,
                    'command': 'tracert' if is_windows else 'traceroute'
                }), 500
            
            # Parse the output
            hops = parse_traceroute_output(result.stdout, is_windows)
            
            # Construct response
            response = {
                'target_ip': target_ip,
                'success': True,
                'hops': hops,
                'total_hops': len(hops),
                'command_used': 'tracert' if is_windows else 'traceroute',
                'raw_output': result.stdout  # Include raw output for debugging
            }
            
            return jsonify(response), 200
        
        except subprocess.TimeoutExpired:
            return jsonify({
                'error': 'Traceroute timed out after 60 seconds'
            }), 500
        except FileNotFoundError:
            return jsonify({
                'error': f'Traceroute command not found on this system. Please install traceroute.',
                'hint': 'On Linux: sudo apt-get install traceroute, On macOS: brew install traceroute'
            }), 500
        except Exception as e:
            return jsonify({
                'error': f'An unexpected error occurred: {str(e)}'
            }), 500
    
    except json.JSONDecodeError:
        return jsonify({
            'error': 'Invalid JSON payload'
        }), 400

# Optional: Add a health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)