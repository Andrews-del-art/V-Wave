# V-WAVE

**A Digital Voting Management System**

V-WAVE is a digital voting application designed to support the management of school elections.

## Features

- Candidate registration and management
- Voter interface
- Administrative dashboard
- Election results management
- Database integration
- Hardware integration using RFID and Arduino

## Technologies Used

- Python
- Kivy
- SQLite
- Arduino / C++

## Project Structure

- `UI/` – Application interface files
- `database/` – Database-related code
- `db/` – Database management modules
- `main.py` – Main application entry point
- `mainhardwarecode/` – Arduino hardware code

## Status

Developed as a school election management project.

# VWaveAppFiles app

## Run the app

### uv

Run as a desktop app:

```
uv run flet run
```

Run as a web app:

```
uv run flet run --web
```

### Poetry

Install dependencies from `pyproject.toml`:

```
poetry install
```

Run as a desktop app:

```
poetry run flet run
```

Run as a web app:

```
poetry run flet run --web
```

For more details on running the app, refer to the [Getting Started Guide](https://flet.dev/docs/getting-started/).

## Build the app

### Android

```
flet build apk -v
```

For more details on building and signing `.apk` or `.aab`, refer to the [Android Packaging Guide](https://flet.dev/docs/publish/android/).

### iOS

```
flet build ipa -v
```

For more details on building and signing `.ipa`, refer to the [iOS Packaging Guide](https://flet.dev/docs/publish/ios/).

### macOS

```
flet build macos -v
```

For more details on building macOS package, refer to the [macOS Packaging Guide](https://flet.dev/docs/publish/macos/).

### Linux

```
flet build linux -v
```

For more details on building Linux package, refer to the [Linux Packaging Guide](https://flet.dev/docs/publish/linux/).

### Windows

```
flet build windows -v
```

For more details on building Windows package, refer to the [Windows Packaging Guide](https://flet.dev/docs/publish/windows/).