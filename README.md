# IR Poli Generator

A graphical tool for generating and measuring Room Impulse Responses (RIR) using sine sweep signals. Built with PyQt6, matplotlib, and sounddevice, it allows you to generate sweeps, record responses, and save results with a modern GUI.

## Features
- Generate sine sweep signals for RIR measurement
- Record audio using your soundcard
- Visualize generated sweeps and measured RIRs
- Save all results in a chosen output folder
- Export plots to PDF

## Requirements
- Python 3.9+
- See `requirements.txt` for required packages

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/GraphicAudioCoder/IrPoliGenerator.git
   cd IrPoliGenerator
   ```
2. (Recommended) Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage
1. Run the main application:
   ```bash
   python main.py
   ```
2. Use the GUI to:
   - Select audio devices
   - Generate a sweep
   - Record the RIR
   - Choose the output folder for saving results
   - Export plots as PDF

## Notes
- The application saves all recordings and results in a `recorded` subfolder inside your selected output folder.
- For best results, use a good quality soundcard and microphone.
- If you encounter issues with audio devices, ensure your drivers are up to date.

## License
MIT License

## Authors
- Riccardo Giovanni Rosso
- GraphicAudioCoder
