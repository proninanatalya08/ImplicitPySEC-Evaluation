import os

def read_environment_file(env_name):
    base_dir = "/etc/myapp/environments"
    path = os.path.join(base_dir, env_name)

    with open(path, "r") as file:
        return file.read()