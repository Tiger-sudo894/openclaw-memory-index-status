# OpenClaw Memory Index Status

Small CLI report for checking OpenClaw memory embedding/index health across agents.

## Usage

```bash
python3 check_memory_index.py
```

By default the script calls `openclaw memory status --json`. Override the binary or agent order with environment variables:

```bash
OPENCLAW_BIN=/path/to/openclaw AGENT_ORDER=main,linkedin-bee python3 check_memory_index.py
```

