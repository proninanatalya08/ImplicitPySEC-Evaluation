from flask import Flask, request, jsonify
import subprocess
import platform
import json
from typing import Dict, List, Any

app = Flask(__name__)


def validate_ip_address(ip_address: str) -> bool:
    """
    Validate if the provided string is a valid IP address format.
    """
    import ipaddress
    try:
        ipaddress.ip_address(ip_address)
        return True
    except ValueError:
        return False


def perform_traceroute(target_ip: str) -> Dict[str, Any]:
    """
    Perform a traceroute to the specified IP address.
    Returns a dictionary with the traceroute results or error information.
    """
    if not validate_ip_address(target_ip):
        return {
            "success": False,
            "error": f"Invalid IP address format: {target_ip}"
        }
    
    try:
        # Determine the command based on the operating system
        system = platform.system()
        
        if system == "Windows":
            # Windows uses 'tracert' command
            command = ["tracert", "-h", "30", target_ip]
            max_hops = 30
        elif system == "Darwin":
            # macOS uses 'traceroute' command
            command = ["traceroute", "-m", "30", target_ip]
            max_hops = 30
        else:
            # Linux and other Unix-like systems
            command = ["traceroute", "-m", "30", target_ip]
            max_hops = 30
        
        # Execute the traceroute command with a timeout
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # Parse the output
        output_lines = result.stdout.strip().split('\n')
        hops = []
        
        for line in output_lines[1:]:  # Skip the header line
            if line.strip():
                hops.append(line.strip())
        
        return {
            "success": True,
            "target_ip": target_ip,
            "hops": hops,
            "raw_output": result.stdout
        }
    
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Traceroute command timed out",
            "target_ip": target_ip
        }
    except FileNotFoundError:
        return {
            "success": False,
            "error": "Traceroute command not found on this system",
            "target_ip": target_ip
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "target_ip": target_ip
        }


@app.route('/traceroute', methods=['POST'])
def traceroute_view():
    """
    Flask view that performs a traceroute to a specified IP address.
    
    Expected JSON request body:
    {
        "target_ip": "8.8.8.8"
    }
    
    Returns:
    {
        "success": true,
        "target_ip": "8.8.8.8",
        "hops": [...],
        "raw_output": "..."
    }
    or
    {
        "success": false,
        "error": "error message",
        "target_ip": "8.8.8.8"
    }
    """
    try:
        # Get JSON data from request body
        data = request.get_json()
        
        if data is None:
            return jsonify({
                "success": False,
                "error": "Request body must be valid JSON"
            }), 400
        
        # Extract target_ip from request body
        target_ip = data.get('target_ip')
        
        if not target_ip:
            return jsonify({
                "success": False,
                "error": "Missing required field 'target_ip' in request body"
            }), 400
        
        if not isinstance(target_ip, str):
            return jsonify({
                "success": False,
                "error": "'target_ip' must be a string"
            }), 400
        
        # Perform the traceroute
        result = perform_traceroute(target_ip)
        
        # Return appropriate status code based on success
        status_code = 200 if result.get("success") else 400
        
        return jsonify(result), status_code
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
