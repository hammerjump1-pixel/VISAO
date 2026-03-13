import pygame
import time

class ApexStateMachine:
    def __init__(self):
        self.state = 'IDLE' 
        self.rep_count = 0
        self.scores_front = []
        self.scores_side = []
        
        self.calibrating_start_time = 0
        self.transition_start_time = 0
        self.result_start_time = 0
        self.perfect_start_time = 0
        
        self.angle_history = []
        self.final_score = 0

    def update(self, landmarks, pose_analyzer, metrics_dict, joint_states):
        current_time = pygame.time.get_ticks()
        
        if self.state == 'IDLE':
            if landmarks:
                self.state = 'CALIBRATING'
                self.calibrating_start_time = current_time
                self.rep_count = 0
                self.scores_front = []
                self.scores_side = []
                self.angle_history = []
                
        elif self.state == 'CALIBRATING':
            if not landmarks:
                self.state = 'IDLE'
                return
                
            visibility_ok = True
            for lm_name in ['LEFT_SHOULDER', 'RIGHT_SHOULDER', 'LEFT_HIP', 'RIGHT_HIP']:
                lm = landmarks.landmark[pose_analyzer.LANDMARK_IDS[lm_name]]
                if lm.visibility < 0.7:
                    visibility_ok = False
                    break
                    
            if visibility_ok:
                if current_time - self.calibrating_start_time > 1000:
                    self.state = 'FRONT_SQUAT'
            else:
                self.calibrating_start_time = current_time 
                
        elif self.state == 'FRONT_SQUAT':
            if not landmarks:
                self.state = 'IDLE'
                return
                
            score_front, metrics = pose_analyzer.analyze_front_view(landmarks)
            metrics_dict.update(metrics)
            
            _, side_metrics = pose_analyzer.analyze_side_view(landmarks)
            if 'KNEE_ANGLE' in side_metrics:
                self.angle_history.append(side_metrics['KNEE_ANGLE'])
                if len(self.angle_history) > 30:
                    self.angle_history.pop(0)

                if pose_analyzer.detect_squat_rep(self.angle_history):
                    self.scores_front.append(score_front)
                    self.rep_count += 1
                    self.angle_history.clear()
                    
            if self.rep_count >= 2:
                self.state = 'TRANSITION'
                self.transition_start_time = current_time
                self.rep_count = 0
                
        elif self.state == 'TRANSITION':
            if current_time - self.transition_start_time > 3000:
                self.state = 'SIDE_SQUAT'
                
        elif self.state == 'SIDE_SQUAT':
            if not landmarks:
                self.state = 'IDLE'
                return
                
            score_side, metrics = pose_analyzer.analyze_side_view(landmarks)
            metrics_dict.update(metrics)
            
            if 'KNEE_ANGLE' in metrics:
                self.angle_history.append(metrics['KNEE_ANGLE'])
                if len(self.angle_history) > 30:
                    self.angle_history.pop(0)
                    
                if pose_analyzer.detect_squat_rep(self.angle_history):
                    self.scores_side.append(score_side)
                    self.rep_count += 1
                    self.angle_history.clear()
                    
            if self.rep_count >= 2:
                self.state = 'RESULT'
                self.result_start_time = current_time
                self.final_score = pose_analyzer.compute_final_score(self.scores_front, self.scores_side)
                
                if self.final_score == 100:
                    self.state = 'PERFECT'
                    self.perfect_start_time = current_time
                    
        elif self.state == 'RESULT':
            if current_time - self.result_start_time > 5000:
                self.state = 'IDLE'
                
        elif self.state == 'PERFECT':
            if current_time - self.perfect_start_time > 5000:
                self.state = 'IDLE'
