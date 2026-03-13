# ON AIR Draw --- Gesture-Based Drawing System

ON AIR Draw is a real-time gesture-controlled drawing application built
using **Python, OpenCV, and MediaPipe**. It allows users to draw in the
air using hand gestures captured from a webcam. The system tracks finger
positions and converts them into drawing actions on a digital canvas.

This project demonstrates **computer vision, hand tracking, gesture
recognition, and real-time interaction**, making it suitable for
presentations, smart classrooms, demos, and technical conferences.

------------------------------------------------------------------------

# Features

## Gesture-Based Interaction

Control the drawing system entirely using hand gestures.

  Gesture                           Action
  --------------------------------- -------------------
  Index finger up                   Draw
  Index + Middle finger up          Toolbar selection
  Index + Middle + Ring finger up   Erase
  Thumb + Index pinch               Laser pointer

------------------------------------------------------------------------

## Drawing Tools

-   Multiple brush colors
-   Brush size control
-   Eraser tool
-   Undo functionality
-   Clear canvas
-   Dynamic stroke thickness based on movement speed

------------------------------------------------------------------------

# User Interface

The system includes a top **toolbar** with:

-   Color selection
-   Eraser toggle
-   Undo
-   Clear screen
-   Brush size increase
-   Eraser size increase

A **size indicator panel** appears when brush or eraser size changes.

------------------------------------------------------------------------

# Technologies Used

  Technology    Purpose
  ------------- --------------------------------------
  Python        Core programming language
  OpenCV        Webcam capture and rendering
  MediaPipe     Hand tracking and landmark detection
  NumPy         Canvas image processing
  Math / Time   Speed-based brush dynamics

------------------------------------------------------------------------

# System Architecture

    Webcam Input
         ↓
    OpenCV Frame Processing
         ↓
    MediaPipe Hand Landmark Detection
         ↓
    Gesture Recognition Logic
         ↓
    Drawing Engine
         ↓
    Canvas Rendering
         ↓
    Final Output Window

------------------------------------------------------------------------

# Installation

## 1. Clone the repository

``` bash
git clone https://github.com/yourusername/on-air-draw.git
cd on-air-draw
```

## 2. Install dependencies

``` bash
pip install opencv-python mediapipe numpy
```

## 3. Run the application

``` bash
python on_air_draw.py
```

Press **Q** to exit the application.

------------------------------------------------------------------------

# Project Structure

    on-air-draw
    │
    ├── on_air_draw.py
    ├── README.md
    └── requirements.txt

------------------------------------------------------------------------

# Configuration Parameters

  Parameter               Description
  ----------------------- --------------------------------------
  WIDTH                   Frame width
  HEIGHT                  Frame height
  TOOLBAR_HEIGHT          Height of control panel
  PINCH_THRESHOLD         Distance threshold for laser pointer
  UNDO_LIMIT              Maximum undo history
  MIN_SPEED / MAX_SPEED   Stroke thickness calculation

------------------------------------------------------------------------

# How It Works

### Hand Tracking

MediaPipe detects **21 hand landmarks** from the webcam feed.

### Gesture Recognition

Finger positions are compared using landmark coordinates.

Example:

``` python
index_up = lm[8].y < lm[6].y
middle_up = lm[12].y < lm[10].y
```

This determines which fingers are raised.

### Drawing Engine

When the index finger moves, the system draws a line between the
**previous and current coordinates**.

Stroke thickness changes dynamically based on **drawing speed**.

------------------------------------------------------------------------

# Dynamic Brush Thickness

The system calculates movement speed:

``` python
speed = distance / time
```

Faster movement → thinner strokes\
Slower movement → thicker strokes

This simulates natural pen behavior.

------------------------------------------------------------------------

# Controls Summary

  Control         Description
  --------------- -----------------------------
  Draw            Raise index finger
  Select Tool     Raise index + middle
  Erase           Raise index + middle + ring
  Laser pointer   Pinch thumb + index
  Quit            Press Q

------------------------------------------------------------------------

# Use Cases

-   Smart classroom teaching
-   Technical conference demonstrations
-   Touchless presentation tools
-   Computer vision demos
-   Gesture interaction research

------------------------------------------------------------------------

# Future Improvements

-   Multi-hand support
-   Shape drawing tools
-   Gesture-based color change
-   AI handwriting recognition
-   Save drawings as images
-   Collaborative drawing

------------------------------------------------------------------------

# Author

**Gaurav Jangid**\
B.Tech Artificial Intelligence & Machine Learning

------------------------------------------------------------------------

# License

This project is intended for **educational and research purposes**.
