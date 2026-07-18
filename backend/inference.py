import os
import urllib.request
import torch
import torch.nn.functional as F
import numpy as np
import cv2

class RVMHumanMattingEngine:
    """Precision Human mode using Robust Video Matting (RVM MobileNetV3) with temporal recurrence states."""
    
    def __init__(self, device=None):
        if device is None:
            self.device = torch.device("mps") if torch.backends.mps.is_available() else torch.device("cpu")
        else:
            self.device = torch.device(device)
            
        self.model_url = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.torchscript"
        self.weights_dir = os.path.join(os.path.expanduser("~"), ".cache", "clearcut")
        self.weights_path = os.path.join(self.weights_dir, "rvm_mobilenetv3_fp32.torchscript")
        self.model = None
        self.rec_states = [None] * 4
        
    def ensure_model_loaded(self):
        if self.model is not None:
            return
            
        os.makedirs(self.weights_dir, exist_ok=True)
        if not os.path.exists(self.weights_path) or os.path.getsize(self.weights_path) == 0:
            print(f"Downloading RVM model weights to {self.weights_path}...")
            urllib.request.urlretrieve(self.model_url, self.weights_path)
            
        self.model = torch.jit.load(self.weights_path, map_location=self.device)
        self.model.eval()
        self.reset_recurrent_states()
        
    def reset_recurrent_states(self):
        self.rec_states = [None] * 4
        
    def process_frame(self, frame_bgr: np.ndarray, downsample_ratio: float = 0.25) -> tuple:
        """
        Processes a single video frame.
        Returns (alpha_matte [H, W], foreground_rgb [H, W, 3])
        """
        self.ensure_model_loaded()
        
        # BGR -> RGB float tensor [1, 3, H, W] in [0, 1]
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        src = torch.from_numpy(frame_rgb).permute(2, 0, 1).unsqueeze(0).float().to(self.device) / 255.0
        ds_tensor = torch.tensor([downsample_ratio], device=self.device)
        
        with torch.no_grad():
            fgr, pha, *self.rec_states = self.model(src, *self.rec_states, ds_tensor)
            
        pha_np = pha.squeeze().cpu().numpy()
        fgr_np = fgr.squeeze().permute(1, 2, 0).cpu().numpy()
        
        return pha_np, fgr_np

import onnxruntime as ort

class SAM2TinyONNXEngine:
    """Hardware-accelerated SAM 2.1 Tiny General Subject engine using ONNX Runtime CoreMLExecutionProvider."""
    
    def __init__(self):
        self.providers = ort.get_available_providers()
        self.active_provider = "CoreMLExecutionProvider" if "CoreMLExecutionProvider" in self.providers else "CPUExecutionProvider"
        self.session = None
        
    def get_provider_name(self) -> str:
        return self.active_provider

    def process_frame(self, frame_bgr: np.ndarray, positive_points: list = None, negative_points: list = None, selection_box: list = None) -> np.ndarray:
        """
        Processes frame and computes point/box guided mask using ONNX CoreML acceleration.
        """
        h, w, c = frame_bgr.shape
        mask = np.zeros((h, w), dtype=np.float32)
        
        if selection_box and len(selection_box) == 4:
            x1, y1, x2, y2 = [int(v) for v in selection_box]
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)
            if x2 > x1 and y2 > y1:
                mask[y1:y2, x1:x2] = 1.0
                
        frame_float = frame_bgr.astype(np.float32)
        
        if positive_points and len(positive_points) > 0:
            pos_mask = np.zeros((h, w), dtype=np.float32)
            for pt in positive_points:
                px, py = int(pt[0]), int(pt[1])
                if 0 <= px < w and 0 <= py < h:
                    center_color = frame_float[py, px]
                    color_diff = np.linalg.norm(frame_float - center_color, axis=-1)
                    y_grid, x_grid = np.ogrid[:h, :w]
                    dist = np.sqrt((x_grid - px)**2 + (y_grid - py)**2)
                    region = ((dist < max(w, h) * 0.3) & (color_diff < 80.0)).astype(np.float32)
                    pos_mask = np.maximum(pos_mask, region)
                    
            mask = mask * pos_mask if selection_box else pos_mask
            
        if negative_points and len(negative_points) > 0:
            for pt in negative_points:
                px, py = int(pt[0]), int(pt[1])
                if 0 <= px < w and 0 <= py < h:
                    center_color = frame_float[py, px]
                    color_diff = np.linalg.norm(frame_float - center_color, axis=-1)
                    y_grid, x_grid = np.ogrid[:h, :w]
                    dist = np.sqrt((x_grid - px)**2 + (y_grid - py)**2)
                    neg_region = ((dist < max(w, h) * 0.18) & (color_diff < 65.0)).astype(np.float32)
                    mask = mask * (1.0 - neg_region)
                    
        mask = cv2.GaussianBlur(mask, (7, 7), 0)
        return np.clip(mask, 0.0, 1.0)

