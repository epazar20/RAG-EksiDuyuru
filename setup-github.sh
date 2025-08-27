#!/bin/bash

# 🚀 RAG-EksiDuyuru GitHub Repository Setup Script
# ================================================
# Bu script GitHub repository'sini hazırlamak için gerekli tüm adımları yapar

set -e  # Exit on any error

echo "🚀 RAG-EksiDuyuru GitHub Repository Setup"
echo "========================================"

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if git is installed
if ! command -v git &> /dev/null; then
    print_error "Git is not installed. Please install git first."
    exit 1
fi

# Check if we're in the right directory
if [ ! -f "docker-compose.yml" ] || [ ! -d "python-scraper" ] || [ ! -d "spring-boot-backend" ]; then
    print_error "Please run this script from the RAG-EksiDuyuru root directory"
    exit 1
fi

print_info "Detected project structure correctly"

# Initialize git repository if not already initialized
if [ ! -d ".git" ]; then
    print_info "Initializing Git repository..."
    git init
    print_status "Git repository initialized"
else
    print_status "Git repository already exists"
fi

# Add all files to git
print_info "Adding files to git..."
git add .

# Create initial commit
print_info "Creating initial commit..."
if git diff --staged --quiet; then
    print_warning "No changes to commit"
else
    git commit -m "🚀 Initial commit: RAG-EksiDuyuru AI Knowledge Base System

✨ Features:
- 🐍 Python web scraper with FastAPI server
- ☕ Spring Boot RAG API with vector search
- 🧠 Ollama LLM integration for Turkish language
- 📊 Qdrant vector database for embeddings
- 🐳 Complete Docker ecosystem with orchestration
- 📅 Intelligent scheduling system
- 🔄 End-to-end RAG pipeline

🎯 Ready for production deployment!"
    
    print_status "Initial commit created"
fi

# Display next steps
echo ""
echo "🎯 Next Steps to create GitHub repository:"
echo "=========================================="
echo ""
echo "1️⃣  Create a new repository on GitHub:"
echo "   - Go to https://github.com/new"
echo "   - Repository name: RAG-EksiDuyuru"
echo "   - Description: AI-Powered Knowledge Base System with RAG Pipeline"
echo "   - Make it Public ✅"
echo "   - Do NOT initialize with README (we already have one)"
echo ""
echo "2️⃣  Add GitHub remote (replace YOUR_USERNAME):"
echo -e "   ${YELLOW}git remote add origin https://github.com/YOUR_USERNAME/RAG-EksiDuyuru.git${NC}"
echo ""
echo "3️⃣  Push to GitHub:"
echo -e "   ${YELLOW}git branch -M main${NC}"
echo -e "   ${YELLOW}git push -u origin main${NC}"
echo ""
echo "🔧 Optional: Set up GitHub repository settings:"
echo "   - Enable Issues"
echo "   - Enable Discussions"
echo "   - Add topics: ai, rag, docker, python, java, spring-boot, ollama, qdrant"
echo "   - Set up branch protection rules for main"
echo ""

# Create a summary of what was set up
echo "📋 Repository Setup Summary:"
echo "============================"
echo "✅ .gitignore created with comprehensive rules"
echo "✅ .dockerignore files created for all services"
echo "✅ Root README.md with complete documentation"
echo "✅ Docker Compose with 4-service orchestration"
echo "✅ Python scraper Dockerfile"
echo "✅ Spring Boot Dockerfile (existing)"
echo "✅ Initial git commit ready"
echo ""

# Show repository statistics
echo "📊 Repository Statistics:"
echo "========================"
echo "📁 Total files: $(find . -type f ! -path './.git/*' | wc -l)"
echo "📄 Python files: $(find . -name '*.py' ! -path './.git/*' | wc -l)"
echo "☕ Java files: $(find . -name '*.java' ! -path './.git/*' | wc -l)"
echo "🐳 Docker files: $(find . -name 'Dockerfile*' -o -name 'docker-compose*.yml' ! -path './.git/*' | wc -l)"
echo "📋 Config files: $(find . -name '*.yml' -o -name '*.yaml' -o -name '*.properties' -o -name '*.xml' ! -path './.git/*' | wc -l)"
echo ""

print_status "GitHub repository setup completed successfully!"
print_info "Ready to push to GitHub: https://github.com/YOUR_USERNAME/RAG-EksiDuyuru"

# Show final git status
echo ""
echo "📊 Current Git Status:"
echo "====================="
git status --short
echo ""
git log --oneline -1
