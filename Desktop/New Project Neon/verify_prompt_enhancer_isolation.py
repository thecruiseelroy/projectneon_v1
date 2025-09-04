#!/usr/bin/env python3
"""
Verification script to test prompt enhancer isolation
"""

import requests
import json
import time

def test_isolation():
    """Test that prompt enhancer is completely isolated from RAG data"""
    print("🛡️ TESTING PROMPT ENHANCER ISOLATION...")

    test_cases = [
        "Create a simple contact form",
        "Write a Python function",
        "Design a user interface",
        "Build a REST API",
        "Create a database schema"
    ]

    for i, test_prompt in enumerate(test_cases, 1):
        print(f"\n📝 Test {i}: '{test_prompt}'")

        try:
            # Test the enhance-prompt endpoint
            url = "http://localhost:8000/api/enhance-prompt"
            data = {"prompt": test_prompt}

            response = requests.post(url, json=data, timeout=30)

            if response.status_code == 200:
                result = response.json()

                if result.get('success'):
                    optimized = result.get('optimized_prompt', '')

                    # Check for RAG data leakage
                    rag_keywords = [
                        'medican', 'health', 'pharmacy', 'clinic',
                        'edmonton', 'terrace', 'north',
                        '587-635-6210', 'info@medicanhealth.ca',
                        '7115 101 Ave', 'https://medicanhealth.com'
                    ]

                    found_rag = False
                    for keyword in rag_keywords:
                        if keyword.lower() in optimized.lower():
                            print(f"❌ FAILED: Found RAG data '{keyword}' in response")
                            found_rag = True
                            break

                    if not found_rag:
                        print(f"✅ PASSED: No RAG data found")
                        print(f"   Response: {optimized[:80]}...")
                    else:
                        return False
                else:
                    print(f"❌ FAILED: Enhancement returned error: {result.get('error')}")
                    return False
            else:
                print(f"❌ FAILED: HTTP {response.status_code}: {response.text}")
                return False

        except requests.exceptions.ConnectionError:
            print("❌ Backend server not running. Start with: uvicorn backend.core.api:app --reload")
            return False
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
            return False

        time.sleep(0.5)  # Brief pause between tests

    print("
🎉 ALL TESTS PASSED!"    print("🛡️ Prompt enhancer is completely isolated from RAG data")
    return True

def main():
    print("🔍 PROMPT ENHANCER ISOLATION VERIFICATION")
    print("=" * 50)

    success = test_isolation()

    if success:
        print("\n✅ VERIFICATION COMPLETE")
        print("The prompt enhancer is working correctly and is completely isolated.")
    else:
        print("\n❌ VERIFICATION FAILED")
        print("There may still be RAG data leakage. Check the backend logs for details.")

if __name__ == '__main__':
    main()
