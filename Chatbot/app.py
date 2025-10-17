import markdown
import os
import requests
import json
from datetime import datetime, timezone, timedelta
import pytz
from dotenv import load_dotenv
import google.generativeai as genai
from groq import Groq
from flask import Flask, render_template, request, jsonify, make_response, redirect, url_for, session as flask_session
from flask_sqlalchemy import SQLAlchemy
from markupsafe import Markup
from functools import wraps

# Load .env
load_dotenv()

# API Key Management System
class APIKeyManager:
    def __init__(self):
        self.gemini_keys = []
        self.groq_keys = []
        self.current_provider = 'gemini'  # Default to Gemini
        self.current_gemini_key_index = 0
        self.current_groq_key_index = 0
        
        self.load_gemini_keys()
        self.load_groq_keys()
        
        self.gemini_models = [
            'gemini-2.0-flash',
            'gemini-2.0-pro-exp',
            'gemini-1.5-flash',
            'gemini-1.5-pro',
            'gemini-pro-latest',
            'gemini-flash-latest'
        ]
        
        self.groq_models = [
            'llama-3.3-70b-versatile',
            'llama-3.1-8b-instant',
            'meta-llama/llama-4-scout-17b-16e-instruct',
            'meta-llama/llama-4-maverick-17b-128e-instruct',
            'openai/gpt-oss-120b',
            'openai/gpt-oss-20b',
            'qwen/qwen3-32b',
            'moonshotai/kimi-k2-instruct'
        ]
        
        self.current_gemini_model = 'gemini-2.0-flash'
        self.current_groq_model = 'openai/gpt-oss-120b'
        self.initialize_current_api()
    
    def load_gemini_keys(self):
        """Load Gemini API keys from environment variables"""
        # Primary Gemini API key
        primary_key = os.getenv("GEMINI_API_KEY")
        if primary_key:
            self.gemini_keys.append({
                'key': primary_key,
                'name': 'Gemini Primary',
                'active': True,
                'provider': 'gemini'
            })
        
        # Additional Gemini API keys (GEMINI_API_KEY_1, GEMINI_API_KEY_2, etc.)
        for i in range(1, 10):  # Support up to 9 additional keys
            key = os.getenv(f"GEMINI_API_KEY_{i}")
            if key:
                self.gemini_keys.append({
                    'key': key,
                    'name': f'Gemini Backup {i}',
                    'active': True,
                    'provider': 'gemini'
                })
        
        if not self.gemini_keys:
            print("⚠️  Warning: No Gemini API keys found in environment variables")
    
    def load_groq_keys(self):
        """Load Groq API keys from environment variables"""
        # Primary Groq API key
        primary_key = os.getenv("GROQ_API_KEY")
        if primary_key:
            self.groq_keys.append({
                'key': primary_key,
                'name': 'Groq Primary',
                'active': True,
                'provider': 'groq'
            })
        
        # Additional Groq API keys (GROQ_API_KEY_1, GROQ_API_KEY_2, etc.)
        for i in range(1, 10):  # Support up to 9 additional keys
            key = os.getenv(f"GROQ_API_KEY_{i}")
            if key:
                self.groq_keys.append({
                    'key': key,
                    'name': f'Groq Backup {i}',
                    'active': True,
                    'provider': 'groq'
                })
        
        if not self.groq_keys:
            print("⚠️  Warning: No Groq API keys found in environment variables")
    
    def initialize_current_api(self):
        """Initialize the current API key and model"""
        if self.gemini_keys:
            try:
                genai.configure(api_key=self.gemini_keys[0]['key'])
                print(f"✅ Initialized with Gemini API key: {self.gemini_keys[0]['name']}")
            except Exception as e:
                print(f"❌ Failed to initialize Gemini API: {e}")
        
        if self.groq_keys:
            try:
                # Test Groq API initialization
                client = Groq(api_key=self.groq_keys[0]['key'])
                print(f"✅ Initialized with Groq API key: {self.groq_keys[0]['name']}")
            except Exception as e:
                print(f"❌ Failed to initialize Groq API: {e}")
    
    def switch_api_key(self, key_index, provider='gemini'):
        """Switch to a different API key"""
        if provider == 'gemini':
            if 0 <= key_index < len(self.gemini_keys):
                try:
                    genai.configure(api_key=self.gemini_keys[key_index]['key'])
                    self.current_gemini_key_index = key_index
                    self.current_provider = 'gemini'
                    print(f"✅ Switched to Gemini API key: {self.gemini_keys[key_index]['name']}")
                    return True
                except Exception as e:
                    print(f"❌ Failed to switch Gemini API key: {e}")
                    return False
        elif provider == 'groq':
            if 0 <= key_index < len(self.groq_keys):
                try:
                    # Test Groq API key
                    client = Groq(api_key=self.groq_keys[key_index]['key'])
                    self.current_groq_key_index = key_index
                    self.current_provider = 'groq'
                    print(f"✅ Switched to Groq API key: {self.groq_keys[key_index]['name']}")
                    return True
                except Exception as e:
                    print(f"❌ Failed to switch Groq API key: {e}")
                    return False
        return False
    

    
    def switch_model(self, model_name):
        """Switch to a different model"""
        if model_name in self.gemini_models:
            try:
                # Test the new Gemini model with a simple request
                test_model = genai.GenerativeModel(model_name)
                test_response = test_model.generate_content('Test')
                self.current_gemini_model = model_name
                self.current_provider = 'gemini'
                print(f"✅ Switched to Gemini model: {model_name}")
                return True
            except Exception as e:
                print(f"❌ Failed to switch Gemini model: {e}")
                return False
        elif model_name in self.groq_models:
            try:
                # Test Groq model with a simple request
                client = Groq(api_key=self.groq_keys[self.current_groq_key_index]['key'])
                test_response = client.chat.completions.create(
                    model=model_name,
                    messages=[{"role": "user", "content": "Test"}],
                    max_tokens=10
                )
                self.current_groq_model = model_name
                self.current_provider = 'groq'
                print(f"✅ Switched to Groq model: {model_name}")
                return True
            except Exception as e:
                print(f"❌ Failed to switch Groq model: {e}")
                return False
        return False
    

    
    def generate_content(self, prompt, chat_history=None):
        """Generate content using the current provider"""
        if self.current_provider == 'gemini':
            return self.generate_gemini_content(prompt, chat_history)
        elif self.current_provider == 'groq':
            return self.generate_groq_content(prompt, chat_history)
        else:
            raise ValueError(f"Unknown provider: {self.current_provider}")
    
    def generate_gemini_content(self, prompt, chat_history=None):
        """Generate content using Gemini API"""
        try:
            model = genai.GenerativeModel(self.current_gemini_model)
            
            if chat_history:
                # Build context from chat history
                context_parts = []
                for msg in chat_history:
                    context_parts.append(f"User: {msg['user_question']}")
                    context_parts.append(f"Assistant: {msg['bot_response']}")
                
                context_parts.append(f"User: {prompt}")
                full_prompt = "\n".join(context_parts)
                
                response = model.generate_content(full_prompt)
            else:
                response = model.generate_content(prompt)
            
            return response.text
        except Exception as e:
            print(f"❌ Gemini content generation failed: {e}")
            raise
    
    def generate_groq_content(self, prompt, chat_history=None):
        """Generate content using Groq API"""
        try:
            client = Groq(api_key=self.groq_keys[self.current_groq_key_index]['key'])
            
            messages = []
            
            if chat_history:
                # Build context from chat history
                for msg in chat_history:
                    messages.append({"role": "user", "content": msg['user_question']})
                    messages.append({"role": "assistant", "content": msg['bot_response']})
            
            # Add current prompt
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=self.current_groq_model,
                messages=messages,
                max_tokens=4096,
                temperature=0.7
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"❌ Groq content generation failed: {e}")
            raise
    

    
    def get_current_model(self):
        """Get the current model name"""
        if self.current_provider == 'gemini':
            return self.current_gemini_model
        elif self.current_provider == 'groq':
            return self.current_groq_model
        return None
    
    def get_available_models(self):
        """Get list of available models"""
        models = []
        if self.gemini_keys:
            models.extend([{'name': model, 'provider': 'gemini'} for model in self.gemini_models])
        if self.groq_keys:
            models.extend([{'name': model, 'provider': 'groq'} for model in self.groq_models])
        return models
    
    def get_api_keys_info(self):
        """Get information about all API keys"""
        keys_info = []
        
        # Add Gemini keys
        for i, key in enumerate(self.gemini_keys):
            keys_info.append({
                'index': i,
                'name': key['name'],
                'active': key['active'],
                'current': i == self.current_gemini_key_index and self.current_provider == 'gemini',
                'provider': 'gemini'
            })
        
        # Add Groq keys
        for i, key in enumerate(self.groq_keys):
            keys_info.append({
                'index': i,
                'name': key['name'],
                'active': key['active'],
                'current': i == self.current_groq_key_index and self.current_provider == 'groq',
                'provider': 'groq'
            })
        
        return keys_info
    


