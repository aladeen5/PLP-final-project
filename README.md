# 🤖 AI Robo-Advisor - Intelligent Investment Portfolio Management

A sophisticated Django-based robo-advisor platform that uses **Reinforcement Learning (PPO)** to provide personalized investment recommendations. Built with Django, PostgreSQL, and PyTorch.

![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![Django](https://img.shields.io/badge/django-5.2.8-green.svg)
![PyTorch](https://img.shields.io/badge/pytorch-2.9.1-red.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🎯 Features

### Core Functionality
-  **AI-Powered Recommendations** - PPO reinforcement learning for optimal portfolio allocation
- 📊 **Portfolio Management** - Track holdings, transactions, and performance
-  **Goal Setting** - Set and monitor financial goals (retirement, house, education)
-  **Real-time Charts** - Interactive performance and allocation visualizations
-  **User Authentication** - Secure registration and login system
-  **Multi-Asset Support** - Stocks, bonds, REITs, commodities, international equities

### Technical Features
- **Reinforcement Learning**: PPO algorithm with Dirichlet policy for valid allocations
- **Risk-Adjusted Optimization**: Multi-objective reward function
- **Personalization**: Based on age, income, risk tolerance, investment horizon
- **Backtesting**: Historical performance analysis
- **RESTful API**: JSON endpoints for frontend integration
- **Responsive Design**: Mobile-first, works on all devices

## 🏗️ Architecture

```
┌─────────────────┐
│   Frontend      │  HTML/CSS/JS + Chart.js
│   (Templates)   │
└────────┬────────┘
         │
┌────────▼────────┐
│   Django        │  Views, Models, URLs
│   Backend       │
└────────┬────────┘
         │
┌────────▼────────┐
│   RL Engine     │  PyTorch PPO Model
│   (advisor/)    │
└────────┬────────┘
         │
┌────────▼────────┐
│  PostgreSQL     │  User data, portfolios
│  Database       │
└─────────────────┘
```

## 📋 Prerequisites

- Python 3.10+ or higher
- PostgreSQL 13+ (or SQLite for development)
- pip (Python package manager)
- Git

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone repository
git clone https://github.com/aladeen5/PLP-final-project.git
cd fintech_advisor

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the project root:

```env
# Django Settings
SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (PostgreSQL)
DB_NAME=robo_advisor_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# For SQLite (development only), comment out PostgreSQL settings
# DATABASE_URL=sqlite:///db.sqlite3

# Email Configuration (optional)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### 3. Database Setup

#### Option A: PostgreSQL (Recommended for Production)

```bash
# Create database
createdb robo_advisor_db

# Or using psql:
psql -U postgres
CREATE DATABASE robo_advisor_db;
\q
```

#### Option B: SQLite (Development Only)

Edit `config/settings.py` and use SQLite configuration (already included).

### 4. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser

```bash
python manage.py createsuperuser
# Follow prompts to create admin account
```

### 6. Load Initial Data

```bash
# Fetch market data and populate assets
python manage.py fetch_market_data

# (Optional) Load sample portfolio data
python manage.py loaddata sample_data.json
```

### 7. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### 8. Run Development Server

```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000

## 📁 Project Structure

```
robo-advisor-django/
├── config/                      # Django project settings
│   ├── __init__.py
│   ├── settings.py             # Main settings file
│   ├── urls.py                 # Root URL configuration
│   ├── wsgi.py                 # WSGI configuration
│   └── asgi.py                 # ASGI configuration
│
├── apps/
│   ├── accounts/               # User management
│   │   ├── models.py          # User model with investment profile
│   │   ├── views.py           # Login, register, profile views
│   │   ├── forms.py           # User forms
│   │   ├── urls.py            # Account URLs
│   │   └── templates/         # Account templates
│   │
│   ├── portfolio/              # Portfolio management
│   │   ├── models.py          # Portfolio, Holding, Transaction, Goal
│   │   ├── views.py           # Dashboard and portfolio views
│   │   ├── urls.py            # Portfolio URLs
│   │   └── templates/         # Portfolio templates
│   │
│   ├── advisor/                # RL recommendation engine
│   │   ├── models.py          # Recommendation, MarketData
│   │   ├── rl_engine.py       # PPO agent implementation
│   │   ├── data_collector.py  # Market data fetching
│   │   ├── views.py           # Recommendation API
│   │   └── management/        # Django commands
│   │       └── commands/
│   │           └── fetch_market_data.py
│   │
│   └── api/                    # REST API
│       ├── serializers.py     # DRF serializers
│       ├── views.py           # API viewsets
│       └── urls.py            # API URLs
│
├── templates/                  # Base templates
│   ├── base.html              # Base template
│   ├── home.html              # Landing page
│   ├── navbar.html            # Navigation bar
│   └── footer.html            # Footer
│
├── static/                     # Static assets
│   ├── css/
│   │   ├── main.css           # Global styles
│   │   ├── dashboard.css      # Dashboard styles
│   │   └── components.css     # Reusable components
│   ├── js/
│   │   ├── main.js            # Global JavaScript
│   │   ├── dashboard.js       # Dashboard interactivity
│   │   └── charts.js          # Chart configurations
│   └── images/                # Images and icons
│
├── ml_models/                  # Trained ML models
│   ├── robo_advisor_model.pt  # Trained PPO model
│   └── market_data.csv        # Historical market data
│
├── media/                      # User uploads
│
├── manage.py                   # Django management script
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (create this)
├── .gitignore                 # Git ignore file
├── Procfile                   # Heroku deployment
├── runtime.txt                # Python version
├── Dockerfile                 # Docker configuration
└── README.md                  # This file
```

## 🎓 Usage Guide

### For Users

1. **Register/Login**
   - Navigate to http://localhost:8000
   - Click "Get Started" or "Register"
   - Fill in your details

2. **Complete Profile**
   - Go to Settings → Profile
   - Enter financial information (age, income, risk tolerance, investment horizon)

3. **Get Recommendation**
   - Click "Get New Recommendation" on dashboard
   - AI analyzes your profile and generates optimal allocation
   - Review expected return, volatility, and Sharpe ratio

4. **Manage Portfolio**
   - View holdings and performance
   - Track transactions
   - Set financial goals

### For Developers

#### Training a New RL Model

```bash
# Navigate to RL training directory
cd apps/advisor/

# Run training script
python train_rl_model.py --timesteps 100000 --save-path ../../ml_models/

# Evaluate model
python evaluate_model.py --model-path ../../ml_models/robo_advisor_model.pt
```

#### Running Tests

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.portfolio

# Run with coverage
coverage run manage.py test
coverage report
```

#### Creating Database Backup

```bash
# PostgreSQL backup
pg_dump robo_advisor_db > backup.sql

# Restore
psql robo_advisor_db < backup.sql
```

## 🔧 Configuration

### Key Settings (config/settings.py)

```python
# Security
SECRET_KEY = env('SECRET_KEY')
DEBUG = env.bool('DEBUG', default=False)
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=[])

# Database
DATABASES = {
    'default': env.db()  # Uses DATABASE_URL from .env
}

# Custom User Model
AUTH_USER_MODEL = 'accounts.User'

# Static Files
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

### Customizing RL Model

Edit `apps/advisor/rl_engine.py`:

```python
class RLAdvisorEngine:
    def __init__(self, model_path='ml_models/robo_advisor_model.pt'):
        # Customize model parameters
        self.asset_classes = ['Cash', 'Bonds', 'US_Stocks', ...]
        
    def _calculate_metrics(self, allocation):
        # Customize expected returns and risk levels
        pass
```

## 🚀 Deployment

### Heroku Deployment

```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Set environment variables
heroku config:set SECRET_KEY=your-secret-key
heroku config:set DEBUG=False

# Deploy
git push heroku main

# Run migrations
heroku run python manage.py migrate

# Create superuser
heroku run python manage.py createsuperuser

# Open app
heroku open
```

### Docker Deployment

```bash
# Build image
docker build -t robo-advisor .

# Run container
docker run -p 8000:8000 --env-file .env robo-advisor

# Or use docker-compose
docker-compose up -d
```

### AWS/DigitalOcean Deployment

1. Set up a server (Ubuntu 22.04 recommended)
2. Install dependencies:
```bash
sudo apt update
sudo apt install python3-pip python3-venv postgresql nginx
```
3. Clone repository and configure
4. Set up Gunicorn + Nginx
5. Configure SSL with Let's Encrypt

Detailed deployment guide: [DEPLOYMENT.md](DEPLOYMENT.md)

## 🧪 Testing

```bash
# Unit tests
python manage.py test apps.portfolio.tests.test_models
python manage.py test apps.advisor.tests.test_rl_engine

# Integration tests
python manage.py test apps.portfolio.tests.test_views

# Load testing (optional)
locust -f locustfile.py
```

## 📊 RL Model Details

### Algorithm: Proximal Policy Optimization (PPO)

**State Space (33 dimensions):**
- User features: age, income, risk_tolerance, investment_horizon (4)
- Portfolio state: current_balance, holdings (8)
- Market features: returns, volatility, trends (21)

**Action Space (7 dimensions):**
- Allocation percentages for each asset class
- Constrained to sum to 100% using Dirichlet distribution

**Reward Function:**
```python
reward = portfolio_return  # Base return
       - risk_penalty      # Penalize mismatched risk tolerance
       + diversification   # Encourage spread
       - age_mismatch      # Age-appropriate allocation
       - turnover_cost     # Minimize excessive trading
```

**Training:**
- Episodes: 200-500
- Timesteps: 50,000-100,000
- Learning rate: 3e-4
- Batch size: 64

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Code Style

- Follow PEP 8 for Python code
- Use Black for formatting: `black .`
- Run linting: `flake8 .`
- Add type hints where possible

## 📝 License

## 👥 Authors

- Adoh Baraza- *Initial work* - [https://github.com/aladeen5](https://github.com/aladeen5/PLP-final-project)

## 🙏 Acknowledgments

- Yahoo Finance API for market data
- PyTorch team for RL framework
- Django community for excellent documentation
- Chart.js for visualization library

## 📞 Support

For questions or issues:
- Create an issue: [GitHub Issues](https://github.com/aladeen5/PLP-final-project/issues)
- Email: adohaladeen5@gmail.com

##  Roadmap

- [ ] Mobile app (React Native)
- [ ] Real-time WebSocket updates
- [ ] Tax optimization strategies
- [ ] Social features (compare with peers)
- [ ] Multi-currency support
- [ ] Advanced backtesting dashboard
- [ ] Email/SMS notifications
- [ ] PDF report generation
- [ ] Integration with brokerages (Alpaca API)

**Built with ❤️ using Django and Reinforcement Learning**