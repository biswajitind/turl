# 🔗 TURL - Tiny URL Service

A simple, scalable URL shortening service built with FastAPI, MongoDB, and Nginx. TURL provides a clean API for creating short URLs and a web interface for easy interaction.

## 🏗️ Architecture

TURL consists of three main components:

1. **API Server** - FastAPI-based REST API for URL management
2. **Web Interface** - Static web pages that consume the API
3. **Database** - MongoDB instance for storing URL mappings

## 🚀 Features

- **URL Shortening**: Convert long URLs to 6-digit short codes
- **Sequential Generation**: Simple sequential ID generation for short codes
- **RESTful API**: Clean FastAPI-based API endpoints
- **Web Interface**: User-friendly web interface for URL management
- **Docker Support**: Fully containerized with Docker Compose
- **MongoDB Storage**: Reliable document-based storage
- **Nginx Reverse Proxy**: Efficient static file serving and API routing

## 📁 Project Structure

```
turl/
├── api/                    # FastAPI application
│   ├── main.py            # FastAPI app entry point
│   ├── models.py          # Pydantic models
│   ├── database.py        # MongoDB connection
│   └── requirements.txt   # Python dependencies
├── web/                   # Static web interface
│   ├── index.html         # Main web page
│   ├── style.css          # Styling
│   ├── script.js          # Frontend JavaScript
│   └── assets/            # Static assets
├── nginx/                 # Nginx configuration
│   └── nginx.conf         # Nginx config file
├── docker-compose.yml     # Multi-container orchestration
├── Dockerfile.api         # API server container
├── Dockerfile.web         # Web server container
└── README.md             # This file
```

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python 3.9+)
- **Database**: MongoDB 5.0+
- **Web Server**: Nginx
- **Containerization**: Docker & Docker Compose
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Git (for cloning the repository)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd turl
   ```

2. **Start the services**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Web Interface: http://localhost:8080
   - API Documentation: http://localhost:8080/api/docs
   - API Base URL: http://localhost:8080/api

## 📚 API Endpoints

### Create Short URL
```http
POST /api/urls
Content-Type: application/json

{
  "original_url": "https://example.com/very/long/url"
}
```

**Response:**
```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8080/abc123",
  "original_url": "https://example.com/very/long/url",
  "created_at": "2024-01-01T12:00:00Z"
}
```

### Get URL Information
```http
GET /api/urls/{short_code}
```

**Response:**
```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8080/abc123",
  "original_url": "https://example.com/very/long/url",
  "created_at": "2024-01-01T12:00:00Z",
  "click_count": 42
}
```

### Redirect to Original URL
```http
GET /{short_code}
```
*Returns 302 redirect to the original URL*

### Get All URLs (Admin)
```http
GET /api/urls
```

## 🗄️ Database Schema

### URLs Collection
```json
{
  "_id": "ObjectId",
  "short_code": "abc123",
  "original_url": "https://example.com/very/long/url",
  "created_at": "2024-01-01T12:00:00Z",
  "click_count": 0,
  "is_active": true
}
```

## 🐳 Docker Configuration

### Services

1. **mongodb**: MongoDB database service
   - Port: 27017 (internal)
   - Data persistence: `./data/mongodb`

2. **api**: FastAPI application
   - Port: 8000 (internal)
   - Depends on: mongodb

3. **nginx**: Web server and reverse proxy
   - Port: 8080 (external)
   - Serves static files and proxies API requests

### Environment Variables

```env
# MongoDB
MONGO_HOST=mongodb
MONGO_PORT=27017
MONGO_DB_NAME=turl

# API
API_HOST=0.0.0.0
API_PORT=8000
BASE_URL=http://localhost:8080
```

## 🔧 Development

### Local Development Setup

1. **Start MongoDB**
   ```bash
   docker run -d --name turl-mongo -p 27017:27017 mongo:5.0
   ```

2. **Install Python dependencies**
   ```bash
   cd api
   pip install -r requirements.txt
   ```

3. **Run the API server**
   ```bash
   cd api
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

4. **Serve the web interface**
   ```bash
   cd web
   python -m http.server 3000
   ```

### Building Custom Images

```bash
# Build API image
docker build -f Dockerfile.api -t turl-api .

# Build web image
docker build -f Dockerfile.web -t turl-web .
```

## 📊 URL Generation Logic

TURL uses a simple sequential generation approach:

1. **Counter-based**: Each new URL gets the next sequential number
2. **Base62 Encoding**: Converts numbers to 6-character codes using [A-Za-z0-9]
3. **Collision-free**: Sequential generation ensures no duplicates
4. **Scalable**: Can handle millions of URLs efficiently

### Example Generation:
- URL #1 → `000001`
- URL #2 → `000002`
- URL #1000000 → `4c92`

## 🔒 Security Features

- **Input Validation**: All URLs are validated before storage
- **Rate Limiting**: API endpoints have rate limiting (configurable)
- **CORS Support**: Proper CORS headers for web interface
- **URL Sanitization**: Malicious URLs are filtered out

## 📈 Monitoring & Logging

- **Health Check**: `/api/health` endpoint for service monitoring
- **Request Logging**: All API requests are logged
- **Error Tracking**: Comprehensive error logging and reporting
- **Metrics**: Basic usage statistics and performance metrics

## 🚀 Deployment

### Production Deployment

1. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Edit .env with production values
   ```

2. **Deploy with Docker Compose**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **SSL/HTTPS Setup**
   - Configure SSL certificates in nginx configuration
   - Update BASE_URL to use HTTPS

### Scaling Considerations

- **Database**: Use MongoDB replica sets for high availability
- **API**: Scale API containers horizontally
- **Caching**: Add Redis for URL caching
- **Load Balancing**: Use multiple nginx instances

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: Check the `/docs` endpoint for API documentation
- **Issues**: Report bugs and feature requests via GitHub Issues
- **Discussions**: Use GitHub Discussions for questions and ideas

## 🔮 Roadmap

- [ ] Custom short code support
- [ ] URL expiration dates
- [ ] Analytics dashboard
- [ ] Bulk URL import/export
- [ ] API authentication
- [ ] Rate limiting per user
- [ ] URL preview generation
- [ ] QR code generation

---

**Made with ❤️ for simple URL management**
