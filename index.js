const express = require('express');
const http = require('http');
const WebSocket = require('ws');
const { v4: uuidv4 } = require('uuid');

const app = express();
const server = http.createServer(app);
const wss = new WebSocket.Server({ server });

// 房间存储
const rooms = new Map();

// 健康检查接口
app.get('/health', (req, res) => {
  res.json({ status: 'ok', rooms: rooms.size });
});

app.get('/', (req, res) => {
  res.json({ 
    name: 'EasyTransfer Server', 
    version: '1.0.0',
    rooms: rooms.size,
    message: 'WebSocket 连接端点: ws://host:port'
  });
});

// 生成6位房间号
function generateRoomCode() {
  return Math.floor(100000 + Math.random() * 900000).toString();
}

// WebSocket 连接处理
wss.on('connection', (ws) => {
  let currentRoom = null;
  let userId = uuidv4();
  let isHost = false;

  console.log(`用户 ${userId} 连接`);

  ws.on('message', (data) => {
    try {
      const message = JSON.parse(data.toString());
      handleMessage(ws, message);
    } catch (err) {
      console.error('消息解析错误:', err);
    }
  });

  ws.on('close', () => {
    if (currentRoom) {
      const room = rooms.get(currentRoom);
      if (room) {
        // 通知房间内另一方
        if (room.host && room.host !== ws) {
          room.host.send(JSON.stringify({ type: 'peer_disconnected' }));
        }
        if (room.guest && room.guest !== ws) {
          room.guest.send(JSON.stringify({ type: 'peer_disconnected' }));
        }
        
        // 如果主持人离开，关闭房间
        if (isHost) {
          if (room.guest) {
            room.guest.send(JSON.stringify({ type: 'room_closed' }));
          }
          rooms.delete(currentRoom);
          console.log(`房间 ${currentRoom} 已关闭（主持人离开）`);
        } else {
          // 如果访客离开，只清除访客连接
          room.guest = null;
        }
      }
    }
    console.log(`用户 ${userId} 断开连接`);
  });

  function handleMessage(ws, message) {
    switch (message.type) {
      case 'create_room': {
        // 创建房间
        let roomCode = generateRoomCode();
        while (rooms.has(roomCode)) {
          roomCode = generateRoomCode();
        }
        
        rooms.set(roomCode, {
          host: ws,
          guest: null,
          createdAt: Date.now()
        });
        
        currentRoom = roomCode;
        isHost = true;
        
        ws.send(JSON.stringify({
          type: 'room_created',
          roomCode: roomCode
        }));
        
        console.log(`房间 ${roomCode} 创建成功`);
        break;
      }

      case 'join_room': {
        const { roomCode } = message;
        
        if (!rooms.has(roomCode)) {
          ws.send(JSON.stringify({
            type: 'error',
            message: '房间不存在'
          }));
          return;
        }
        
        const room = rooms.get(roomCode);
        
        if (room.guest) {
          ws.send(JSON.stringify({
            type: 'error',
            message: '房间已满'
          }));
          return;
        }
        
        room.guest = ws;
        currentRoom = roomCode;
        
        // 通知主持人有访客加入
        if (room.host) {
          room.host.send(JSON.stringify({
            type: 'peer_joined'
          }));
        }
        
        // 通知加入者成功
        ws.send(JSON.stringify({
          type: 'room_joined',
          roomCode: roomCode
        }));
        
        console.log(`用户加入房间 ${roomCode}`);
        break;
      }

      case 'file_info': {
        // 转发文件信息给另一方
        const room = rooms.get(currentRoom);
        if (!room) return;
        
        const target = isHost ? room.guest : room.host;
        if (target && target.readyState === WebSocket.OPEN) {
          target.send(JSON.stringify({
            type: 'file_info',
            fileName: message.fileName,
            fileSize: message.fileSize,
            isHost: isHost
          }));
        }
        break;
      }

      case 'file_chunk': {
        // 转发文件数据块
        const room = rooms.get(currentRoom);
        if (!room) return;
        
        const target = isHost ? room.guest : room.host;
        if (target && target.readyState === WebSocket.OPEN) {
          target.send(JSON.stringify({
            type: 'file_chunk',
            data: message.data,
            chunkIndex: message.chunkIndex,
            totalChunks: message.totalChunks
          }));
        }
        break;
      }

      case 'transfer_complete': {
        // 转发传输完成信号
        const room = rooms.get(currentRoom);
        if (!room) return;
        
        const target = isHost ? room.guest : room.host;
        if (target && target.readyState === WebSocket.OPEN) {
          target.send(JSON.stringify({
            type: 'transfer_complete'
          }));
        }
        break;
      }
    }
  }
}

const PORT = process.env.PORT || 3000;
server.listen(PORT, '0.0.0.0', () => {
  console.log(`EasyTransfer 服务器运行在端口 ${PORT}`);
});
