import mediapipe as mp

# Resolução alvo para o telão vertical
RESOLUTION_W = 1080
RESOLUTION_H = 1920

# Cores neon (RGB para Pygame, inverter para BGR onde usar OpenCV puro)
COLOR_NEON_CYAN = (0, 255, 255)
COLOR_WHITE = (255, 255, 255)
COLOR_ALERT_RED = (255, 50, 50)
COLOR_HIT_GREEN = (50, 255, 100)

COLOR_NEON_CYAN_BGR = (255, 255, 0)
COLOR_ALERT_RED_BGR = (50, 50, 255)
COLOR_HIT_GREEN_BGR = (100, 255, 50)

# Thresholds de ângulo e posições
KNEE_VALGUS_THRESHOLD = 0.05  # Desvio lateral do joelho em relação ao quadril (normalizado)
SQUAT_DEPTH_ANGLE = 95        # Ângulo do joelho <= 95 graus
SPINE_ANGLE_MAX = 45          # Inclinação máxima do tronco
HEEL_LIFT_THRESHOLD = 0.03    # Distância vertical máxima entre calcanhar e chão/tornozelo (normalizado)

# Landmark IDs do MediaPipe
mp_pose = mp.solutions.pose
LANDMARK_IDS = {
    'NOSE': mp_pose.PoseLandmark.NOSE.value,
    'LEFT_SHOULDER': mp_pose.PoseLandmark.LEFT_SHOULDER.value,
    'RIGHT_SHOULDER': mp_pose.PoseLandmark.RIGHT_SHOULDER.value,
    'LEFT_HIP': mp_pose.PoseLandmark.LEFT_HIP.value,
    'RIGHT_HIP': mp_pose.PoseLandmark.RIGHT_HIP.value,
    'LEFT_KNEE': mp_pose.PoseLandmark.LEFT_KNEE.value,
    'RIGHT_KNEE': mp_pose.PoseLandmark.RIGHT_KNEE.value,
    'LEFT_ANKLE': mp_pose.PoseLandmark.LEFT_ANKLE.value,
    'RIGHT_ANKLE': mp_pose.PoseLandmark.RIGHT_ANKLE.value,
    'LEFT_HEEL': mp_pose.PoseLandmark.LEFT_HEEL.value,
    'RIGHT_HEEL': mp_pose.PoseLandmark.RIGHT_HEEL.value,
    'LEFT_FOOT_INDEX': mp_pose.PoseLandmark.LEFT_FOOT_INDEX.value,
    'RIGHT_FOOT_INDEX': mp_pose.PoseLandmark.RIGHT_FOOT_INDEX.value
}

# Índice da câmera no OpenCV (0 = padrão, 1 = secundária/celular, etc)
# Pode ser uma string com IP se for usar app como IP Webcam
CAMERA_INDEX = 0

