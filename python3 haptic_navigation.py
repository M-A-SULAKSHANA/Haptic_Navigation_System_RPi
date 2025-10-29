#final upgraded 2
import sounddevice as sd
import queue
import json
import threading
import time
try:
    import RPi.GPIO as GPIO
except ImportError:
    import rpi_lgpio as GPIO
from vosk import Model, KaldiRecognizer

# ===== GPIO Configuration =====
LEFT_MOTOR_PIN = 18   # GPIO 18 (Physical pin 12) - PWM capable
RIGHT_MOTOR_PIN = 19  # GPIO 19 (Physical pin 35) - PWM capable

# Setup GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup(LEFT_MOTOR_PIN, GPIO.OUT)
GPIO.setup(RIGHT_MOTOR_PIN, GPIO.OUT)

# Create PWM instances for both motors
left_motor_pwm = GPIO.PWM(LEFT_MOTOR_PIN, 1000)  # 1kHz frequency
right_motor_pwm = GPIO.PWM(RIGHT_MOTOR_PIN, 1000)  # 1kHz frequency

# Start PWM with 0% duty cycle (motors off)
left_motor_pwm.start(0)
right_motor_pwm.start(0)

# ===== Audio Configuration =====
MODEL_PATH = "vosk-model-small-en-us-0.15"  # Ensure this model is available
SAMPLE_RATE = 16000
BLOCK_SIZE = 4000
CHANNELS = 1
DTYPE = 'int16'

# ===== Setup =====
q = queue.Queue()
model = Model(MODEL_PATH)
recognizer = KaldiRecognizer(model, SAMPLE_RATE)

# Global variables for motor control
motor_threads = []
stop_motors = threading.Event()

# ===== Motor Control Functions =====
def startup_vibration():
    """Vibrate both motors for 3 seconds to indicate system is ready"""
    print("🚀 System Ready - Starting startup vibration...")
    
    # Turn on both motors at full power
    left_motor_pwm.ChangeDutyCycle(100)
    right_motor_pwm.ChangeDutyCycle(100)
    
    # Vibrate for 3 seconds
    time.sleep(3)
    
    # Turn off both motors
    left_motor_pwm.ChangeDutyCycle(0)
    right_motor_pwm.ChangeDutyCycle(0)
    
    print("✅ Startup vibration completed - System ready for voice commands!")

def vibrate_continuous(motor_pwm, motor_name, duration=3):
    """Vibrate motor continuously for specified duration"""
    print(f"🔄 {motor_name} motor: Continuous vibration for {duration} seconds")
    
    def continuous_pattern():
        motor_pwm.ChangeDutyCycle(100)  # Full power
        time.sleep(duration)
        motor_pwm.ChangeDutyCycle(0)  # Turn off
        print(f"✅ {motor_name} motor: Continuous vibration completed")
    
    # Run continuous pattern in a separate thread
    continuous_thread = threading.Thread(target=continuous_pattern)
    continuous_thread.daemon = True
    continuous_thread.start()
    motor_threads.append(continuous_thread)
    
def vibrate_pulsating(motor_pwm, motor_name, duration=5):
    """Vibrate motor in pulsating pattern for specified duration"""
    print(f"⚡ {motor_name} motor: Pulsating vibration for {duration} seconds")
    
    def pulse_pattern():
        start_time = time.time()
        while time.time() - start_time < duration:
            if stop_motors.is_set():
                break
            # Pulse on for 0.5 seconds
            motor_pwm.ChangeDutyCycle(100)
            time.sleep(0.5)
            if stop_motors.is_set():
                break
            # Pulse off for 0.3 seconds
            motor_pwm.ChangeDutyCycle(0)
            time.sleep(0.3)
        
        # Ensure motor is off after pulsating
        motor_pwm.ChangeDutyCycle(0)
        print(f"✅ {motor_name} motor: Pulsating vibration completed")
    
    # Run pulsating pattern in a separate thread
    pulse_thread = threading.Thread(target=pulse_pattern)
    pulse_thread.daemon = True
    pulse_thread.start()
    motor_threads.append(pulse_thread)

def stop_all_motors():
    """Stop all motor vibrations"""
    stop_motors.set()
    left_motor_pwm.ChangeDutyCycle(0)
    right_motor_pwm.ChangeDutyCycle(0)
    print("🛑 All motors stopped")
    
    # Wait for all threads to complete
    for thread in motor_threads:
        thread.join(timeout=1)
    
    motor_threads.clear()
    stop_motors.clear()

# ===== Callback function for audio stream =====
def callback(indata, frames, time, status):
    if status:
        print("Audio status:", status, flush=True)
    q.put(bytes(indata))

# ===== Command Processing =====
def process_command(text):
    """Process the recognized text and control motors accordingly"""
    text = text.lower().strip()
    
    # Stop any currently running motors before starting new command
    stop_all_motors()
    time.sleep(0.1)  # Small delay to ensure motors are stopped
    
    has_meters = "meter" in text or "meters" in text
    
    if "left" in text:
        if has_meters:
            print("✅ Detected Command: METERS LEFT")
            vibrate_pulsating(left_motor_pwm, "LEFT", duration=5)
        else:
            print("✅ Detected Command: LEFT")
            vibrate_continuous(left_motor_pwm, "LEFT")
            
    elif "right" in text:
        if has_meters:
            print("✅ Detected Command: METERS RIGHT")
            vibrate_pulsating(right_motor_pwm, "RIGHT", duration=5)
        else:
            print("✅ Detected Command: RIGHT")
            vibrate_continuous(right_motor_pwm, "RIGHT")
    
    elif "stop" in text:
        print("✅ Detected Command: STOP")
        stop_all_motors()

# ===== Main STT function =====
def main():
    print("🎤 Speech-to-Vibration System Starting...")
    print("Loading speech recognition model...")
    
    # Perform startup vibration to indicate system is ready
    startup_vibration()
    
    print("Say: 'left', 'right', 'meters left', 'meters right', or 'stop'")
    print("Press Ctrl+C to exit")
    
    try:
        with sd.RawInputStream(samplerate=SAMPLE_RATE, blocksize=BLOCK_SIZE,
                               dtype=DTYPE, channels=CHANNELS, callback=callback):
            while True:
                data = q.get()
                if recognizer.AcceptWaveform(data):
                    result = json.loads(recognizer.Result())
                    text = result.get("text", "")
                    if text:
                        print(f"\nYou said: '{text}'")
                        process_command(text)
                else:
                    partial = json.loads(recognizer.PartialResult())
                    if partial.get("partial"):
                        print(f"\rPartial: {partial['partial']}", end="", flush=True)
                        
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
    finally:
        # Cleanup
        stop_all_motors()
        left_motor_pwm.stop()
        right_motor_pwm.stop()
        GPIO.cleanup()
        print("✅ GPIO cleanup completed")

# ===== Entry Point =====
if __name__ == "__main__":
    main()