#!/usr/bin/env python3
"""
PDF Power Tools - All-in-One PDF utility with Merge, IMG to PDF, Split & Extract features
"""

import sys
import os
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from pikepdf import Pdf
import fitz  # PyMuPDF for thumbnails
from PIL import Image
from PyPDF2 import PdfReader


class DraggableListWidget(QListWidget):
    """Custom list widget that supports drag and drop reordering"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragDropMode(QAbstractItemView.InternalMove)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setStyleSheet("""
            QListWidget {
                border: 2px dashed #ccc;
                border-radius: 5px;
                padding: 5px;
                background-color: #f8f9fa;
            }
            QListWidget::item {
                padding: 8px;
                margin: 2px;
                border: 1px solid #dee2e6;
                border-radius: 3px;
                background-color: white;
            }
            QListWidget::item:selected {
                background-color: #0d6efd;
                color: white;
            }
        """)


class ImageListWidget(QListWidget):
    """Custom list widget for images with drag and drop"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragDropMode(QAbstractItemView.InternalMove)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setStyleSheet("""
            QListWidget {
                border: 2px dashed #ccc;
                border-radius: 5px;
                padding: 5px;
                background-color: #f8f9fa;
            }
            QListWidget::item {
                padding: 8px;
                margin: 2px;
                border: 1px solid #dee2e6;
                border-radius: 3px;
                background-color: white;
            }
            QListWidget::item:selected {
                background-color: #0d6efd;
                color: white;
            }
        """)


class PDFPreviewWidget(QWidget):
    """Widget for displaying PDF preview"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_pdf = None
        self.current_page = 0
        self.doc = None
        self.total_pages = 0
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Preview label
        self.preview_label = QLabel("Select a PDF to preview")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("""
            QLabel {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                background-color: #f8f9fa;
                font-size: 14px;
            }
        """)
        self.preview_label.setMinimumHeight(300)
        self.preview_label.setScaledContents(False)
        
        # Page navigation
        nav_layout = QHBoxLayout()
        self.prev_btn = QPushButton("◀ Previous")
        self.prev_btn.clicked.connect(self.prev_page)
        self.prev_btn.setEnabled(False)
        self.page_label = QLabel("Page 0/0")
        self.page_label.setAlignment(Qt.AlignCenter)
        self.next_btn = QPushButton("Next ▶")
        self.next_btn.clicked.connect(self.next_page)
        self.next_btn.setEnabled(False)
        
        nav_layout.addWidget(self.prev_btn)
        nav_layout.addWidget(self.page_label)
        nav_layout.addWidget(self.next_btn)
        
        layout.addWidget(QLabel("📄 Document Preview:"))
        layout.addWidget(self.preview_label)
        layout.addWidget(QLabel("Page Navigation:"))
        layout.addLayout(nav_layout)
        
        self.setLayout(layout)
        
    def load_pdf(self, pdf_path):
        """Load and display PDF preview"""
        if not pdf_path or not os.path.exists(pdf_path):
            self.preview_label.setText("❌ File not found")
            return
            
        self.current_pdf = pdf_path
        self.current_page = 0
        
        try:
            if self.doc:
                self.doc.close()
                
            self.doc = fitz.open(pdf_path)
            self.total_pages = len(self.doc)
            self.page_label.setText(f"Page 1/{self.total_pages}")
            self.show_page(0)
            self.prev_btn.setEnabled(False)
            self.next_btn.setEnabled(self.total_pages > 1)
        except Exception as e:
            self.preview_label.setText(f"❌ Cannot preview: {str(e)}")
            self.doc = None
            
    def show_page(self, page_num):
        """Display specific page"""
        if not self.doc or page_num >= self.total_pages:
            return
            
        try:
            page = self.doc.load_page(page_num)
            zoom = 1.5
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            
            img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(img)
            
            scaled_pixmap = pixmap.scaled(
                self.preview_label.size(), 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            self.preview_label.setPixmap(scaled_pixmap)
            self.preview_label.setText("")
            
        except Exception as e:
            self.preview_label.setText(f"❌ Cannot display page: {str(e)}")
            
    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.show_page(self.current_page)
            self.page_label.setText(f"Page {self.current_page + 1}/{self.total_pages}")
            self.next_btn.setEnabled(True)
            self.prev_btn.setEnabled(self.current_page > 0)
            
    def next_page(self):
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self.show_page(self.current_page)
            self.page_label.setText(f"Page {self.current_page + 1}/{self.total_pages}")
            self.prev_btn.setEnabled(True)
            self.next_btn.setEnabled(self.current_page < self.total_pages - 1)
            
    def closeEvent(self, event):
        if self.doc:
            self.doc.close()
        event.accept()


class ImagePreviewWidget(QWidget):
    """Widget for displaying image preview"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.current_image = None
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        self.preview_label = QLabel("Select an image to preview")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("""
            QLabel {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                background-color: #f8f9fa;
                font-size: 14px;
            }
        """)
        self.preview_label.setMinimumHeight(300)
        self.preview_label.setScaledContents(False)
        
        # Info label
        self.info_label = QLabel("")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("color: #6c757d; font-size: 12px;")
        
        layout.addWidget(QLabel("🖼️ Image Preview:"))
        layout.addWidget(self.preview_label)
        layout.addWidget(self.info_label)
        
        self.setLayout(layout)
        
    def load_image(self, image_path):
        """Load and display image preview"""
        if not image_path or not os.path.exists(image_path):
            self.preview_label.setText("❌ File not found")
            return
            
        try:
            # Get image info
            img = Image.open(image_path)
            file_size = os.path.getsize(image_path) / 1024  # KB
            self.info_label.setText(f"Size: {img.size[0]}x{img.size[1]} px | Format: {img.format} | File size: {file_size:.2f} KB")
            
            pixmap = QPixmap(image_path)
            scaled_pixmap = pixmap.scaled(
                self.preview_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.preview_label.setPixmap(scaled_pixmap)
            self.preview_label.setText("")
        except Exception as e:
            self.preview_label.setText(f"❌ Cannot preview: {str(e)}")


class MergePDFTab(QWidget):
    """Tab for merging PDF files"""
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.pdf_files = []
        self.current_directory = QDir.homePath()
        self.init_ui()
        
    def init_ui(self):
        layout = QHBoxLayout()
        
        # Left panel
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        left_panel.setLayout(left_layout)
        
        title_label = QLabel("📑 Merge PDF Files")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        left_layout.addWidget(title_label)
        
        self.add_btn = QPushButton("➕ Add PDF files")
        self.add_btn.clicked.connect(self.add_files)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #0d6efd;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0b5ed7; }
        """)
        left_layout.addWidget(self.add_btn)
        
        instruction = QLabel("💡 Drag and drop to reorder PDFs")
        instruction.setWordWrap(True)
        instruction.setStyleSheet("color: #6c757d; padding: 5px; font-style: italic;")
        left_layout.addWidget(instruction)
        
        self.pdf_list = DraggableListWidget()
        self.pdf_list.itemSelectionChanged.connect(self.on_item_selected)
        left_layout.addWidget(QLabel("📋 PDF Files (drag to reorder):"))
        left_layout.addWidget(self.pdf_list)
        
        # Button layout
        button_layout = QHBoxLayout()
        remove_btn = QPushButton("🗑️ Remove selected")
        remove_btn.clicked.connect(self.remove_selected)
        remove_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #bb2d3b; }
        """)
        
        clear_btn = QPushButton("🗑️ Clear all")
        clear_btn.clicked.connect(self.clear_all)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #5a6268; }
        """)
        
        button_layout.addWidget(remove_btn)
        button_layout.addWidget(clear_btn)
        left_layout.addLayout(button_layout)
        
        # Right panel
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        right_panel.setLayout(right_layout)
        
        self.preview_widget = PDFPreviewWidget()
        right_layout.addWidget(self.preview_widget)
        
        merge_group = QGroupBox("⚙️ Merge Settings")
        merge_layout = QVBoxLayout()
        
        filename_layout = QHBoxLayout()
        filename_layout.addWidget(QLabel("Output filename:"))
        self.filename_input = QLineEdit()
        self.filename_input.setPlaceholderText("merged_document")
        filename_layout.addWidget(self.filename_input)
        merge_layout.addLayout(filename_layout)
        
        self.merge_btn = QPushButton("🚀 Merge PDFs")
        self.merge_btn.clicked.connect(self.merge_pdfs)
        self.merge_btn.setEnabled(False)
        self.merge_btn.setStyleSheet("""
            QPushButton {
                background-color: #198754;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #157347; }
            QPushButton:disabled { background-color: #6c757d; }
        """)
        merge_layout.addWidget(self.merge_btn)
        
        merge_group.setLayout(merge_layout)
        right_layout.addWidget(merge_group)
        
        layout.addWidget(left_panel, 2)
        layout.addWidget(right_panel, 1)
        self.setLayout(layout)
        
    def add_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select PDF files to merge", self.current_directory, "PDF Files (*.pdf)"
        )
        for file in files:
            if file not in self.pdf_files:
                self.pdf_files.append(file)
                self.pdf_list.addItem(QListWidgetItem(os.path.basename(file)))
                self.current_directory = os.path.dirname(file)
        self.update_status()
        
    def remove_selected(self):
        current_item = self.pdf_list.currentItem()
        if current_item:
            row = self.pdf_list.row(current_item)
            self.pdf_list.takeItem(row)
            self.pdf_files.pop(row)
            self.preview_widget.preview_label.setText("Select a PDF to preview")
            self.update_status()
            
    def clear_all(self):
        if self.pdf_list.count() > 0:
            reply = QMessageBox.question(self, "Clear All", "Remove all PDFs?", QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.pdf_list.clear()
                self.pdf_files.clear()
                self.update_status()
            
    def on_item_selected(self):
        current_item = self.pdf_list.currentItem()
        if current_item:
            row = self.pdf_list.row(current_item)
            if row < len(self.pdf_files):
                self.preview_widget.load_pdf(self.pdf_files[row])
                
    def update_status(self):
        count = self.pdf_list.count()
        self.main_window.statusBar.showMessage(f"{count} PDF file(s) ready to merge")
        self.merge_btn.setEnabled(count > 0)
        
    def get_merge_order(self):
        ordered_files = []
        for i in range(self.pdf_list.count()):
            item = self.pdf_list.item(i)
            for pdf_path in self.pdf_files:
                if os.path.basename(pdf_path) == item.text():
                    ordered_files.append(pdf_path)
                    break
        return ordered_files
        
    def merge_pdfs(self):
        if self.pdf_list.count() == 0:
            QMessageBox.warning(self, "No Files", "Please add PDF files to merge!")
            return
            
        output_name = self.filename_input.text().strip()
        if not output_name:
            output_name = "merged_document"
        if not output_name.endswith('.pdf'):
            output_name += '.pdf'
            
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save Merged PDF", os.path.join(self.current_directory, output_name), "PDF Files (*.pdf)"
        )
        if not output_path:
            return
            
        ordered_files = self.get_merge_order()
        
        try:
            merger = Pdf.new()
            failed_files = []
            successful_count = 0
            
            for pdf_file in ordered_files:
                try:
                    merger.pages.extend(Pdf.open(pdf_file).pages)
                    successful_count += 1
                except:
                    failed_files.append(os.path.basename(pdf_file))
                    
            if successful_count == 0:
                QMessageBox.critical(self, "Error", "No valid PDFs could be merged!")
                return
                    
            merger.save(output_path)
            
            success_message = f"Successfully merged {successful_count} PDF(s)!\n\nSaved to:\n{output_path}"
            if failed_files:
                success_message += f"\n\n⚠️ Skipped {len(failed_files)} file(s):\n{', '.join(failed_files)}"
            
            QMessageBox.information(self, "Success! 🎉", success_message)
            self.main_window.statusBar.showMessage(f"PDF merged: {os.path.basename(output_path)}")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to merge PDFs:\n{str(e)}")


