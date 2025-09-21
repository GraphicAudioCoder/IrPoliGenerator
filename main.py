import sys
import os
import json
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QPushButton, QComboBox, QLabel, QSpinBox, 
                             QDoubleSpinBox, QFileDialog, QTextEdit, QTabWidget,
                             QGroupBox, QGridLayout, QColorDialog, QScrollArea)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QFontDatabase, QColor
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import numpy as np
import sounddevice as sd

# Import local modules
import stimulus as stim
import utils as utils

class SweepGeneratorGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IR Poli Generator - RIR Measurement")
        self.setGeometry(100, 100, 1200, 800)
        
        # Initialize variables
        self.output_folder = os.getcwd()
        self.test_stimulus = None
        self.recorded_data = None
        self.rir_data = None
        
        # Color configuration and settings (default values)
        self.config = {
            'output_folder': self.output_folder,
            'plot_bg_color': '#2a2a2a',
            'plot_line_color': '#00d4ff'
        }
        
        self.load_config()
        self.init_ui()
        self.apply_dark_theme()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)

        # Left panel - controls with scroll
        controls_widget = QWidget()
        controls_layout = QVBoxLayout(controls_widget)
        controls_layout.setSpacing(6)  # Reduced spacing between groups
        
        # Scroll area for controls
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(controls_widget)
        scroll_area.setFixedWidth(340)  # Increased from 320 for the scrollbar
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        # Audio devices group
        device_group = QGroupBox("Audio Devices")
        device_layout = QGridLayout(device_group)

        self.input_device_combo = QComboBox()
        self.output_device_combo = QComboBox()

        device_layout.addWidget(QLabel("Input Device:"), 0, 0)
        device_layout.addWidget(self.input_device_combo, 0, 1)
        device_layout.addWidget(QLabel("Output Device:"), 1, 0)
        device_layout.addWidget(self.output_device_combo, 1, 1)

        refresh_btn = QPushButton("Refresh Devices")
        refresh_btn.clicked.connect(self.refresh_devices)
        device_layout.addWidget(refresh_btn, 2, 0, 1, 2)

        # Sweep parameters group
        params_group = QGroupBox("Sweep Parameters")
        params_layout = QGridLayout(params_group)

        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(1, 60)
        self.duration_spin.setValue(5)
        self.duration_spin.setSuffix(" sec")
        self.duration_spin.setButtonSymbols(QSpinBox.ButtonSymbols.PlusMinus)

        self.amplitude_spin = QDoubleSpinBox()
        self.amplitude_spin.setRange(0.01, 1.0)
        self.amplitude_spin.setValue(0.2)
        self.amplitude_spin.setDecimals(2)
        self.amplitude_spin.setSingleStep(0.01)
        self.amplitude_spin.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.PlusMinus)

        self.fs_combo = QComboBox()
        self.fs_combo.addItems(["44100", "48000", "96000"])

        params_layout.addWidget(QLabel("Duration:"), 0, 0)
        params_layout.addWidget(self.duration_spin, 0, 1)
        params_layout.addWidget(QLabel("Amplitude:"), 1, 0)
        params_layout.addWidget(self.amplitude_spin, 1, 1)
        params_layout.addWidget(QLabel("Sample Rate:"), 2, 0)
        params_layout.addWidget(self.fs_combo, 2, 1)

        # Actions group
        actions_group = QGroupBox("Actions")
        actions_layout = QVBoxLayout(actions_group)

        self.generate_btn = QPushButton("Generate Sweep")
        self.generate_btn.clicked.connect(self.generate_sweep)

        self.record_btn = QPushButton("Record RIR")
        self.record_btn.clicked.connect(self.record_rir)
        self.record_btn.setEnabled(False)

        self.save_btn = QPushButton("Choose Output Folder")
        self.save_btn.clicked.connect(self.choose_output_folder)

        self.folder_label = QLabel(f"Output: {self.output_folder}")
        self.folder_label.setWordWrap(True)

        actions_layout.addWidget(self.generate_btn)
        actions_layout.addWidget(self.record_btn)
        actions_layout.addWidget(self.save_btn)
        actions_layout.addWidget(self.folder_label)

        # Plot configuration group
        plot_config_group = QGroupBox("Plot Configuration")
        plot_config_layout = QGridLayout(plot_config_group)

        # Plot background color
        self.bg_color_btn = QPushButton()
        self.bg_color_btn.setFixedSize(40, 30)
        self.bg_color_btn.setStyleSheet(f"background-color: {self.config['plot_bg_color']}; border: 2px solid #5d5d5d; border-radius: 4px;")
        self.bg_color_btn.clicked.connect(self.choose_bg_color)

        # Plot line color
        self.line_color_btn = QPushButton()
        self.line_color_btn.setFixedSize(40, 30)
        self.line_color_btn.setStyleSheet(f"background-color: {self.config['plot_line_color']}; border: 2px solid #5d5d5d; border-radius: 4px;")
        self.line_color_btn.clicked.connect(self.choose_line_color)

        # Export PDF button
        self.export_pdf_btn = QPushButton("Export PDF")
        self.export_pdf_btn.clicked.connect(self.export_plots_pdf)

        plot_config_layout.addWidget(QLabel("Background:"), 0, 0)
        plot_config_layout.addWidget(self.bg_color_btn, 0, 1)
        plot_config_layout.addWidget(QLabel("Line Color:"), 1, 0)
        plot_config_layout.addWidget(self.line_color_btn, 1, 1)
        plot_config_layout.addWidget(self.export_pdf_btn, 2, 0, 1, 2)

        # Console output
        console_group = QGroupBox("Console Output")
        console_layout = QVBoxLayout(console_group)
        self.console = QTextEdit()
        self.console.setMaximumHeight(80)  # Further reduced from 100 to 80
        console_layout.addWidget(self.console)

        # Clear Console button
        self.clear_console_btn = QPushButton("Clear Console")
        self.clear_console_btn.setObjectName("clearConsoleButton")
        self.clear_console_btn.clicked.connect(self.clear_console)
        console_layout.addWidget(self.clear_console_btn)

        # Add groups to controls layout
        controls_layout.addWidget(device_group)
        controls_layout.addWidget(params_group)
        controls_layout.addWidget(actions_group)
        controls_layout.addWidget(plot_config_group)
        controls_layout.addWidget(console_group)
        controls_layout.addStretch()

        # Now that console exists, update device list
        self.refresh_devices()

        # Right panel - plots
        plots_widget = QTabWidget()

        # Sweep tab with toolbar
        sweep_tab = QWidget()
        sweep_layout = QVBoxLayout(sweep_tab)
        self.sweep_canvas = PlotCanvas(self.config['plot_bg_color'], self.config['plot_line_color'])
        self.sweep_toolbar = NavigationToolbar(self.sweep_canvas, self)
        self.sweep_toolbar.setStyleSheet("QToolBar { background-color: #2a2a2a; border: none; }")
        sweep_layout.addWidget(self.sweep_toolbar)
        sweep_layout.addWidget(self.sweep_canvas)
        plots_widget.addTab(sweep_tab, "Generated Sweep")

        # RIR tab with toolbar
        rir_tab = QWidget()
        rir_layout = QVBoxLayout(rir_tab)
        self.rir_canvas = PlotCanvas(self.config['plot_bg_color'], self.config['plot_line_color'])
        self.rir_toolbar = NavigationToolbar(self.rir_canvas, self)
        self.rir_toolbar.setStyleSheet("QToolBar { background-color: #2a2a2a; border: none; }")
        rir_layout.addWidget(self.rir_toolbar)
        rir_layout.addWidget(self.rir_canvas)
        plots_widget.addTab(rir_tab, "Room Impulse Response")

        # Add to main layout
        main_layout.addWidget(scroll_area)
        main_layout.addWidget(plots_widget)

    def clear_console(self):
        self.console.clear()
        
    def refresh_devices(self):
        self.input_device_combo.clear()
        self.output_device_combo.clear()

        devices = sd.query_devices()

        input_items = []
        output_items = []
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                text = f"{i}: {device['name']}"
                self.input_device_combo.addItem(text, i)
                input_items.append(text)
            if device['max_output_channels'] > 0:
                text = f"{i}: {device['name']}"
                self.output_device_combo.addItem(text, i)
                output_items.append(text)

        # Restore original combo width, but set popup (dropdown) view width to fit longest item
        fm = self.input_device_combo.fontMetrics()
        if input_items:
            max_input_width = max(fm.horizontalAdvance(text) for text in input_items) + 40  # padding for arrow
            self.input_device_combo.view().setMinimumWidth(max_input_width)
        if output_items:
            max_output_width = max(fm.horizontalAdvance(text) for text in output_items) + 40
            self.output_device_combo.view().setMinimumWidth(max_output_width)

        self.log(f"Found {len(devices)} audio devices")
        
    def generate_sweep(self):
        try:
            fs = int(self.fs_combo.currentText())
            duration = self.duration_spin.value()
            amplitude = self.amplitude_spin.value()
            
            self.test_stimulus = stim.stimulus('sinesweep', fs)
            self.test_stimulus.generate(fs, duration, amplitude, 1, 1, 1, [0, 0])
            
            # Plot sweep
            time_axis = np.arange(len(self.test_stimulus.signal)) / fs
            self.sweep_canvas.plot(time_axis, self.test_stimulus.signal.flatten(), 
                                 'Generated Sine Sweep', 'Time [s]', 'Amplitude')
            
            self.record_btn.setEnabled(True)
            self.log(f"Sweep generated: {duration}s, {amplitude:.2f} amplitude, {fs}Hz")
            
        except Exception as e:
            self.log(f"Error generating sweep: {e}")
            
    def record_rir(self):
        try:
            input_device = self.input_device_combo.currentData()
            output_device = self.output_device_combo.currentData()
            fs = int(self.fs_combo.currentText())
            
            self.log("Starting recording...")
            
            # Record
            self.recorded_data = utils.record(self.test_stimulus.signal, fs, [1], [1])
            
            # Deconvolve
            self.rir_data = self.test_stimulus.deconvolve(self.recorded_data)
            
            # Truncate RIR
            lenRIR = 1.2
            startId = self.test_stimulus.signal.shape[0] - fs - 1
            endId = startId + int(lenRIR * fs)
            rir_truncated = self.rir_data[startId:endId, :]
            
            # Plot RIR
            time_axis = np.arange(len(rir_truncated)) / fs
            self.rir_canvas.plot(time_axis, rir_truncated.flatten(),
                               'Room Impulse Response', 'Time [s]', 'Amplitude')
            
            # Save in chosen output folder
            startIdToSave = startId - int(fs/2)
            rir_to_save = self.rir_data[startIdToSave:endId, :]
            
            # Save using the selected output folder as base
            utils.saverecording(
                rir_truncated, rir_to_save, 
                self.test_stimulus.signal, self.recorded_data, fs,
                base_output_dir=self.output_folder
            )
            self.log(f"Recording completed and saved to: {self.output_folder}/recorded")
            
        except Exception as e:
            self.log(f"Error during recording: {e}")
            
    def choose_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose Output Folder")
        if folder:
            self.output_folder = folder
            self.config['output_folder'] = folder
            self.folder_label.setText(f"Output: {folder}")
            self.save_config()
            
    def choose_bg_color(self):
        color = QColorDialog.getColor(QColor(self.config['plot_bg_color']), self, "Choose Background Color")
        if color.isValid():
            color_hex = color.name()
            self.config['plot_bg_color'] = color_hex
            self.bg_color_btn.setStyleSheet(f"background-color: {color_hex}; border: 2px solid #5d5d5d; border-radius: 4px;")
            self.update_plot_colors()
            self.save_config()
    
    def choose_line_color(self):
        color = QColorDialog.getColor(QColor(self.config['plot_line_color']), self, "Choose Line Color")
        if color.isValid():
            color_hex = color.name()
            self.config['plot_line_color'] = color_hex
            self.line_color_btn.setStyleSheet(f"background-color: {color_hex}; border: 2px solid #5d5d5d; border-radius: 4px;")
            self.update_plot_colors()
            self.save_config()
    
    def update_plot_colors(self):
        """Aggiorna i colori di entrambi i plot"""
        self.sweep_canvas.update_colors(self.config['plot_bg_color'], self.config['plot_line_color'])
        self.rir_canvas.update_colors(self.config['plot_bg_color'], self.config['plot_line_color'])
    
    def export_plots_pdf(self):
        """Esporta i plot correnti in PDF"""
        folder = QFileDialog.getExistingDirectory(self, "Choose PDF Export Folder")
        if folder:
            try:
                # Export sweep plot
                if hasattr(self.sweep_canvas, 'has_data') and self.sweep_canvas.has_data:
                    sweep_path = os.path.join(folder, "sweep_plot.pdf")
                    self.sweep_canvas.fig.savefig(sweep_path, format='pdf', bbox_inches='tight', 
                                                facecolor=self.config['plot_bg_color'])
                    
                # Export RIR plot
                if hasattr(self.rir_canvas, 'has_data') and self.rir_canvas.has_data:
                    rir_path = os.path.join(folder, "rir_plot.pdf")
                    self.rir_canvas.fig.savefig(rir_path, format='pdf', bbox_inches='tight',
                                              facecolor=self.config['plot_bg_color'])
                
                self.log(f"Plots exported to PDF in: {folder}")
            except Exception as e:
                self.log(f"Error exporting plots: {e}")
    
    def load_config(self):
        """Carica la configurazione da file"""
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        try:
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    loaded_config = json.load(f)
                    self.config.update(loaded_config)
                    self.output_folder = self.config['output_folder']
        except Exception as e:
            print(f"Error loading config: {e}")
    
    def save_config(self):
        """Salva la configurazione su file"""
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        try:
            with open(config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
            
    def log(self, message):
        self.console.append(message)
        
    def apply_dark_theme(self):
        qss_path = os.path.join(os.path.dirname(__file__), "style.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r") as f:
                self.setStyleSheet(f.read())
        else:
            print("style.qss not found, using default style.")

class PlotCanvas(FigureCanvas):
    def __init__(self, bg_color='#2a2a2a', line_color='#00d4ff'):
        self.bg_color = bg_color
        self.line_color = line_color
        self.has_data = False
        self._last_plot = None  # (x, y, title, xlabel, ylabel)
        
        self.fig = Figure(figsize=(8, 6), facecolor='#1e1e1e')
        super().__init__(self.fig)
        self.ax = self.fig.add_subplot(111)
        self.setup_plot_style()
        
    def setup_plot_style(self):
        """Configura lo stile del plot con i colori correnti"""
        self.ax.set_facecolor(self.bg_color)
        self.ax.tick_params(colors='white')
        for spine in self.ax.spines.values():
            spine.set_color('white')
        
    def update_colors(self, bg_color, line_color):
        """Aggiorna i colori del plot e ridisegna se ci sono dati"""
        self.bg_color = bg_color
        self.line_color = line_color
        self.setup_plot_style()
        if self.has_data and self._last_plot:
            x, y, title, xlabel, ylabel = self._last_plot
            self.plot(x, y, title, xlabel, ylabel)
        else:
            self.draw()
        
    def plot(self, x, y, title, xlabel, ylabel):
        self.ax.clear()
        self.setup_plot_style()
        self.ax.plot(x, y, color=self.line_color, linewidth=1)
        self.ax.set_title(title, color='white', fontsize=14, fontweight='bold')
        self.ax.set_xlabel(xlabel, color='white')
        self.ax.set_ylabel(ylabel, color='white')
        self.ax.grid(True, alpha=0.3, color='gray')
        self.fig.tight_layout()
        self.has_data = True
        self._last_plot = (x, y, title, xlabel, ylabel)
        self.draw()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    # Register the Poppins font using relative paths (no fallbacks)
    base_path = os.path.abspath(os.path.dirname(__file__))
    poppins_regular = os.path.join(base_path, "assets", "fonts", "Poppins", "Poppins-Regular.ttf")
    poppins_bold = os.path.join(base_path, "assets", "fonts", "Poppins", "Poppins-Bold.ttf")
    poppins_italic = os.path.join(base_path, "assets", "fonts", "Poppins", "Poppins-Italic.ttf")
    
    font_ids = []
    if os.path.exists(poppins_regular):
        font_ids.append(QFontDatabase.addApplicationFont(poppins_regular))
    if os.path.exists(poppins_bold):
        font_ids.append(QFontDatabase.addApplicationFont(poppins_bold))
    if os.path.exists(poppins_italic):
        font_ids.append(QFontDatabase.addApplicationFont(poppins_italic))
    
    if font_ids and all(fid != -1 for fid in font_ids):
        app.setFont(QFont("Poppins"))
    else:
        print("Warning: Poppins font not loaded. Check assets/fonts/Poppins/ directory.")
    
    window = SweepGeneratorGUI()
    window.show()
    sys.exit(app.exec())