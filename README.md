# Haptic_Navigation_System_RPi
Bluetooth-enabled navigation device for bikers, using Raspberry Pi Zero 2W, speech recognition, and haptic feedback for real-time guidance.
1. Project Overview

This project implements a Haptic Navigation System for bikers using a Raspberry Pi Zero 2W. The system connects via Bluetooth to provide navigation instructions from Google Maps and uses the Vosk speech-to-text model to recognize commands and deliver real-time haptic feedback for safe, hands-free guidance.

2. Features

Bluetooth integration for communication with wearable haptic devices

Speech recognition using Vosk for detecting navigation commands

Real-time haptic feedback for turn-by-turn navigation

Hands-free, rider-friendly interface for safer biking

3. Tools & Technologies

Raspberry Pi Zero 2W

Python

Vosk speech-to-text library

Bluetooth communication

Google Maps API for route guidance

4. How to Use

Set up the Raspberry Pi Zero 2W with Python and required libraries (vosk, pybluez, etc.).

Connect the Pi via Bluetooth to the haptic device.

Run the Python script to start listening for navigation commands.

Follow haptic cues while riding, which correspond to navigation directions.
