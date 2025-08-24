#!/usr/bin/env python3
"""
Simple test script to verify Phase 1 setup
Run this to check if all components are working correctly
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing module imports...")
    
    try:
        # Test configuration
        from app.utils.config import config
        print("✅ Configuration module imported successfully")
        
        # Test data APIs
        from app.data.news_api import NewsAPI
        from app.data.financial_api import FinancialAPI
        print("✅ Data API modules imported successfully")
        
        # Test agent
        from app.agent.core import SemiconductorAgent
        print("✅ Agent module imported successfully")
        
        # Test UI
        from app.ui.chat_interface import ChatInterface
        print("✅ UI module imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    print("\n🔧 Testing configuration...")
    
    try:
        from app.utils.config import config
        
        # Check if API keys are loaded
        missing_keys = config.get_missing_keys()
        
        if not missing_keys:
            print("✅ All API keys are configured")
            return True
        else:
            print(f"⚠️  Missing API keys: {', '.join(missing_keys)}")
            print("   Please set up your .env file with the required API keys")
            return False
            
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_dependencies():
    """Test if required packages are installed"""
    print("\n📦 Testing dependencies...")
    
    required_packages = [
        ('streamlit', 'streamlit'),
        ('openai', 'openai'),
        ('requests', 'requests'),
        ('yfinance', 'yfinance'),
        ('python-dotenv', 'dotenv'),
        ('pandas', 'pandas'),
        ('beautifulsoup4', 'bs4'),
        ('lxml', 'lxml')
    ]
    
    missing_packages = []
    
    for package_name, import_name in required_packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            print(f"❌ {package_name} - MISSING")
            missing_packages.append(package_name)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("   Run: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All required packages are installed")
        return True

def main():
    """Main test function"""
    print("🤖 Semiconductor Intelligence Agent - Phase 1 Setup Test")
    print("=" * 60)
    
    # Test imports
    imports_ok = test_imports()
    
    # Test dependencies
    deps_ok = test_dependencies()
    
    # Test configuration
    config_ok = test_configuration()
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)
    
    if imports_ok and deps_ok and config_ok:
        print("🎉 ALL TESTS PASSED!")
        print("\n🚀 You're ready to run the application:")
        print("   streamlit run app/main.py")
    else:
        print("❌ SOME TESTS FAILED")
        print("\n🔧 Please fix the issues above before running the application")
        
        if not imports_ok:
            print("   - Check that all Python files are in the correct locations")
        if not deps_ok:
            print("   - Install missing packages with: pip install -r requirements.txt")
        if not config_ok:
            print("   - Set up your .env file with the required API keys")
    
    print("\n📚 For setup instructions, see README.md")
    
    print("\n📚 For setup instructions, see README.md")

if __name__ == "__main__":
    main()
