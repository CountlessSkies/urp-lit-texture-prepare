import os
import sys
from PySide6.QtCore import Qt, QSize, QThread, Signal
from PySide6.QtGui import QIcon, QFont, QColor, QPalette
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QLineEdit, QFileDialog, QProgressBar, 
    QTextEdit, QTabWidget, QCheckBox, QGroupBox, QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView
)
import converter

# Global Stylesheet for a Premium Dark Mode UI
STYLE_SHEET = """
QMainWindow {
    background-color: #121214;
}

QWidget {
    color: #E2E8F0;
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
    font-size: 13px;
}

/* Group Box Styling */
QGroupBox {
    background-color: #1A1A1E;
    border: 1px solid #2D2D34;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 16px;
    font-weight: bold;
    color: #F8FAFC;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 0 4px;
}

/* Tabs */
QTabWidget::pane {
    border: 1px solid #2D2D34;
    background-color: #1A1A1E;
    border-radius: 8px;
    top: -1px;
}

QTabBar::tab {
    background-color: #121214;
    border: 1px solid #2D2D34;
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
    color: #94A3B8;
}

QTabBar::tab:selected {
    background-color: #1A1A1E;
    border-bottom-color: #1A1A1E;
    color: #6366F1; /* Accent Color */
    font-weight: bold;
}

QTabBar::tab:hover {
    background-color: #24242A;
    color: #F8FAFC;
}

/* Inputs */
QLineEdit {
    background-color: #0F0F11;
    border: 1px solid #2D2D34;
    border-radius: 6px;
    padding: 8px 12px;
    color: #E2E8F0;
}

QLineEdit:focus {
    border: 1px solid #6366F1;
}

/* Buttons */
QPushButton {
    background-color: #2D2D34;
    border: 1px solid #3F3F46;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 500;
    color: #F8FAFC;
}

QPushButton:hover {
    background-color: #3F3F46;
    border-color: #52525B;
}

QPushButton:pressed {
    background-color: #18181B;
}

/* Special Convert Button */
QPushButton#convertBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366F1, stop:1 #4F46E5);
    border: none;
    font-weight: bold;
    padding: 12px;
    font-size: 14px;
}

QPushButton#convertBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #818CF8, stop:1 #6366F1);
}

QPushButton#convertBtn:pressed {
    background: #4338CA;
}

/* Labels */
QLabel {
    color: #94A3B8;
}

QLabel#titleLabel {
    color: #F8FAFC;
    font-size: 18px;
    font-weight: bold;
}

/* Text Edit (Console Logs) */
QTextEdit {
    background-color: #0F0F11;
    border: 1px solid #2D2D34;
    border-radius: 6px;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 12px;
    color: #10B981; /* Emerald/Green text for logs */
    padding: 8px;
}

/* Table Widget */
QTableWidget {
    background-color: #0F0F11;
    border: 1px solid #2D2D34;
    gridline-color: #2D2D34;
    border-radius: 6px;
}

QHeaderView::section {
    background-color: #1A1A1E;
    color: #E2E8F0;
    padding: 4px;
    border: 1px solid #2D2D34;
    font-weight: bold;
}

QTableWidget::item {
    padding: 4px;
}

/* Progress Bar */
QProgressBar {
    border: 1px solid #2D2D34;
    border-radius: 6px;
    background-color: #0F0F11;
    text-align: center;
    color: #E2E8F0;
    font-weight: bold;
}

QProgressBar::chunk {
    background-color: #6366F1;
    border-radius: 5px;
}

/* Checkbox */
QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #2D2D34;
    background-color: #0F0F11;
}

QCheckBox::indicator:checked {
    background-color: #6366F1;
    border-color: #6366F1;
}

/* Drag & Drop Area */
QLabel#dropLabel {
    border: 2px dashed #4F46E5;
    border-radius: 8px;
    background-color: #1E1B4B;
    color: #C7D2FE;
    padding: 30px;
    font-size: 14px;
    font-weight: 500;
}
"""

class DragDropLabel(QLabel):
    fileDropped = Signal(str)

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setObjectName("dropLabel")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("background-color: #312E81; border: 2px dashed #818CF8;")
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.setStyleSheet("")

    def dropEvent(self, event):
        self.setStyleSheet("")
        if event.mimeData().hasUrls():
            file_path = event.mimeData().urls()[0].toLocalFile()
            self.fileDropped.emit(file_path)
            event.acceptProposedAction()


