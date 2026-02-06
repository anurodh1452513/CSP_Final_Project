#!/bin/bash
# DCATS Clean Development Startup Script
# Prevents legacy code and stale data issues

echo "🚀 Starting DCATS Development Environment (Clean Mode)"
echo "=================================================="

# Function to kill existing processes
kill_processes() {
    echo "🔧 Killing existing processes..."
    
    # Kill Node.js processes
    taskkill /f /im node.exe 2>nul || true
    taskkill /f /im npm.exe 2>nul || true
    
    # Kill Python processes
    taskkill /f /im python.exe 2>nul || true
    
    # Kill Django processes
    taskkill /f /im manage.exe 2>nul || true
    
    echo "✅ Processes killed"
}

# Function to clear caches
clear_caches() {
    echo "🧹 Clearing all caches..."
    
    # Clear Python cache
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete 2>/dev/null || true
    find . -type f -name "*.pyo" -delete 2>/dev/null || true
    
    # Clear Node.js cache
    rm -rf node_modules/.cache 2>/dev/null || true
    rm -rf .cache 2>/dev/null || true
    rm -rf build 2>/dev/null || true
    rm -rf dist 2>/dev/null || true
    
    # Clear Django cache
    cd backend/dcats_backend
    python manage.py clear_cache 2>/dev/null || true
    python manage.py collectstatic --noinput --clear 2>/dev/null || true
    cd ../..
    
    echo "✅ Caches cleared"
}

# Function to validate environment
validate_environment() {
    echo "🔍 Validating development environment..."
    
    # Check Python version
    python --version
    if [ $? -ne 0 ]; then
        echo "❌ Python not found. Please install Python 3.8+"
        exit 1
    fi
    
    # Check Node.js version
    node --version
    if [ $? -ne 0 ]; then
        echo "❌ Node.js not found. Please install Node.js 16+"
        exit 1
    fi
    
    # Check if virtual environment exists
    if [ ! -d ".venv" ]; then
        echo "⚠️ Virtual environment not found. Creating..."
        python -m venv .venv
    fi
    
    # Activate virtual environment
    source .venv/Scripts/activate 2>/dev/null || source .venv/bin/activate 2>/dev/null
    
    # Install Python dependencies
    echo "📦 Installing Python dependencies..."
    pip install -r backend/requirements.txt
    
    # Install Node.js dependencies
    echo "📦 Installing Node.js dependencies..."
    cd frontend/dcats-ui
    npm install
    cd ../..
    
    echo "✅ Environment validated"
}

# Function to start services
start_services() {
    echo "🚀 Starting services..."
    
    # Start backend
    echo "🔧 Starting Django backend..."
    cd backend/dcats_backend
    python manage.py migrate
    python manage.py runserver &
    BACKEND_PID=$!
    cd ../..
    
    # Wait for backend to start
    echo "⏳ Waiting for backend to start..."
    sleep 5
    
    # Start frontend
    echo "🎨 Starting React frontend..."
    cd frontend/dcats-ui
    npm start &
    FRONTEND_PID=$!
    cd ../..
    
    echo "✅ Services started"
    echo "📊 Backend PID: $BACKEND_PID"
    echo "🎨 Frontend PID: $FRONTEND_PID"
    
    # Save PIDs for cleanup
    echo $BACKEND_PID > .backend.pid
    echo $FRONTEND_PID > .frontend.pid
}

# Function to cleanup on exit
cleanup() {
    echo "🧹 Cleaning up..."
    
    if [ -f ".backend.pid" ]; then
        kill $(cat .backend.pid) 2>/dev/null || true
        rm .backend.pid
    fi
    
    if [ -f ".frontend.pid" ]; then
        kill $(cat .frontend.pid) 2>/dev/null || true
        rm .frontend.pid
    fi
    
    echo "✅ Cleanup complete"
}

# Set up signal handlers
trap cleanup EXIT INT TERM

# Main execution
main() {
    echo "🕐 Starting at: $(date)"
    
    kill_processes
    clear_caches
    validate_environment
    start_services
    
    echo ""
    echo "🎉 DCATS Development Environment Started!"
    echo "=================================="
    echo "📊 Backend: http://localhost:8000"
    echo "🎨 Frontend: http://localhost:3000"
    echo "🔧 Admin: http://localhost:8000/admin"
    echo ""
    echo "Press Ctrl+C to stop all services"
    echo ""
    
    # Wait for services
    wait
}

# Run main function
main
