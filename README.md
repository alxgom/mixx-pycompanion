# Mixxx PyCompanion

https://github.com/user-attachments/assets/2b85fef4-6505-4777-bc13-529da84a60db

## Overview

Mixxx PyCompanion is a real-time visualization tool designed for Swing DJs using Mixxx. It connects to the Mixxx SQLite database to fetch live track information and displays it in a modern, web-based interface embedded in a desktop application.

## Features

- **Real-time Synchronization**: Polls the Mixxx database every 5 seconds to detect the latest playlist and tracks.
- **Live Visualization**: Displays BPM, Artist, and Title of the current session tracks.
- **Hybrid Architecture**:
  - **Backend**: Python with Flask serving the API.
  - **Frontend**: D3.js for dynamic data visualization.
  - **Desktop App**: PyQt6 wrapper for a seamless standalone experience.
- **Standalone Executable**: Can be built into a single `.exe` file for easy distribution.

## Installation & Development

### Prerequisites

- Python 3.13+
- [Poetry](https://python-poetry.org/) for dependency management.
- [Mixxx](https://mixxx.org/) installed (for the database).

### Running from Source

1. Clone the repository:
   ```bash
   git clone https://github.com/alxgom/mixx-pycompanion.git
   cd mixx-pycompanion
   ```
2. Install dependencies:
   ```bash
   poetry install
   ```
3. Run the application:
   ```bash
   poetry run start
   ```

### Building the Executable

To create a standalone `.exe` file:

```bash
poetry run pyinstaller main.spec
```

The output will be in the `dist/` folder.

## Technologies

- **Python 3.13**
- **Flask**: Web server and API.
- **PyQt6**: Desktop GUI framework (WebEngine).
- **SQLite**: Database integration.
- **HTML/CSS/JS**: UI rendering.
