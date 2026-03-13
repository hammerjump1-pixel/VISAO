import cv2
import mediapipe as mp
import pygame
import time

from config import RESOLUTION_W, RESOLUTION_H, CAMERA_INDEX
import modules.pose_analyzer as pose_analyzer
from modules.renderer import draw_neon_skeleton, draw_hud_overlay, draw_ranking, draw_floating_metrics
from modules.effects import WingsEffect, trigger_perfect_moment
from modules.state_machine import ApexStateMachine
from modules.ranking import RankingManager

def main():
    pygame.init()
    pygame.mixer.init()
    
    screen = pygame.display.set_mode((RESOLUTION_W, RESOLUTION_H))
    pygame.display.set_caption("APEX - Perfect Form")
    clock = pygame.time.Clock()
    
    cap = cv2.VideoCapture(CAMERA_INDEX)
    
    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose(
        model_complexity=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6
    )
    
    fsm = ApexStateMachine()
    ranking_mgr = RankingManager()
    wings_effect = WingsEffect()
    
    sound_transition_played = False
    sound_powerup_played = False
    perfect_effect_triggered = False
    added_to_ranking = False
    
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                    
        success, frame = cap.read()
        if not success:
            continue
            
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        results = pose.process(rgb_frame)
        landmarks = results.pose_landmarks
        
        metrics_dict = {}
        joint_states = {}
        
        fsm.update(landmarks, pose_analyzer, metrics_dict, joint_states)
        
        for k, v in metrics_dict.items():
            if isinstance(k, int): 
                joint_states[k] = v
                
        if fsm.state == 'TRANSITION' and not sound_transition_played:
            try:
                # sound = pygame.mixer.Sound('assets/sounds/transition.wav')
                # sound.play()
                print("PLAY SOUND: transition.wav")
            except:
                pass
            sound_transition_played = True
            
        if fsm.state != 'TRANSITION':
            sound_transition_played = False
            
        if fsm.state == 'RESULT' and not added_to_ranking:
            user_name = f"ATLETA #{int(time.time() % 1000)}"
            ranking_mgr.add_score(user_name, fsm.final_score)
            added_to_ranking = True
            
        if fsm.state == 'IDLE':
            added_to_ranking = False
            perfect_effect_triggered = False
            sound_powerup_played = False
            
        if fsm.state == 'PERFECT' and not perfect_effect_triggered:
            try:
                # sound = pygame.mixer.Sound('assets/sounds/powerup.wav')
                # sound.play()
                print("PLAY SOUND: powerup.wav")
            except:
                pass
            perfect_effect_triggered = True
            sound_powerup_played = True
        
        if landmarks:
            frame = draw_neon_skeleton(frame, landmarks, mp_pose, joint_states)
            
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, _ = frame_rgb.shape
        frame_surface = pygame.image.frombuffer(frame_rgb.flatten(), (w, h), 'RGB')
        
        frame_surface = pygame.transform.scale(frame_surface, (RESOLUTION_W, RESOLUTION_H))
        
        screen.blit(frame_surface, (0, 0))
        
        draw_hud_overlay(screen, fsm.state, fsm.rep_count, fsm.state)
        draw_ranking(screen, ranking_mgr.get_top10())
        
        if fsm.state == 'PERFECT':
            trigger_perfect_moment(screen, fsm.perfect_start_time)
            if landmarks:
                h_scale = RESOLUTION_H / h
                w_scale = RESOLUTION_W / w
                
                l_shoulder = landmarks.landmark[pose_analyzer.LANDMARK_IDS['LEFT_SHOULDER']]
                r_shoulder = landmarks.landmark[pose_analyzer.LANDMARK_IDS['RIGHT_SHOULDER']]
                
                l_pos = (int(l_shoulder.x * w * w_scale), int(l_shoulder.y * h * h_scale))
                r_pos = (int(r_shoulder.x * w * w_scale), int(r_shoulder.y * h * h_scale))
                
                wings_effect.update_and_draw(screen, l_pos, r_pos)
        else:
            wings_effect.particles.clear()
            
        pygame.display.flip()
        clock.tick(30) 
        
    cap.release()
    pygame.quit()

if __name__ == '__main__':
    main()
