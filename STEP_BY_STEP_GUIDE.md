# Step-by-Step Guide to Running the Ollama Configuration Test Harness

This guide will walk you through everything you need to know to run the Ollama Configuration Test Harness, from setup to understanding your results.

## 🎯 Realistic User Experience Testing

**This test harness simulates real user behavior!** Instead of waiting for complete responses, it measures **Time To First Token (TTFT)** - the actual time from when you hit enter to when you start seeing the response. This makes tests:
- ⚡ **Fast** - Under 1 second per request (not 3-5 seconds)
- 🎯 **Accurate** - Measures what users actually experience
- 💯 **Realistic** - Just like typing in the Ollama console

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Initial Setup](#initial-setup)
3. [⚠️ CRITICAL: Set OLLAMA_NUM_PARALLEL Before Testing](#️-critical-set-ollama_num_parallel-before-testing)
4. [Method 1: Quick Start (Recommended for First-Time Users)](#method-1-quick-start-recommended-for-first-time-users)
5. [Method 2: Running Tests Directly with Python](#method-2-running-tests-directly-with-python)
6. [Method 3: Configuration-Based Testing](#method-3-configuration-based-testing)
7. [Understanding Your Results](#understanding-your-results)
8. [Advanced Usage](#advanced-usage)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before you begin, ensure you have the following:

### Step 1: Check Python Installation

**Windows:**
```cmd
python --version
```

**Linux/Mac:**
```bash
python3 --version
```

You need **Python 3.7 or higher**. If you don't have Python installed:
- Windows: Download from [python.org](https://www.python.org/downloads/)
- Linux: `sudo apt install python3 python3-pip`
- Mac: `brew install python3`

### Step 2: Verify Ollama is Running

Check if Ollama is installed and running:

**Windows:**
```cmd
curl http://localhost:11434/api/version
```

**Linux/Mac:**
```bash
curl http://localhost:11434/api/version
```

**Expected Response:**
```json
{"version":"0.1.17"}
```

If you get an error:
- **Ollama not installed?** Download from [ollama.ai](https://ollama.ai)
- **Ollama not running?** Start it:
  - Windows: Start Ollama from the Start menu
  - Linux/Mac: Run `ollama serve` in a terminal

### Step 3: Install at Least One Model

You need at least one Ollama model installed. Check what you have:

```bash
ollama list
```

If you have no models, install one:

```bash
ollama pull llama2
```

**For full testing** (recommended), install at least 2 models:

```bash
ollama pull llama2
ollama pull mistral
```

### Step 4: Configure Ollama for Concurrent Testing (IMPORTANT!)

**⚠️ CRITICAL:** Before running high-concurrency tests, you **MUST** configure `OLLAMA_NUM_PARALLEL`. The default value is `1`, which processes only one request at a time and will cause timeout issues when testing with many parallel requests.

#### Why This Matters

- **Default (`OLLAMA_NUM_PARALLEL=1`)**: Only 1 request processes at a time
  - Running 100 parallel requests will queue them sequentially
  - Most requests will timeout waiting in queue (30 second timeout)
  - **This is what caused your Batch 5 failures!**

- **Recommended (`OLLAMA_NUM_PARALLEL=4`)**: 4 requests process simultaneously
  - Efficiently handles concurrent load
  - Dramatically reduces wait times
  - Makes full use of your GPU resources

#### How to Configure

**Windows (PowerShell as Administrator):**

1. Right-click Start menu → **Windows PowerShell (Admin)**
2. Run this command:

```powershell
[System.Environment]::SetEnvironmentVariable('OLLAMA_NUM_PARALLEL', '4', 'Machine')
```

3. Restart Ollama for changes to take effect:

```cmd
taskkill /F /IM ollama.exe
```

Then start Ollama again from the Start menu, or run:

```cmd
ollama serve
```

**Linux/Mac:**

Add this to your shell profile (`~/.bashrc`, `~/.zshrc`, or `~/.profile`):

```bash
export OLLAMA_NUM_PARALLEL=4
```

Then reload your shell:

```bash
source ~/.bashrc  # or ~/.zshrc or ~/.profile
```

Restart Ollama:

```bash
pkill ollama
ollama serve
```

#### Recommended Values by Hardware

- **RTX 3050 6GB** (your hardware): `OLLAMA_NUM_PARALLEL=4`
- **RTX 3060 8-12GB**: `OLLAMA_NUM_PARALLEL=6`
- **RTX 4090 24GB**: `OLLAMA_NUM_PARALLEL=8-12`
- **CPU only (16GB+ RAM)**: `OLLAMA_NUM_PARALLEL=2-4`

#### Verify Configuration

After restarting Ollama, check the setting in the server logs. When you run `ollama serve`, look for:

```
OLLAMA_NUM_PARALLEL:4
```

Or check programmatically:

**Windows:**
```powershell
[System.Environment]::GetEnvironmentVariable('OLLAMA_NUM_PARALLEL', 'Machine')
```

**Linux/Mac:**
```bash
echo $OLLAMA_NUM_PARALLEL
```

---

## Initial Setup

### Step 1: Navigate to the Project Directory

Open your terminal/command prompt and navigate to the project folder:

**Windows:**
```cmd
cd C:\Users\chris\OneDrive\Documents\Cursor\Ollama Testing
```

**Linux/Mac:**
```bash
cd "/path/to/Ollama Testing"
```

### Step 2: Install Python Dependencies

Install the required Python package (only `requests` is needed):

```bash
pip install -r requirements.txt
```

**Expected Output:**
```
Collecting requests>=2.31.0
...
Successfully installed requests-2.31.0
```

---

## ⚠️ CRITICAL: Set OLLAMA_NUM_PARALLEL Before Testing

**Before running any tests**, you MUST configure `OLLAMA_NUM_PARALLEL` to match your testing needs. Skipping this step will cause timeout cascades and test failures.

### Why This Matters

- **Default (`OLLAMA_NUM_PARALLEL=1`)**: Ollama processes only 1 request at a time
  - High-concurrency tests (50+ parallel requests) will timeout
  - After ~400 requests, the system enters an unrecoverable failure state
  - **This was the root cause of your cascading failures!**

- **Recommended (`OLLAMA_NUM_PARALLEL=50`)**: Handles 50 concurrent requests
  - Supports high-concurrency testing
  - Prevents queue overflow and timeout cascades
  - Required for tests with `--parallel 20` or higher

### Quick Decision Guide

**Choose based on your test parameters:**

| Test Configuration | Recommended Setting | Command |
|-------------------|---------------------|---------|
| `--parallel 4` or less | `OLLAMA_NUM_PARALLEL=4` | Small-scale testing |
| `--parallel 5-20` | `OLLAMA_NUM_PARALLEL=20` | Medium testing |
| `--parallel 50-200` | `OLLAMA_NUM_PARALLEL=50` | Large-scale testing |
| Production server | `OLLAMA_NUM_PARALLEL=10-20` | Balance performance/resources |

### How to Set It

#### Scenario 1: Ollama is NOT Currently Running (Easiest)

**Windows (PowerShell as Administrator):**

1. Right-click Start → **Windows PowerShell (Admin)**
2. Run:
```powershell
[System.Environment]::SetEnvironmentVariable('OLLAMA_NUM_PARALLEL', '50', 'Machine')
```
3. Start Ollama (from Start menu or run `ollama serve`)

**Linux/Mac:**

1. Add to your shell profile (`~/.bashrc`, `~/.zshrc`, or `~/.profile`):
```bash
export OLLAMA_NUM_PARALLEL=50
```
2. Reload your shell:
```bash
source ~/.bashrc  # or ~/.zshrc
```
3. Start Ollama:
```bash
ollama serve
```

#### Scenario 2: Ollama IS Currently Running (Need to Restart)

**Windows:**

1. **Set the variable** (PowerShell as Admin):
```powershell
[System.Environment]::SetEnvironmentVariable('OLLAMA_NUM_PARALLEL', '50', 'Machine')
```

2. **Kill all Ollama processes:**
```cmd
taskkill /F /IM ollama.exe
```

3. **Restart Ollama** (one of these methods):
   - **Option A:** Start Ollama from Start menu (recommended)
   - **Option B:** Run in command prompt:
     ```cmd
     ollama serve
     ```

**Linux/Mac:**

1. **Set the variable:**
```bash
export OLLAMA_NUM_PARALLEL=50
echo 'export OLLAMA_NUM_PARALLEL=50' >> ~/.bashrc
source ~/.bashrc
```

2. **Kill Ollama:**
```bash
pkill ollama
```

3. **Restart Ollama:**
```bash
ollama serve
```

### Verify Configuration

After setting and restarting, verify it worked:

**Method 1: Check Environment Variable**

Windows (PowerShell):
```powershell
[System.Environment]::GetEnvironmentVariable('OLLAMA_NUM_PARALLEL', 'Machine')
```

Linux/Mac:
```bash
echo $OLLAMA_NUM_PARALLEL
```

Expected output: `50` (or whatever you set)

**Method 2: Check Ollama Server Logs**

When Ollama starts, look for this line in the logs:
```
OLLAMA_NUM_PARALLEL:50
```

**Method 3: Run a Quick Test**

```bash
python ollama_config_tester.py --model TinyLlama:latest --total 20 --parallel 20
```

If all 20 requests succeed with "Estimated parallelism: ~18-20", you're configured correctly!

### Common Issues

**Issue: "I set the variable but tests still fail"**
- Solution: You forgot to restart Ollama! Environment variables only take effect when the process starts.

**Issue: "tasklist shows multiple ollama.exe processes"**
- Solution: Kill them all and restart cleanly:
  ```cmd
  taskkill /F /IM ollama.exe
  ollama serve
  ```

**Issue: "Variable shows correct value but server logs show OLLAMA_NUM_PARALLEL:1"**
- Solution: You set it in your user environment but Ollama is running as a service. Set it as a system variable (use `/M` flag with `setx` or `'Machine'` with PowerShell).

---

## Method 1: Quick Start (Recommended for First-Time Users)

This is the easiest way to run the tests using the provided convenience scripts.

**⚠️ IMPORTANT:** Make sure you've set `OLLAMA_NUM_PARALLEL` (see section above) before running these tests!

### Windows Users

#### Step 1: Open Command Prompt
- Press `Win + R`
- Type `cmd` and press Enter

#### Step 2: Navigate to Project Directory
```cmd
cd C:\Users\chris\OneDrive\Documents\Cursor\Ollama Testing
```

#### Step 3: Run the Test Script
```cmd
run_test.bat
```

This will automatically:
- Check for dependencies
- Install them if needed
- Run the behavioral test on your local Ollama instance

**What you'll see:**
```
============================================================
  Ollama Configuration Behavioral Test Suite
============================================================

✓ Connected to Ollama server (Version: 0.1.17)
✓ Found 2 available model(s): llama2, mistral
...
```

### Linux/Mac Users

#### Step 1: Open Terminal
- Mac: `Cmd + Space`, type "Terminal"
- Linux: `Ctrl + Alt + T`

#### Step 2: Navigate to Project Directory
```bash
cd "/path/to/Ollama Testing"
```

#### Step 3: Make Script Executable (First Time Only)
```bash
chmod +x run_test.sh
```

#### Step 4: Run the Test Script
```bash
./run_test.sh
```

---

## Method 2: Running Tests Directly with Python

This method gives you more control over the test parameters.

**⚠️ PREREQUISITE:** Ensure you've set `OLLAMA_NUM_PARALLEL` appropriately (see [Critical Configuration](#️-critical-set-ollama_num_parallel-before-testing) section above) BEFORE running these tests!

### Option A: Behavioral Test (Recommended)

This test actively probes your Ollama server to estimate configuration values.

#### Step 1: Run the Behavioral Tester

**Interactive Mode (Recommended for First-Time Users):**
```bash
python ollama_config_tester.py
```

The test will guide you through three interactive selections:

**1. Model Selection:**
```
======================================================================
  Available Models
======================================================================

  1. mistral:latest
  2. TinyLlama:latest
  3. wizardlm2:7b
  4. phi3:mini
  5. llama3:latest
  6. gemma3:4b

======================================================================

Select a model to test (1-6):
```

**2. Total Requests Configuration:**
```
======================================================================
  Test Configuration
======================================================================

How many total test requests to send? (default: 5): 10
```

**3. Parallel Requests Configuration:**
```
How many requests in parallel? (1-10, default: 5): 2
```

The test will show you the configuration before starting:
```
======================================================================
✓ Test Configuration:
======================================================================
  Total requests: 10
  Parallel at once: 2
  Batches: 5
======================================================================
```

**Command-Line Configuration:**

You can also specify everything via command line to skip the interactive prompts:

**Specify model only (will still prompt for test configuration):**
```bash
python ollama_config_tester.py --model mistral:latest
```

**Full command-line configuration:**
```bash
python ollama_config_tester.py --model phi3:mini --total 10 --parallel 2
```

This will:
- Test the `phi3:mini` model
- Send 10 total requests
- Run 2 requests in parallel at a time
- Execute in 5 batches
- Show what OLLAMA_NUM_PARALLEL is detected to be

**More examples:**
```bash
# Quick test: 4 requests, all in parallel
python ollama_config_tester.py --model llama3:latest --total 4 --parallel 4

# Stress test: 20 requests, 5 at a time
python ollama_config_tester.py --model mistral:latest --total 20 --parallel 5

# Sequential test: 10 requests, 1 at a time
python ollama_config_tester.py --model phi3:mini --total 10 --parallel 1
```

#### Step 2: Watch the Output

The test will:
1. **Connect to Ollama** and show the version
2. **List available models** and let you choose one
3. **Test parallel request handling** by sending simultaneous requests to your chosen model
4. **Measure Time To First Token (TTFT)** for realistic user experience
5. **Show estimates** for `OLLAMA_NUM_PARALLEL`

#### Step 3: Review the Results

At the end, you'll see a summary showing what OLLAMA_NUM_PARALLEL is detected to be:

```
======================================================================
  Configuration Summary
======================================================================

  Tested Model: phi3:mini
  Total Requests: 10
  Parallel at Once: 2

  Server Configuration:
  OLLAMA_NUM_PARALLEL (detected): ~2

======================================================================
```

The detected value is based on analyzing how the server handled the parallel requests.

### Option B: Basic API Query Test

This test only queries the Ollama API without running behavioral tests.

```bash
python ollama_test_harness.py
```

**When to use this:**
- Quick connectivity check
- View available models
- See currently running models
- You don't want to send test requests

### Testing a Remote Ollama Server

If your Ollama instance is on a different machine:

```bash
python ollama_config_tester.py --url http://192.168.1.100:11434
```

Or with the runner script:

**Windows:**
```cmd
run_test.bat behavioral http://192.168.1.100:11434
```

**Linux/Mac:**
```bash
./run_test.sh behavioral http://192.168.1.100:11434
```

### Adjusting Test Parameters

**Choose a specific model to test:**

```bash
python ollama_config_tester.py --model llama3:latest
```

**Set total and parallel requests:**

```bash
python ollama_config_tester.py --total 10 --parallel 2
```

This will send 10 total requests, 2 at a time (5 batches).

**Combine all options:**

```bash
python ollama_config_tester.py --model phi3:mini --total 8 --parallel 4
```

**Understanding the parameters:**
- `--total` (or `--total-requests`): Total number of requests to send
- `--parallel` (or `--parallel-requests`): How many run simultaneously
- `--model`: Which model to test
- `--url`: Server URL (default: http://localhost:11434)

---

## Method 3: Configuration-Based Testing

**⚠️ PREREQUISITE:** Ensure you've set `OLLAMA_NUM_PARALLEL` appropriately (see [Critical Configuration](#️-critical-set-ollama_num_parallel-before-testing) section above) BEFORE running these tests!

This method is best for:
- Repeated testing with the same settings
- Validating expected configuration values
- CI/CD integration

### Step 1: Create Your Configuration File

Copy the example configuration:

**Windows:**
```cmd
copy config.json.example config.json
```

**Linux/Mac:**
```bash
cp config.json.example config.json
```

### Step 2: Edit the Configuration

Open `config.json` in your text editor:

```json
{
  "ollama": {
    "base_url": "http://localhost:11434",
    "timeout": 30,
    "description": "Default Ollama instance"
  },
  "test_settings": {
    "parallel_requests": 5,
    "request_timeout": 30,
    "test_models": ["llama2", "mistral"],
    "description": "Configuration for behavioral testing"
  },
  "expected_config": {
    "OLLAMA_NUM_PARALLEL": 1,
    "OLLAMA_MAX_LOADED_MODELS": 1,
    "description": "Expected configuration values for validation"
  }
}
```

**Customize:**
- `base_url`: Change if Ollama is on a different server
- `parallel_requests`: Number of simultaneous requests to test
- `test_models`: List the models you want to test with
- `expected_config`: Set what you expect the configuration to be

### Step 3: Run Tests with Configuration

```bash
python run_with_config.py
```

The tool will:
1. Load your configuration
2. Run the tests
3. Compare actual results with expected values
4. Report any discrepancies

---

## Understanding Your Results

### Parallel Request Test Results

**What you'll see:**
```
Testing Parallel Request Handling (OLLAMA_NUM_PARALLEL)
============================================================
Model: phi3:mini
Total requests: 6
Parallel at once: 2
Measuring Time To First Token (TTFT) - simulating real user experience

--- Batch 1/3 (2 requests) ---
  ✓ Request 0: Started 14:30:15.234 → Ended 14:30:17.484 (2.25s TTFT)
  ✓ Request 1: Started 14:30:15.237 → Ended 14:30:17.517 (2.28s TTFT)
  Batch time: 2.28s

--- Batch 2/3 (2 requests) ---
  ✓ Request 2: Started 14:30:17.520 → Ended 14:30:19.610 (2.09s TTFT)
  ✓ Request 3: Started 14:30:17.522 → Ended 14:30:19.702 (2.18s TTFT)
  Batch time: 2.18s

--- Batch 3/3 (2 requests) ---
  ✓ Request 4: Started 14:30:19.706 → Ended 14:30:21.836 (2.13s TTFT)
  ✓ Request 5: Started 14:30:19.708 → Ended 14:30:21.958 (2.25s TTFT)
  Batch time: 2.25s

============================================================
Overall Results:
============================================================
  Total time: 6.72s
  Successful requests: 6/6
  Average Time To First Token (TTFT): 2.20s
  (Time from hitting enter to seeing first response)

  Estimated parallelism: ~2.0
  (If value is close to 2, requests ran in parallel)
  (If value is close to 1, requests ran sequentially)
```

**Understanding the Timestamps:**

Notice the start times in each batch:
- Request 0: Started at `14:30:15.234`
- Request 1: Started at `14:30:15.237` (only 3ms later!)

This **proves** the requests are running in parallel - they started almost simultaneously!

**What is Time To First Token (TTFT)?**

TTFT measures the time from when you hit enter on your question to when the console starts showing you the response - just like real usage! This is much faster and more accurate than waiting for the complete response, making the tests:
- ✅ **Faster** - Usually under 1 second instead of 3-5 seconds per request
- ✅ **More realistic** - Simulates actual user experience
- ✅ **More accurate** - Measures perceived responsiveness, not generation speed

**How to interpret:**

| Estimated Parallelism | What It Means | Likely OLLAMA_NUM_PARALLEL |
|----------------------|---------------|---------------------------|
| Close to number of requests (e.g., ~4.9 out of 5) | Requests processed in parallel | ≥ 5 |
| Around 2-3 (out of 5 requests) | Partial parallelism | 2-3 |
| Close to 1 | Sequential processing | 1 (default) |

### Max Loaded Models Test Results

**What you'll see:**
```
Testing Maximum Loaded Models (OLLAMA_MAX_LOADED_MODELS)
============================================================
Loading model 1: llama2
  ✓ Model loaded successfully (2.34s)
  Running models: 1
  Models: llama2

Loading model 2: mistral
  ✓ Model loaded successfully (1.89s)
  Running models: 2
  Models: llama2, mistral

Loading model 3: codellama
  ✓ Model loaded successfully (2.01s)
  Running models: 2
  Models: mistral, codellama

Analysis:
  Maximum models observed running simultaneously: 2
  This suggests OLLAMA_MAX_LOADED_MODELS might be: 2
```

**How to interpret:**

- **Running models count stays constant** = You've hit the limit
- In the example above, even after loading 3 models, only 2 remain loaded
- The oldest model (llama2) was unloaded when the 3rd model was loaded
- **Result:** `OLLAMA_MAX_LOADED_MODELS = 2`

### JSON Output

At the end of each test, you'll see complete results in JSON format:

```json
{
  "version": "0.1.17",
  "available_models": ["llama2", "mistral"],
  "parallel_test": {
    "total_time": 2.45,
    "avg_request_time": 2.38,
    "successful_requests": 5,
    "total_requests": 5,
    "estimated_parallel": 4.9
  },
  "max_models_test": {
    "max_observed": 2,
    "estimated_max_loaded_models": 2,
    "history": [...]
  }
}
```

This JSON can be:
- Saved to a file for records
- Parsed by other tools
- Used in automated testing pipelines

---

## Advanced Usage

### Running Example Scripts

View programmatic usage examples:

```bash
python example_usage.py
```

Run specific examples:

```bash
python example_usage.py 1  # Basic query example
python example_usage.py 2  # Behavioral test example
python example_usage.py 3  # Custom workflow example
```

### Using the Runner Script Options

The `run_test.bat` and `run_test.sh` scripts support multiple modes:

**Run basic API query:**
```bash
run_test.bat basic           # Windows
./run_test.sh basic          # Linux/Mac
```

**Run behavioral test (default):**
```bash
run_test.bat behavioral      # Windows
./run_test.sh behavioral     # Linux/Mac
```

**Run with remote server:**
```bash
run_test.bat behavioral http://remote-server:11434      # Windows
./run_test.sh behavioral http://remote-server:11434     # Linux/Mac
```

**Run examples:**
```bash
run_test.bat example         # Windows
./run_test.sh example        # Linux/Mac
```

### Integrating into Your Own Code

You can import the test harness classes into your own Python scripts:

```python
from ollama_config_tester import OllamaConfigTester

# Create tester instance
tester = OllamaConfigTester("http://localhost:11434")

# Run full test suite
tester.run_full_test(num_parallel_requests=5)

# Access results
print(tester.results)
```

See `example_usage.py` for more integration examples.

---

## Troubleshooting

### Problem: Tests Timing Out / Most Requests Fail After ~400 Requests

**Symptoms:**
- First few batches succeed (✓ 100 requests successful)
- Later batches suddenly fail (✗ 99 timeouts at ~32 seconds)
- Only 1-2 requests per batch succeed
- Consistent failure at same point (e.g., Batch 5)

**Root Cause:**

This happens due to **TWO issues** that often occur together:

1. **`OLLAMA_NUM_PARALLEL=1` (Default)**: Only processes 1 request at a time
   - With 100 parallel requests, 99 wait in queue
   - Queue builds up faster than it can drain
   - Requests timeout after 30 seconds waiting

2. **Connection Leak** (Fixed in latest version): Earlier versions didn't properly close streaming connections

**Solution:**

**Step 1: Increase OLLAMA_NUM_PARALLEL (REQUIRED)**

**Windows (PowerShell as Administrator):**
```powershell
[System.Environment]::SetEnvironmentVariable('OLLAMA_NUM_PARALLEL', '4', 'Machine')
```

**Linux/Mac:**
```bash
export OLLAMA_NUM_PARALLEL=4
echo 'export OLLAMA_NUM_PARALLEL=4' >> ~/.bashrc  # Make it permanent
```

**Step 2: Restart Ollama**

**Windows:**
```cmd
taskkill /F /IM ollama.exe
ollama serve
```

**Linux/Mac:**
```bash
pkill ollama
ollama serve
```

**Step 3: Verify Configuration**

When Ollama starts, check the logs for:
```
OLLAMA_NUM_PARALLEL:4
```

**Step 4: Update Test Script (if using old version)**

Ensure you're using the latest `ollama_config_tester.py` which includes connection leak fixes. See `CONNECTION_LEAK_FIX.md` for technical details.

**Expected Results After Fix:**
- All batches complete successfully
- Consistent performance across all batches
- No timeout cascades

---

### Problem: "Failed to connect to Ollama server"

**Solution:**

1. **Check if Ollama is running:**
   ```bash
   curl http://localhost:11434/api/version
   ```

2. **Start Ollama if it's not running:**
   - Windows: Launch Ollama from Start menu
   - Linux/Mac: Run `ollama serve` in a terminal

3. **Check the port:**
   - Default is 11434
   - If you changed it, specify with `--url http://localhost:YOUR_PORT`

### Problem: "No models available for testing"

**Solution:**

Install at least one model:
```bash
ollama pull llama2
```

Verify it's installed:
```bash
ollama list
```

### Problem: "Need at least 2 models to test OLLAMA_MAX_LOADED_MODELS"

**Solution:**

This warning appears when you only have one model. The test can still run, but the max loaded models test will be skipped.

To get full test results, install a second model:
```bash
ollama pull mistral
```

### Problem: Requests are timing out

**Solution:**

1. **Increase timeout in code:**
   Edit the test script and increase timeout values

2. **Or use smaller models:**
   Smaller models respond faster. Try:
   ```bash
   ollama pull phi
   ```

3. **Check server resources:**
   Ollama needs sufficient RAM/VRAM. Close other applications.

### Problem: "ModuleNotFoundError: No module named 'requests'"

**Solution:**

Install dependencies:
```bash
pip install -r requirements.txt
```

Or install directly:
```bash
pip install requests
```

### Problem: Permission denied on `run_test.sh` (Linux/Mac)

**Solution:**

Make the script executable:
```bash
chmod +x run_test.sh
```

### Problem: Results don't match expectations

**Possible reasons:**

1. **Server under load:** Other requests might be interfering
2. **Model loading times vary:** Large models take longer to load
3. **Network latency:** For remote servers, network delays affect timing
4. **Caching effects:** First model load is slower than subsequent loads

**Try:**
- Run the test multiple times
- Close other applications using Ollama
- Use models of similar size for consistent results

---

## Quick Reference Commands

### First Time Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Make scripts executable (Linux/Mac only)
chmod +x run_test.sh

# Install test models
ollama pull llama2
ollama pull mistral
```

### Running Tests

```bash
# Quickest method - use runner script
run_test.bat              # Windows
./run_test.sh             # Linux/Mac

# Interactive mode - prompts for everything (RECOMMENDED)
python ollama_config_tester.py

# Specify model only (still prompts for test config)
python ollama_config_tester.py --model mistral:latest

# Full command-line config
python ollama_config_tester.py --model phi3:mini --total 10 --parallel 2

# Quick test - 4 requests all in parallel
python ollama_config_tester.py --model llama3:latest --total 4 --parallel 4

# Test remote server
python ollama_config_tester.py --url http://remote-host:11434 --model llama3:latest --total 5 --parallel 2

# Configuration-based testing
cp config.json.example config.json
# Edit config.json with your settings
python run_with_config.py
```

### Checking Ollama Status

```bash
# Check version
curl http://localhost:11434/api/version

# List installed models
ollama list

# See running models
curl http://localhost:11434/api/ps
```

---

## Next Steps

After successfully running the tests:

1. **Document your configuration:** Save the JSON output for your records
2. **Adjust Ollama settings:** Based on the results, you may want to change `OLLAMA_NUM_PARALLEL` or `OLLAMA_MAX_LOADED_MODELS` on your server
3. **Automate testing:** Add to your CI/CD pipeline using `run_with_config.py`
4. **Monitor regularly:** Run tests after configuration changes to verify behavior

---

## Additional Resources

- **Main Documentation:** See `README.md` for complete feature list
- **Quick Start:** See `QUICKSTART.md` for condensed instructions
- **Project Overview:** See `PROJECT_SUMMARY.md` for high-level architecture
- **Code Examples:** See `example_usage.py` for integration patterns

---

## Need Help?

If you encounter issues not covered in this guide:

1. Check the Ollama documentation: [ollama.ai/docs](https://ollama.ai)
2. Review the project files for additional details
3. Check that all prerequisites are met
4. Try running with verbose output or debug mode

---

**Happy Testing!** 🚀

*Last Updated: October 2024*

