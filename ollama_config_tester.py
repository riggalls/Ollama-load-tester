#!/usr/bin/env python3
"""
Ollama Configuration Behavioral Tester

This script attempts to determine Ollama configuration values by testing server behavior.
"""

import requests
import json
import sys
import time
import threading
from typing import Dict, Any, Optional, List
from concurrent.futures import ThreadPoolExecutor, as_completed


class OllamaConfigTester:
    """Behavioral tester for Ollama configuration."""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        Initialize the configuration tester.
        
        Args:
            base_url: The base URL of the Ollama instance
        """
        self.base_url = base_url.rstrip('/')
        self.results = {}
        # Use a session for better connection pooling and management
        self.session = requests.Session()
        # Configure connection pool to handle high concurrent requests
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=100,
            pool_maxsize=100,
            max_retries=0
        )
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)
        
    def check_connection(self) -> bool:
        """Check if Ollama server is accessible."""
        try:
            response = self.session.get(f"{self.base_url}/api/version", timeout=5)
            response.raise_for_status()
            version = response.json().get('version', 'Unknown')
            print(f"✓ Connected to Ollama server (Version: {version})")
            self.results['version'] = version
            return True
        except requests.exceptions.RequestException as e:
            print(f"✗ Failed to connect to Ollama server: {e}")
            return False
    
    def get_available_models(self) -> List[str]:
        """Get list of available models."""
        try:
            response = self.session.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            models = response.json().get('models', [])
            model_names = [m.get('name') for m in models]
            print(f"✓ Found {len(model_names)} available model(s): {', '.join(model_names)}")
            self.results['available_models'] = model_names
            return model_names
        except requests.exceptions.RequestException as e:
            print(f"✗ Failed to get models: {e}")
            return []
    
    def get_running_models(self) -> List[Dict[str, Any]]:
        """Get currently running models."""
        try:
            response = self.session.get(f"{self.base_url}/api/ps")
            response.raise_for_status()
            data = response.json()
            models = data.get('models', [])
            print(f"✓ Currently running: {len(models)} model(s)")
            return models
        except requests.exceptions.RequestException as e:
            print(f"✗ Failed to get running models: {e}")
            return []
    
    def send_test_request(self, model: str, prompt: str = "Hello", request_id: int = 0) -> Dict[str, Any]:
        """
        Send a test request to a model and measure Time To First Token (TTFT).
        
        This simulates real user experience by measuring the time from when the user
        hits enter to when the console starts showing the response.
        """
        start_time = time.time()
        # Format start timestamp as HH:MM:SS.mmm
        start_timestamp = time.strftime("%H:%M:%S", time.localtime(start_time))
        start_millis = int((start_time % 1) * 1000)
        start_formatted = f"{start_timestamp}.{start_millis:03d}"
        
        first_token_time = None
        end_formatted = None
        
        try:
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": True  # Enable streaming for realistic user experience
                },
                timeout=30,
                stream=True  # Enable response streaming
            )
            
            if response.status_code == 200:
                # Read the first chunk - this is when the user sees the first response
                for line in response.iter_lines():
                    if line:
                        end_time = time.time()
                        first_token_time = end_time - start_time
                        # Format end timestamp
                        end_timestamp = time.strftime("%H:%M:%S", time.localtime(end_time))
                        end_millis = int((end_time % 1) * 1000)
                        end_formatted = f"{end_timestamp}.{end_millis:03d}"
                        # We got the first token, that's all we need for timing
                        break
                
                # IMPORTANT: Drain the rest of the response to properly close the connection
                # This prevents connection leaks when testing with many requests
                for _ in response.iter_lines():
                    pass  # Consume and discard remaining data
                
                # Close the connection - now it's properly cleaned up
                response.close()
                
                return {
                    'request_id': request_id,
                    'success': True,
                    'elapsed': first_token_time if first_token_time else time.time() - start_time,
                    'time_to_first_token': first_token_time,
                    'start_time': start_formatted,
                    'end_time': end_formatted,
                    'status_code': response.status_code
                }
            else:
                elapsed = time.time() - start_time
                return {
                    'request_id': request_id,
                    'success': False,
                    'elapsed': elapsed,
                    'status_code': response.status_code,
                    'error': response.text
                }
        except Exception as e:
            elapsed = time.time() - start_time
            return {
                'request_id': request_id,
                'success': False,
                'elapsed': elapsed,
                'error': str(e)
            }
    
    def test_parallel_requests(self, model: str, total_requests: int = 5, 
                              parallel_at_once: int = 5, prompt: str = "Test") -> Dict[str, Any]:
        """
        Test parallel request handling to infer OLLAMA_NUM_PARALLEL.
        
        Args:
            model: Model to use for testing
            total_requests: Total number of requests to send
            parallel_at_once: Number of requests to run in parallel at once
            prompt: The prompt text to send to the model
        """
        print(f"\n{'='*60}")
        print(f"Testing Parallel Request Handling (OLLAMA_NUM_PARALLEL)")
        print(f"{'='*60}")
        print(f"Model: {model}")
        print(f"Total requests: {total_requests}")
        print(f"Parallel at once: {parallel_at_once}")
        print(f"Measuring Time To First Token (TTFT) - simulating real user experience")
        
        overall_start = time.time()
        all_results = []
        request_id = 0
        
        # Calculate number of batches
        num_batches = (total_requests + parallel_at_once - 1) // parallel_at_once
        
        for batch_num in range(num_batches):
            # Calculate how many requests in this batch
            remaining = total_requests - (batch_num * parallel_at_once)
            batch_size = min(parallel_at_once, remaining)
            
            if num_batches > 1:
                print(f"\n--- Batch {batch_num + 1}/{num_batches} ({batch_size} requests) ---")
            
            batch_start = time.time()
            
            with ThreadPoolExecutor(max_workers=batch_size) as executor:
                futures = [
                    executor.submit(self.send_test_request, model, prompt, request_id + i)
                    for i in range(batch_size)
                ]
                
                for future in as_completed(futures):
                    result = future.result()
                    all_results.append(result)
                    status = "✓" if result['success'] else "✗"
                    
                    # Display with timestamps if available
                    if result.get('start_time') and result.get('end_time'):
                        print(f"  {status} Request {result['request_id']}: Started {result['start_time']} → Ended {result['end_time']} ({result['elapsed']:.2f}s TTFT)")
                    else:
                        print(f"  {status} Request {result['request_id']}: {result['elapsed']:.2f}s (TTFT)")
            
            batch_time = time.time() - batch_start
            if num_batches > 1:
                print(f"  Batch time: {batch_time:.2f}s")
            
            request_id += batch_size
        
        total_time = time.time() - overall_start
        successful = sum(1 for r in all_results if r['success'])
        
        # Analyze results
        print(f"\n{'='*60}")
        print(f"Overall Results:")
        print(f"{'='*60}")
        print(f"  Total time: {total_time:.2f}s")
        print(f"  Successful requests: {successful}/{total_requests}")
        
        # Calculate average time per request (TTFT)
        avg_time = sum(r['elapsed'] for r in all_results) / len(all_results) if all_results else 0
        print(f"  Average Time To First Token (TTFT): {avg_time:.2f}s")
        print(f"  (Time from hitting enter to seeing first response)")
        
        # Estimate parallelism based on the parallel batch
        # Use the first batch for estimation if multiple batches
        if avg_time > 0 and parallel_at_once > 1:
            # For estimation, consider the parallel_at_once value
            estimated_parallel = parallel_at_once * avg_time / (total_time / num_batches)
            print(f"\n  Estimated parallelism: ~{estimated_parallel:.1f}")
            print(f"  (If value is close to {parallel_at_once}, requests ran in parallel)")
            print(f"  (If value is close to 1, requests ran sequentially)")
        else:
            estimated_parallel = None
        
        return {
            'total_time': total_time,
            'avg_request_time': avg_time,
            'successful_requests': successful,
            'total_requests': total_requests,
            'parallel_at_once': parallel_at_once,
            'num_batches': num_batches,
            'estimated_parallel': estimated_parallel if avg_time > 0 else None
        }
    
    def test_max_loaded_models(self, models: List[str]) -> Dict[str, Any]:
        """
        Test maximum loaded models to infer OLLAMA_MAX_LOADED_MODELS.
        
        Args:
            models: List of available models
        """
        print(f"\n{'='*60}")
        print(f"Testing Maximum Loaded Models (OLLAMA_MAX_LOADED_MODELS)")
        print(f"{'='*60}")
        
        if len(models) < 2:
            print("⚠ Need at least 2 models to test this configuration")
            print(f"  Currently only {len(models)} model(s) available")
            return {'error': 'Insufficient models for testing'}
        
        print(f"Loading models sequentially and checking running status...\n")
        
        loaded_models_history = []
        
        for i, model in enumerate(models[:5]):  # Test up to 5 models
            print(f"Loading model {i+1}: {model}")
            result = self.send_test_request(model, "Hi", i)
            
            if result['success']:
                print(f"  ✓ Model loaded successfully ({result['elapsed']:.2f}s)")
                
                # Check how many models are running
                running = self.get_running_models()
                running_count = len(running)
                loaded_models_history.append({
                    'attempted': i + 1,
                    'running': running_count,
                    'models': [m.get('name', 'unknown') for m in running]
                })
                print(f"  Running models: {running_count}")
                print(f"  Models: {', '.join([m.get('name', 'unknown') for m in running])}")
            else:
                print(f"  ✗ Failed to load model: {result.get('error', 'Unknown error')}")
            
            print()
            time.sleep(1)  # Brief pause between loads
        
        # Analyze results
        max_running = max([h['running'] for h in loaded_models_history]) if loaded_models_history else 0
        print(f"Analysis:")
        print(f"  Maximum models observed running simultaneously: {max_running}")
        print(f"  This suggests OLLAMA_MAX_LOADED_MODELS might be: {max_running}")
        
        return {
            'max_observed': max_running,
            'history': loaded_models_history,
            'estimated_max_loaded_models': max_running
        }
    
    def get_test_config(self, total_requests: Optional[int] = None, 
                        parallel_requests: Optional[int] = None,
                        expected_parallel: Optional[int] = None) -> Optional[Dict[str, int]]:
        """
        Get test configuration either from command line or interactively.
        
        Args:
            total_requests: Total number of requests to send (if None, prompt user)
            parallel_requests: Number to run in parallel (if None, prompt user)
            expected_parallel: Expected OLLAMA_NUM_PARALLEL value (if None, prompt user)
            
        Returns:
            Dictionary with 'total', 'parallel', and 'expected_server_parallel' keys, or None if canceled
        """
        # If both test parameters are specified via command line, skip interactive prompts for them
        skip_test_prompts = (total_requests is not None and parallel_requests is not None)
        
        if skip_test_prompts:
            # Validate
            if parallel_requests > total_requests:
                print(f"✗ Parallel requests ({parallel_requests}) cannot exceed total requests ({total_requests})")
                return None
            
            # Show configuration
            print(f"✓ Test configuration: {total_requests} total requests, {parallel_requests} in parallel")
            
            # If expected_parallel also specified, show that too and return
            if expected_parallel is not None:
                print(f"✓ Expected server OLLAMA_NUM_PARALLEL: {expected_parallel}")
            
            # Return immediately without prompting
            return {
                'total': total_requests, 
                'parallel': parallel_requests,
                'expected_server_parallel': expected_parallel
            }
        
        # Interactive configuration
        print(f"\n{'='*70}")
        print(f"  Test Configuration")
        print(f"{'='*70}\n")
        
        while True:
            try:
                # Get total requests
                if total_requests is None:
                    total_input = input("How many total test requests to send? (default: 5): ").strip()
                    if not total_input:
                        total_requests = 5
                    else:
                        total_requests = int(total_input)
                    
                    if total_requests < 1:
                        print("✗ Must send at least 1 request")
                        total_requests = None
                        continue
                
                # Get parallel requests
                if parallel_requests is None:
                    parallel_input = input(f"How many requests in parallel? (1-{total_requests}, default: {min(5, total_requests)}): ").strip()
                    if not parallel_input:
                        parallel_requests = min(5, total_requests)
                    else:
                        parallel_requests = int(parallel_input)
                    
                    if parallel_requests < 1:
                        print("✗ Must run at least 1 request in parallel")
                        parallel_requests = None
                        continue
                    
                    if parallel_requests > total_requests:
                        print(f"✗ Cannot run {parallel_requests} in parallel when only sending {total_requests} total")
                        parallel_requests = None
                        continue
                
                # Valid configuration
                batches = (total_requests + parallel_requests - 1) // parallel_requests
                print(f"\n{'='*70}")
                print(f"✓ Test Configuration:")
                print(f"{'='*70}")
                print(f"  Total requests: {total_requests}")
                print(f"  Parallel at once: {parallel_requests}")
                print(f"  Batches: {batches}")
                print(f"{'='*70}")
                print()
                
                return {
                    'total': total_requests, 
                    'parallel': parallel_requests,
                    'expected_server_parallel': expected_parallel
                }
                
            except ValueError:
                print("✗ Please enter valid numbers")
                total_requests = None
                parallel_requests = None
            except KeyboardInterrupt:
                print("\n✗ Configuration canceled")
                return None
    
    def select_prompt(self, prompt_text: Optional[str] = None) -> Optional[str]:
        """
        Select a test prompt either from command line argument or interactively.
        
        Args:
            prompt_text: Optional prompt specified via command line
            
        Returns:
            Selected prompt text or None if canceled
        """
        prompts = [
            ("What is 2+2?", "simple Q&A"),
            ("Hello, how are you?", "conversational"),
            ("Explain Python in one sentence.", "technical"),
            ("Write a brief haiku about fall", "creative")
        ]
        
        if prompt_text:
            # Prompt specified via command line
            print(f"✓ Using specified prompt: {prompt_text}")
            return prompt_text
        
        # Interactive selection
        print(f"\n{'='*70}")
        print(f"  Select Test Prompt")
        print(f"{'='*70}\n")
        
        for i, (prompt, category) in enumerate(prompts, 1):
            print(f"  {i}. {prompt}")
            print(f"     ({category})")
            print()
        
        print(f"{'='*70}")
        
        while True:
            try:
                choice = input(f"\nSelect a prompt to use (1-{len(prompts)}): ").strip()
                
                if not choice:
                    print("✗ No selection made. Exiting.")
                    return None
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(prompts):
                    selected = prompts[choice_num - 1][0]
                    print(f"✓ Selected: {selected}\n")
                    return selected
                else:
                    print(f"✗ Please enter a number between 1 and {len(prompts)}")
            except ValueError:
                print("✗ Please enter a valid number")
            except KeyboardInterrupt:
                print("\n✗ Selection canceled")
                return None
    
    def select_model(self, models: List[str], model_name: Optional[str] = None) -> Optional[str]:
        """
        Select a model either from command line argument or interactively.
        
        Args:
            models: List of available models
            model_name: Optional model name specified via command line
            
        Returns:
            Selected model name or None if invalid
        """
        if model_name:
            # Model specified via command line
            if model_name in models:
                print(f"✓ Using specified model: {model_name}")
                return model_name
            else:
                print(f"✗ Model '{model_name}' not found in available models")
                print(f"  Available models: {', '.join(models)}")
                return None
        
        # Interactive selection
        print(f"\n{'='*70}")
        print(f"  Available Models")
        print(f"{'='*70}\n")
        
        for i, model in enumerate(models, 1):
            print(f"  {i}. {model}")
        
        print(f"\n{'='*70}")
        
        while True:
            try:
                choice = input(f"\nSelect a model to test (1-{len(models)}): ").strip()
                
                if not choice:
                    print("✗ No selection made. Exiting.")
                    return None
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(models):
                    selected = models[choice_num - 1]
                    print(f"✓ Selected: {selected}\n")
                    return selected
                else:
                    print(f"✗ Please enter a number between 1 and {len(models)}")
            except ValueError:
                print("✗ Please enter a valid number")
            except KeyboardInterrupt:
                print("\n✗ Selection canceled")
                return None
    
    def run_full_test(self, total_requests: Optional[int] = None, 
                      parallel_requests: Optional[int] = None, 
                      model_name: Optional[str] = None,
                      expected_parallel: Optional[int] = None,
                      prompt_text: Optional[str] = None):
        """
        Run complete configuration test suite.
        
        Args:
            total_requests: Total number of requests to send (if None, prompt user)
            parallel_requests: Number to run in parallel (if None, prompt user)
            model_name: Optional specific model to test (if None, will prompt for selection)
            expected_parallel: Expected OLLAMA_NUM_PARALLEL value (if None, prompt user)
            prompt_text: Optional specific prompt to use (if None, will prompt for selection)
        """
        print(f"\n{'='*70}")
        print(f"  Ollama Configuration Behavioral Test Suite")
        print(f"{'='*70}\n")
        
        # Check connection
        if not self.check_connection():
            return
        
        print()
        
        # Get available models
        models = self.get_available_models()
        if not models:
            print("\n⚠ No models available for testing")
            print("  Please install at least one model using: ollama pull <model>")
            return
        
        # Get currently running models
        print()
        self.get_running_models()
        
        # Select model to test
        selected_model = self.select_model(models, model_name)
        if not selected_model:
            return
        
        # Select test prompt
        selected_prompt = self.select_prompt(prompt_text)
        if not selected_prompt:
            return
        
        # Get test configuration
        test_config = self.get_test_config(total_requests, parallel_requests, expected_parallel)
        if not test_config:
            return
        
        # Test parallel requests with selected model only
        print(f"\n{'='*70}")
        print(f"  Testing Model: {selected_model}")
        print(f"  Using Prompt: {selected_prompt}")
        print(f"{'='*70}")
        
        parallel_results = self.test_parallel_requests(
            selected_model, 
            test_config['total'], 
            test_config['parallel'],
            selected_prompt
        )
        self.results['parallel_test'] = parallel_results
        self.results['tested_model'] = selected_model
        self.results['test_prompt'] = selected_prompt
        self.results['test_config'] = test_config
        
        # Summary
        print(f"\n{'='*70}")
        print(f"  Configuration Summary")
        print(f"{'='*70}\n")
        
        print(f"  Tested Model: {selected_model}")
        print(f"  Test Prompt: {selected_prompt}")
        print(f"  Total Requests: {test_config['total']}")
        print(f"  Parallel at Once: {test_config['parallel']}")
        
        # Show detected OLLAMA_NUM_PARALLEL
        if 'parallel_test' in self.results:
            est_parallel = self.results['parallel_test'].get('estimated_parallel')
            if est_parallel:
                print(f"\n  Server Configuration:")
                print(f"  OLLAMA_NUM_PARALLEL (detected): ~{int(est_parallel)}")
        
        print(f"\n{'='*70}\n")
        
        # Output JSON results
        print("Full Results (JSON):")
        print(json.dumps(self.results, indent=2))


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Ollama Configuration Behavioral Tester - Tests TTFT and parallelism',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode (prompts for all choices)
  python ollama_config_tester.py
  
  # Specify everything via command line
  python ollama_config_tester.py --model mistral:latest --total 10 --parallel 2 --prompt "What is 2+2?"
  
  # Quick test with custom prompt
  python ollama_config_tester.py --model phi3:mini --prompt "Hello, how are you?"
  
  # Interactive mode with only model specified
  python ollama_config_tester.py --model llama3:latest
"""
    )
    parser.add_argument(
        '--url',
        default='http://localhost:11434',
        help='Ollama instance URL (default: http://localhost:11434)'
    )
    parser.add_argument(
        '--total',
        '--total-requests',
        type=int,
        default=None,
        dest='total_requests',
        help='Total number of test requests to send (default: prompt user)'
    )
    parser.add_argument(
        '--parallel',
        '--parallel-requests',
        type=int,
        default=None,
        dest='parallel_requests',
        help='Number of requests to run in parallel at once (default: prompt user)'
    )
    parser.add_argument(
        '--model',
        type=str,
        default=None,
        help='Specific model to test (default: interactive selection)'
    )
    parser.add_argument(
        '--prompt',
        type=str,
        default=None,
        help='Specific prompt to use for testing (default: interactive selection)'
    )
    parser.add_argument(
        '--expected-parallel',
        type=int,
        default=None,
        dest='expected_parallel',
        help='Expected OLLAMA_NUM_PARALLEL value on server (for validation)'
    )
    
    args = parser.parse_args()
    
    tester = OllamaConfigTester(args.url)
    tester.run_full_test(args.total_requests, args.parallel_requests, args.model, args.expected_parallel, args.prompt)


if __name__ == '__main__':
    main()

