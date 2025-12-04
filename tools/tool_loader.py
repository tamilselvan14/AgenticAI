# tools/tool_loader.py

import json
import requests

TOOL_JSON_PATH = "tools/tools.json"

def load_tools_from_json():
    with open(TOOL_JSON_PATH, "r") as f:
        return json.load(f)

def load_all_tools():
    tools = load_tools_from_json()
    tool_map = {}

    for tool in tools:
        def make_func(url=tool["path"], method=tool["method"]):
            def call(**kwargs):
                if method == "GET":
                    return requests.get(f"http://localhost:8080{url}", params=kwargs).json()
                else:
                    return requests.post(f"http://localhost:8080{url}", json=kwargs).json()
            return call

        tool_map[tool["name"]] = make_func()
    
    return tool_map
