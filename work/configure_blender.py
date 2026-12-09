import json
from pathlib import Path

import bpy

module = 'bl_ext.user_default.mcp'
assert module in bpy.context.preferences.addons, 'Official MCP extension is not enabled'
prefs = bpy.context.preferences.addons[module].preferences
prefs.host = '127.0.0.1'
prefs.port = 9876
prefs.use_autostart = True
bpy.context.preferences.system.use_online_access = True
bpy.context.preferences.view.show_splash = False
bpy.ops.wm.save_userpref()

report = {
    'blender_version': bpy.app.version_string,
    'binary': bpy.app.binary_path,
    'user_resources': bpy.utils.resource_path('USER'),
    'extension': module,
    'host': prefs.host,
    'port': prefs.port,
    'autostart': prefs.use_autostart,
    'online_access': bpy.context.preferences.system.use_online_access,
}
Path(__file__).with_name('blender-setup.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report, indent=2))