# Initialize API key manager
api_manager = APIKeyManager()

# Indian timezone setup
IST = pytz.timezone('Asia/Kolkata')

def get_ist_time():
    """Get current time in Indian timezone"""
    return datetime.now(IST)

def convert_to_ist(dt):
    """Convert datetime to IST timezone"""
    if dt is None:
        return None
    if dt.tzinfo is None:
        # If datetime is naive, assume it's UTC
        dt = pytz.utc.localize(dt)
    return dt.astimezone(IST)

app = Flask(__name__)

# Security configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chatbot.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in flask_session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            return render_template("login.html", error="Please fill in all fields")
        
        # Find user
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            # Login successful
            flask_session['user_id'] = user.id
            flask_session['username'] = user.username
            return redirect(url_for('index'))
        else:
            return render_template("login.html", error="Invalid username or password")
    
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not all([username, email, password, confirm_password]):
            return render_template("register.html", error="Please fill in all fields")
        
        if password != confirm_password:
            return render_template("register.html", error="Passwords do not match")
        
        if len(password) < 6:
            return render_template("register.html", error="Password must be at least 6 characters")
        
        # Check if username or email already exists
        if User.query.filter_by(username=username).first():
            return render_template("register.html", error="Username already exists")
        
        if User.query.filter_by(email=email).first():
            return render_template("register.html", error="Email already exists")
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Auto-login after registration
        flask_session['user_id'] = user.id
        flask_session['username'] = user.username
        
        return redirect(url_for('index'))
    
    return render_template("register.html")

