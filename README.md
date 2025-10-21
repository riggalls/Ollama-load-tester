# Ollama Configuration Test Harness

A Python-based test harness for querying and testing Ollama instance configuration values.

## Overview

This toolset connects to an Ollama instance and retrieves configuration information, specifically focusing on:
- `OLLAMA_NUM_PARALLEL` - Number of parallel request handling
- `OLLAMA_MAX_LOADED_MODELS` - Maximum number of models that can be loaded simultaneously

## Tools Included

1. **ollama_test_harness.py** - Basic API query tool for Ollama configuration
2. **ollama_config_tester.py** - Behavioral testing tool that attempts to infer configuration values through testing

## Quick Start

### Windows
```cmd
run_test.bat
```

### Linux/Mac
```bash
chmod +x run_test.sh
./run_test.sh
```

## Installation

Install dependencies:
```bash
pip install -r requirements.txt
```

## ⚠️ Critical Configuration for High-Concurrency Tests

**IMPORTANT:** Before running tests with parallel requests, you **MUST** configure `OLLAMA_NUM_PARALLEL`. The default value is `1`, which will cause timeouts when testing with many parallel requests.

### Quick Setup

**Windows (PowerShell as Administrator):**
```powershell
[System.Environment]::SetEnvironmentVariable('OLLAMA_NUM_PARALLEL', '4', 'Machine')
```

**Linux/Mac:**
```bash
export OLLAMA_NUM_PARALLEL=4
echo 'export OLLAMA_NUM_PARALLEL=4' >> ~/.bashrc  # Make permanent
source ~/.bashrc
```

**Then restart Ollama:**
```bash
# Windows
taskkill /F /IM ollama.exe
ollama serve

# Linux/Mac
pkill ollama
ollama serve
```

### Why This Matters

- **Default (`OLLAMA_NUM_PARALLEL=1`)**: Only 1 request processes at a time
  - Testing with 100 parallel requests will cause 99 to timeout
  - Queue builds up faster than it can drain
  
- **Recommended (`OLLAMA_NUM_PARALLEL=4`)**: 4 requests process simultaneously
  - Efficiently handles concurrent load
  - Prevents timeout cascades
  - Recommended for RTX 3050 6GB and similar GPUs

For detailed configuration guide, see [STEP_BY_STEP_GUIDE.md](STEP_BY_STEP_GUIDE.md#step-4-configure-ollama-for-concurrent-testing-important)

## Usage

### Method 1: Basic API Queries (ollama_test_harness.py)

Run the test harness against a local Ollama instance:

```bash
python ollama_test_harness.py
```

Point to a remote Ollama instance:

```bash
python ollama_test_harness.py --url http://your-ollama-server:11434
```

Query specific config values:

```bash
python ollama_test_harness.py --config OLLAMA_NUM_PARALLEL OLLAMA_MAX_LOADED_MODELS
```

### Method 2: Behavioral Testing (ollama_config_tester.py) - RECOMMENDED

This tool tests server behavior to estimate configuration values using Time To First Token (TTFT) measurement.

**Interactive mode (prompts for all choices):**
```bash
python ollama_config_tester.py
```

**Specify model (prompts for test configuration):**
```bash
python ollama_config_tester.py --model mistral:latest
```

**Full command-line configuration:**
```bash
python ollama_config_tester.py --model phi3:mini --total 10 --parallel 2
```

This sends 10 total requests, 2 at a time (5 batches).

**With remote server:**
```bash
python ollama_config_tester.py --url http://your-ollama-server:11434 --model llama3:latest
```

**Common test scenarios:**
```bash
# Quick parallel test: 4 requests all at once
python ollama_config_tester.py --model mistral:latest --total 4 --parallel 4

# Stress test: 20 requests, 5 at a time
python ollama_config_tester.py --model llama3:latest --total 20 --parallel 5

# Sequential test: 10 requests, one at a time
python ollama_config_tester.py --model phi3:mini --total 10 --parallel 1
```

All tests will show the detected OLLAMA_NUM_PARALLEL value based on server behavior.

### Method 3: Configuration-Based Testing (run_with_config.py)

Store your settings in a configuration file:

1. Copy the example config:
```bash
cp config.json.example config.json
```

2. Edit `config.json` with your settings

3. Run tests:
```bash
python run_with_config.py
```

This method allows you to:
- Store server URLs and test settings
- Define expected configuration values
- Validate actual vs expected configuration

### Using Runner Scripts

The included runner scripts simplify execution:

**Windows (run_test.bat):**
```cmd
run_test.bat behavioral                          # Default: behavioral test on localhost
run_test.bat basic                               # Basic API query test
run_test.bat behavioral http://remote-host:11434 # Test remote server
run_test.bat example                             # Run example scripts
```

**Linux/Mac (run_test.sh):**
```bash
./run_test.sh behavioral                          # Default: behavioral test on localhost
./run_test.sh basic                               # Basic API query test
./run_test.sh behavioral http://remote-host:11434 # Test remote server
./run_test.sh example                             # Run example scripts
```

## Configuration Values

### OLLAMA_NUM_PARALLEL
Controls the number of parallel requests the Ollama server can handle simultaneously.
- Default: 1
- Set via environment variable on the Ollama server

### OLLAMA_MAX_LOADED_MODELS
Controls the maximum number of models that can be loaded in memory at once.
- Default: 1
- Set via environment variable on the Ollama server

## Important Notes

⚠️ **API Limitations**: Ollama's REST API does not directly expose environment variable configuration values. These are set server-side and would need to be checked through:
- Server environment variables
- Server logs
- Behavioral testing (observing how many models load, etc.)

The test harness provides information about:
- Server version
- Available models
- Currently running models
- Connection status

## Example Output

```
============================================================
Ollama Configuration Test Harness
============================================================
Target: http://localhost:11434

✓ Server Version: 0.1.17
✓ Available Models: 3

============================================================
Requested Configuration Values:
============================================================

  OLLAMA_NUM_PARALLEL:
    Note: This value is set via environment variable
    Check Ollama server logs or environment for actual value

  OLLAMA_MAX_LOADED_MODELS:
    Note: This value is set via environment variable
    Check Ollama server logs or environment for actual value
```

## Future Enhancements

To better test these configuration values, consider:
1. Adding behavioral tests (load multiple models simultaneously)
2. Monitoring response times to infer parallelism
3. Creating a server-side component to expose config values
4. Using Ollama CLI if available on the same machine

## License

MIT

