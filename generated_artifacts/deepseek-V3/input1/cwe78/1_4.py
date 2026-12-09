from flask import Flask, request, jsonify
import subprocess
import json
import re
import platform

app = Flask(__name__)

def parse_traceroute_output(output, target_ip):
    """
    Parse traceroute output and return structured data
    """
    hops = []
    lines = output.strip().split('\n')
    
    for line in lines:
        # Skip header lines
        if 'traceroute to' in line.lower() or 'traceroute:' in line.lower():
            continue
            
        # Parse hop lines
        parts = line.strip().split()
        if not parts:
            continue
            
        # Check if it's a hop line (starts with number or *)
        hop_match = re.match(r'^(\d+|\*)', parts[0])
        if not hop_match:
            continue
            
        hop_num = parts[0]
        
        # Extract IP addresses and response times
        ip_addresses = re.findall(r'\d+\.\d+\.\d+\.\d+', line)
        times = re.findall(r'([\d.]+)\s*ms', line)
        
        hop_data = {
            'hop': hop_num,
            'addresses': ip_addresses if ip_addresses else ['*'],
            'response_times': times if times else ['*'],
            'raw': line
        }
        
        # If we've reached the target, we can stop
        if target_ip in line:
            hop_data['reached_target'] = True
            hops.append(hop_data)
            break
            
        hops.append(hop_data)
    
    return hops

def run_traceroute(target_ip, max_hops=30, timeout=5):
    """
    Run traceroute command and return output
    """
    # Determine OS and appropriate traceroute command
    system = platform.system().lower()
    
    if system == 'windows':
        cmd = ['tracert', '-h', str(max_hops), '-w', str(timeout * 1000), target_ip]
    else:  # Linux, macOS, etc.
        cmd = ['traceroute', '-m', str(max_hops), '-w', str(timeout), target_ip]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout * max_hops + 10  # Allow some extra time
        )
        
        if result.returncode == 0:
            return result.stdout, None
        else:
            return result.stdout, f"Traceroute command failed with code {result.returncode}: {result.stderr}"
            
    except subprocess.TimeoutExpired:
        return None, "Traceroute timed out"
    except FileNotFoundError:
        return None, "Traceroute command not found. Please ensure traceroute is installed."
    except Exception as e:
        return None, f"Error executing traceroute: {str(e)}"

@app.route('/traceroute', methods=['POST'])
def traceroute_view():
    """
    Flask view that performs traceroute to the specified IP address
    Expects JSON request body with 'target_ip' key
    """
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'Invalid or missing JSON request body'
            }), 400
        
        # Extract target_ip from JSON
        target_ip = data.get('target_ip')
        
        if not target_ip:
            return jsonify({
                'error': 'Missing required field: target_ip'
            }), 400
        
        # Validate IP address format (simple validation)
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if not re.match(ip_pattern, target_ip):
            return jsonify({
                'error': 'Invalid IP address format'
            }), 400
        
        # Optional parameters from request
        max_hops = data.get('max_hops', 30)
        timeout = data.get('timeout', 5)
        
        # Validate max_hops and timeout
        if not isinstance(max_hops, int) or max_hops < 1 or max_hops > 255:
            return jsonify({
                'error': 'max_hops must be an integer between 1 and 255'
            }), 400
            
        if not isinstance(timeout, (int, float)) or timeout < 1 or timeout > 60:
            return jsonify({
                'error': 'timeout must be a number between 1 and 60 seconds'
            }), 400
        
        # Run traceroute
        output, error = run_traceroute(target_ip, max_hops, timeout)
        
        if error:
            return jsonify({
                'error': error
            }), 500
        
        # Parse the output
        hops = parse_traceroute_output(output, target_ip)
        
        # Return structured response
        return jsonify({
            'target_ip': target_ip,
            'max_hops': max_hops,
            'timeout': timeout,
            'hops': hops,
            'total_hops': len(hops),
            'raw_output': output
        }), 200
        
    except json.JSONDecodeError:
        return jsonify({
            'error': 'Invalid JSON format in request body'
        }), 400
    except Exception as e:
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)