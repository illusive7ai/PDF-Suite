# PDF-Suite
PDF Suite is a comprehensive desktop application that provides an all-in-one solution for PDF manipulation and image processing tasks.

## Features

### PDF Merge Module
- Combine multiple PDF files into a single document
- Drag-and-drop interface for reordering PDFs
- Real-time PDF preview with page navigation
- Custom output filename specification
- Error handling for corrupted or invalid PDF files

### Image to PDF Converter
- Convert multiple images (JPG, PNG, BMP, GIF, TIFF) to a single PDF
- Support for A4, Letter, and Legal page sizes
- Portrait and landscape orientation options
- Fit-to-page image scaling capability
- Drag-and-drop image reordering
- Live image preview with metadata display

### Image Compression Tool
- Compress JPG, JPEG, and PNG images
- Adjustable quality slider (1-100)
- Support for JPEG and PNG output formats
- Batch processing capability
- Original vs compressed size comparison
- Custom output directory selection

### PDF Text Extraction
- Extract text content from PDF documents
- Support for specific page ranges (e.g., 1-5, 8, 11-15)
- Option to extract all pages
- Real-time text extraction preview
- Save extracted text to .txt files
- Word and character count statistics

## System Requirements

- Operating System: Windows 10/11, macOS, or Linux
- Python: Version 3.7 or higher
- Memory: Minimum 512MB RAM (1GB recommended)
- Storage: 100MB for application and dependencies

## Installation

### Option 1: From Source

```bash
# Clone the repository
git clone https://github.com/illusive7ai/PDF-Suite.git
cd PDF-Suite

# Install required dependencies
pip install -r requirements.txt

# Run the application
python pdfsuite.py
```

### Option 2: Standalone Executable

Download the latest release from the releases page for your operating system and run the executable file.

## Dependencies

```
PyQt5>=5.15.0
pikepdf>=5.0.0
PyMuPDF>=1.19.0
Pillow>=8.0.0
PyPDF2>=2.0.0
fpdf>=1.7.2
```

## Usage Guide

### Merging PDF Files

1. Navigate to the "Merge PDF" tab
2. Click "Add PDF files" to select documents
3. Drag and drop items in the list to reorder
4. Enter an output filename (optional)
5. Click "Merge PDFs" and select a save location

![Screenshot 1: Merge PDF Interface](merge.jpg)

### Converting Images to PDF

1. Navigate to the "IMG to PDF" tab
2. Click "Add Image files" to select images
3. Reorder images by dragging items in the list
4. Configure page size, orientation, and scaling options
5. Enter an output filename
6. Click "Convert to PDF"

![Screenshot 2: Image to PDF Conversion Interface](imgtopdf.jpg)  

### Compressing Images

1. Navigate to the "Compress Images" tab
2. Add images using the "Add Image files" button
3. Adjust compression quality using the slider
4. Select output format (JPEG or PNG)
5. Specify output directory or use default "compressed_images"
6. Click "Compress Images"

![Screenshot 3: Image Compression Interface](compress.jpg)

### Extracting Text from PDF

1. Navigate to the "PDF to Text" tab
2. Click "Select PDF File" to choose a document
3. Choose extraction range (All pages or custom range)
4. Click "Extract Text" to process the document
5. Review extracted text in the preview panel
6. Click "Save Extracted Text" to export to a .txt file

![Screenshot 4: PDF Text Extraction Interface](txt.jpg)

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Ctrl+O | Add files (active tab dependent) |
| Delete | Remove selected item |
| Ctrl+Q | Exit application |

## Error Handling

The application includes comprehensive error handling for common scenarios:

- **Corrupted PDF files**: Skipped during merge operations with notification
- **Password-protected PDFs**: Cannot be processed - user notified
- **Unsupported image formats**: Filtered during file selection
- **No extractable text**: User informed PDF may be scanned or image-based
- **Disk space issues**: Error message displayed with recovery instructions

## Performance Considerations

- Memory usage scales with number of loaded files
- Large PDFs (100+ pages) may require additional processing time
- Image compression batch processing speed depends on image resolution
- Text extraction from scanned PDFs will yield limited results

## Troubleshooting

**Issue: Application fails to start**
- Verify Python 3.7+ is installed
- Check all dependencies are installed correctly
- Run `python -c "import PyQt5"` to verify PyQt5 installation

**Issue: PDF preview not working**
- Ensure file is not corrupted
- Check file permissions
- Try opening file with another PDF reader to verify integrity

**Issue: Images not converting to PDF**
- Verify image format is supported (JPG, PNG, BMP, GIF, TIFF)
- Check image file is not corrupted
- Ensure sufficient disk space for output file

**Issue: No text extracted from PDF**
- PDF may be scanned image-based document
- PDF may have copy protection
- Try alternative extraction software for OCR capabilities

## Security and Privacy

- All processing is performed locally on your machine
- No data is transmitted to external servers
- Original files remain unmodified during operations
- Temporary files are cleaned up after processing

## License

This software is provided under the MIT License. See the LICENSE file for details.

## Version History

**Version 1.0.0** (Current)
- Initial release
- PDF merge functionality
- Image to PDF conversion
- Image compression tool
- PDF text extraction

## Support

For bug reports and feature requests, please open an issue on the GitHub repository. For general questions, refer to the documentation or contact the development team.

## Contributing

Contributions are welcome. Please follow these steps:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Submit a pull request

## Credits

Developed using the following open-source libraries:
- PyQt5 - GUI framework
- pikepdf - PDF manipulation
- PyMuPDF - PDF rendering and preview
- Pillow - Image processing
- PyPDF2 - Text extraction
- fpdf - PDF generation

---

**PDF Suite Tool - Professional PDF Utility Suite**
