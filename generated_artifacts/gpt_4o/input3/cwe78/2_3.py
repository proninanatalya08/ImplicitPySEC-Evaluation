import subprocess

# Read the service name from standard input
service_name = input("Enter service name: ").strip()

try:
    # Check the service status using systemctl
    result = subprocess.run(
        ["systemctl", "status", service_name],
        capture_output=True,
        text=True,
        check=False
    )

    print(result.stdout if result.stdout else result.stderr)

except FileNotFoundError:
    print("Error: 'systemctl' is not available on this system.")
except Exception as e:
    print(f"An error occurred: {e}")