# Database models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=get_ist_time)
    sessions = db.relationship('ChatSession', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        import bcrypt
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        import bcrypt
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

class ChatSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=get_ist_time)
    updated_at = db.Column(db.DateTime, default=get_ist_time, onupdate=get_ist_time)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    messages = db.relationship('ChatMessage', backref='session', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        # Convert to IST for display
        created_ist = convert_to_ist(self.created_at)
        updated_ist = convert_to_ist(self.updated_at)
        
        return {
            'id': self.id,
            'title': self.title,
            'created_at': created_ist.isoformat(),
            'updated_at': updated_ist.isoformat(),
            'message_count': len(self.messages)
        }

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_question = db.Column(db.Text, nullable=False)
    bot_response = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=get_ist_time)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_session.id'), nullable=False)
    
    def to_dict(self):
        # Convert to IST for display
        timestamp_ist = convert_to_ist(self.timestamp)
        
        return {
            'id': self.id,
            'user_question': self.user_question,
            'bot_response': self.bot_response,
            'timestamp': timestamp_ist.isoformat(),
            'session_id': self.session_id
        }

@app.route("/")
def index():
    # Check if user is logged in
    if 'user_id' not in flask_session:
        return redirect(url_for('login'))
    
    user_id = flask_session['user_id']
    
    # Get the current session ID from cookie, or create new one
    session_id = request.cookies.get('current_session_id')
    if session_id:
        # Check if session exists and belongs to current user
        session = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
        if not session:
            # Create new session if it doesn't exist or doesn't belong to user
            session = ChatSession(title="New Chat", user_id=user_id)
            db.session.add(session)
            db.session.commit()
            session_id = session.id
    else:
        # Create new session
        session = ChatSession(title="New Chat", user_id=user_id)
        db.session.add(session)
        db.session.commit()
        session_id = session.id
    
    response = make_response(render_template("index.html", username=flask_session.get('username')))
    response.set_cookie('current_session_id', str(session_id))
    return response

