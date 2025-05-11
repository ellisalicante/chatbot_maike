const express = require('express');
const cors = require('cors');
const { v4: uuidv4 } = require('uuid');

const app = express();

// Configure CORS to allow requests from specific origins
app.use(cors({
  origin: [
    'http://localhost:8100',
    'https://my-app-six-dun.vercel.app'
  ],
  methods: ['POST'],                // Only allow POST requests
  allowedHeaders: ['Content-Type'] // Allow only Content-Type header
}));

// Parse incoming JSON payloads
app.use(express.json());

/**
 * POST /api/messages
 * Expects: { uid, essayId, versionId, text }
 * Returns: partial ChatMessage object for the bot (without timestamp)
 * The client is responsible for assigning the Firestore server timestamp.
 */
app.post('/api/messages', (req, res) => {
  const { uid, essayId, versionId, text } = req.body;

  // Validate required fields
  if (!uid || !essayId || !versionId || !text) {
    return res.status(400).json({
      error: 'Missing uid, essayId, versionId, or text'
    });
  }

  // Create the bot's response message payload
  const botMsg = {
    id: uuidv4(),                      // Unique ID for the message
    sender: 'bot',                     // Mark sender as 'bot'
    text: `Server response to: ${text}` // Construct the response text
    // timestamp is omitted here; client will assign serverTimestamp()
  };

  // Respond with HTTP 201 Created and return the bot message
  return res.status(201).json(botMsg);
});

// Export the Express app for deployment (e.g., as a serverless function)
module.exports = app;
