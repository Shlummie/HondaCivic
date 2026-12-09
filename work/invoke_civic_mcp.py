import argparse
import asyncio
import base64
import json
import os
import sys
from datetime import timedelta
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]

async def run(args):
    env = os.environ.copy()
    env.setdefault('BLENDER_PATH', 'blender')
    env.update({'BLENDER_MCP_HOST': '127.0.0.1', 'BLENDER_MCP_PORT': '9876', 'PYTHONUTF8': '1'})
    parameters = StdioServerParameters(command=sys.executable, args=['-m', 'blmcp'], env=env)
    tool = 'execute_blender_code' if args.code else args.tool
    arguments = {'code': Path(args.code).read_text(encoding='utf-8')} if args.code else json.loads(args.arguments)
    async with stdio_client(parameters) as (read, write):
        async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=300)) as session:
            await session.initialize()
            if args.camera:
                code = 'import bpy\nbpy.context.scene.camera = bpy.data.objects[' + repr(args.camera) + ']\n'
                if args.size:
                    width, height = map(int, args.size.split(','))
                    code += f'bpy.context.scene.render.resolution_x={width}\nbpy.context.scene.render.resolution_y={height}\n'
                code += "result={'camera':bpy.context.scene.camera.name}"
                changed = await session.call_tool('execute_blender_code', {'code':code})
                if changed.isError: raise RuntimeError(changed.model_dump_json())
            response = await session.call_tool(tool, arguments)
    records = []
    for content in response.content:
        if content.type == 'image':
            target = Path(args.image or ROOT / 'work' / 'civic-viewport.png')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(base64.b64decode(content.data))
            records.append({'image': str(target)})
        elif content.type == 'text':
            try:
                records.append(json.loads(content.text))
            except json.JSONDecodeError:
                records.append(content.text)
    payload = {'tool': tool, 'isError': bool(response.isError), 'results': records}
    if args.output:
        Path(args.output).write_text(json.dumps(payload, indent=2), encoding='utf-8')
    display = json.loads(json.dumps(payload))
    for item in display['results']:
        if isinstance(item, dict) and len(item.get('stdout', '')) > 1200:
            item['stdout'] = item['stdout'][:500] + '\n...full log retained in output JSON...\n' + item['stdout'][-500:]
    print(json.dumps(display, indent=2))
    if response.isError or any(isinstance(r, dict) and r.get('status') == 'error' for r in records):
        raise SystemExit(1)

parser = argparse.ArgumentParser()
parser.add_argument('--code')
parser.add_argument('--tool', default='get_objects_summary')
parser.add_argument('--arguments', default='{}')
parser.add_argument('--image')
parser.add_argument('--output')
parser.add_argument('--camera')
parser.add_argument('--size')
asyncio.run(run(parser.parse_args()))
