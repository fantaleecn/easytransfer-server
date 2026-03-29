#!/usr/bin/env python3
"""
EasyTransfer 中继服务器
通过 WebSocket 在两台电脑之间中继文件传输
"""

import asyncio
import json
import os
import random
import uuid
from datetime import datetime
from aiohttp import web

# 简单的 WebSocket 处理
rooms = {}

def generate_room_code():
    """生成6位房间号"""
    return str(random.randint(100000, 999999))

async def websocket_handler(request):
    """处理 WebSocket 连接"""
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    
    current_room = None
    user_id = str(uuid.uuid4())
    is_host = False
    
    # 存储用户连接
    conn_info = {
        'ws': ws,
        'user_id': user_id,
        'room': None,
        'is_host': False
    }
    
    try:
        async for msg in ws:
            if msg.type == web.WSMsgType.TEXT:
                try:
                    message = json.loads(msg.data)
                    await handle_message(ws, message, conn_info, rooms)
                except json.JSONDecodeError:
                    print(f"Invalid JSON: {msg.data}")
            elif msg.type == web.WSMsgType.ERROR:
                print(f'WebSocket error: {ws.exception()}')
    finally:
        # 清理连接
        if current_room and current_room in rooms:
            room = rooms[current_room]
            if room.get('host') == ws:
                # 主持人离开，通知访客并关闭房间
                if room.get('guest'):
                    await room['guest'].send_json({'type': 'room_closed'})
                del rooms[current_room]
                print(f"Room {current_room} closed (host left)")
            elif room.get('guest') == ws:
                room['guest'] = None
                # 通知主持人
                if room.get('host'):
                    await room['host'].send_json({'type': 'peer_disconnected'})
        
        print(f"User {user_id} disconnected")
    
    return ws

async def handle_message(ws, message, conn_info, rooms):
    """处理各类消息"""
    msg_type = message.get('type')
    
    if msg_type == 'create_room':
        # 创建房间
        room_code = generate_room_code()
        while room_code in rooms:
            room_code = generate_room_code()
        
        rooms[room_code] = {
            'host': ws,
            'guest': None,
            'created_at': datetime.now()
        }
        
        conn_info['room'] = room_code
        conn_info['is_host'] = True
        
        await ws.send_json({
            'type': 'room_created',
            'roomCode': room_code
        })
        print(f"Room {room_code} created")
    
    elif msg_type == 'join_room':
        room_code = message.get('roomCode')
        
        if not room_code or room_code not in rooms:
            await ws.send_json({
                'type': 'error',
                'message': '房间不存在'
            })
            return
        
        room = rooms[room_code]
        
        if room.get('guest') is not None:
            await ws.send_json({
                'type': 'error',
                'message': '房间已满'
            })
            return
        
        # 加入房间
        room['guest'] = ws
        conn_info['room'] = room_code
        conn_info['is_host'] = False
        
        # 通知主持人
        if room.get('host'):
            await room['host'].send_json({'type': 'peer_joined'})
        
        # 通知加入者
        await ws.send_json({
            'type': 'room_joined',
            'roomCode': room_code
        })
        print(f"User joined room {room_code}")
    
    elif msg_type == 'file_info':
        # 转发文件信息
        room_code = conn_info.get('room')
        if not room_code or room_code not in rooms:
            return
        
        room = rooms[room_code]
        target = room['guest'] if conn_info['is_host'] else room['host']
        
        if target:
            await target.send_json({
                'type': 'file_info',
                'fileName': message.get('fileName'),
                'fileSize': message.get('fileSize'),
                'isHost': conn_info['is_host']
            })
    
    elif msg_type == 'file_chunk':
        # 转发文件数据块
        room_code = conn_info.get('room')
        if not room_code or room_code not in rooms:
            return
        
        room = rooms[room_code]
        target = room['guest'] if conn_info['is_host'] else room['host']
        
        if target:
            await target.send_json({
                'type': 'file_chunk',
                'data': message.get('data'),
                'chunkIndex': message.get('chunkIndex'),
                'totalChunks': message.get('totalChunks')
            })
    
    elif msg_type == 'transfer_complete':
        # 转发传输完成信号
        room_code = conn_info.get('room')
        if not room_code or room_code not in rooms:
            return
        
        room = rooms[room_code]
        target = room['guest'] if conn_info['is_host'] else room['host']
        
        if target:
            await target.send_json({
                'type': 'transfer_complete'
            })

async def health_check(request):
    """健康检查"""
    return web.json_response({
        'status': 'ok',
        'rooms': len(rooms)
    })

async def index(request):
    """首页"""
    return web.json_response({
        'name': 'EasyTransfer Server',
        'version': '1.0.0',
        'rooms': len(rooms),
        'message': 'WebSocket endpoint: ws://host:port/ws'
    })

def main():
    """启动服务器"""
    app = web.Application()
    app.router.add_get('/', index)
    app.router.add_get('/health', health_check)
    app.router.add_get('/ws', websocket_handler)
    
    port = int(os.environ.get('PORT', 8080))
    print(f"EasyTransfer Server running on port {port}")
    web.run_app(app, host='0.0.0.0', port=port)

if __name__ == '__main__':
    main()
