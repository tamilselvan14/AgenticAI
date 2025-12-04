# import os
# import re
# import json

# # 📁 Paths
# ROUTES_DIR = "/Users/tamilselvan/Desktop/viben backend/Backend 12/src/routes"
# CONTROLLERS_DIR = "/Users/tamilselvan/Desktop/viben backend/Backend 12/src/controllers"
# OUTPUT_FILE = "tools/tools.json"

# # 🔍 Extract routes + controller name from route file
# def extract_routes_from_file(filepath):
#     with open(filepath, "r") as f:
#         content = f.read()

#     # Match: const { createCommunity } = require("../controllers/community");
#     controller_match = re.search(
#         r'require\(["\'](?:\.\./)?controllers/([a-zA-Z0-9_]+)["\']\)',
#         content
#     )
#     controller_name = controller_match.group(1) if controller_match else None

#     # Match: router.get("/path", handler)
#     routes = re.findall(
#         r'router\.(get|post|put|delete|patch)\(\s*["\'](.*?)["\']\s*,\s*([a-zA-Z0-9_]+)\s*\)',
#         content
#     )

#     # Return method, path, handler, controller name
#     return [(method, path, handler, controller_name) for method, path, handler in routes]

# # 📁 Match controller file by name
# def find_controller_file(controller_name):
#     file_path = os.path.join(CONTROLLERS_DIR, controller_name + ".js")
#     return file_path if os.path.exists(file_path) else None

# # 🧠 Extract parameters from controller function (req.body, req.params, req.query)
# def extract_params_from_controller(controller_file_path, function_name):
#     try:
#         with open(controller_file_path, "r") as f:
#             content = f.read()
#     except FileNotFoundError:
#         return []

#     params = set()

#     # Limit scope to only the function body (if desired)
#     function_pattern = rf"exports\.{function_name}\s*=\s*(?:async\s*)?\(\s*req\s*,\s*res\s*\)\s*=>\s*{{(.*?)\n}}"
#     match = re.search(function_pattern, content, re.DOTALL)
#     function_body = match.group(1) if match else content  # fallback to entire file

#     for source in ["body", "params", "query"]:
#         # Destructured usage
#         destructured_matches = re.findall(
#             rf'const\s*{{([^}}]+)}}\s*=\s*req\.{source}',
#             function_body
#         )
#         for group in destructured_matches:
#             fields = [f.strip().split('=')[0] for f in group.split(',')]
#             params.update(fields)

#         # Dot notation: req.body.title
#         dot_matches = re.findall(rf'req\.{source}\.([a-zA-Z0-9_]+)', function_body)
#         params.update(dot_matches)

#         # Bracket notation: req.body["title"]
#         bracket_matches = re.findall(rf'req\.{source}\["([^"]+)"\]', function_body)
#         params.update(bracket_matches)

#     return sorted(params)


# # 🛠 Generate tools.json data
# def generate_tools():
#     all_tools = []

#     for route_file in os.listdir(ROUTES_DIR):
#         if not route_file.endswith(".js"):
#             continue

#         route_path = os.path.join(ROUTES_DIR, route_file)
#         route_entries = extract_routes_from_file(route_path)

#         for method, path, handler, controller_name in route_entries:
#             controller_file = find_controller_file(controller_name)
#             parameters = extract_params_from_controller(controller_file, handler) if controller_file else []

#             tool = {
#                 "method": method.upper(),
#                 "path": "/api" + path if not path.startswith("/api") else path,
#                 "name": handler,
#                 "description": f"{method.upper()} {path}",
#                 "parameters": parameters
#             }
#             all_tools.append(tool)

#     return all_tools

# # 💾 Write JSON file
# def write_tools_json(tools):
#     os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
#     with open(OUTPUT_FILE, "w") as f:
#         json.dump(tools, f, indent=2)
#     print(f"✅ Generated {len(tools)} tools → {OUTPUT_FILE}")

# # 🚀 Main
# if __name__ == "__main__":
#     tools = generate_tools()
#     write_tools_json(tools)


import os
import re
import json