class ConverterWorker(QThread):
    finished = Signal(list)
    error = Signal(str)
    progress = Signal(int)

    def __init__(self, mode, params):
        super().__init__()
        self.mode = mode
        self.params = params

    def run(self):
        try:
            if self.mode == "orm":
                self.progress.emit(20)
                results = converter.pack_orm_to_urp(
                    orm_path=self.params["orm_path"],
                    output_dir=self.params["output_dir"],
                    export_ao=self.params["export_ao"]
                )
                self.progress.emit(100)
                self.finished.emit(results)
            elif self.mode == "separate":
                results = []
                self.progress.emit(10)
                
                # Check if metallic/roughness packing should run
                has_pbr = any([self.params["metallic_path"], self.params["roughness_path"], self.params["ao_path"]])
                if has_pbr:
                    pbr_files = converter.pack_individual_maps_to_urp(
                        metallic_path=self.params["metallic_path"],
                        roughness_path=self.params["roughness_path"],
                        ao_path=self.params["ao_path"],
                        output_dir=self.params["output_dir"],
                        base_name=self.params["base_name"]
                    )
                    results.extend(pbr_files)
                self.progress.emit(50)
                
                # Check if albedo/opacity packing should run
                if self.params["albedo_path"]:
                    alb_file = converter.pack_albedo_opacity(
                        albedo_path=self.params["albedo_path"],
                        opacity_path=self.params["opacity_path"],
                        output_dir=self.params["output_dir"],
                        output_prefix=self.params["base_name"]
                    )
                    results.append(alb_file)
                self.progress.emit(100)
                self.finished.emit(results)
            elif self.mode == "batch":
                assets = self.params["assets"]
                output_dir = self.params["output_dir"]
                total = len(assets)
                results = []
                for idx, (asset_name, asset_info) in enumerate(assets.items()):
                    # ORM Conversion
                    if asset_info["mode"] == "orm":
                        out_files = converter.pack_orm_to_urp(
                            orm_path=asset_info["orm_path"],
                            output_dir=output_dir,
                            output_prefix=asset_name,
                            export_ao=True
                        )
                        results.extend(out_files)
                    else:
                        # PBR Metallic/Roughness Conversion
                        if any([asset_info["metallic_path"], asset_info["roughness_path"], asset_info["ao_path"]]):
                            out_files = converter.pack_individual_maps_to_urp(
                                metallic_path=asset_info["metallic_path"],
                                roughness_path=asset_info["roughness_path"],
                                ao_path=asset_info["ao_path"],
                                output_dir=output_dir,
                                base_name=asset_name
                            )
                            results.extend(out_files)
                            
                        # Albedo/Opacity Conversion
                        if asset_info["albedo_path"]:
                            alb_file = converter.pack_albedo_opacity(
                                albedo_path=asset_info["albedo_path"],
                                opacity_path=asset_info["opacity_path"],
                                output_dir=output_dir,
                                output_prefix=asset_name
                            )
                            results.append(alb_file)
                            
                    progress_pct = int(((idx + 1) / total) * 100)
                    self.progress.emit(progress_pct)
                self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("URP Lit Texture Packer")
        self.setMinimumSize(QSize(850, 750))
        self.setStyleSheet(STYLE_SHEET)
        self.detected_batch_assets = {}
        self.init_ui()

    def init_ui(self):
        # Main widget & layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        # Header Title
        title = QLabel("URP Lit Texture Packer")
        title.setObjectName("titleLabel")
        main_layout.addWidget(title)

        # Tab Widget
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        self.setup_orm_tab()
        self.setup_separate_tab()
        self.setup_batch_tab()

        # Output folder panel
        output_group = QGroupBox("Output Settings")
        output_layout = QVBoxLayout(output_group)
        output_path_layout = QHBoxLayout()
        self.output_edit = QLineEdit()
        self.output_edit.setPlaceholderText("Select output directory...")
        output_path_layout.addWidget(self.output_edit)
        
        browse_output_btn = QPushButton("Browse")
        browse_output_btn.clicked.connect(self.browse_output_dir)
        output_path_layout.addWidget(browse_output_btn)
        output_layout.addLayout(output_path_layout)
        main_layout.addWidget(output_group)

        # Progress & Action Panel
        action_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(24)
        action_layout.addWidget(self.progress_bar)

        self.convert_btn = QPushButton("Pack Textures")
        self.convert_btn.setObjectName("convertBtn")
        self.convert_btn.clicked.connect(self.start_conversion)
        action_layout.addWidget(self.convert_btn)
        main_layout.addLayout(action_layout)

        # Logger Panel
        log_group = QGroupBox("Logs / Progress")
        log_layout = QVBoxLayout(log_group)
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.append("Ready. Load files or directories to begin.")
        log_layout.addWidget(self.log_area)
        main_layout.addWidget(log_group)

    def setup_orm_tab(self):
        orm_widget = QWidget()
        orm_layout = QVBoxLayout(orm_widget)
        orm_layout.setContentsMargins(12, 12, 12, 12)
        orm_layout.setSpacing(12)

        # Drag and drop area
        self.drop_area = DragDropLabel("Drag & Drop your ORM Map (.png, .tga) here")
        self.drop_area.fileDropped.connect(self.on_orm_file_dropped)
        orm_layout.addWidget(self.drop_area)

        # Input Path selector
        path_layout = QHBoxLayout()
        self.orm_path_edit = QLineEdit()
        self.orm_path_edit.setPlaceholderText("Or browse ORM texture file path...")
        self.orm_path_edit.textChanged.connect(self.on_orm_path_changed)
        path_layout.addWidget(self.orm_path_edit)

        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_orm_file)
        path_layout.addWidget(browse_btn)
        orm_layout.addLayout(path_layout)

        # Config Options
        self.export_ao_cb = QCheckBox("Export Ambient Occlusion Map separately")
        self.export_ao_cb.setChecked(True)
        orm_layout.addWidget(self.export_ao_cb)

        orm_layout.addStretch()
        self.tabs.addTab(orm_widget, "ORM Map packing")

    def setup_separate_tab(self):
        sep_widget = QWidget()
        sep_layout = QVBoxLayout(sep_widget)
        sep_layout.setContentsMargins(12, 12, 12, 12)
        sep_layout.setSpacing(10)

        # Base Prefix Name
        prefix_layout = QHBoxLayout()
        prefix_layout.addWidget(QLabel("Output Base Name Prefix:"))
        self.prefix_edit = QLineEdit("Packed_URP")
        prefix_layout.addWidget(self.prefix_edit)
        sep_layout.addLayout(prefix_layout)

        # Albedo Selector
        alb_layout = QHBoxLayout()
        alb_layout.addWidget(QLabel("Base Color (Albedo):"))
        self.albedo_edit = QLineEdit()
        alb_layout.addWidget(self.albedo_edit)
        browse_alb = QPushButton("Browse")
        browse_alb.clicked.connect(lambda: self.browse_map_file(self.albedo_edit))
        alb_layout.addWidget(browse_alb)
        sep_layout.addLayout(alb_layout)

        # Opacity Selector
        opac_layout = QHBoxLayout()
        opac_layout.addWidget(QLabel("Opacity (Alpha):   "))
        self.opacity_edit = QLineEdit()
        opac_layout.addWidget(self.opacity_edit)
        browse_opac = QPushButton("Browse")
        browse_opac.clicked.connect(lambda: self.browse_map_file(self.opacity_edit))
        opac_layout.addWidget(browse_opac)
        sep_layout.addLayout(opac_layout)

        # Divider line / label
        sep_layout.addWidget(QLabel("----------------------------------------------------------------------------------------------------------------------"))

        # Metallic Selector
        met_layout = QHBoxLayout()
        met_layout.addWidget(QLabel("Metallic Map:      "))
        self.metallic_edit = QLineEdit()
        met_layout.addWidget(self.metallic_edit)
        browse_met = QPushButton("Browse")
        browse_met.clicked.connect(lambda: self.browse_map_file(self.metallic_edit))
        met_layout.addWidget(browse_met)
        sep_layout.addLayout(met_layout)

        # Roughness Selector
        rough_layout = QHBoxLayout()
        rough_layout.addWidget(QLabel("Roughness Map:     "))
        self.roughness_edit = QLineEdit()
        rough_layout.addWidget(self.roughness_edit)
        browse_rough = QPushButton("Browse")
        browse_rough.clicked.connect(lambda: self.browse_map_file(self.roughness_edit))
        rough_layout.addWidget(browse_rough)
        sep_layout.addLayout(rough_layout)

        # AO Selector
        ao_layout = QHBoxLayout()
        ao_layout.addWidget(QLabel("Occlusion (AO):     "))
        self.ao_edit = QLineEdit()
        ao_layout.addWidget(self.ao_edit)
        browse_ao = QPushButton("Browse")
        browse_ao.clicked.connect(lambda: self.browse_map_file(self.ao_edit))
        ao_layout.addWidget(browse_ao)
        sep_layout.addLayout(ao_layout)

        sep_layout.addStretch()
        self.tabs.addTab(sep_widget, "Separate Channels packing")

    def setup_batch_tab(self):
        batch_widget = QWidget()
        batch_layout = QVBoxLayout(batch_widget)
        batch_layout.setContentsMargins(12, 12, 12, 12)
        batch_layout.setSpacing(12)

        # Drag and drop area for folder
        self.batch_drop_area = DragDropLabel("Drag & Drop folder containing multiple textures here")
        self.batch_drop_area.fileDropped.connect(self.on_batch_dir_dropped)
        batch_layout.addWidget(self.batch_drop_area)

        # Folder path picker
        folder_layout = QHBoxLayout()
        self.batch_folder_edit = QLineEdit()
        self.batch_folder_edit.setPlaceholderText("Or browse folder path to scan...")
        folder_layout.addWidget(self.batch_folder_edit)
        browse_folder_btn = QPushButton("Browse Folder")
        browse_folder_btn.clicked.connect(self.browse_batch_folder)
        folder_layout.addWidget(browse_folder_btn)
        batch_layout.addLayout(folder_layout)

        # Table showing detected items (expanded to include Albedo & Opacity details)
        self.batch_table = QTableWidget(0, 6)
        self.batch_table.setHorizontalHeaderLabels(["Asset Name", "Mode", "Albedo Map", "Opacity Map", "Metallic Map", "Roughness / AO"])
        self.batch_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        batch_layout.addWidget(self.batch_table)

        self.tabs.addTab(batch_widget, "Batch Folder packing")

    # Slots
    def browse_orm_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open ORM Map", "", "Images (*.png *.tga *.jpg *.jpeg *.tif *.tiff)")
        if file_path:
            self.orm_path_edit.setText(file_path)

    def on_orm_file_dropped(self, file_path):
        if os.path.isdir(file_path):
            # If user drops folder in ORM tab, switch to Batch tab
            self.tabs.setCurrentIndex(2)
            self.on_batch_dir_dropped(file_path)
            return
        self.orm_path_edit.setText(file_path)
        self.log_area.append(f"Loaded ORM texture: {file_path}")

    def on_orm_path_changed(self, text):
        if text and not self.output_edit.text():
            self.output_edit.setText(os.path.dirname(text))

    def browse_map_file(self, line_edit):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Map", "", "Images (*.png *.tga *.jpg *.jpeg *.tif *.tiff)")
        if file_path:
            line_edit.setText(file_path)
            if not self.output_edit.text():
                self.output_edit.setText(os.path.dirname(file_path))

    def browse_output_dir(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Output Directory", "")
        if dir_path:
            self.output_edit.setText(dir_path)

    def browse_batch_folder(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Folder to Scan", "")
        if dir_path:
            self.batch_folder_edit.setText(dir_path)
            self.scan_and_update_batch_ui(dir_path)

    def on_batch_dir_dropped(self, dir_path):
        if not os.path.isdir(dir_path):
            dir_path = os.path.dirname(dir_path)
            
        self.batch_folder_edit.setText(dir_path)
        self.log_area.append(f"Dropped folder for scanning: {dir_path}")
        self.scan_and_update_batch_ui(dir_path)

    def scan_and_update_batch_ui(self, folder_path):
        self.detected_batch_assets = converter.scan_folder_for_textures(folder_path)
        self.batch_table.setRowCount(0)
        
        self.log_area.append(f"Scanned folder. Found {len(self.detected_batch_assets)} asset texture sets:")
        
        if not self.output_edit.text():
            self.output_edit.setText(folder_path)

        for asset_name, info in self.detected_batch_assets.items():
            row = self.batch_table.rowCount()
            self.batch_table.insertRow(row)

            # Asset name
            self.batch_table.setItem(row, 0, QTableWidgetItem(asset_name))
            
            # Mode
            mode_str = "ORM Map" if info["mode"] == "orm" else "Separate Maps"
            self.batch_table.setItem(row, 1, QTableWidgetItem(mode_str))

            if info["mode"] == "orm":
                self.batch_table.setItem(row, 2, QTableWidgetItem("-"))
                self.batch_table.setItem(row, 3, QTableWidgetItem("-"))
                self.batch_table.setItem(row, 4, QTableWidgetItem(os.path.basename(info["orm_path"])))
                self.batch_table.setItem(row, 5, QTableWidgetItem("AO & Roughness in ORM"))
                self.log_area.append(f" - [ORM] {asset_name} -> {os.path.basename(info['orm_path'])}")
            else:
                alb = os.path.basename(info["albedo_path"]) if info["albedo_path"] else "Missing"
                opac = os.path.basename(info["opacity_path"]) if info["opacity_path"] else "Missing"
                met = os.path.basename(info["metallic_path"]) if info["metallic_path"] else "Missing"
                rough = "Rough" if info["roughness_path"] else "No Rough"
                ao = "AO" if info["ao_path"] else "No AO"
                
                self.batch_table.setItem(row, 2, QTableWidgetItem(alb))
                self.batch_table.setItem(row, 3, QTableWidgetItem(opac))
                self.batch_table.setItem(row, 4, QTableWidgetItem(met))
                self.batch_table.setItem(row, 5, QTableWidgetItem(f"{rough} / {ao}"))
                self.log_area.append(f" - [Separate] {asset_name} -> Albedo: {alb}, Opacity: {opac}, Metallic: {met}")

    def start_conversion(self):
        output_dir = self.output_edit.text()
        if not output_dir:
            QMessageBox.warning(self, "Validation Error", "Please specify an output directory first.")
            return

        mode_index = self.tabs.currentIndex()
        if mode_index == 0:  # ORM Mode
            orm_path = self.orm_path_edit.text()
            if not orm_path or not os.path.exists(orm_path):
                QMessageBox.warning(self, "Validation Error", "Please select a valid input ORM Map file.")
                return
            
            params = {
                "orm_path": orm_path,
                "output_dir": output_dir,
                "export_ao": self.export_ao_cb.isChecked()
            }
            mode = "orm"
            self.log_area.append(f"Starting ORM packing conversion for: {orm_path}")
            
        elif mode_index == 1:  # Separate mode
            m_path = self.metallic_edit.text()
            r_path = self.roughness_edit.text()
            ao_path = self.ao_edit.text()
            alb_path = self.albedo_edit.text()
            opac_path = self.opacity_edit.text()
            
            if not any([m_path, r_path, ao_path, alb_path]):
                QMessageBox.warning(self, "Validation Error", "Please provide at least one input texture channel map.")
                return

            params = {
                "metallic_path": m_path,
                "roughness_path": r_path,
                "ao_path": ao_path,
                "albedo_path": alb_path,
                "opacity_path": opac_path,
                "output_dir": output_dir,
                "base_name": self.prefix_edit.text() or "Packed_URP"
            }
            mode = "separate"
            self.log_area.append("Starting individual channels packing...")
            
        else:  # Batch folder mode
            if not self.detected_batch_assets:
                QMessageBox.warning(self, "Validation Error", "No asset texture sets detected. Drag/select a folder containing PBR maps.")
                return

            params = {
                "assets": self.detected_batch_assets,
                "output_dir": output_dir
            }
            mode = "batch"
            self.log_area.append(f"Starting batch conversion of {len(self.detected_batch_assets)} assets...")

        self.progress_bar.setValue(0)
        self.convert_btn.setEnabled(False)

        # Worker thread to avoid freezing UI
        self.worker = ConverterWorker(mode, params)
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.finished.connect(self.on_conversion_finished)
        self.worker.error.connect(self.on_conversion_error)
        self.worker.start()

    def on_conversion_finished(self, results):
        self.progress_bar.setValue(100)
        self.convert_btn.setEnabled(True)
        self.log_area.append("Conversion successfully finished! Generated files:")
        for r in results:
            self.log_area.append(f" - {r}")
        QMessageBox.information(self, "Success", "Textures packed successfully!")

    def on_conversion_error(self, err_msg):
        self.progress_bar.setValue(0)
        self.convert_btn.setEnabled(True)
        self.log_area.append(f"ERROR: {err_msg}")
        QMessageBox.critical(self, "Conversion Error", f"An error occurred during packing:\n{err_msg}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Modern Palette Configuration (backup in case CSS fails)
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(18, 18, 20))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(226, 232, 240))
    app.setPalette(palette)
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
