# Anomaly Dataset Browser

A professional desktop application for visualizing industrial anomaly detection datasets. Built with Python and PySide6, it provides intuitive browsing and analysis capabilities for datasets like MVTec AD, MPDD, WFDD, VisA, and MVTec LOCO.

## Features

### Data Browsing
- **Multi-level Navigation**: Dataset → Product → Train/Test → Defect Type → Sample
- **Thumbnail Strip**: Quick navigation through all samples in current defect category
- **Keyboard Shortcuts**: Arrow keys (←/→) for fast sample switching

### Visualization Modes
1. **Overlay Mode**: Display mask overlay and bounding boxes on original image
2. **Side-by-Side Mode**: Three-column comparison (Original | Mask | Annotated)

### Customization
- Toggle mask and bounding box visibility
- Adjustable mask color (RGB color picker)
- Adjustable mask opacity (0.0 - 1.0)

### Analysis & Export
- **Statistics Dialog** (Ctrl+I): Dataset/product/defect statistics
- **Export Current View** (Ctrl+E): Save visualization to file

## Supported Datasets

| Dataset | Adapter | Description |
|---------|---------|-------------|
| MVTec AD | MVTecAdapter | Industrial anomaly detection benchmark |
| MPDD | MVTecAdapter | MVTec-compatible format |
| WFDD | MVTecAdapter | MVTec-compatible format |
| VisA | VisaAdapter | Visual Anomaly dataset |
| MVTec LOCO | MVTecLocoAdapter | Logical Constraints dataset |

## Installation

### Prerequisites
- Python 3.8+
- Conda (recommended) or pip

### Setup

```bash
# Clone the repository
git clone <repository-url>
cd anomaly_browser

# Create conda environment (recommended)
conda create -n qt python=3.10
conda activate qt

# Install dependencies
pip install PySide6 numpy opencv-python
```

## Usage

### Basic Usage

```bash
# Use default data directory (parent directory of project)
python main.py

# Specify custom data directory
python main.py /path/to/datasets
```

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `←` / `→` | Previous / Next sample |
| `Ctrl+0` | Fit to window |
| `Ctrl+=` | Zoom in |
| `Ctrl+-` | Zoom out |
| `Ctrl+I` | Show statistics |
| `Ctrl+E` | Export current view |
| `Ctrl+O` | Open directory |
| `Ctrl+Q` | Quit application |

### Mouse Controls
- **Scroll Wheel**: Zoom in/out
- **Drag**: Pan image

## Project Structure

```
anomaly_browser/
├── main.py                     # Application entry point
├── config.py                   # Global configuration constants
├── adapters/                   # Dataset adapters (Factory pattern)
│   ├── adapter_factory.py      # Factory for creating adapters
│   ├── base_adapter.py         # Abstract base class
│   ├── mvtec_adapter.py        # MVTec/MPDD/WFDD adapter
│   ├── visa_adapter.py         # VisA adapter
│   └── mvtec_loco_adapter.py   # MVTec LOCO adapter
├── models/                     # Data models
│   ├── dataset_info.py         # Dataset and product info classes
│   └── sample.py               # Sample and BoundingBox classes
├── services/                   # Business logic layer
│   ├── dataset_manager.py      # Dataset discovery and management
│   ├── image_loader.py         # Image loading with LRU cache
│   ├── mask_processor.py       # Mask processing and overlay
│   ├── stats_service.py        # Statistics calculation
│   └── export_service.py       # Image export service
├── views/                      # GUI components (Qt)
│   ├── main_window.py          # Main window
│   ├── control_panel.py        # Left control panel
│   ├── image_viewer.py         # Overlay mode viewer
│   ├── sidebyside_viewer.py    # Side-by-side viewer
│   ├── thumbnail_strip.py      # Thumbnail navigation
│   └── stats_dialog.py         # Statistics dialog
├── controllers/                # Controller layer
│   └── view_controller.py      # Main controller
├── utils/                      # Utility functions
│   ├── image_utils.py          # Image processing utilities
│   └── qt_utils.py             # Qt helper functions
└── resources/
    └── styles/
        └── style.qss           # Qt stylesheet
```

## Architecture

The application follows the **MVC (Model-View-Controller)** pattern with an additional **Service** and **Adapter** layer:

```
┌─────────────────────────────────────────────────────┐
│                   View Layer                        │
│  (MainWindow, ImageViewer, ControlPanel, etc.)      │
└─────────────────────┬───────────────────────────────┘
                      │ Qt Signals
┌─────────────────────▼───────────────────────────────┐
│                Controller Layer                     │
│              (ViewController)                       │
└─────────────────────┬───────────────────────────────┘
                      │ Coordinates
┌─────────────────────▼───────────────────────────────┐
│                 Service Layer                       │
│  (DatasetManager, ImageLoader, MaskProcessor)       │
└─────────────────────┬───────────────────────────────┘
                      │ Uses
┌─────────────────────▼───────────────────────────────┐
│                 Adapter Layer                       │
│  (MVTecAdapter, VisaAdapter, MVTecLocoAdapter)      │
└─────────────────────┬───────────────────────────────┘
                      │ Operates on
┌─────────────────────▼───────────────────────────────┐
│                  Model Layer                        │
│       (DatasetInfo, ProductInfo, Sample)            │
└─────────────────────────────────────────────────────┘
```

## Development Guide

### Adding a New Dataset Adapter

1. Create a new adapter file in `adapters/`:

```python
# adapters/my_adapter.py
from adapters.base_adapter import BaseAdapter

class MyAdapter(BaseAdapter):
    def get_products(self) -> list[str]:
        # Return list of product categories
        pass

    def get_splits(self, product: str) -> list[str]:
        # Return ['train', 'test'] or similar
        pass

    def get_defect_types(self, product: str, split: str) -> list[str]:
        # Return list of defect types including 'good'
        pass

    def get_samples(self, product: str, split: str, defect_type: str) -> list[Sample]:
        # Return list of Sample objects
        pass
```

2. Register in `adapters/adapter_factory.py`:

```python
ADAPTER_MAP = {
    # ... existing adapters
    'my_dataset': MyAdapter,
}
```

### Extending Visualization

To add new visualization features, modify the relevant service:

- **MaskProcessor**: Add new overlay/annotation methods
- **ImageViewer/SideBySideViewer**: Add new display modes
- **ControlPanel**: Add UI controls for new features

### Configuration

Edit `config.py` to modify default settings:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `IMAGE_CACHE_SIZE` | 100 | LRU cache size for images |
| `THUMBNAIL_SIZE` | (80, 80) | Thumbnail dimensions |
| `DEFAULT_MASK_COLOR` | (255, 0, 0) | Mask overlay color (RGB) |
| `DEFAULT_MASK_OPACITY` | 0.4 | Mask transparency |
| `DEFAULT_BBOX_COLOR` | (0, 255, 0) | Bounding box color |
| `MIN_CONTOUR_AREA` | 10 | Minimum defect region area |

### Code Style

- Use type hints for function parameters and return values
- Follow PEP 8 naming conventions
- Document classes and complex methods with docstrings
- Keep UI logic in views, business logic in services

## Dependencies

| Package | Purpose |
|---------|---------|
| PySide6 | Qt GUI framework |
| NumPy | Numerical operations |
| OpenCV (cv2) | Image processing |

## License

This project is for research and educational purposes.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
