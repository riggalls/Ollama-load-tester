#!/usr/bin/env python3
"""
Ollama Configuration Test Harness

This script queries an Ollama instance to retrieve configuration values.
"""

import requests
import json
import sys
from typing import Dict, Any, Optional


class OllamaTestHarness:
    """Test harness for querying Ollama configuration."""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        Initialize the test harness.
        
        Args:
            base_url: The base URL of the Ollama instance
        """
        self.base_url = base_url.rstrip('/')
        
    def get_server_info(self) -> Optional[Dict[str, Any]]:
        """Get general server information."""
        try:
            response = requests.get(f"{self.base_url}/api/version")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting server info: {e}")
            return None
    
    def get_tags(self) -> Optional[Dict[str, Any]]:
        """Get available models/tags."""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting tags: {e}")
            return None
    
    def get_environment_config(self) -> Dict[str, str]:
        """
        Retrieve Ollama environment configuration values.
        
        Note: Ollama doesn't directly expose environment variables through its API,
        so we'll query the ps endpoint and show endpoint which may contain some config info.
        """
        config = {}
        
        # Try to get process information
        try:
            response = requests.get(f"{self.base_url}/api/ps")
            if response.status_code == 200:
                data = response.json()
                config['running_models'] = data
        except requests.exceptions.RequestException as e:
            print(f"Error getting process info: {e}")
        
        return config
    
    def query_config_values(self, config_keys: list) -> Dict[str, Any]:
        """
        Query specific configuration values.
        
        Args:
            config_keys: List of configuration keys to query
            
        Returns:
            Dictionary with configuration values
        """
        results = {}
        
        print(f"\n{'='*60}")
        print(f"Ollama Configuration Test Harness")
        print(f"{'='*60}")
        print(f"Target: {self.base_url}\n")
        
        # Get server info
        server_info = self.get_server_info()
        if server_info:
            print(f"✓ Server Version: {server_info.get('version', 'Unknown')}")
            results['version'] = server_info.get('version')
        else:
            print(f"✗ Could not connect to Ollama server at {self.base_url}")
            return results
        
        # Get running models info (may contain config data)
        env_config = self.get_environment_config()
        if env_config:
            results['environment'] = env_config
        
        # Get models
        tags = self.get_tags()
        if tags:
            models = tags.get('models', [])
            results['available_models'] = len(models)
            print(f"✓ Available Models: {len(models)}")
            
        print(f"\n{'='*60}")
        print(f"Requested Configuration Values:")
        print(f"{'='*60}\n")
        
        for key in config_keys:
            print(f"  {key}:")
            print(f"    Note: This value is set via environment variable")
            print(f"    Check Ollama server logs or environment for actual value")
            results[key] = "Check server environment/logs"
            print()
        
        # Note about configuration
        print(f"{'='*60}")
        print(f"Configuration Note:")
        print(f"{'='*60}")
        print("""
Ollama configuration values like OLLAMA_NUM_PARALLEL and 
OLLAMA_MAX_LOADED_MODELS are set via environment variables
on the server side and are not directly exposed through the API.

To verify these values, you can:
1. Check the environment variables on the Ollama server
2. Check the Ollama server logs
3. Use 'ollama ps' command on the server to see running models
4. Monitor behavior (e.g., how many models load in parallel)

Current running models from API:
""")
        if 'running_models' in env_config:
            print(json.dumps(env_config['running_models'], indent=2))
        else:
            print("  No running models information available")
        
        return results


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Ollama Configuration Test Harness'
    )
    parser.add_argument(
        '--url',
        default='http://localhost:11434',
        help='Ollama instance URL (default: http://localhost:11434)'
    )
    parser.add_argument(
        '--config',
        nargs='+',
        default=['OLLAMA_NUM_PARALLEL', 'OLLAMA_MAX_LOADED_MODELS'],
        help='Configuration keys to query'
    )
    
    args = parser.parse_args()
    
    harness = OllamaTestHarness(args.url)
    results = harness.query_config_values(args.config)
    
    # Output results as JSON
    print(f"\n{'='*60}")
    print(f"Results (JSON):")
    print(f"{'='*60}")
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()