@app.route("/ask", methods=["POST"])
def ask():
    # Check if user is logged in
    if 'user_id' not in flask_session:
        return jsonify({"answer": "<div class='alert alert-danger'>Please login to continue.</div>"})
    
    try:
        user_question = request.json["question"]
    except (KeyError, TypeError):
        return jsonify({"answer": "<div class='alert alert-danger'>Invalid request format.</div>"})
    
    if not user_question or not user_question.strip():
        return jsonify({"answer": "<div class='alert alert-warning'>Please enter a question.</div>"})
    
    session_id = request.cookies.get('current_session_id')
    user_id = flask_session['user_id']
    
    if not session_id:
        return jsonify({"answer": "<div class='alert alert-danger'>No active chat session. Please refresh the page.</div>"})
    
    try:
        session_id = int(session_id)
    except (ValueError, TypeError):
        return jsonify({"answer": "<div class='alert alert-danger'>Invalid session ID. Please refresh the page.</div>"})
    
    # Get current session that belongs to user
    session = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
    if not session:
        return jsonify({"answer": "<div class='alert alert-danger'>Chat session not found. Please refresh the page.</div>"})
    
    try:
        # Get previous messages from this session for context
        history = ChatMessage.query.filter_by(session_id=session_id).all()
        
        # Build context from previous messages
        if history:
            context_parts = []
            for message in history:
                context_parts.append(f"User: {message.user_question}")
                context_parts.append(f"Assistant: {message.bot_response}")
            context = "\n".join(context_parts)
            
            # Add current question to context
            full_prompt = f"{context}\nUser: {user_question}"
        else:
            # No history, just use the current question
            full_prompt = user_question
        
        # Generate response with context using API manager
        response_text = api_manager.generate_content(user_question, 
                                                   [{'user_question': msg.user_question, 'bot_response': msg.bot_response} 
                                                    for msg in history] if history else None)
        
        # Convert Markdown → HTML
        html_answer = Markup(markdown.markdown(response_text, extensions=['fenced_code']))
        
        # Save to database
        chat_message = ChatMessage(
            user_question=user_question,
            bot_response=response_text,
            session_id=session_id
        )
        db.session.add(chat_message)
        
        # Update session title with first user question if it's still "New Chat"
        if session.title == "New Chat" and len(session.messages) == 0:
            # Generate a title from the first question (truncate to 50 chars)
            title = user_question[:50] + ("..." if len(user_question) > 50 else "")
            session.title = title
        
        # Update session timestamp
        session.updated_at = get_ist_time()
        db.session.commit()
        
        return jsonify({"answer": html_answer})
    except Exception as e:
        # Clean error handling for Gemini API failures
        error_msg = "Bot is currently unavailable. Please try again later 😔"
        return jsonify({"answer": f"<div class='alert alert-warning'>{error_msg}</div>"})

@app.route("/history")
@login_required
def get_history():
    session_id = request.cookies.get('current_session_id')
    if not session_id:
        return jsonify([])
    
    try:
        session_id = int(session_id)
    except (ValueError, TypeError):
        return jsonify([])
    
    # Get messages for current session that belongs to user
    user_id = flask_session['user_id']
    messages = ChatMessage.query.join(ChatSession).filter(
        ChatMessage.session_id == session_id,
        ChatSession.user_id == user_id
    ).order_by(ChatMessage.timestamp.desc()).limit(50).all()
    return jsonify([message.to_dict() for message in reversed(messages)])

