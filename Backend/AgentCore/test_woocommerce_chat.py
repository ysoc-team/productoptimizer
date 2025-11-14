"""
Test script for WooCommerce Chat Agent
Run this to verify the chat agent is working correctly
"""

import requests
import json
import time

# API Configuration
API_URL = "http://localhost:8000"

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text:^60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")

def print_success(text):
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")

def print_error(text):
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")

def print_info(text):
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")

def print_question(text):
    print(f"{Colors.OKBLUE}❓ Question: {text}{Colors.ENDC}")

def print_answer(text):
    print(f"{Colors.OKGREEN}🤖 Answer:{Colors.ENDC}")
    print(f"{Colors.OKGREEN}{text}{Colors.ENDC}\n")

def test_chat_endpoint(question):
    """Test the chat endpoint with a question"""
    print_question(question)
    
    try:
        response = requests.post(
            f"{API_URL}/chat/ask",
            json={"message": question},
            timeout=60  # Chat might take a while
        )
        
        if response.status_code == 200:
            data = response.json()
            if data['status'] == 'success':
                print_answer(data['message'])
                if 'iterations' in data:
                    print_info(f"Completed in {data['iterations']} iterations")
                return True
            else:
                print_error(f"Error: {data.get('message', 'Unknown error')}")
                return False
        else:
            print_error(f"HTTP Error: {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
    
    except requests.exceptions.Timeout:
        print_error("Request timed out (60s)")
        return False
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return False

def test_suggestions_endpoint():
    """Test the suggestions endpoint"""
    print_info("Fetching suggested questions...")
    
    try:
        response = requests.get(f"{API_URL}/chat/suggestions")
        
        if response.status_code == 200:
            data = response.json()
            if data['status'] == 'success':
                print_success("Suggestions fetched successfully!")
                print(f"\nFound {len(data['suggestions'])} categories:")
                for category in data['suggestions']:
                    print(f"  • {category['category']}: {len(category['questions'])} questions")
                return True
            else:
                print_error("Failed to fetch suggestions")
                return False
        else:
            print_error(f"HTTP Error: {response.status_code}")
            return False
    
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return False

def test_wordpress_connection():
    """Test if WordPress is connected"""
    print_info("Checking WordPress connection...")
    
    try:
        response = requests.get(f"{API_URL}/wordpress/status")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('connected'):
                print_success(f"WordPress connected: {data.get('store_url')}")
                return True
            else:
                print_error("WordPress not connected")
                print_info("Please connect WordPress first using /wordpress/connect")
                return False
        else:
            print_error(f"HTTP Error: {response.status_code}")
            return False
    
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return False

def main():
    print_header("WooCommerce Chat Agent - Test Suite")
    
    # Test 1: Check if API is running
    print_header("Test 1: API Health Check")
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            print_success("API is running!")
        else:
            print_error("API health check failed")
            return
    except Exception as e:
        print_error(f"API is not accessible: {str(e)}")
        print_info("Make sure the backend is running: python Backend/AgentCore/api.py")
        return
    
    # Test 2: Check WordPress connection
    print_header("Test 2: WordPress Connection")
    if not test_wordpress_connection():
        print_error("\n⚠️  WordPress not connected. Skipping chat tests.")
        print_info("To connect WordPress, use:")
        print_info("POST http://localhost:8000/wordpress/connect")
        print_info('{"store_url": "...", "consumer_key": "...", "consumer_secret": "..."}')
        return
    
    # Test 3: Suggestions endpoint
    print_header("Test 3: Get Suggestions")
    if not test_suggestions_endpoint():
        print_error("Suggestions test failed")
    
    time.sleep(2)
    
    # Test 4: Simple chat queries
    print_header("Test 4: Simple Chat Queries")
    
    test_questions = [
        "How many products do I have?",
        "What are my top 5 selling products?",
        "Show me products with low stock",
    ]
    
    passed = 0
    failed = 0
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n--- Test 4.{i} ---")
        if test_chat_endpoint(question):
            passed += 1
        else:
            failed += 1
        
        # Wait between requests to avoid rate limiting
        if i < len(test_questions):
            time.sleep(3)
    
    # Summary
    print_header("Test Summary")
    print(f"Total Tests: {len(test_questions)}")
    print_success(f"Passed: {passed}")
    if failed > 0:
        print_error(f"Failed: {failed}")
    else:
        print("\n🎉 All tests passed! The chat agent is working correctly.")
    
    print("\n" + "="*60)
    print("Next steps:")
    print("  1. Open the React frontend: cd Frontend/amazon-optimizer && npm start")
    print("  2. Navigate to the WooCommerce Chat component")
    print("  3. Start asking questions about your store!")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
