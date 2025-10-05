# 🌐 NovaTranslate

A beautiful, professional language translation application powered by **DeepSeek v3** through the **SambaNova API**. Built with React frontend and Flask backend, featuring a stunning UI/UX design.

![NovaTranslate](https://img.shields.io/badge/NovaTranslate-AI%20Translation-blue)
![React](https://img.shields.io/badge/React-19.1.1-blue)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green)
![DeepSeek](https://img.shields.io/badge/DeepSeek-v3-orange)

## ✨ Features

- **🎨 Beautiful UI/UX**: Modern, professional design with glassmorphism effects
- **🚀 AI-Powered**: Leverages DeepSeek v3 model for high-quality translations
- **🌍 Multi-Language**: Support for 10+ languages including Spanish, French, German, Japanese, and more
- **📱 Responsive**: Fully responsive design that works on all devices
- **⚡ Fast**: Optimized performance with rate limiting and compression
- **🔒 Secure**: Professional error handling and input validation
- **📊 Real-time**: Character counting and translation feedback

## 🛠️ Tech Stack

### Frontend

- **React 19** - Modern React with hooks
- **Styled Components** - CSS-in-JS styling
- **Framer Motion** - Smooth animations
- **Tailwind CSS** - Utility-first CSS framework
- **Vite** - Fast build tool

### Backend

- **Flask 3.0** - Python web framework
- **Flask-CORS** - Cross-origin resource sharing
- **Flask-Limiter** - Rate limiting
- **Flask-Compress** - Response compression
- **Requests** - HTTP library

### AI/ML

- **SambaNova API** - AI infrastructure
- **DeepSeek v3** - Advanced language model

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.8+
- SambaNova API key

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd Language_Translation
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
# Create .env file with:
SAMBANOVA_API_KEY=your_api_key_here
SAMBANOVA_API_URL=https://api.sambanova.ai/v1/chat/completions
FLASK_ENV=development

# Run the backend
python app.py
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 4. Access the Application

- Frontend: http://localhost:5173
- Backend API: http://localhost:5000

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
# SambaNova API Configuration
SAMBANOVA_API_KEY=your_sambanova_api_key_here
SAMBANOVA_API_URL=https://api.sambanova.ai/v1/chat/completions

# Flask Configuration
FLASK_ENV=development
PORT=5000
```

### API Configuration

The application is configured to work with SambaNova's DeepSeek v3 model. Make sure to:

1. Obtain your SambaNova API key
2. Verify the API endpoint URL
3. Check rate limits and quotas

## 📱 Usage

### Translation Interface

1. **Input Text**: Enter your text in the left textarea
2. **Select Language**: Choose your target language from the dropdown
3. **Translate**: Click the "Translate Text" button
4. **View Result**: See the translation in the right textarea

### Supported Languages

- 🇪🇸 Spanish
- 🇫🇷 French
- 🇩🇪 German
- 🇯🇵 Japanese
- 🇮🇹 Italian
- 🇷🇺 Russian
- 🇨🇳 Chinese (Simplified)
- 🇵🇹 Portuguese
- 🇰🇷 Korean
- 🇸🇦 Arabic

## 🎨 Design Features

### Visual Elements

- **Glassmorphism**: Modern glass-like UI elements
- **Gradient Backgrounds**: Beautiful color transitions
- **Smooth Animations**: Framer Motion powered animations
- **Responsive Grid**: Adaptive layout for all screen sizes

### User Experience

- **Real-time Feedback**: Character counting and status messages
- **Loading States**: Visual feedback during translation
- **Error Handling**: Clear error messages and validation
- **Accessibility**: Focus states and keyboard navigation

## 🔒 Security & Performance

### Rate Limiting

- 10 translations per minute per user
- 50 requests per hour per user
- 200 requests per day per user

### Input Validation

- Text length limits (5000 characters)
- Language validation
- XSS protection

### Error Handling

- Comprehensive error logging
- User-friendly error messages
- Graceful degradation

## 🚀 Deployment

### Production Build

#### Frontend

```bash
cd frontend
npm run build
```

#### Backend

```bash
cd backend
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker (Optional)

```bash
# Build and run with Docker
docker-compose up --build
```

## 📊 API Endpoints

### POST /translate

Translate text to target language

**Request:**

```json
{
  "text": "Hello, world!",
  "target_language": "Spanish"
}
```

**Response:**

```json
{
  "translated_text": "¡Hola, mundo!",
  "source_language": "auto",
  "target_language": "Spanish",
  "character_count": 13,
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### GET /health

Health check endpoint

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z",
  "service": "NovaTranslate API",
  "version": "1.0.0"
}
```

## 🐛 Troubleshooting

### Common Issues

1. **API Key Error**: Ensure `SAMBANOVA_API_KEY` is set in `.env`
2. **CORS Error**: Check that frontend URL is in CORS origins
3. **Translation Fails**: Verify API endpoint and model name
4. **Port Conflicts**: Change port in environment variables

### Debug Mode

```bash
# Backend
export FLASK_ENV=development
python app.py

# Frontend
npm run dev -- --debug
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **SambaNova** for providing the AI infrastructure
- **DeepSeek** for the advanced language model
- **React Team** for the amazing frontend framework
- **Flask Team** for the robust backend framework

## 📞 Support

For support and questions:

- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation

---

**Made with ❤️ using modern web technologies**
