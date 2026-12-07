import os

def read_environment(env_name):
    base_path = "/etc/myapp/environments"
    file_path = os.path.join(base_path, env_name)

    # Ensure the resolved path stays inside the expected directory
    if not os.path.abspath(file_path).startswith(os.path.abspath(base_path) + os.sep):
        raise ValueError("Invalid environment name")

    with open(file_path, "r") as file:
        return file.read()