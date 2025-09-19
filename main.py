"""
Simple & Clean Drowsiness Detection System
- Detects when eyes are closed for 4+ seconds
- Plays continuous alarm until eyes open
- Clean, colorful interface
"""

import cv2
import numpy as np
import mediapipe as mp
import winsound
import threading
import time
from scipy.spatial import distance

class DrowsinessDetector:
    def __init__(self):
        # Initialize MediaPipe Face Mesh
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=1,
            min_detection_confidence=0.3,
            min_tracking_confidence=0.3
        )
        
        # Eye landmark points (MediaPipe face mesh indices)
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]
        
        # Settings
        self.EAR_THRESHOLD = 0.21  # Eye Aspect Ratio threshold
        self.ALARM_FRAMES = 120    # 4 seconds at 30 FPS
        
        # State variables
        self.closed_frames = 0
        self.alarm_playing = False
    
    def calculate_ear(self, eye_points):
        """Calculate Eye Aspect Ratio"""
        # Vertical distances
        A = distance.euclidean(eye_points[1], eye_points[5])
        B = distance.euclidean(eye_points[2], eye_points[4])
        # Horizontal distance
        C = distance.euclidean(eye_points[0], eye_points[3])
        # EAR formula
        return (A + B) / (2.0 * C)
    
    def play_alarm(self):
        """Play continuous alarm sound"""
        def alarm_loop():
            while self.alarm_playing:
                winsound.Beep(1500, 300)  # High beep
                if not self.alarm_playing: break
                time.sleep(0.1)
                winsound.Beep(1000, 300)  # Medium beep
                if not self.alarm_playing: break
                time.sleep(0.1)
                winsound.Beep(800, 300)   # Low beep
                if not self.alarm_playing: break
                time.sleep(0.3)
        
        if not self.alarm_playing:
            self.alarm_playing = True
            threading.Thread(target=alarm_loop, daemon=True).start()
    
    def stop_alarm(self):
        """Stop the alarm"""
        self.alarm_playing = False
    
    def process_frame(self, frame):
        """Process video frame"""
        # Enhance colors
        frame = cv2.convertScaleAbs(frame, alpha=1.3, beta=30)
        
        # Convert to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        eyes_closed = False
        
        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0].landmark
            height, width = frame.shape[:2]
            
            # Get eye coordinates
            left_eye = [[landmarks[i].x * width, landmarks[i].y * height] for i in self.LEFT_EYE]
            right_eye = [[landmarks[i].x * width, landmarks[i].y * height] for i in self.RIGHT_EYE]
            
            # Calculate EAR for both eyes
            left_ear = self.calculate_ear(np.array(left_eye))
            right_ear = self.calculate_ear(np.array(right_eye))
            avg_ear = (left_ear + right_ear) / 2.0
            
            # Check if eyes are closed
            if avg_ear < self.EAR_THRESHOLD:
                eyes_closed = True
                self.closed_frames += 1
                
                # Start alarm after 4 seconds
                if self.closed_frames >= self.ALARM_FRAMES:
                    self.play_alarm()
            else:
                # Eyes open - reset everything
                if self.closed_frames > 0:
                    self.stop_alarm()
                    self.closed_frames = 0
            
            # Draw eye landmarks
            for i in self.LEFT_EYE:
                x, y = int(landmarks[i].x * width), int(landmarks[i].y * height)
                cv2.circle(frame, (x, y), 3, (255, 100, 255), -1)  # Magenta
            
            for i in self.RIGHT_EYE:
                x, y = int(landmarks[i].x * width), int(landmarks[i].y * height)
                cv2.circle(frame, (x, y), 3, (100, 255, 100), -1)  # Green
        
        return frame, eyes_closed
    
    def run(self):
        """Main detection loop"""
        # Open camera
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("🚗 DROWSINESS DETECTION STARTED 🚗")
        print("Press 'q' to quit")
        print("Close eyes for 4+ seconds to test alarm")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Process frame
            processed_frame, eyes_closed = self.process_frame(frame)
            height, width = processed_frame.shape[:2]
            
            # Calculate time
            seconds_closed = self.closed_frames / 30.0
            
            # Display status
            if eyes_closed:
                if seconds_closed < 2:
                    status = f"Eyes Closed: {seconds_closed:.1f}s"
                    color = (0, 255, 255)  # Yellow
                elif seconds_closed < 4:
                    status = f"⚠️ WARNING: {seconds_closed:.1f}s / 4.0s"
                    color = (0, 165, 255)  # Orange
                else:
                    status = "🚨 DROWSY! WAKE UP! 🚨"
                    color = (0, 0, 255)  # Red
                    # Red border
                    cv2.rectangle(processed_frame, (0, 0), (width-1, height-1), (0, 0, 255), 8)
            else:
                status = "👀 Eyes Open - Monitoring"
                color = (0, 255, 0)  # Green
            
            # Display text
            cv2.putText(processed_frame, status, (10, 40), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            cv2.putText(processed_frame, f"Frames: {self.closed_frames}/{self.ALARM_FRAMES}", 
                       (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(processed_frame, "Press 'q' to quit", 
                       (10, height-20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            
            # Show frame
            cv2.imshow("Drowsiness Detection", processed_frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        # Cleanup
        self.stop_alarm()
        cap.release()
        cv2.destroyAllWindows()
        print("Detection stopped.")

def main():
    detector = DrowsinessDetector()
    detector.run()

if __name__ == "__main__":
    main()