class IMGtoPDFTab(QWidget):
    """Tab for converting images to PDF"""
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.image_files = []
        self.current_directory = QDir.homePath()
        self.init_ui()
        
    def init_ui(self):
        layout = QHBoxLayout()
        
        # Left panel
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        left_panel.setLayout(left_layout)
        
        title_label = QLabel("🖼️ Convert Images to PDF")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        left_layout.addWidget(title_label)
        
        self.add_btn = QPushButton("➕ Add Image files")
        self.add_btn.clicked.connect(self.add_images)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #0d6efd;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0b5ed7; }
        """)
        left_layout.addWidget(self.add_btn)
        
        instruction = QLabel("💡 Supported formats: JPG, PNG, BMP, GIF, TIFF\nDrag and drop to reorder images")
        instruction.setWordWrap(True)
        instruction.setStyleSheet("color: #6c757d; padding: 5px; font-style: italic;")
        left_layout.addWidget(instruction)
        
        self.image_list = ImageListWidget()
        self.image_list.itemSelectionChanged.connect(self.on_item_selected)
        left_layout.addWidget(QLabel("📋 Images (drag to reorder):"))
        left_layout.addWidget(self.image_list)
        
        # Button layout
        button_layout = QHBoxLayout()
        remove_btn = QPushButton("🗑️ Remove selected")
        remove_btn.clicked.connect(self.remove_selected)
        remove_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #bb2d3b; }
        """)
        
        clear_btn = QPushButton("🗑️ Clear all")
        clear_btn.clicked.connect(self.clear_all)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #5a6268; }
        """)
        
        button_layout.addWidget(remove_btn)
        button_layout.addWidget(clear_btn)
        left_layout.addLayout(button_layout)
        
        # Settings
        settings_group = QGroupBox("⚙️ Conversion Settings")
        settings_layout = QVBoxLayout()
        
        # Page size selection
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Page size:"))
        self.page_size = QComboBox()
        self.page_size.addItems(["A4", "Letter", "Legal"])
        size_layout.addWidget(self.page_size)
        settings_layout.addLayout(size_layout)
        
        # Orientation
        orient_layout = QHBoxLayout()
        orient_layout.addWidget(QLabel("Orientation:"))
        self.orientation = QComboBox()
        self.orientation.addItems(["Portrait", "Landscape"])
        orient_layout.addWidget(self.orientation)
        settings_layout.addLayout(orient_layout)
        
        # Image scaling
        self.fit_to_page = QCheckBox("Fit image to page")
        self.fit_to_page.setChecked(True)
        settings_layout.addWidget(self.fit_to_page)
        
        settings_group.setLayout(settings_layout)
        left_layout.addWidget(settings_group)
        
        # Right panel
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        right_panel.setLayout(right_layout)
        
        self.preview_widget = ImagePreviewWidget()
        right_layout.addWidget(self.preview_widget)
        
        convert_group = QGroupBox("📄 Convert to PDF")
        convert_layout = QVBoxLayout()
        
        filename_layout = QHBoxLayout()
        filename_layout.addWidget(QLabel("Output filename:"))
        self.filename_input = QLineEdit()
        self.filename_input.setPlaceholderText("converted_images")
        filename_layout.addWidget(self.filename_input)
        convert_layout.addLayout(filename_layout)
        
        self.convert_btn = QPushButton("🎨 Convert to PDF")
        self.convert_btn.clicked.connect(self.convert_to_pdf)
        self.convert_btn.setEnabled(False)
        self.convert_btn.setStyleSheet("""
            QPushButton {
                background-color: #198754;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #157347; }
            QPushButton:disabled { background-color: #6c757d; }
        """)
        convert_layout.addWidget(self.convert_btn)
        
        convert_group.setLayout(convert_layout)
        right_layout.addWidget(convert_group)
        
        layout.addWidget(left_panel, 2)
        layout.addWidget(right_panel, 1)
        self.setLayout(layout)
        
    def add_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Images", self.current_directory,
            "Images (*.png *.jpg *.jpeg *.bmp *.gif *.tiff)"
        )
        for file in files:
            if file not in self.image_files:
                self.image_files.append(file)
                self.image_list.addItem(QListWidgetItem(os.path.basename(file)))
                self.current_directory = os.path.dirname(file)
        self.update_status()
        
    def remove_selected(self):
        current_item = self.image_list.currentItem()
        if current_item:
            row = self.image_list.row(current_item)
            self.image_list.takeItem(row)
            self.image_files.pop(row)
            self.update_status()
            
    def clear_all(self):
        if self.image_list.count() > 0:
            reply = QMessageBox.question(self, "Clear All", "Remove all images?", QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.image_list.clear()
                self.image_files.clear()
                self.update_status()
            
    def on_item_selected(self):
        current_item = self.image_list.currentItem()
        if current_item:
            row = self.image_list.row(current_item)
            if row < len(self.image_files):
                self.preview_widget.load_image(self.image_files[row])
                
    def update_status(self):
        count = self.image_list.count()
        self.main_window.statusBar.showMessage(f"{count} image(s) ready to convert")
        self.convert_btn.setEnabled(count > 0)
        
    def get_order(self):
        ordered_files = []
        for i in range(self.image_list.count()):
            item = self.image_list.item(i)
            for img_path in self.image_files:
                if os.path.basename(img_path) == item.text():
                    ordered_files.append(img_path)
                    break
        return ordered_files
        
    def convert_to_pdf(self):
        if self.image_list.count() == 0:
            QMessageBox.warning(self, "No Images", "Please add images to convert!")
            return
            
        from fpdf import FPDF
        
        output_name = self.filename_input.text().strip()
        if not output_name:
            output_name = "converted_images"
        if not output_name.endswith('.pdf'):
            output_name += '.pdf'
            
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF", os.path.join(self.current_directory, output_name), "PDF Files (*.pdf)"
        )
        if not output_path:
            return
            
        ordered_images = self.get_order()
        
        try:
            size_map = {"A4": "A4", "Letter": "Letter", "Legal": "Legal"}
            page_size = size_map[self.page_size.currentText()]
            orientation = self.orientation.currentText().lower()[0]
            
            if page_size == "A4":
                if orientation == 'p':
                    page_width, page_height = 210, 297
                else:
                    page_width, page_height = 297, 210
            elif page_size == "Letter":
                if orientation == 'p':
                    page_width, page_height = 216, 279
                else:
                    page_width, page_height = 279, 216
            else:
                if orientation == 'p':
                    page_width, page_height = 216, 356
                else:
                    page_width, page_height = 356, 216
            
            pdf = FPDF(orientation, "mm", page_size)
            
            for img_path in ordered_images:
                pdf.add_page()
                
                if self.fit_to_page.isChecked():
                    pdf.image(img_path, x=0, y=0, w=page_width, h=page_height)
                else:
                    pdf.image(img_path, x=10, y=10, w=page_width - 20)
                    
            pdf.output(output_path)
            
            QMessageBox.information(self, "Success! 🎉", f"Images converted to PDF successfully!\n\nSaved to:\n{output_path}")
            self.main_window.statusBar.showMessage(f"PDF created: {os.path.basename(output_path)}")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to convert images:\n{str(e)}")


class ImageCompressionTab(QWidget):
    """Tab for compressing images"""
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.image_files = []
        self.current_directory = QDir.homePath()
        self.init_ui()
        
    def init_ui(self):
        layout = QHBoxLayout()
        
        # Left panel
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        left_panel.setLayout(left_layout)
        
        title_label = QLabel("🗜️ Compress Images")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        left_layout.addWidget(title_label)
        
        self.add_btn = QPushButton("➕ Add Image files")
        self.add_btn.clicked.connect(self.add_images)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #0d6efd;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0b5ed7; }
        """)
        left_layout.addWidget(self.add_btn)
        
        instruction = QLabel("💡 Supported formats: JPG, JPEG, PNG\nCompression reduces file size while maintaining quality")
        instruction.setWordWrap(True)
        instruction.setStyleSheet("color: #6c757d; padding: 5px; font-style: italic;")
        left_layout.addWidget(instruction)
        
        self.image_list = ImageListWidget()
        self.image_list.itemSelectionChanged.connect(self.on_item_selected)
        left_layout.addWidget(QLabel("📋 Images to compress:"))
        left_layout.addWidget(self.image_list)
        
        # Button layout
        button_layout = QHBoxLayout()
        remove_btn = QPushButton("🗑️ Remove selected")
        remove_btn.clicked.connect(self.remove_selected)
        remove_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #bb2d3b; }
        """)
        
        clear_btn = QPushButton("🗑️ Clear all")
        clear_btn.clicked.connect(self.clear_all)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #5a6268; }
        """)
        
        button_layout.addWidget(remove_btn)
        button_layout.addWidget(clear_btn)
        left_layout.addLayout(button_layout)
        
        # Compression settings
        settings_group = QGroupBox("⚙️ Compression Settings")
        settings_layout = QVBoxLayout()
        
        # Quality slider
        quality_layout = QVBoxLayout()
        quality_layout.addWidget(QLabel("Compression Quality:"))
        
        self.quality_slider = QSlider(Qt.Horizontal)
        self.quality_slider.setRange(1, 100)
        self.quality_slider.setValue(85)
        self.quality_slider.valueChanged.connect(self.update_quality_label)
        
        self.quality_label = QLabel("85% (Good quality)")
        self.quality_label.setAlignment(Qt.AlignCenter)
        
        quality_layout.addWidget(self.quality_slider)
        quality_layout.addWidget(self.quality_label)
        settings_layout.addLayout(quality_layout)
        
        # Format selection
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("Output format:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["JPEG", "PNG"])
        self.format_combo.currentTextChanged.connect(self.on_format_changed)
        format_layout.addWidget(self.format_combo)
        settings_layout.addLayout(format_layout)
        
        # Info label about PNG
        self.png_info = QLabel("⚠️ PNG compression is lossless (file size reduction may be minimal)")
        self.png_info.setWordWrap(True)
        self.png_info.setStyleSheet("color: #856404; background-color: #fff3cd; padding: 5px; border-radius: 3px;")
        self.png_info.setVisible(False)
        settings_layout.addWidget(self.png_info)
        
        settings_group.setLayout(settings_layout)
        left_layout.addWidget(settings_group)
        
        # Right panel
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        right_panel.setLayout(right_layout)
        
        self.preview_widget = ImagePreviewWidget()
        right_layout.addWidget(self.preview_widget)
        
        compress_group = QGroupBox("📦 Compress Images")
        compress_layout = QVBoxLayout()
        
        # Output directory
        output_dir_layout = QHBoxLayout()
        output_dir_layout.addWidget(QLabel("Output directory:"))
        self.output_dir_input = QLineEdit()
        self.output_dir_input.setPlaceholderText("compressed_images")
        self.output_dir_input.setText("compressed_images")
        output_dir_layout.addWidget(self.output_dir_input)
        
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_output_dir)
        browse_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover { background-color: #5a6268; }
        """)
        output_dir_layout.addWidget(browse_btn)
        compress_layout.addLayout(output_dir_layout)
        
        self.compress_btn = QPushButton("🗜️ Compress Images")
        self.compress_btn.clicked.connect(self.compress_images)
        self.compress_btn.setEnabled(False)
        self.compress_btn.setStyleSheet("""
            QPushButton {
                background-color: #198754;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #157347; }
            QPushButton:disabled { background-color: #6c757d; }
        """)
        compress_layout.addWidget(self.compress_btn)
        
        compress_group.setLayout(compress_layout)
        right_layout.addWidget(compress_group)
        
        layout.addWidget(left_panel, 2)
        layout.addWidget(right_panel, 1)
        self.setLayout(layout)
        
    def update_quality_label(self):
        quality = self.quality_slider.value()
        if quality >= 90:
            desc = "Excellent quality"
        elif quality >= 75:
            desc = "Good quality"
        elif quality >= 50:
            desc = "Medium quality"
        else:
            desc = "Low quality (small file)"
        self.quality_label.setText(f"{quality}% ({desc})")
        
    def on_format_changed(self, format):
        if format == "PNG":
            self.png_info.setVisible(True)
        else:
            self.png_info.setVisible(False)
            
    def browse_output_dir(self):
        directory = QFileDialog.getExistingDirectory(self, "Select Output Directory", self.current_directory)
        if directory:
            self.output_dir_input.setText(directory)
            
    def add_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Images", self.current_directory,
            "Images (*.png *.jpg *.jpeg)"
        )
        for file in files:
            if file not in self.image_files:
                self.image_files.append(file)
                self.image_list.addItem(QListWidgetItem(os.path.basename(file)))
                self.current_directory = os.path.dirname(file)
        self.update_status()
        
    def remove_selected(self):
        current_item = self.image_list.currentItem()
        if current_item:
            row = self.image_list.row(current_item)
            self.image_list.takeItem(row)
            self.image_files.pop(row)
            self.update_status()
            
    def clear_all(self):
        if self.image_list.count() > 0:
            reply = QMessageBox.question(self, "Clear All", "Remove all images?", QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.image_list.clear()
                self.image_files.clear()
                self.update_status()
            
    def on_item_selected(self):
        current_item = self.image_list.currentItem()
        if current_item:
            row = self.image_list.row(current_item)
            if row < len(self.image_files):
                self.preview_widget.load_image(self.image_files[row])
                
    def update_status(self):
        count = self.image_list.count()
        self.main_window.statusBar.showMessage(f"{count} image(s) ready to compress")
        self.compress_btn.setEnabled(count > 0)
        
    def compress_images(self):
        if self.image_list.count() == 0:
            QMessageBox.warning(self, "No Images", "Please add images to compress!")
            return
            
        output_dir = self.output_dir_input.text().strip()
        if not output_dir:
            output_dir = "compressed_images"
            
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        quality = self.quality_slider.value()
        format_type = self.format_combo.currentText()
        
        successful = 0
        failed = []
        original_size = 0
        compressed_size = 0
        error_details = []
        
        for i in range(self.image_list.count()):
            item = self.image_list.item(i)
            for img_path in self.image_files:
                if os.path.basename(img_path) == item.text():
                    try:
                        # Get original size
                        original_size += os.path.getsize(img_path)
                        
                        # Open and compress image
                        img = Image.open(img_path)
                        
                        # Convert RGBA to RGB for JPEG
                        if format_type == "JPEG" and img.mode in ('RGBA', 'LA', 'P'):
                            rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                            if img.mode == 'RGBA':
                                rgb_img.paste(img, mask=img.split()[-1])
                            else:
                                rgb_img.paste(img)
                            img = rgb_img
                        
                        # Generate output filename
                        base_name = os.path.basename(img_path)
                        name_without_ext = os.path.splitext(base_name)[0]
                        
                        if format_type == "JPEG":
                            output_filename = os.path.join(output_dir, f"compressed_{name_without_ext}.jpg")
                        else:
                            output_filename = os.path.join(output_dir, f"compressed_{base_name}")
                        
                        # Save compressed image
                        if format_type == "JPEG":
                            img.save(output_filename, format=format_type, quality=quality, optimize=True)
                        else:
                            # PNG uses compress_level instead of quality (0-9, where 9 is maximum compression)
                            compress_level = int(quality / 11.11)  # Map 0-100 to 0-9
                            img.save(output_filename, format=format_type, compress_level=compress_level, optimize=True)
                        
                        # Get compressed size
                        compressed_size += os.path.getsize(output_filename)
                        successful += 1
                        
                    except Exception as e:
                        failed.append(os.path.basename(img_path))
                        error_details.append(f"{os.path.basename(img_path)}: {str(e)}")
                    break
                    
        # Show results
        if successful > 0:
            reduction = ((original_size - compressed_size) / original_size) * 100 if original_size > 0 else 0
            size_saved = (original_size - compressed_size) / 1024  # KB
            
            result_msg = f"✅ Successfully compressed {successful} image(s)!\n\n"
            result_msg += f"📊 Original size: {original_size / 1024:.2f} KB\n"
            result_msg += f"📦 Compressed size: {compressed_size / 1024:.2f} KB\n"
            result_msg += f"💾 Space saved: {size_saved:.2f} KB ({reduction:.1f}% reduction)\n"
            result_msg += f"\n📁 Saved to: {os.path.abspath(output_dir)}"
            
            if failed:
                result_msg += f"\n\n⚠️ Failed to compress ({len(failed)} file(s)):\n"
                result_msg += "\n".join(failed)
                if error_details:
                    result_msg += f"\n\n📋 Error details:\n" + "\n".join(error_details[:3])
                
            QMessageBox.information(self, "Success! 🎉", result_msg)
            self.main_window.statusBar.showMessage(f"Compressed {successful} image(s), saved {size_saved:.1f} KB")
        else:
            error_msg = "No images were compressed successfully!\n\n"
            if error_details:
                error_msg += "Errors encountered:\n" + "\n".join(error_details[:5])
            QMessageBox.warning(self, "Error", error_msg)


class PDFtoTextTab(QWidget):
    """Tab for extracting text from PDF files"""
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.current_pdf_path = None
        self.current_directory = QDir.homePath()
        self.init_ui()
        
    def init_ui(self):
        layout = QHBoxLayout()
        
        # Left panel - PDF selection
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        left_panel.setLayout(left_layout)
        
        title_label = QLabel("📄 PDF to Text Extractor")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        left_layout.addWidget(title_label)
        
        # PDF selection button
        self.select_btn = QPushButton("📂 Select PDF File")
        self.select_btn.clicked.connect(self.select_pdf)
        self.select_btn.setStyleSheet("""
            QPushButton {
                background-color: #0d6efd;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0b5ed7; }
        """)
        left_layout.addWidget(self.select_btn)
        
        # Selected file info
        self.file_info_label = QLabel("No PDF file selected")
        self.file_info_label.setWordWrap(True)
        self.file_info_label.setStyleSheet("color: #6c757d; padding: 10px; background-color: #f8f9fa; border-radius: 5px;")
        left_layout.addWidget(self.file_info_label)
        
        # Extraction options
        options_group = QGroupBox("⚙️ Extraction Options")
        options_layout = QVBoxLayout()
        
        # Page range selection
        page_range_layout = QVBoxLayout()
        page_range_layout.addWidget(QLabel("Page Range:"))
        
        self.all_pages_radio = QRadioButton("All pages")
        self.all_pages_radio.setChecked(True)
        self.custom_range_radio = QRadioButton("Custom range")
        
        self.page_range_input = QLineEdit()
        self.page_range_input.setPlaceholderText("e.g., 1-5, 8, 11-15")
        self.page_range_input.setEnabled(False)
        self.custom_range_radio.toggled.connect(self.page_range_input.setEnabled)
        
        page_range_layout.addWidget(self.all_pages_radio)
        page_range_layout.addWidget(self.custom_range_radio)
        page_range_layout.addWidget(self.page_range_input)
        options_layout.addLayout(page_range_layout)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        options_layout.addWidget(separator)
        
        # Layout options
        self.preserve_layout = QCheckBox("Preserve layout (experimental)")
        self.preserve_layout.setChecked(False)
        options_layout.addWidget(self.preserve_layout)
        
        options_group.setLayout(options_layout)
        left_layout.addWidget(options_group)
        
        # Extract button
        self.extract_btn = QPushButton("🔍 Extract Text")
        self.extract_btn.clicked.connect(self.extract_text)
        self.extract_btn.setEnabled(False)
        self.extract_btn.setStyleSheet("""
            QPushButton {
                background-color: #198754;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #157347; }
            QPushButton:disabled { background-color: #6c757d; }
        """)
        left_layout.addWidget(self.extract_btn)
        
        # Save button
        self.save_btn = QPushButton("💾 Save Extracted Text")
        self.save_btn.clicked.connect(self.save_text)
        self.save_btn.setEnabled(False)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffc107;
                color: #000;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #ffca2c; }
            QPushButton:disabled { background-color: #6c757d; color: #fff; }
        """)
        left_layout.addWidget(self.save_btn)
        
        # Info label
        info_label = QLabel("💡 Tip: Some PDFs may have restricted text extraction due to permissions or scanned content.")
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #6c757d; padding: 10px; font-style: italic;")
        left_layout.addWidget(info_label)
        
        # Right panel - Text display
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        right_panel.setLayout(right_layout)
        
        right_layout.addWidget(QLabel("📝 Extracted Text:"))
        
        self.text_display = QTextEdit()
        self.text_display.setReadOnly(True)
        self.text_display.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                font-family: monospace;
                font-size: 12px;
            }
        """)
        right_layout.addWidget(self.text_display)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(self.status_label)
        
        layout.addWidget(left_panel, 1)
        layout.addWidget(right_panel, 2)
        self.setLayout(layout)
        
    def select_pdf(self):
        """Open file dialog to select PDF"""
        pdf_path, _ = QFileDialog.getOpenFileName(
            self, "Select PDF File", self.current_directory, "PDF Files (*.pdf)"
        )
        if pdf_path:
            self.current_pdf_path = pdf_path
            self.current_directory = os.path.dirname(pdf_path)
            
            # Display file info
            file_size = os.path.getsize(pdf_path) / 1024  # KB
            file_name = os.path.basename(pdf_path)
            self.file_info_label.setText(f"📄 {file_name}\nSize: {file_size:.2f} KB")
            
            self.extract_btn.setEnabled(True)
            self.main_window.statusBar.showMessage(f"Loaded: {file_name}")
        else:
            self.file_info_label.setText("No PDF file selected")
            self.extract_btn.setEnabled(False)
            
    def parse_page_range(self, total_pages):
        """Parse custom page range string"""
        if self.all_pages_radio.isChecked():
            return range(1, total_pages + 1)
            
        range_text = self.page_range_input.text().strip()
        if not range_text:
            return range(1, total_pages + 1)
            
        pages = set()
        parts = range_text.split(',')
        
        for part in parts:
            part = part.strip()
            if '-' in part:
                start, end = part.split('-')
                start = int(start.strip())
                end = int(end.strip())
                pages.update(range(start, min(end, total_pages) + 1))
            else:
                page_num = int(part)
                if 1 <= page_num <= total_pages:
                    pages.add(page_num)
                    
        return sorted(pages)
        
    def extract_text(self):
        """Extract text from PDF"""
        if not self.current_pdf_path:
            QMessageBox.warning(self, "No File", "Please select a PDF file first!")
            return
            
        try:
            self.text_display.clear()
            self.status_label.setText("⏳ Extracting text... Please wait...")
            self.main_window.statusBar.showMessage("Extracting text from PDF...")
            QApplication.processEvents()  # Update UI
            
            # Open PDF with PyPDF2
            pdf_reader = PdfReader(self.current_pdf_path)
            total_pages = len(pdf_reader.pages)
            
            # Get page range
            pages_to_extract = self.parse_page_range(total_pages)
            
            extracted_text = ""
            successful_pages = 0
            
            for page_num in pages_to_extract:
                try:
                    page = pdf_reader.pages[page_num - 1]
                    page_text = page.extract_text()
                    
                    if page_text.strip():
                        extracted_text += f"\n{'='*60}\n"
                        extracted_text += f"Page {page_num}\n"
                        extracted_text += f"{'='*60}\n\n"
                        extracted_text += page_text
                        extracted_text += "\n\n"
                        successful_pages += 1
                    else:
                        extracted_text += f"\n{'='*60}\n"
                        extracted_text += f"Page {page_num}\n"
                        extracted_text += f"{'='*60}\n\n"
                        extracted_text += "[No extractable text found on this page]\n\n"
                        
                except Exception as e:
                    extracted_text += f"\n{'='*60}\n"
                    extracted_text += f"Page {page_num}\n"
                    extracted_text += f"{'='*60}\n\n"
                    extracted_text += f"[Error extracting page {page_num}: {str(e)}]\n\n"
            
            # Display results
            if extracted_text.strip():
                self.text_display.setPlainText(extracted_text)
                word_count = len(extracted_text.split())
                char_count = len(extracted_text)
                
                status_msg = f"✅ Extracted {successful_pages}/{len(pages_to_extract)} pages | {word_count:,} words | {char_count:,} characters"
                self.status_label.setText(status_msg)
                self.main_window.statusBar.showMessage(status_msg)
                self.save_btn.setEnabled(True)
            else:
                self.text_display.setPlainText("No text could be extracted from this PDF.")
                self.status_label.setText("⚠️ No text found - PDF may be scanned or image-based")
                self.main_window.statusBar.showMessage("No extractable text found")
                self.save_btn.setEnabled(False)
                
        except Exception as e:
            error_msg = f"Error extracting text: {str(e)}"
            self.text_display.setPlainText(error_msg)
            self.status_label.setText("❌ Extraction failed")
            self.main_window.statusBar.showMessage(error_msg)
            QMessageBox.critical(self, "Extraction Error", error_msg)
            
    def save_text(self):
        """Save extracted text to file"""
        if not self.text_display.toPlainText().strip():
            QMessageBox.warning(self, "No Text", "No text to save!")
            return
            
        # Generate default filename
        if self.current_pdf_path:
            base_name = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
            default_name = f"{base_name}_extracted.txt"
        else:
            default_name = "extracted_text.txt"
            
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Text File", 
            os.path.join(self.current_directory, default_name),
            "Text Files (*.txt)"
        )
        
        if save_path:
            try:
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(self.text_display.toPlainText())
                    
                QMessageBox.information(self, "Success!", f"Text saved to:\n{save_path}")
                self.main_window.statusBar.showMessage(f"Text saved: {os.path.basename(save_path)}")
                
            except Exception as e:
                QMessageBox.critical(self, "Save Error", f"Failed to save file:\n{str(e)}")


class PDFPowerTools(QMainWindow):
    """Main application window with tabbed interface"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("PDF Power Tools - All-in-One PDF Utility Suite")
        self.setGeometry(100, 100, 1400, 800)
        
        # Create tab widget
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        # Add tabs - pass self (main window) to each tab
        self.merge_tab = MergePDFTab(self)
        self.img_tab = IMGtoPDFTab(self)
        self.compress_tab = ImageCompressionTab(self)
        self.text_tab = PDFtoTextTab(self)  # NEW TAB!
        
        self.tabs.addTab(self.merge_tab, "📑 Merge PDF")
        self.tabs.addTab(self.img_tab, "🖼️ IMG to PDF")
        self.tabs.addTab(self.compress_tab, "🗜️ Compress Images")
        self.tabs.addTab(self.text_tab, "📄 PDF to Text")  # NEW TAB!
        
        # Status bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Ready - Select a tool to get started")
        
        # Apply stylesheet
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ffffff;
            }
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            QTabBar::tab {
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #0d6efd;
                color: white;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QLineEdit, QComboBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QSlider::groove:horizontal {
                height: 6px;
                background: #ddd;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #0d6efd;
                width: 18px;
                height: 18px;
                margin: -6px 0;
                border-radius: 9px;
            }
            QRadioButton {
                margin: 5px;
            }
        """)


def main():
    app = QApplication(sys.argv)
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    window = PDFPowerTools()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()