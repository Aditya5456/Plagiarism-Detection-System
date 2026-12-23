import requests
import sys
import os
from datetime import datetime
import tempfile

class PlagiarismAPITester:
    def __init__(self, base_url=os.environ.get("BACKEND_URL", "http://localhost:8001")):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {}
        
        if files is None:
            headers['Content-Type'] = 'application/json'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                if files:
                    response = requests.post(url, files=files)
                else:
                    response = requests.post(url, json=data, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                if response.content:
                    try:
                        response_data = response.json()
                        print(f"   Response: {response_data}")
                        return True, response_data
                    except:
                        print(f"   Response: {response.text[:200]}...")
                        return True, response.text
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def create_test_files(self):
        """Create temporary test files for upload"""
        test_files = []
        
        # File 1: Similar content
        content1 = """This is a sample document about artificial intelligence.
        Machine learning is a subset of artificial intelligence.
        Deep learning uses neural networks to process data.
        Natural language processing helps computers understand human language."""
        
        # File 2: Similar content with some differences
        content2 = """This document discusses artificial intelligence concepts.
        Machine learning represents a subset of artificial intelligence.
        Deep learning utilizes neural networks for data processing.
        Natural language processing enables computers to understand human speech."""
        
        # File 3: Different content
        content3 = """The weather today is sunny and warm.
        Birds are singing in the trees outside.
        Children are playing in the park nearby.
        The flowers are blooming beautifully in spring."""
        
        contents = [content1, content2, content3]
        filenames = ["test1.txt", "test2.txt", "test3.txt"]
        
        for i, (content, filename) in enumerate(zip(contents, filenames)):
            temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False)
            temp_file.write(content)
            temp_file.close()
            test_files.append((filename, temp_file.name, content))
        
        return test_files

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        success, response = self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )
        return success

    def test_status_endpoints(self):
        """Test status check endpoints"""
        # Test POST status
        success, response = self.run_test(
            "Create Status Check",
            "POST",
            "status",
            200,
            data={"client_name": "test_client"}
        )
        
        if not success:
            return False
        
        # Test GET status
        success, response = self.run_test(
            "Get Status Checks",
            "GET",
            "status",
            200
        )
        
        return success

    def test_compare_documents_validation(self):
        """Test document comparison validation"""
        print("\n📋 Testing Document Comparison Validations...")
        
        # Test with no files
        success, response = self.run_test(
            "Compare with No Files",
            "POST",
            "compare-documents",
            422  # FastAPI validation error
        )
        
        # Test with single file
        test_files = self.create_test_files()
        try:
            with open(test_files[0][1], 'rb') as f:
                files = {'files': (test_files[0][0], f, 'text/plain')}
                success, response = self.run_test(
                    "Compare with Single File",
                    "POST",
                    "compare-documents",
                    400,
                    files=files
                )
        except Exception as e:
            print(f"❌ Single file test failed: {e}")
            success = False
        
        # Clean up test files
        for _, temp_path, _ in test_files:
            try:
                os.unlink(temp_path)
            except:
                pass
        
        return success

    def test_compare_documents_success(self):
        """Test successful document comparison"""
        print("\n📋 Testing Successful Document Comparison...")
        
        test_files = self.create_test_files()
        
        try:
            # Prepare files for upload
            files_data = []
            file_handles = []
            
            for filename, temp_path, content in test_files:
                f = open(temp_path, 'rb')
                file_handles.append(f)
                files_data.append(('files', (filename, f, 'text/plain')))
            
            success, response = self.run_test(
                "Compare Multiple Documents",
                "POST",
                "compare-documents",
                200,
                files=files_data
            )
            
            # Close file handles
            for f in file_handles:
                f.close()
            
            if success and isinstance(response, dict):
                # Validate response structure
                if 'results' in response and 'file_names' in response:
                    print("✅ Response structure is correct")
                    
                    # Check if we have the expected number of comparisons
                    expected_pairs = len(test_files) * (len(test_files) - 1) // 2  # n*(n-1)/2
                    actual_pairs = len(response['results'])
                    
                    if actual_pairs == expected_pairs:
                        print(f"✅ Correct number of pairs: {actual_pairs}")
                    else:
                        print(f"❌ Expected {expected_pairs} pairs, got {actual_pairs}")
                        success = False
                    
                    # Check if all three algorithms are present
                    if response['results']:
                        first_result = response['results'][0]
                        required_fields = ['token_matching', 'cosine_similarity', 'lcs_similarity']
                        for field in required_fields:
                            if field in first_result:
                                print(f"✅ {field} algorithm present")
                            else:
                                print(f"❌ {field} algorithm missing")
                                success = False
                else:
                    print("❌ Response structure is incorrect")
                    success = False
            
        except Exception as e:
            print(f"❌ Document comparison test failed: {e}")
            success = False
        
        finally:
            # Clean up test files
            for _, temp_path, _ in test_files:
                try:
                    os.unlink(temp_path)
                except:
                    pass
        
        return success

    def test_file_validation(self):
        """Test file type validation"""
        print("\n📋 Testing File Type Validation...")
        
        # Create a non-txt file
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.pdf', delete=False)
        temp_file.write("This is not a txt file")
        temp_file.close()
        
        try:
            with open(temp_file.name, 'rb') as f:
                files = {'files': ('test.pdf', f, 'application/pdf')}
                success, response = self.run_test(
                    "Upload Non-TXT File",
                    "POST",
                    "compare-documents",
                    400,
                    files=files
                )
        except Exception as e:
            print(f"❌ File validation test failed: {e}")
            success = False
        finally:
            try:
                os.unlink(temp_file.name)
            except:
                pass
        
        return success

def main():
    print("🚀 Starting Plagiarism Detection API Tests...")
    print("=" * 60)
    
    # Setup
    tester = PlagiarismAPITester()
    
    # Run all tests
    tests = [
        tester.test_root_endpoint,
        tester.test_status_endpoints,
        tester.test_compare_documents_validation,
        tester.test_file_validation,
        tester.test_compare_documents_success,
    ]
    
    for test in tests:
        try:
            test()
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    # Print results
    print("\n" + "=" * 60)
    print(f"📊 Tests Summary: {tester.tests_passed}/{tester.tests_run} passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())