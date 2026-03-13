import numpy as np
from config import LANDMARK_IDS, KNEE_VALGUS_THRESHOLD, SQUAT_DEPTH_ANGLE, SPINE_ANGLE_MAX, HEEL_LIFT_THRESHOLD

def calculate_angle(a, b, c):
    """Calcula o ângulo em graus entre três pontos (A, B, C) com B como vértice."""
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    
    if angle > 180.0:
        angle = 360.0 - angle
        
    return angle

def get_landmark_coords(landmarks, landmark_name):
    landmark = landmarks.landmark[LANDMARK_IDS[landmark_name]]
    return [landmark.x, landmark.y]

def analyze_front_view(landmarks):
    """Analisa a visão frontal (valgus e simetria). Retorna (score, metrics)."""
    left_hip = get_landmark_coords(landmarks, 'LEFT_HIP')
    right_hip = get_landmark_coords(landmarks, 'RIGHT_HIP')
    left_knee = get_landmark_coords(landmarks, 'LEFT_KNEE')
    right_knee = get_landmark_coords(landmarks, 'RIGHT_KNEE')
    
    metrics = {}
    score = 50  # 25 valgus, 25 simetria
    
    # Valgus dinâmico
    center_x = (left_hip[0] + right_hip[0]) / 2.0
    
    left_knee_to_center = abs(left_knee[0] - center_x)
    left_hip_to_center = abs(left_hip[0] - center_x)
    
    right_knee_to_center = abs(right_knee[0] - center_x)
    right_hip_to_center = abs(right_hip[0] - center_x)
    
    if left_knee_to_center < (left_hip_to_center - KNEE_VALGUS_THRESHOLD):
        score -= 5
        metrics[LANDMARK_IDS['LEFT_KNEE']] = 'warning'
    else:
        metrics[LANDMARK_IDS['LEFT_KNEE']] = 'correct'
        
    if right_knee_to_center < (right_hip_to_center - KNEE_VALGUS_THRESHOLD):
        score -= 5
        metrics[LANDMARK_IDS['RIGHT_KNEE']] = 'warning'
    else:
        metrics[LANDMARK_IDS['RIGHT_KNEE']] = 'correct'
        
    # Simetria de altura dos joelhos
    knee_diff_y = abs(left_knee[1] - right_knee[1])
    if knee_diff_y > 0.05:
        score -= 3
        
    return max(0, score), metrics

def analyze_side_view(landmarks):
    """Analisa a visão lateral (profundidade, coluna, calcanhar). Retorna (score, metrics)."""
    left_hip = get_landmark_coords(landmarks, 'LEFT_HIP')
    left_knee = get_landmark_coords(landmarks, 'LEFT_KNEE')
    left_ankle = get_landmark_coords(landmarks, 'LEFT_ANKLE')
    left_shoulder = get_landmark_coords(landmarks, 'LEFT_SHOULDER')
    left_heel = get_landmark_coords(landmarks, 'LEFT_HEEL')
    
    right_hip = get_landmark_coords(landmarks, 'RIGHT_HIP')
    right_knee = get_landmark_coords(landmarks, 'RIGHT_KNEE')
    right_ankle = get_landmark_coords(landmarks, 'RIGHT_ANKLE')
    right_shoulder = get_landmark_coords(landmarks, 'RIGHT_SHOULDER')
    right_heel = get_landmark_coords(landmarks, 'RIGHT_HEEL')
    
    # Média entre os lados
    hip = [(left_hip[0] + right_hip[0])/2, (left_hip[1] + right_hip[1])/2]
    knee = [(left_knee[0] + right_knee[0])/2, (left_knee[1] + right_knee[1])/2]
    ankle = [(left_ankle[0] + right_ankle[0])/2, (left_ankle[1] + right_ankle[1])/2]
    shoulder = [(left_shoulder[0] + right_shoulder[0])/2, (left_shoulder[1] + right_shoulder[1])/2]
    heel = [(left_heel[0] + right_heel[0])/2, (left_heel[1] + right_heel[1])/2]
    
    metrics = {}
    score = 50 
    
    # 1. Profundidade
    knee_angle = calculate_angle(hip, knee, ankle)
    if knee_angle <= SQUAT_DEPTH_ANGLE:
        metrics['SQUAT_DEPTH'] = 'correct'
        metrics[LANDMARK_IDS['LEFT_HIP']] = 'correct'
        metrics[LANDMARK_IDS['RIGHT_HIP']] = 'correct'
    else:
        metrics['SQUAT_DEPTH'] = 'warning'
        metrics[LANDMARK_IDS['LEFT_HIP']] = 'warning'
        metrics[LANDMARK_IDS['RIGHT_HIP']] = 'warning'
        score -= 5
        
    metrics['KNEE_ANGLE'] = int(knee_angle)
        
    # 2. Coluna neutra
    vertical_ref = [hip[0], hip[1] - 0.1]
    spine_angle = calculate_angle(shoulder, hip, vertical_ref)
    
    if spine_angle > SPINE_ANGLE_MAX:
        metrics['SPINE'] = 'warning'
        excess = spine_angle - SPINE_ANGLE_MAX
        score -= min(15, 3 * int(excess))
    else:
        metrics['SPINE'] = 'correct'
        
    # 3. Calcanhar no chão
    foot_index = [(landmarks.landmark[LANDMARK_IDS['LEFT_FOOT_INDEX']].x + landmarks.landmark[LANDMARK_IDS['RIGHT_FOOT_INDEX']].x)/2,
                  (landmarks.landmark[LANDMARK_IDS['LEFT_FOOT_INDEX']].y + landmarks.landmark[LANDMARK_IDS['RIGHT_FOOT_INDEX']].y)/2]
    
    if heel[1] < foot_index[1] - HEEL_LIFT_THRESHOLD:
        metrics['HEEL'] = 'warning'
        score -= 5
    else:
        metrics['HEEL'] = 'correct'

    return max(0, score), metrics

def detect_squat_rep(angle_history):
    """Detecta uma rep completa usando histórico de ângulos do joelho."""
    if len(angle_history) < 10:
        return False
        
    min_angle = min(angle_history)
    current_angle = angle_history[-1]
    
    if min_angle <= SQUAT_DEPTH_ANGLE and current_angle > 150:
        return True
    return False

def compute_final_score(scores_front, scores_side):
    """Calcula a nota final de 0 a 100."""
    if not scores_front or not scores_side:
        return 0
        
    avg_front = sum(scores_front) / len(scores_front)
    avg_side = sum(scores_side) / len(scores_side)
    
    return int(avg_front + avg_side)
