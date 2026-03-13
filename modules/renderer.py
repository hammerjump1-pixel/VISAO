import cv2
import pygame
import numpy as np
from config import COLOR_NEON_CYAN_BGR, COLOR_ALERT_RED_BGR, COLOR_HIT_GREEN_BGR, COLOR_WHITE

def draw_neon_skeleton(frame, landmarks, mp_pose, joint_states=None):
    if joint_states is None:
        joint_states = {}
        
    h, w, _ = frame.shape
    overlay = np.zeros((h, w, 3), dtype=np.uint8)
    
    points = {}
    for id, lm in enumerate(landmarks.landmark):
        cx, cy = int(lm.x * w), int(lm.y * h)
        points[id] = (cx, cy)
        
    connections = mp_pose.POSE_CONNECTIONS
    for conn in connections:
        p1 = points.get(conn[0])
        p2 = points.get(conn[1])
        if p1 and p2:
            cv2.line(overlay, p1, p2, COLOR_NEON_CYAN_BGR, thickness=8)
            
    overlay_blur = cv2.GaussianBlur(overlay, (21, 21), 0)
    
    for conn in connections:
        p1 = points.get(conn[0])
        p2 = points.get(conn[1])
        if p1 and p2:
            cv2.line(overlay_blur, p1, p2, (255, 255, 255), thickness=2)
            
    cv2.addWeighted(overlay_blur, 1.0, frame, 1.0, 0, frame)
    
    for id, pt in points.items():
        state = joint_states.get(id, 'neutral')
        color = COLOR_NEON_CYAN_BGR
        if state == 'correct':
            color = COLOR_HIT_GREEN_BGR
        elif state == 'warning':
            color = COLOR_ALERT_RED_BGR
            
        cv2.circle(frame, pt, 5, color, -1)
        cv2.circle(frame, pt, 8, (255, 255, 255), 1)
        
    return frame

def draw_floating_metrics(frame, metrics, landmarks, mp_pose):
    pass

def draw_hud_overlay(surface, state, rep_count, phase):
    font = pygame.font.SysFont('Arial', 40, bold=True)
    
    state_text = font.render(f"FASE: {phase}", True, COLOR_WHITE)
    surface.blit(state_text, (50, 50))
    
    rep_text = font.render(f"REPS: {rep_count}/2", True, COLOR_WHITE)
    surface.blit(rep_text, (50, 100))
    
    if state == 'TRANSITION':
        alpha = int((np.sin(pygame.time.get_ticks() / 200.0) + 1.0) * 127.0)
        warning_font = pygame.font.SysFont('Arial', 60, bold=True)
        txt = warning_font.render("VIRE DE LADO ->", True, COLOR_WHITE)
        txt.set_alpha(alpha)
        surface.blit(txt, (surface.get_width()//2 - txt.get_width()//2, surface.get_height()//2))

def draw_ranking(surface, ranking_data):
    font = pygame.font.SysFont('Arial', 30, bold=True)
    start_y = 150
    start_x = surface.get_width() - 350
    
    title = font.render("TOP 10 APEX", True, (0, 255, 255))
    surface.blit(title, (start_x, start_y - 40))
    
    for i, entry in enumerate(ranking_data[:10]):
        # Se os dados forem dicionários ou tuplas
        name = entry.get('name', 'UNKNOWN') if isinstance(entry, dict) else entry[0]
        score = entry.get('score', 0) if isinstance(entry, dict) else entry[1]
        
        txt = font.render(f"{i+1}. {name} - {score}", True, COLOR_WHITE)
        surface.blit(txt, (start_x, start_y + (i * 35)))
