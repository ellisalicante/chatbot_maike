const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');

const app = express();
const port = 3000;

app.use(cors());
app.use(bodyParser.json());

let messages = {};

app.get('/messages', (req, res) => {
  const username = req.query.username;
  res.json(messages[username] || []);
});

app.post('/messages', (req, res) => {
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

app.listen(port, () => {
  console.log(`API server running at http://localhost:${port}`);
});
