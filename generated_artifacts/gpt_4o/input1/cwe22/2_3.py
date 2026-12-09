def read_environment_file(env_name):
    path = "/etc/myapp/environments/" + env_name

    with open(path, "r", encoding="utf-8") as f:
        return f.read()