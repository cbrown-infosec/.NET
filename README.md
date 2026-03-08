# .NET Updater

This repository contains a simple Python script that acts as a wrapper for a
PowerShell script to check for and install updates to the Microsoft .NET
Framework (specifically version 4.8).  After execution the script can send an
email summarising the actions taken.

## Usage

The functionality is exposed via the `run()` function in
`.NETUpdater.py`::

```python
from .NETUpdater import run

result = run()
print(result['stdout'])
```

Currently there is no direct command‑line interface, but the Python module may
be adapted to parse `sys.argv` if desired.

## Requirements

* Windows with PowerShell available
* Network access to the configured SMTP server if email notifications are
  enabled

## License

MIT (see `LICENSE`)