# 📁 Directory Paths (⚠️ Update these if needed)
BASE_DIR = "/Users/tamilselvan/Desktop/viben backend/Backend 13/src"
ROUTES_DIR = os.path.join(BASE_DIR, "routes")
CONTROLLERS_DIR = os.path.join(BASE_DIR, "controllers")
INDEX_FILE = os.path.join(BASE_DIR, "index.js")
OUTPUT_FILE = "tools/tools.json"

# 🧠 Parse base paths from index.js (e.g., /api/auth → authRoutes.js)
def parse_base_routes_from_index(index_path):
    with open(index_path, "r") as f:
        content = f.read()

    route_map = {}
    matches = re.findall(
        r'app\.use\(["\'](.*?)["\']\s*,\s*require\(["\']\.\/routes\/(.*?)["\']\)\)',
        content
    )

    for base_path, route_file in matches:
        if not route_file.endswith(".js"):
            route_file += ".js"
        route_map[route_file] = base_path

    return route_map

# 🔍 Extract method, path, handler, and controller from a route file
def extract_routes_from_file(filepath):
    with open(filepath, "r") as f:
        content = f.read()

    controller_match = re.search(
        r'require\(["\'](?:\.\./)?controllers/([a-zA-Z0-9_]+)["\']\)',
        content
    )
    controller_name = controller_match.group(1) if controller_match else None

    routes = re.findall(
        r'router\.(get|post|put|delete|patch)\(\s*["\'](.*?)["\']\s*,\s*([a-zA-Z0-9_]+)\s*\)',
        content
    )

    return [(method, path, handler, controller_name) for method, path, handler in routes]

# 📁 Match controller file
def find_controller_file(controller_name):
    if not controller_name:
        return None
    file_path = os.path.join(CONTROLLERS_DIR, controller_name + ".js")
    return file_path if os.path.exists(file_path) else None

# 📥 Extract parameters used in controller function
def extract_params_from_controller(controller_file_path, function_name):
    try:
        with open(controller_file_path, "r") as f:
            content = f.read()
    except FileNotFoundError:
        return []

    params = set()

    # Narrow to function body
    function_pattern = rf"exports\.{function_name}\s*=\s*(?:async\s*)?\(\s*req\s*,\s*res\s*\)\s*=>\s*{{(.*?)\n}}"
    match = re.search(function_pattern, content, re.DOTALL)
    function_body = match.group(1) if match else content

    for source in ["body", "params", "query"]:
        destructured = re.findall(rf'const\s*{{([^}}]+)}}\s*=\s*req\.{source}', function_body)
        for group in destructured:
            fields = [f.strip().split('=')[0] for f in group.split(',')]
            params.update(fields)

        dot_notation = re.findall(rf'req\.{source}\.([a-zA-Z0-9_]+)', function_body)
        params.update(dot_notation)

        bracket_notation = re.findall(rf'req\.{source}\["([^"]+)"\]', function_body)
        params.update(bracket_notation)

    return sorted(params)

# 🛠 Generate tool metadata
def generate_tools():
    all_tools = []
    base_paths = parse_base_routes_from_index(INDEX_FILE)

    for route_file in os.listdir(ROUTES_DIR):
        if not route_file.endswith(".js"):
            continue

        route_path = os.path.join(ROUTES_DIR, route_file)
        route_entries = extract_routes_from_file(route_path)
        base_path = base_paths.get(route_file, "")

        for method, path, handler, controller_name in route_entries:
            controller_file = find_controller_file(controller_name)
            parameters = extract_params_from_controller(controller_file, handler) if controller_file else []

            full_path = base_path + path if not path.startswith("/") else base_path + path

            tool = {
                "method": method.upper(),
                "path": full_path,
                "name": handler,
                "description": f"{method.upper()} {full_path}",
                "parameters": parameters
            }
            all_tools.append(tool)

    return all_tools

# 💾 Write output to JSON
def write_tools_json(tools):
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w") as f:
        json.dump(tools, f, indent=2)
    print(f"✅ Generated {len(tools)} tools → {OUTPUT_FILE}")

# 🚀 Run generator
if __name__ == "__main__":
    tools = generate_tools()
    write_tools_json(tools)
