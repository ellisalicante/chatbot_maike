const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');

const app = express();

// 🛠️ Configurar CORS para permitir `localhost:8100`
app.use(cors({
  origin: ['http://localhost:8100', 'https://my-app-six-dun.vercel.app'],
  methods: ['GET', 'POST'],
  allowedHeaders: ['Content-Type']
}));

app.use(bodyParser.json());

let messages = {};

// GET /api/messages
app.get('/api/messages', (req, res) => {
  const username = req.query.username;
  res.json(messages[username] || []);
});

// POST /api/messages
app.post('/api/messages', (req, res) => {
  const newMessage = req.body;
  const username = newMessage.username;
  if (!messages[username]) {
    messages[username] = [];
  }
  messages[username].push(newMessage);
  const responseMessage = { text: 'Server response to: ' + newMessage.text, sent: false, username: 'server' };
  messages[username].push(responseMessage);
  res.status(201).json(responseMessage);
});

// Exporta la API como una función serverless
module.exports = app;