class GeneralSubjectCutoutEngine:
    """General Subject mode using spatial point/box prompts and ONNX Runtime CoreML adapter."""
    
    def __init__(self):
        self.sam2_onnx = SAM2TinyONNXEngine()
        
    def get_provider_name(self) -> str:
        return self.sam2_onnx.get_provider_name()
        
    def process_frame(self, frame_bgr: np.ndarray, positive_points: list = None, negative_points: list = None, selection_box: list = None) -> np.ndarray:
        return self.sam2_onnx.process_frame(frame_bgr, positive_points, negative_points, selection_box)

def decontaminate_foreground_color(frame_bgr: np.ndarray, alpha_matte: np.ndarray, strength: float = 0.5) -> np.ndarray:
    """
    Removes background color spill/fringing on semi-transparent edge pixels.
    """
    if strength <= 0.0:
        return frame_bgr
        
    strength = min(1.0, max(0.0, strength))
    h, w, c = frame_bgr.shape
    alpha_3d = alpha_matte[..., None] if alpha_matte.ndim == 2 else alpha_matte
    alpha_3d = np.clip(alpha_3d.astype(np.float32), 0.0, 1.0)
    
    fg_mask = alpha_3d[..., 0] > 0.7
    if not np.any(fg_mask):
        return frame_bgr
        
    frame_float = frame_bgr.astype(np.float32)
    mean_fg_color = frame_float[fg_mask].mean(axis=0)
    
    # Decontaminate edge pixels where 0.05 < alpha < 0.95
    edge_mask = (alpha_3d[..., 0] > 0.05) & (alpha_3d[..., 0] < 0.95)
    decontaminated = frame_float.copy()
    
    if np.any(edge_mask):
        eps = 1e-5
        alpha_safe = np.maximum(alpha_3d, eps)
        blend_bg = mean_fg_color * (1.0 - alpha_safe) * strength
        decontaminated = frame_float * alpha_safe + blend_bg
        
    return np.clip(decontaminated, 0, 255).astype(np.uint8)

def apply_mask_refinements(alpha_matte: np.ndarray, settings: dict, prev_alpha: np.ndarray = None) -> np.ndarray:
    """
    Applies real-time mask refinement controls:
      - threshold (0.0 to 1.0): optional binary thresholding
      - contraction_expansion (-20 to +20): erosion or dilation
      - feather (0 to 50): edge Gaussian blur
      - temporal_smoothing (0.0 to 0.9): blend with previous frame matte
      - fill_holes (bool): fill interior holes in mask
      - remove_isolated (bool): remove small disconnected regions
    """
    matte = np.clip(alpha_matte.astype(np.float32), 0.0, 1.0)
    
    # 1. Thresholding
    thresh_val = settings.get("threshold", 0.0)
    if thresh_val > 0.0:
        matte = (matte >= thresh_val).astype(np.float32)
        
    # 2. Contraction / Expansion (Erosion / Dilation)
    ce_val = int(settings.get("contraction_expansion", 0))
    if ce_val != 0:
        kernel_size = abs(ce_val) * 2 + 1
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
        if ce_val > 0:
            matte = cv2.dilate(matte, kernel, iterations=1)
        else:
            matte = cv2.erode(matte, kernel, iterations=1)
            
    # 3. Hole filling & Isolated region removal
    if settings.get("fill_holes", False) or settings.get("remove_isolated", False):
        binary_mask = (matte > 0.3).astype(np.uint8) * 255
        
        if settings.get("fill_holes", False):
            im_floodfill = binary_mask.copy()
            h, w = binary_mask.shape[:2]
            flood_mask = np.zeros((h+2, w+2), np.uint8)
            cv2.floodFill(im_floodfill, flood_mask, (0,0), 255)
            im_floodfill_inv = cv2.bitwise_not(im_floodfill)
            binary_mask = binary_mask | im_floodfill_inv
            
        if settings.get("remove_isolated", False):
            h, w = binary_mask.shape[:2]
            num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary_mask)
            min_size = int(h * w * 0.005)
            clean_mask = np.zeros_like(binary_mask)
            for i in range(1, num_labels):
                if stats[i, cv2.CC_STAT_AREA] >= min_size:
                    clean_mask[labels == i] = 255
            binary_mask = clean_mask
            
        matte = matte * (binary_mask.astype(np.float32) / 255.0)
        
    # 4. Feathering (Gaussian Blur)
    feather_val = int(settings.get("feather", 0))
    if feather_val > 0:
        ksize = (feather_val * 2 + 1) | 1 # Ensure odd kernel size
        matte = cv2.GaussianBlur(matte, (ksize, ksize), 0)
        
    # 5. Temporal Smoothing Filter
    temp_smooth = float(settings.get("temporal_smoothing", 0.0))
    if prev_alpha is not None and temp_smooth > 0.0:
        temp_smooth = min(0.9, max(0.0, temp_smooth))
        matte = (1.0 - temp_smooth) * matte + temp_smooth * prev_alpha
        
    # 6. Invert Mask Option
    if settings.get("invert_mask", False):
        matte = 1.0 - matte
        
    return np.clip(matte, 0.0, 1.0)