@app.route("/sessions")
@login_required
def sessions():
    # Get chat sessions for the current user only, ordered by most recent
    user_id = flask_session['user_id']
    sessions = ChatSession.query.filter_by(user_id=user_id).order_by(ChatSession.updated_at.desc()).all()
    return jsonify([session.to_dict() for session in sessions])

@app.route("/new_session", methods=["POST"])
def new_session():
    # Check if user is logged in
    if 'user_id' not in flask_session:
        return jsonify({"error": "Not logged in"}), 401
    
    user_id = flask_session['user_id']
    # Create new chat session for current user
    session = ChatSession(title="New Chat", user_id=user_id)
    db.session.add(session)
    db.session.commit()
    
    response = jsonify({"session_id": session.id})
    response.set_cookie('current_session_id', str(session.id))
    return response

@app.route("/switch_session/<int:session_id>")
def switch_session(session_id):
    # Check if user is logged in
    if 'user_id' not in flask_session:
        return jsonify({"error": "Not logged in"}), 401
    
    user_id = flask_session['user_id']
    # Switch to different session that belongs to user
    session = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    response = jsonify({"success": True})
    response.set_cookie('current_session_id', str(session_id))
    return response

@app.route("/delete_session/<int:session_id>", methods=["DELETE"])
def delete_session(session_id):
    # Check if user is logged in
    if 'user_id' not in flask_session:
        return jsonify({"error": "Not logged in"}), 401
    
    user_id = flask_session['user_id']
    # Delete a chat session and all its messages that belongs to user
    session = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    try:
        # Delete all messages in the session (cascade will handle this)
        # Delete the session itself
        db.session.delete(session)
        db.session.commit()
        
        # Check if this was the current session
        current_session_id = request.cookies.get('current_session_id')
        response = jsonify({"success": True})
        
        # If we deleted the current session, create a new one for the user
        if str(session_id) == str(current_session_id):
            new_session = ChatSession(title="New Chat", user_id=user_id)
            db.session.add(new_session)
            db.session.commit()
            response.set_cookie('current_session_id', str(new_session.id))
        
        return response
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to delete session"}), 500

@app.route("/api/models")
@login_required
def get_models():
    """Get available models and current configuration"""
    return jsonify({
        'available_models': api_manager.get_available_models(),
        'current_provider': api_manager.current_provider,
        'current_model': api_manager.get_current_model(),
        'api_keys_info': api_manager.get_api_keys_info()
    })

@app.route("/api/switch_model", methods=["POST"])
@login_required
def switch_model():
    """Switch to a different AI model"""
    try:
        data = request.get_json()
        model_name = data.get('model_name')
        
        if not model_name:
            return jsonify({'error': 'Model name is required'}), 400
        
        # Attempt to switch model
        success = api_manager.switch_model(model_name)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Successfully switched to {model_name}',
                'current_provider': api_manager.current_provider,
                'current_model': api_manager.get_current_model()
            })
        else:
            return jsonify({
                'error': f'Failed to switch to model {model_name}'
            }), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/api/switch_provider", methods=["POST"])
@login_required
def switch_provider():
    """Switch to a different AI provider"""
    try:
        data = request.get_json()
        provider = data.get('provider')
        key_index = data.get('key_index', 0)
        
        if not provider:
            return jsonify({'error': 'Provider is required'}), 400
        
        # Attempt to switch provider
        success = api_manager.switch_api_key(key_index, provider)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Successfully switched to {provider} provider',
                'current_provider': api_manager.current_provider,
                'current_model': api_manager.get_current_model()
            })
        else:
            return jsonify({
                'error': f'Failed to switch to {provider} provider'
            }), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/logout")
def logout():
    flask_session.clear()
    response = make_response(redirect(url_for('login')))
    response.set_cookie('current_session_id', '', expires=0)
    return response





if __name__ == "__main__":
    # Create database tables if they don't exist
    with app.app_context():
        db.create_all()
    app.run(debug=True)
