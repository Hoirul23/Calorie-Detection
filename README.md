# Food Calorie Detection

This application uses a YOLO model to detect food items from a live camera feed and estimate their total calorie count.

## Features

*   **Real-time Food Detection:** Detects multiple food items from a live camera feed.
*   **Calorie Estimation:** Calculates the total calorie count of the detected food items.
*   **User-Friendly Interface:** A simple graphical user interface built with PyQt5.

## Installation

1.  Clone the repository.
2.  Install the required dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  Run the application:
    ```bash
    python calorie_detection.py
    ```
2.  Click the "Start Camera" button to begin the food detection.
3.  The application will display the detected food items and their total calorie count.

## Dependencies

The following libraries are required to run the application:

*   PyQt5
*   opencv-python
*   numpy
*   ultralytics
