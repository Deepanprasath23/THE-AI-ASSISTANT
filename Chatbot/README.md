# 🤖 AI Chatbot

A feature-rich web-based AI chatbot that supports multiple AI providers (Google Gemini and Groq) with user authentication, chat history, and model switching capabilities.

## 🌟 Key Features

- **Multi-AI Support**: Switch between Google Gemini and Groq AI providers
- **Model Switching**: Choose from different AI models (Gemini: gemini-2.0-flash, gemini-2.0-pro-exp; Groq: llama-3.3-70b-versatile, llama-3.1-8b-instant, and more)
- **User Authentication**: Secure login/register system with password hashing
- **Chat History**: Save and manage conversation history with timestamps
- **Modern UI**: Clean, responsive design with dark/light theme support
- **Real-time Chat**: Fast, interactive chat interface with typing indicators
- **Database Storage**: SQLite database for persistent user data and chat history
- **Session Management**: Automatic session handling with user isolation
- **Error Handling**: Comprehensive error handling and user notifications

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- API keys for Google Gemini and/or Groq

### Installation

1. **Clone the repository**
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Set up API keys in `.env` file:**
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   GROQ_API_KEY=your_groq_api_key_here
   SECRET_KEY=your_secret_key_for_flask
   ```
4. **Run the application:**
   ```bash
   python app.py
   ```
5. **Open your browser and go to:** `http://127.0.0.1:5000`

## 📋 How to Use

### For First-Time Users:
1. Click "Register" to create a new account
2. Enter username, email, and password
3. Login with your credentials
4. Start chatting with the AI!

### For Existing Users:
1. Login with your username and password
2. Your chat history will be loaded automatically
3. Use the settings icon (⚙️) to switch AI providers and models
4. Type your questions and get intelligent responses

## 🔧 Configuration

### Available AI Models:
- **Google Gemini**: gemini-2.0-flash, gemini-2.0-pro-exp
- **Groq**: llama-3.3-70b-versatile, llama-3.1-8b-instant, llama-3.2-3b-preview, mixtral-8x7b-32768, gemma2-9b-it, llava-v1.5-7b-4096, whisper-large-v3

### Database:
- Uses SQLite for data storage
- Automatically creates `chatbot.db` file on first run
- Stores user accounts, chat sessions, and messages

## 🛠️ Technical Details

### Built With:
- **Backend**: Flask web framework
- **AI Integration**: Google Generative AI SDK, Groq API
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Security**: Flask-Login, Werkzeug password hashing
- **Styling**: Custom CSS with modern design principles

### API Endpoints:
- `/api/chat` - Send messages to AI
- `/api/models` - Get available models
- `/api/switch_model` - Change AI model
- `/api/switch_provider` - Change AI provider

## 💡 Common Questions

**Q: Can I use this without API keys?**
A: No, you need at least one AI provider API key (Gemini or Groq) for the chatbot to work.

**Q: Is my chat history saved?**
A: Yes, all conversations are saved to your account and persist between sessions.

**Q: Can I switch AI models during a conversation?**
A: Yes! Use the settings menu to switch providers and models anytime.

**Q: Is this secure?**
A: Yes, it uses password hashing, session management, and secure Flask configurations.

**Q: What if I forget my password?**
A: Currently, there's no password recovery feature. You'll need to register a new account.

## 🔒 Security Features

- Password hashing with Werkzeug
- Session-based authentication
- CSRF protection
- Input validation and sanitization
- Secure cookie configuration

## 📱 Browser Compatibility

- Chrome/Chromium (recommended)
- Firefox
- Safari
- Edge

## 📝 License

This project is open source and available for educational and personal use.

## 🤝 Contributing

Feel free to fork this project and submit pull requests for improvements!