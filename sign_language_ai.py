import cv2
import numpy as np
import mediapipe as mp
from tensorflow import keras
from tensorflow.keras import layers
import pickle
import os

class SignLanguageAI:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,  # Can detect both hands now
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Your custom words/phrases
        self.labels = []
        
        self.model = None
        self.data = []
        self.targets = []
        
    def create_model(self, input_shape=126):  # 126 = 2 hands × 21 landmarks × 3 coords
        """Create a neural network model for classification"""
        model = keras.Sequential([
            layers.Input(shape=(input_shape,)),
            layers.Dense(256, activation='relu'),
            layers.Dropout(0.4),
            layers.Dense(128, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(len(self.labels), activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def extract_hand_landmarks(self, frame):
        """Extract hand landmark coordinates from frame (supports 2 hands)"""
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        
        # Initialize with zeros (for when hands not detected)
        landmarks = np.zeros(126)  # 2 hands × 21 landmarks × 3 coords
        hand_landmarks_list = []
        
        if results.multi_hand_landmarks:
            # Extract landmarks from up to 2 hands
            for idx, hand_landmarks in enumerate(results.multi_hand_landmarks[:2]):
                hand_landmarks_list.append(hand_landmarks)
                
                # Extract x, y, z coordinates for all 21 landmarks
                start_idx = idx * 63
                for i, landmark in enumerate(hand_landmarks.landmark):
                    landmarks[start_idx + i*3] = landmark.x
                    landmarks[start_idx + i*3 + 1] = landmark.y
                    landmarks[start_idx + i*3 + 2] = landmark.z
        
        return landmarks, hand_landmarks_list
    
    def add_new_sign(self, sign_name):
        """Add a new sign to the vocabulary"""
        if sign_name not in self.labels:
            self.labels.append(sign_name)
            print(f"Added new sign: {sign_name}")
        else:
            print(f"Sign '{sign_name}' already exists!")
    
    def collect_training_data(self, label, num_samples=100):
        """Collect training data for a specific sign"""
        if label not in self.labels:
            self.add_new_sign(label)
        
        cap = cv2.VideoCapture(0)
        collected = 0
        
        print(f"\n{'='*50}")
        print(f"Collecting data for: '{label}'")
        print(f"{'='*50}")
        print("Instructions:")
        print("1. Position your hands to make the sign")
        print("2. Press SPACEBAR repeatedly to capture samples")
        print("3. Try different angles and distances")
        print("4. Press ESC when done or after reaching target\n")
        
        while collected < num_samples:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            landmarks, hand_landmarks_list = self.extract_hand_landmarks(frame)
            
            # Draw hand landmarks
            for hand_landmarks in hand_landmarks_list:
                self.mp_draw.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS
                )
            
            # Display info
            cv2.rectangle(frame, (0, 0), (640, 150), (0, 0, 0), -1)
            cv2.putText(frame, f"Sign: {label}", (10, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            cv2.putText(frame, f"Collected: {collected}/{num_samples}", (10, 80),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            cv2.putText(frame, "Press SPACEBAR to capture | ESC to finish", (10, 120),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Show hand detection status
            hands_detected = len(hand_landmarks_list)
            color = (0, 255, 0) if hands_detected > 0 else (0, 0, 255)
            cv2.putText(frame, f"Hands: {hands_detected}", (500, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            
            cv2.imshow('Collect Training Data', frame)
            
            key = cv2.waitKey(1)
            if key == 32:  # SPACE key
                self.data.append(landmarks)
                self.targets.append(self.labels.index(label))
                collected += 1
                print(f"✓ Captured sample {collected}/{num_samples}")
            elif key == 27:  # ESC key
                break
        
        cap.release()
        cv2.destroyAllWindows()
        print(f"\nFinished! Collected {collected} samples for '{label}'")
    
    def train_model(self, epochs=50):
        """Train the model on collected data"""
        if len(self.data) == 0:
            print("\n❌ No training data available!")
            print("Collect data first using option 1")
            return
        
        X = np.array(self.data)
        y = np.array(self.targets)
        
        # Shuffle data
        indices = np.random.permutation(len(X))
        X = X[indices]
        y = y[indices]
        
        # Split into train and validation sets
        split = int(0.8 * len(X))
        X_train, X_val = X[:split], X[split:]
        y_train, y_val = y[:split], y[split:]
        
        print(f"\n{'='*50}")
        print(f"Training Model")
        print(f"{'='*50}")
        print(f"Signs in vocabulary: {self.labels}")
        print(f"Training samples: {len(X_train)}")
        print(f"Validation samples: {len(X_val)}")
        print(f"Epochs: {epochs}\n")
        
        self.model = self.create_model()
        
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=32,
            verbose=1
        )
        
        final_acc = history.history['val_accuracy'][-1]
        print(f"\n{'='*50}")
        print(f"✓ Training Complete!")
        print(f"Final validation accuracy: {final_acc*100:.2f}%")
        print(f"{'='*50}\n")
    
    def recognize_sign(self):
        """Real-time sign language recognition"""
        if self.model is None:
            print("\n❌ Model not trained!")
            print("Please train the model first (option 2)")
            return
        
        cap = cv2.VideoCapture(0)
        print("\n{'='*50}")
        print("Real-time Sign Recognition")
        print("{'='*50}")
        print("Show your signs to the camera!")
        print("Press ESC to exit\n")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            landmarks, hand_landmarks_list = self.extract_hand_landmarks(frame)
            
            # Draw landmarks
            for hand_landmarks in hand_landmarks_list:
                self.mp_draw.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS
                )
            
            # Predict
            if len(hand_landmarks_list) > 0:
                prediction = self.model.predict(landmarks.reshape(1, -1), verbose=0)
                predicted_class = np.argmax(prediction)
                confidence = prediction[0][predicted_class]
                
                if confidence > 0.6:
                    sign = self.labels[predicted_class]
                    
                    # Display prediction with confidence
                    cv2.rectangle(frame, (0, 0), (640, 120), (0, 0, 0), -1)
                    cv2.putText(frame, f"{sign}", (10, 70),
                               cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 4)
                    cv2.putText(frame, f"Confidence: {confidence*100:.1f}%", (10, 110),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                else:
                    cv2.putText(frame, "Uncertain...", (10, 50),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 2)
            else:
                cv2.putText(frame, "No hands detected", (10, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            cv2.imshow('Sign Language Recognition', frame)
            
            if cv2.waitKey(1) == 27:  # ESC key
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def show_vocabulary(self):
        """Display current vocabulary"""
        print(f"\n{'='*50}")
        print("Current Vocabulary")
        print(f"{'='*50}")
        if len(self.labels) == 0:
            print("No signs learned yet!")
        else:
            for idx, sign in enumerate(self.labels, 1):
                # Count samples for this sign
                count = self.targets.count(idx-1) if self.targets else 0
                print(f"{idx}. {sign} ({count} samples)")
        print(f"{'='*50}\n")
    
    def save_model(self, filename='sign_language_model.h5'):
        """Save trained model and data"""
        if self.model:
            self.model.save(filename)
            with open('training_data.pkl', 'wb') as f:
                pickle.dump({
                    'data': self.data, 
                    'targets': self.targets,
                    'labels': self.labels
                }, f)
            print(f"\n✓ Model saved to {filename}")
            print(f"✓ Training data saved to training_data.pkl\n")
        else:
            print("\n❌ No model to save! Train first.\n")
    
    def load_model(self, filename='sign_language_model.h5'):
        """Load trained model and data"""
        if os.path.exists(filename):
            self.model = keras.models.load_model(filename)
            if os.path.exists('training_data.pkl'):
                with open('training_data.pkl', 'rb') as f:
                    data_dict = pickle.load(f)
                    self.data = data_dict['data']
                    self.targets = data_dict['targets']
                    self.labels = data_dict['labels']
            print(f"\n✓ Model loaded from {filename}")
            print(f"✓ Vocabulary: {self.labels}\n")
        else:
            print(f"\n❌ Model file not found: {filename}\n")


# Example usage
if __name__ == "__main__":
    ai = SignLanguageAI()
    
    print("\n" + "="*60)
    print(" "*15 + "SIGN LANGUAGE AI")
    print(" "*10 + "Teach me words and phrases!")
    print("="*60)
    
    while True:
        print("\n MENU:")
        print("1.  Collect training data for a sign")
        print("2.  Train the AI model")
        print("3.  Recognize signs (real-time)")
        print("4.  Show vocabulary")
        print("5.  Save model")
        print("6.  Load model")
        print("q.  Quit")
        
        choice = input("\nEnter choice: ").strip().lower()
        
        if choice == '1':
            sign_name = input("Enter word/phrase (e.g., 'Hello', 'I love you', 'Thank you'): ").strip()
            if sign_name:
                samples = input("Number of samples (default 100, min 50 recommended): ").strip()
                samples = int(samples) if samples else 100
                ai.collect_training_data(sign_name, samples)
            else:
                print("Invalid input!")
        
        elif choice == '2':
            epochs = input("Number of epochs (default 50): ").strip()
            epochs = int(epochs) if epochs else 50
            ai.train_model(epochs)
        
        elif choice == '3':
            ai.recognize_sign()
        
        elif choice == '4':
            ai.show_vocabulary()
        
        elif choice == '5':
            ai.save_model()
        
        elif choice == '6':
            ai.load_model()
        
        elif choice == 'q':
            print("\n Goodbye!\n")
            break
        
        else:
            print("❌ Invalid choice!")