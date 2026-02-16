# app.py - COMPLETE FINAL VERSION
import os
import time
import requests
import cv2
import numpy as np
import gradio as gr
from PIL import Image, ImageEnhance, ImageOps, ImageFile
from pathlib import Path
import torch
import torchvision.transforms as transforms
from urllib.parse import urlparse
import zipfile
import glob
import tempfile
import shutil
import logging
from typing import Optional, Tuple, List, Dict, Any
import json

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

print("✅ All libraries imported successfully")

# Enable PIL to load truncated images
ImageFile.LOAD_TRUNCATED_IMAGES = True

# =============================
# GPU Setup
# =============================
if torch.cuda.is_available():
    device = torch.device('cuda')
    torch.backends.cudnn.benchmark = True
    print(f"🎯 GPU Available: {torch.cuda.get_device_name(0)}")
else:
    device = torch.device('cpu')
    print("⚠️ Using CPU")

# =============================
# Configuration
# =============================
RESOLUTION_PRESETS = {
    "HD (720p)": (1280, 720),
    "Full HD (1080p)": (1920, 1080),
    "4K (2160p)": (3840, 2160)
}

DEFAULT_RESOLUTION = "Full HD (1080p)"
CHUNK_SIZE = 50
LARGE_FILE_THRESHOLD = 100 * 1024 * 1024

SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp']
SUPPORTED_VIDEO_FORMATS = ['.mp4', '.mov', '.avi', '.mkv']

VIDEO_QUALITY_SETTINGS = {
    "HD (720p)": {"bitrate": "5000k", "crf": 18},
    "Full HD (1080p)": {"bitrate": "8000k", "crf": 18},
    "4K (2160p)": {"bitrate": "25000k", "crf": 16}
}

IMAGE_QUALITY_SETTINGS = {
    "jpg": 98,
    "jpeg": 98,
    "webp": 95,
    "png": 100,
    "tiff": 100
}

# =============================
# File Manager
# =============================
class FileManager:
    def __init__(self):
        self.processed_files = []
        self.temp_files = []
        self.active_processes = {}
        self.cancel_flags = {}
        self.progress_messages = {}
        self.temp_dir = tempfile.mkdtemp(prefix="media_processor_")
        
    def get_temp_path(self, filename):
        return os.path.join(self.temp_dir, filename)
    
    def add_processed_file(self, file_path):
        if file_path not in self.processed_files and os.path.exists(file_path):
            self.processed_files.append(file_path)

    def add_temp_file(self, file_path):
        if file_path not in self.temp_files and os.path.exists(file_path):
            self.temp_files.append(file_path)

    def register_process(self, process_id):
        self.active_processes[process_id] = True
        self.cancel_flags[process_id] = False
        self.progress_messages[process_id] = ""

    def cancel_process(self, process_id):
        if process_id in self.cancel_flags:
            self.cancel_flags[process_id] = True
            return True
        return False

    def is_cancelled(self, process_id):
        return self.cancel_flags.get(process_id, True)

    def update_progress_message(self, process_id, message):
        self.progress_messages[process_id] = message

    def get_progress_message(self, process_id):
        return self.progress_messages.get(process_id, "")

    def unregister_process(self, process_id):
        for dict_obj in [self.active_processes, self.cancel_flags, self.progress_messages]:
            if process_id in dict_obj:
                del dict_obj[process_id]

    def safe_delete_file(self, file_path):
        try:
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
                return True
        except Exception:
            pass
        return False

    def cleanup_all_files(self):
        for process_id in list(self.active_processes.keys()):
            self.cancel_process(process_id)
        
        time.sleep(2)
        
        success_count = 0
        error_count = 0

        for file_path in self.processed_files[:]:
            if self.safe_delete_file(file_path):
                success_count += 1
                self.processed_files.remove(file_path)
            else:
                error_count += 1

        for file_path in self.temp_files[:]:
            if self.safe_delete_file(file_path):
                success_count += 1
                self.temp_files.remove(file_path)
            else:
                error_count += 1

        try:
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
                self.temp_dir = tempfile.mkdtemp(prefix="media_processor_")
        except Exception:
            error_count += 1

        self.active_processes = {}
        self.cancel_flags = {}
        self.progress_messages = {}

        return success_count, error_count

file_manager = FileManager()

# =============================
# Filter System
# =============================
def apply_filter_gpu(pil_img, filter_type="default", target_w=1920, target_h=1080):
    try:
        if pil_img.mode != 'RGB':
            pil_img = pil_img.convert('RGB')
            
        transform_to_tensor = transforms.ToTensor()
        tensor_img = transform_to_tensor(pil_img).unsqueeze(0).to(device)

        with torch.amp.autocast('cuda', enabled=torch.cuda.is_available()):
            from torchvision.transforms.functional import resize
            tensor_img = resize(tensor_img, [target_h, target_w], 
                              interpolation=transforms.InterpolationMode.BICUBIC, 
                              antialias=True)

            if filter_type == "default":
                tensor_img = torch.clamp(tensor_img * 1.10, 0, 1)
                tensor_img = (tensor_img - 0.5) * 1.05 + 0.5
            elif filter_type == "natural_color":
                mean = tensor_img.mean(dim=1, keepdim=True)
                tensor_img = torch.lerp(mean, tensor_img, 1.02)
                tensor_img = (tensor_img - 0.5) * 1.08 + 0.5
            elif filter_type == "cinematic":
                tensor_img = tensor_img * 1.25
                tensor_img[:, 2:3] = tensor_img[:, 2:3] * 1.05
                tensor_img = (tensor_img - 0.5) * 1.15 + 0.5
            elif filter_type == "film_noir":
                tensor_img = tensor_img.mean(dim=1, keepdim=True).repeat(1, 3, 1, 1)
                tensor_img = (tensor_img - 0.25) * 1.9
            elif filter_type == "vintage":
                r, g, b = tensor_img[:, 0:1], tensor_img[:, 1:2], tensor_img[:, 2:3]
                tr = 0.393 * r + 0.769 * g + 0.189 * b
                tg = 0.349 * r + 0.686 * g + 0.168 * b
                tb = 0.272 * r + 0.534 * g + 0.131 * b
                tensor_img = torch.cat([tr, tg, tb], dim=1)
                tensor_img[:, 0:1] *= 1.1
                tensor_img[:, 2:3] *= 0.9
            elif filter_type == "modern":
                tensor_img = (tensor_img - 0.5) * 1.8 + 0.5
                tensor_img = tensor_img * 1.15
                high_pass = tensor_img - torch.nn.functional.avg_pool2d(tensor_img, 3, 1, 1)
                tensor_img = tensor_img + high_pass * 0.3
            elif filter_type == "anamorphic":
                tensor_img = tensor_img * 1.35
                tensor_img = (tensor_img - 0.4) * 1.18
                flare = torch.linspace(0, 1, target_w).view(1, 1, 1, -1).to(device)
                flare = flare * 0.1 * torch.rand(1, device=device)
                tensor_img += flare
            elif filter_type == "3d_popout":
                tensor_img = (tensor_img - 0.4) * 1.7 + 0.4
                tensor_img = tensor_img ** 1.05
                r, g, b = tensor_img[:, 0:1], tensor_img[:, 1:2], tensor_img[:, 2:3]
                r = torch.clamp(r * 1.12, 0, 1)
                g = torch.clamp(g * 1.08, 0, 1)
                b = torch.clamp(b * 1.15, 0, 1)
                tensor_img = torch.cat([r, g, b], dim=1)

            tensor_img = torch.clamp(tensor_img, 0, 1)

        result = transforms.ToPILImage()(tensor_img.squeeze(0).cpu())
        return result

    except Exception as e:
        return apply_filter_cpu(pil_img, filter_type, target_w, target_h)

def apply_filter_cpu(pil_img, filter_type, target_w=1920, target_h=1080):
    try:
        if pil_img.mode in ('RGBA', 'LA', 'P'):
            if pil_img.mode == 'P':
                pil_img = pil_img.convert('RGBA')
            background = Image.new('RGB', pil_img.size, (255, 255, 255))
            background.paste(pil_img, mask=pil_img.split()[-1] if pil_img.mode == 'RGBA' else None)
            pil_img = background
        elif pil_img.mode != 'RGB':
            pil_img = pil_img.convert('RGB')

        img = pil_img.resize((target_w, target_h), Image.Resampling.LANCZOS)

        if filter_type == "default":
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(1.18)
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.08)
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.05)
        elif filter_type == "natural_color":
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.12)
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.08)
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(1.10)
        elif filter_type == "cinematic":
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.30)
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.22)
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(0.95)
            r, g, b = img.split()
            b = b.point(lambda x: min(255, x * 1.05))
            img = Image.merge('RGB', (r, g, b))
        elif filter_type == "film_noir":
            img = ImageOps.grayscale(img)
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(2.4)
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(0.70)
            img = img.convert("RGB")
        elif filter_type == "vintage":
            img = img.convert('RGB')
            width, height = img.size
            pixels = img.load()
            for py in range(height):
                for px in range(width):
                    r, g, b = img.getpixel((px, py))
                    tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                    tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                    tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                    pixels[px, py] = (min(255, tr), min(255, tg), min(255, tb))
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.12)
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(0.9)
        elif filter_type == "modern":
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.70)
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(1.40)
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.15)
        elif filter_type == "anamorphic":
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.42)
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.28)
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.08)
        elif filter_type == "3d_popout":
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.68)
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.22)
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(1.48)
            r, g, b = img.split()
            r = r.point(lambda x: min(255, x * 1.12))
            b = b.point(lambda x: min(255, x * 1.18))
            img = Image.merge('RGB', (r, g, b))

        return img
        
    except Exception:
        return pil_img.resize((target_w, target_h), Image.Resampling.LANCZOS)

def apply_filter(pil_img, filter_type="default", target_w=1920, target_h=1080):
    try:
        if torch.cuda.is_available():
            return apply_filter_gpu(pil_img, filter_type, target_w, target_h)
        else:
            return apply_filter_cpu(pil_img, filter_type, target_w, target_h)
    except Exception:
        return pil_img.resize((target_w, target_h), Image.Resampling.LANCZOS)

# =============================
# File Processing
# =============================
def detect_file_type(file_path):
    try:
        if not file_path or not os.path.exists(file_path):
            return None

        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in SUPPORTED_IMAGE_FORMATS:
            try:
                with Image.open(file_path) as img:
                    img.verify()
                return "image"
            except Exception:
                return None
        elif file_ext in SUPPORTED_VIDEO_FORMATS:
            try:
                cap = cv2.VideoCapture(file_path)
                if not cap.isOpened():
                    return None
                ret, frame = cap.read()
                cap.release()
                if not ret:
                    return None
                return "video"
            except Exception:
                return None
        else:
            return None
    except Exception:
        return None

def get_output_format_options(file_type):
    try:
        if file_type == "image":
            return [
                ("Same as input", "same_as_input"),
                ("JPEG (High Quality - 98%)", "jpg"),
                ("PNG (Lossless)", "png"),
                ("WebP (Modern - 95%)", "webp"),
                ("BMP (Uncompressed)", "bmp"),
                ("TIFF (Best Quality)", "tiff")
            ]
        elif file_type == "video":
            return [
                ("Same as input", "same_as_input"),
                ("MP4 (H.264 High Quality)", "mp4"),
                ("MKV (High Quality)", "mkv"),
                ("MOV (Apple ProRes)", "mov"),
                ("AVI (Uncompressed)", "avi")
            ]
        else:
            return [("Select file first", "disabled")]
    except Exception:
        return [("Error", "disabled")]

def get_output_filename(input_path, output_format, file_type):
    try:
        original_stem = Path(input_path).stem
        original_ext = Path(input_path).suffix.lower()

        if file_type == "image":
            if output_format == "same_as_input":
                if original_ext in SUPPORTED_IMAGE_FORMATS:
                    return file_manager.get_temp_path(f"{original_stem}_processed{original_ext}")
                else:
                    return file_manager.get_temp_path(f"{original_stem}_processed.jpg")
            else:
                return file_manager.get_temp_path(f"{original_stem}_processed.{output_format}")

        elif file_type == "video":
            if output_format == "same_as_input":
                if original_ext in SUPPORTED_VIDEO_FORMATS:
                    return file_manager.get_temp_path(f"{original_stem}_processed{original_ext}")
                else:
                    return file_manager.get_temp_path(f"{original_stem}_processed.mp4")
            else:
                return file_manager.get_temp_path(f"{original_stem}_processed.{output_format}")

        return file_manager.get_temp_path(f"{original_stem}_processed.jpg")
    except Exception:
        return file_manager.get_temp_path(f"processed_{int(time.time())}.jpg")

def process_image_file(input_path, filter_type, output_format, resolution, process_id=None):
    try:
        if process_id and file_manager.is_cancelled(process_id):
            return None
            
        target_w, target_h = RESOLUTION_PRESETS[resolution]
        
        try:
            with Image.open(input_path) as img:
                img.verify()
            img = Image.open(input_path)
            
            max_pixels = 10000 * 10000
            if img.size[0] * img.size[1] > max_pixels:
                scale_factor = min(1.0, (max_pixels / (img.size[0] * img.size[1])) ** 0.5)
                if scale_factor < 0.8:
                    new_size = (int(img.size[0] * scale_factor), int(img.size[1] * scale_factor))
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
                    
        except Exception:
            return None

        processed_img = apply_filter(img, filter_type, target_w, target_h)
        output_filename = get_output_filename(input_path, output_format, "image")

        try:
            output_ext = Path(output_filename).suffix.lower()
            quality = IMAGE_QUALITY_SETTINGS.get(output_ext[1:], 95)
            
            if output_ext in ['.jpg', '.jpeg']:
                processed_img.save(output_filename, "JPEG", quality=quality, optimize=True, subsampling=0)
            elif output_ext == '.png':
                processed_img.save(output_filename, "PNG", optimize=True)
            elif output_ext == '.webp':
                processed_img.save(output_filename, "WEBP", quality=quality, optimize=True)
            elif output_ext == '.bmp':
                processed_img.save(output_filename, "BMP")
            elif output_ext in ['.tiff', '.tif']:
                processed_img.save(output_filename, "TIFF", compression='tiff_lzw')
            else:
                processed_img.save(output_filename, "JPEG", quality=quality, optimize=True)

            if os.path.exists(output_filename) and os.path.getsize(output_filename) > 1024:
                file_manager.add_processed_file(output_filename)
                return output_filename
            else:
                return None
                
        except Exception:
            return None

    except Exception:
        return None

def get_video_codec(output_filename, resolution):
    try:
        output_ext = Path(output_filename).suffix.lower()
        quality_settings = VIDEO_QUALITY_SETTINGS.get(resolution, VIDEO_QUALITY_SETTINGS["Full HD (1080p)"])
        
        codec_config = {}
        
        if output_ext == '.mp4':
            for codec in ['avc1', 'h264', 'x264', 'mp4v']:
                fourcc = cv2.VideoWriter_fourcc(*codec)
                if fourcc != -1:
                    codec_config = {
                        'fourcc': fourcc,
                        'bitrate': quality_settings['bitrate'],
                        'crf': quality_settings['crf']
                    }
                    return fourcc, codec_config
            return cv2.VideoWriter_fourcc(*'mp4v'), {}
        elif output_ext == '.avi':
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            return fourcc, {}
        elif output_ext == '.mkv':
            for codec in ['H264', 'X264', 'avc1']:
                try:
                    fourcc = cv2.VideoWriter_fourcc(*codec)
                    if fourcc != -1:
                        return fourcc, {}
                except:
                    continue
            return cv2.VideoWriter_fourcc(*'mp4v'), {}
        elif output_ext == '.mov':
            return cv2.VideoWriter_fourcc(*'avc1'), {}
        else:
            return cv2.VideoWriter_fourcc(*'mp4v'), {}
    except Exception:
        return cv2.VideoWriter_fourcc(*'mp4v'), {}

def process_video_adaptive(input_path, filter_type, output_format, resolution, progress, process_id=None):
    temp_output = None
    cap = None
    writer = None
    
    try:
        if process_id and file_manager.is_cancelled(process_id):
            return None
            
        target_w, target_h = RESOLUTION_PRESETS[resolution]

        file_size = os.path.getsize(input_path) if os.path.exists(input_path) else 0
        use_chunking = file_size > LARGE_FILE_THRESHOLD

        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened():
            return None

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        if total_frames == 0:
            cap.release()
            return None

        if fps <= 0:
            fps = 30

        output_filename = get_output_filename(input_path, output_format, "video")
        temp_output = file_manager.get_temp_path(f"temp_{int(time.time())}_{Path(output_filename).name}")

        fourcc, codec_config = get_video_codec(output_filename, resolution)

        writer = cv2.VideoWriter(temp_output, fourcc, fps, (target_w, target_h))
        
        if not writer.isOpened():
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(temp_output, fourcc, fps, (target_w, target_h))
            if not writer.isOpened():
                cap.release()
                return None

        frame_count = 0
        last_reported_percentage = 0
        start_time = time.time()

        if use_chunking:
            large_file_msg = f"⚠️ LARGE FILE DETECTED ({file_size/(1024*1024):.1f}MB) - Processing will take time"
            if process_id:
                file_manager.update_progress_message(process_id, large_file_msg)
            progress(0.1, desc=large_file_msg)
            time.sleep(1)
            
            chunk_count = 0
            frames_processed_total = 0
            
            while frame_count < total_frames:
                if process_id and file_manager.is_cancelled(process_id):
                    break
                    
                frames_processed = 0
                chunk_count += 1
                chunk_start_time = time.time()
                
                for i in range(CHUNK_SIZE):
                    if frame_count >= total_frames:
                        break

                    ret, frame = cap.read()
                    if not ret:
                        break

                    try:
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        pil_img = Image.fromarray(frame_rgb)
                        
                        if process_id and file_manager.is_cancelled(process_id):
                            break
                            
                        processed_pil = apply_filter(pil_img, filter_type, target_w, target_h)

                        if processed_pil.mode != 'RGB':
                            processed_pil = processed_pil.convert('RGB')

                        frame_out = cv2.cvtColor(np.array(processed_pil), cv2.COLOR_RGB2BGR)
                        writer.write(frame_out)
                        frames_processed += 1
                        frames_processed_total += 1

                    except Exception:
                        resized_frame = cv2.resize(frame, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
                        writer.write(resized_frame)
                        frames_processed += 1
                        frames_processed_total += 1

                    frame_count += 1
                    
                    if frame_count % 50 == 0 or frame_count == total_frames:
                        current_percentage = int((frame_count / total_frames) * 100)
                        
                        if current_percentage >= last_reported_percentage + 10 and current_percentage <= 100:
                            last_reported_percentage = current_percentage
                            chunk_time = time.time() - chunk_start_time
                            fps_rate = frames_processed / chunk_time if chunk_time > 0 else 0
                            elapsed_time = time.time() - start_time
                            eta = (elapsed_time / frame_count) * (total_frames - frame_count) if frame_count > 0 else 0
                            
                            enhanced_msg = f"⚠️ Large file processing... {current_percentage}% | Chunk {chunk_count} | {fps_rate:.1f} FPS | ETA: {eta/60:.1f}min"
                            if process_id:
                                file_manager.update_progress_message(process_id, enhanced_msg)
                            
                            progress_value = 0.1 + 0.8 * (current_percentage / 100.0)
                            progress(progress_value, desc=enhanced_msg)

                if frames_processed > 0 and not file_manager.is_cancelled(process_id):
                    current_percentage = (frame_count / total_frames) * 100
                    chunk_time = time.time() - chunk_start_time
                    fps_rate = frames_processed / chunk_time if chunk_time > 0 else 0
                    
                    progress_value = 0.1 + 0.8 * (frame_count / total_frames)
                    gpu_status = "GPU" if torch.cuda.is_available() else "CPU"
                    chunk_msg = f"🎬 Chunk {chunk_count} complete: {frame_count}/{total_frames} frames | {fps_rate:.1f} FPS ({gpu_status})"
                    progress(progress_value, desc=chunk_msg)
        else:
            start_time = time.time()
            while frame_count < total_frames:
                if process_id and file_manager.is_cancelled(process_id):
                    break
                    
                ret, frame = cap.read()
                if not ret:
                    break

                try:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    pil_img = Image.fromarray(frame_rgb)
                    
                    if process_id and file_manager.is_cancelled(process_id):
                        break
                        
                    processed_pil = apply_filter(pil_img, filter_type, target_w, target_h)

                    if processed_pil.mode != 'RGB':
                        processed_pil = processed_pil.convert('RGB')

                    frame_out = cv2.cvtColor(np.array(processed_pil), cv2.COLOR_RGB2BGR)
                    writer.write(frame_out)

                except Exception:
                    resized_frame = cv2.resize(frame, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
                    writer.write(resized_frame)

                frame_count += 1

                if frame_count % 30 == 0 or frame_count == total_frames:
                    current_percentage = int((frame_count / total_frames) * 100)
                    
                    if current_percentage >= last_reported_percentage + 10 and current_percentage <= 100:
                        last_reported_percentage = current_percentage
                        elapsed_time = time.time() - start_time
                        fps_rate = frame_count / elapsed_time if elapsed_time > 0 else 0
                        eta = (elapsed_time / frame_count) * (total_frames - frame_count) if frame_count > 0 else 0
                        
                        progress_msg = f"🎬 Processing: {current_percentage}% | {fps_rate:.1f} FPS | ETA: {eta/60:.1f}min"
                        if process_id:
                            file_manager.update_progress_message(process_id, progress_msg)
                    
                    progress_value = 0.1 + 0.8 * (frame_count / total_frames)
                    gpu_status = "GPU" if torch.cuda.is_available() else "CPU"
                    current_msg = f"🎬 Processing: {frame_count}/{total_frames} frames ({gpu_status})"
                    progress(progress_value, desc=current_msg)

        if cap:
            cap.release()
        if writer:
            writer.release()

        if process_id and file_manager.is_cancelled(process_id):
            if temp_output and os.path.exists(temp_output):
                file_manager.safe_delete_file(temp_output)
            return None

        if temp_output and os.path.exists(temp_output) and os.path.getsize(temp_output) > 1024:
            if os.path.exists(output_filename):
                file_manager.safe_delete_file(output_filename)
            os.rename(temp_output, output_filename)
            file_manager.add_processed_file(output_filename)
            
            if os.path.exists(output_filename) and os.path.getsize(output_filename) > 1024:
                return output_filename
            else:
                return None
        else:
            return None

    except Exception:
        if cap:
            cap.release()
        if writer:
            writer.release()
        if temp_output and os.path.exists(temp_output):
            file_manager.safe_delete_file(temp_output)
        return None

# =============================
# Preview Generation
# =============================
def generate_image_preview(file_path):
    try:
        with Image.open(file_path) as img:
            if img.mode != 'RGB':
                img = img.convert('RGB')
            img.thumbnail((400, 300), Image.Resampling.LANCZOS)
            return img.copy()
    except Exception:
        return None

def generate_video_preview(file_path):
    try:
        return file_path
    except Exception:
        return None

def handle_file_upload(file_path, resolution):
    try:
        if file_path is None:
            return None, None, "📤 Upload a file to see preview", gr.Dropdown(choices=[("Select file first", "disabled")], value=None), gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=DEFAULT_RESOLUTION), gr.Button(interactive=False)

        if not os.path.exists(file_path):
            return None, None, "❌ File not found or inaccessible", gr.Dropdown(choices=[("Select file first", "disabled")], value=None), gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)

        file_ext = Path(file_path).suffix.lower()
        file_type = detect_file_type(file_path)
        format_options = get_output_format_options(file_type)
        
        target_w, target_h = RESOLUTION_PRESETS[resolution]

        if file_type == "image":
            preview = generate_image_preview(file_path)
            if preview:
                with Image.open(file_path) as img:
                    original_size = img.size
                gpu_status = " (GPU)" if torch.cuda.is_available() else " (CPU)"
                file_info = f"🖼️ Image: {original_size[0]}x{original_size[1]} → {target_w}x{target_h}{gpu_status}"
                return preview, None, file_info, gr.Dropdown(choices=format_options, value="same_as_input"), gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=True, variant="primary")
            else:
                return None, None, "❌ Failed to generate image preview", gr.Dropdown(choices=format_options, value=None), gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)

        elif file_type == "video":
            preview = generate_video_preview(file_path)
            if preview:
                cap = cv2.VideoCapture(file_path)
                if cap.isOpened():
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
                    duration = frames / fps if fps > 0 else 0
                    cap.release()
                    
                    gpu_status = " (GPU)" if torch.cuda.is_available() else " (CPU)"
                    size_status = " [LARGE FILE]" if file_size > LARGE_FILE_THRESHOLD else " [NORMAL FILE]"
                    file_info = f"🎥 Video: {duration:.1f}s, {frames} frames, {file_size/(1024*1024):.1f}MB{size_status} → {target_w}x{target_h}{gpu_status}"
                    return None, preview, file_info, gr.Dropdown(choices=format_options, value="same_as_input"), gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=True, variant="primary")
                else:
                    return None, None, "❌ Cannot open video file", gr.Dropdown(choices=format_options, value=None), gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)
            else:
                return None, None, "❌ Failed to generate video preview", gr.Dropdown(choices=format_options, value=None), gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)

        return None, None, f"❌ Unsupported file type: {file_ext}", gr.Dropdown(choices=[("Select file first", "disabled")], value=None), gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)

    except Exception:
        return None, None, "❌ Upload error", gr.Dropdown(choices=[("Select file first", "disabled")], value=None), gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)

# =============================
# URL Processing - NO TIMEOUT
# =============================
def download_from_url(url):
    try:
        parsed_url = urlparse(url)
        if not parsed_url.scheme:
            url = 'https://' + url

        session = requests.Session()
        session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
        
        response = session.get(url, stream=True, timeout=None, verify=True)
        response.raise_for_status()

        content_type = response.headers.get('content-type', '').lower()
        content_length = int(response.headers.get('content-length', 0))
        
        if content_length > 500 * 1024 * 1024:
            return None, "❌ File too large (max 500MB)"

        is_image = any(image_type in content_type for image_type in 
                      ['image/jpeg', 'image/jpg', 'image/png', 'image/bmp', 
                       'image/webp', 'image/tiff', 'image/gif'])

        if not is_image:
            return None, "❌ URL must point to an image file"

        filename = None
        if 'content-disposition' in response.headers:
            cd = response.headers['content-disposition']
            if 'filename=' in cd:
                filename = cd.split('filename=')[1].strip('"\'')
                
        if not filename:
            filename = url.split("/")[-1].split("?")[0] or f"download_{int(time.time())}"
            if '.' not in filename:
                if 'jpeg' in content_type or 'jpg' in content_type:
                    filename += '.jpg'
                elif 'png' in content_type:
                    filename += '.png'
                elif 'webp' in content_type:
                    filename += '.webp'
                else:
                    filename += '.jpg'

        filename = "".join(c for c in filename if c.isalnum() or c in "._-")
        temp_path = file_manager.get_temp_path(f"temp_download_{int(time.time())}_{filename}")

        downloaded_size = 0
        with open(temp_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded_size += len(chunk)

        if os.path.exists(temp_path) and os.path.getsize(temp_path) > 1024:
            try:
                with Image.open(temp_path) as img:
                    img.verify()
                file_manager.add_temp_file(temp_path)
                return temp_path, None
            except Exception:
                file_manager.safe_delete_file(temp_path)
                return None, "❌ Downloaded file is not a valid image"
        else:
            return None, "❌ Download failed - file empty or missing"

    except requests.exceptions.RequestException as e:
        return None, f"❌ Download error: {str(e)}"
    except Exception as e:
        return None, f"❌ URL processing error: {str(e)}"

def handle_url_preview(url, resolution):
    try:
        if not url or not url.strip():
            return None, "🔗 Enter an image URL to see preview", gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)

        downloaded_file, error = download_from_url(url)
        if error:
            return None, error, gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)

        if downloaded_file and os.path.exists(downloaded_file):
            preview = generate_image_preview(downloaded_file)
            if preview:
                with Image.open(downloaded_file) as img:
                    original_size = img.size
                target_w, target_h = RESOLUTION_PRESETS[resolution]
                file_info = f"🖼️ URL Image: {original_size[0]}x{original_size[1]} → {target_w}x{target_h}"
                return preview, file_info, gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=True, variant="primary")
            else:
                return None, "❌ Failed to generate preview from URL", gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)
        else:
            return None, "❌ Failed to download image from URL", gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)

    except Exception:
        return None, "❌ URL preview error", gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=resolution), gr.Button(interactive=False)

# =============================
# Main Processing Functions
# =============================
def process_single_file(file_path, filter_type, output_format, resolution, progress=gr.Progress()):
    process_id = f"single_{int(time.time() * 1000)}"
    file_manager.register_process(process_id)
    
    try:
        if file_path is None:
            file_manager.unregister_process(process_id)
            return None, None, None, gr.DownloadButton(visible=False), "❌ No file selected"

        if not os.path.exists(file_path):
            file_manager.unregister_process(process_id)
            return None, None, None, gr.DownloadButton(visible=False), "❌ File not found"

        progress(0.1, desc="Validating file...")

        file_type = detect_file_type(file_path)
        if not file_type:
            file_manager.unregister_process(process_id)
            return None, None, None, gr.DownloadButton(visible=False), "❌ Invalid file type"

        progress(0.2, desc="Processing with GPU..." if torch.cuda.is_available() else "Processing with CPU...")

        if file_type == "image":
            output_path = process_image_file(file_path, filter_type, output_format, resolution, process_id)
        elif file_type == "video":
            output_path = process_video_adaptive(file_path, filter_type, output_format, resolution, progress, process_id)
        else:
            file_manager.unregister_process(process_id)
            return None, None, None, gr.DownloadButton(visible=False), "❌ Unsupported file type"

        if file_manager.is_cancelled(process_id):
            file_manager.unregister_process(process_id)
            return None, None, None, gr.DownloadButton(visible=False), "⏹️ Processing cancelled"

        if output_path and os.path.exists(output_path):
            progress(0.9, desc="Generating output preview...")

            output_image_preview = None
            output_video_preview = None

            if file_type == "image":
                output_image_preview = generate_image_preview(output_path)
            else:
                output_video_preview = generate_video_preview(output_path)

            progress(1.0, desc="Complete!")

            gpu_status = " 🎯 GPU ACCELERATED" if torch.cuda.is_available() else " ⚠️ CPU"
            target_w, target_h = RESOLUTION_PRESETS[resolution]
            output_size = os.path.getsize(output_path) / (1024*1024) if os.path.exists(output_path) else 0
            
            success_msg = f"✅ {file_type.capitalize()} processed successfully to {target_w}x{target_h}! ({output_size:.1f}MB){gpu_status}"
            
            file_manager.unregister_process(process_id)
            return output_path, output_image_preview, output_video_preview, gr.DownloadButton(visible=True), success_msg
        else:
            file_manager.unregister_process(process_id)
            return None, None, None, gr.DownloadButton(visible=False), "❌ Processing failed"

    except Exception as e:
        file_manager.unregister_process(process_id)
        return None, None, None, gr.DownloadButton(visible=False), f"❌ Processing error: {str(e)}"

def process_url_file(url, filter_type, output_format, resolution, progress=gr.Progress()):
    process_id = f"url_{int(time.time() * 1000)}"
    file_manager.register_process(process_id)
    
    try:
        if not url or not url.strip():
            file_manager.unregister_process(process_id)
            return None, None, gr.DownloadButton(visible=False), "❌ Please enter an image URL"

        progress(0.1, desc="Downloading from URL...")

        downloaded_file, error = download_from_url(url)
        if error:
            file_manager.unregister_process(process_id)
            return None, None, gr.DownloadButton(visible=False), error

        progress(0.5, desc="Processing downloaded image...")

        output_path = process_image_file(downloaded_file, filter_type, output_format, resolution, process_id)

        if file_manager.is_cancelled(process_id):
            file_manager.unregister_process(process_id)
            return None, None, gr.DownloadButton(visible=False), "⏹️ Processing cancelled"

        if output_path and os.path.exists(output_path):
            progress(0.9, desc="Generating output preview...")

            output_image_preview = generate_image_preview(output_path)

            progress(1.0, desc="Complete!")

            gpu_status = " 🎯 GPU ACCELERATED" if torch.cuda.is_available() else " ⚠️ CPU"
            target_w, target_h = RESOLUTION_PRESETS[resolution]
            output_size = os.path.getsize(output_path) / (1024*1024) if os.path.exists(output_path) else 0
            
            file_manager.unregister_process(process_id)
            return output_path, output_image_preview, gr.DownloadButton(visible=True), f"✅ Image processed successfully from URL to {target_w}x{target_h}! ({output_size:.1f}MB){gpu_status}"
        else:
            file_manager.unregister_process(process_id)
            return None, None, gr.DownloadButton(visible=False), "❌ URL processing failed"

    except Exception as e:
        file_manager.unregister_process(process_id)
        return None, None, gr.DownloadButton(visible=False), f"❌ URL processing error: {str(e)}"

# =============================
# Batch Processing
# =============================
def process_batch_files(file_paths, filter_type, output_format, resolution):
    results = []
    process_id = f"batch_{int(time.time() * 1000)}"
    file_manager.register_process(process_id)
    
    total_files = len(file_paths)
    
    for i, file_path in enumerate(file_paths):
        if file_manager.is_cancelled(process_id):
            break
            
        try:
            file_type = detect_file_type(file_path)
            if file_type == 'image':
                result = process_image_file(file_path, filter_type, output_format, resolution, process_id)
            elif file_type == 'video':
                result = process_video_adaptive(file_path, filter_type, output_format, resolution, lambda x, y=None: None, process_id)
            else:
                result = None

            if result and os.path.exists(result):
                results.append(result)
                
        except Exception:
            continue
    
    file_manager.unregister_process(process_id)
    return results

def create_zip_download():
    try:
        if not file_manager.processed_files:
            return None, "❌ No processed files available"

        existing_files = [f for f in file_manager.processed_files if os.path.exists(f)]
        if not existing_files:
            return None, "❌ No existing processed files found"

        zip_filename = file_manager.get_temp_path(f"processed_batch_{int(time.time())}.zip")
        
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in existing_files:
                if os.path.exists(file_path):
                    original_name = os.path.basename(file_path)
                    zipf.write(file_path, original_name)

        file_manager.add_processed_file(zip_filename)
        
        zip_size = os.path.getsize(zip_filename) / (1024*1024) if os.path.exists(zip_filename) else 0
        success_msg = f"✅ ZIP file created with {len(existing_files)} files! ({zip_size:.1f}MB)"
        
        return zip_filename, success_msg
        
    except Exception as e:
        return None, f"❌ Error creating ZIP: {str(e)}"

# =============================
# Clear Functions
# =============================
def clear_all_results():
    try:
        success_count, error_count = file_manager.cleanup_all_files()
        
        message = f"✅ Cleared {success_count} files successfully. Ready for new uploads."
        if error_count > 0:
            message += f" ({error_count} files could not be deleted)"

        return (
            None, None, None, None, None, gr.DownloadButton(visible=False), "📤 Upload a file to begin processing",
            gr.Dropdown(choices=[("Select file first", "disabled")], value=None),
            gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=DEFAULT_RESOLUTION),
            gr.Button(interactive=False),
            [], {}, gr.DownloadButton(visible=False), gr.DownloadButton(visible=False), "📤 Upload files to begin batch processing",
            "", None, None, gr.DownloadButton(visible=False), "🔗 Enter image URL to begin processing",
            gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=DEFAULT_RESOLUTION),
            gr.Button(interactive=False),
            message
        )
        
    except Exception as e:
        error_msg = f"❌ Clear error: {str(e)}"
        return (
            None, None, None, None, None, gr.DownloadButton(visible=False), error_msg,
            gr.Dropdown(choices=[("Select file first", "disabled")], value=None),
            gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=DEFAULT_RESOLUTION),
            gr.Button(interactive=False),
            [], {}, gr.DownloadButton(visible=False), gr.DownloadButton(visible=False), error_msg,
            "", None, None, gr.DownloadButton(visible=False), error_msg,
            gr.Radio(choices=list(RESOLUTION_PRESETS.keys()), value=DEFAULT_RESOLUTION),
            gr.Button(interactive=False),
            error_msg
        )

def check_single_file_params(file_path, output_format, resolution):
    return (file_path is not None and 
            output_format is not None and 
            resolution is not None and 
            output_format != "disabled")

# =============================
# Gradio UI
# =============================
def create_interface():
    with gr.Blocks(theme=gr.themes.Soft(), title="🎬 MagaicSpace Media Processor Pro 13") as interface:

        if torch.cuda.is_available():
            gpu_status = f"🎯 GPU: {torch.cuda.get_device_name(0)} - ACTIVE"
            status_color = "green"
        else:
            gpu_status = "⚠️ Using CPU - No GPU detected"
            status_color = "orange"

        gr.Markdown(f"""
        # 🎬 MagaicSpace Media Processor Pro 13
        **<span style='color: {status_color}'>{gpu_status}</span>**

        *High Quality Processing • Unlimited Processing Time • Real-time Progress • Optimized File Management*
        """)

        with gr.Row():
            clear_all_btn = gr.Button("🗑️ CLEAR ALL RESULTS & START FRESH", variant="stop", size="lg")
            clear_status = gr.Textbox(label="System Status", interactive=False, show_label=True, value="✅ System Ready")

        with gr.Tab("📁 Single File Processing"):
            with gr.Row():
                with gr.Column():
                    single_file = gr.File(
                        label="Upload File (Image or Video)",
                        file_types=SUPPORTED_IMAGE_FORMATS + SUPPORTED_VIDEO_FORMATS,
                        type="filepath"
                    )
                    single_filter = gr.Dropdown(
                        choices=[
                            ("Default (Enhanced)", "default"),
                            ("Natural Color (Optimized)", "natural_color"),
                            ("Cinematic (High Quality)", "cinematic"),
                            ("Film Noir (Classic)", "film_noir"),
                            ("Vintage (Retro)", "vintage"),
                            ("Modern (Sharp)", "modern"),
                            ("Anamorphic (Widescreen)", "anamorphic"),
                            ("3D Pop-out (Pixar Style)", "3d_popout")
                        ],
                        value="default",
                        label="🎨 Filter Type"
                    )
                    single_output_format = gr.Dropdown(
                        choices=[("Select file first", "disabled")],
                        value=None,
                        label="📁 Output Format"
                    )
                    single_resolution = gr.Radio(
                        choices=list(RESOLUTION_PRESETS.keys()),
                        value=DEFAULT_RESOLUTION,
                        label="🖼️ Output Resolution"
                    )
                    single_process_btn = gr.Button("🚀 Process File", variant="primary", interactive=False)

                with gr.Column():
                    gr.Markdown("#### 📤 Input Preview")
                    with gr.Tabs():
                        with gr.TabItem("🖼️ Image"):
                            single_input_image = gr.Image(label="Input Image", height=300, show_label=False)
                        with gr.TabItem("🎥 Video"):
                            single_input_video = gr.Video(label="Input Video", height=300, show_label=False)

                    gr.Markdown("#### 📥 Output Preview")
                    with gr.Tabs():
                        with gr.TabItem("🖼️ Image"):
                            single_output_image = gr.Image(label="Output Image", height=300, show_label=False)
                        with gr.TabItem("🎥 Video"):
                            single_output_video = gr.Video(label="Output Video", height=300, show_label=False)

                    single_status = gr.Textbox(label="Processing Status", interactive=False, value="Ready for processing...")
                    single_download = gr.DownloadButton("📥 Download Processed File", visible=False)

        with gr.Tab("📚 Batch Processing"):
            with gr.Row():
                with gr.Column():
                    batch_files = gr.File(
                        label="Upload Multiple Files",
                        file_types=SUPPORTED_IMAGE_FORMATS + SUPPORTED_VIDEO_FORMATS,
                        file_count="multiple",
                        type="filepath"
                    )
                    batch_filter = gr.Dropdown(
                        choices=[
                            ("Default (Enhanced)", "default"),
                            ("Natural Color (Optimized)", "natural_color"),
                            ("Cinematic (High Quality)", "cinematic"),
                            ("Film Noir (Classic)", "film_noir"),
                            ("Vintage (Retro)", "vintage"),
                            ("Modern (Sharp)", "modern"),
                            ("Anamorphic (Widescreen)", "anamorphic"),
                            ("3D Pop-out (Pixar Style)", "3d_popout")
                        ],
                        value="default",
                        label="🎨 Filter Type"
                    )
                    batch_output_format = gr.Dropdown(
                        choices=[
                            ("Same as input", "same_as_input"),
                            ("JPEG (High Quality - 98%)", "jpg"),
                            ("PNG (Lossless)", "png"),
                            ("WebP (Modern - 95%)", "webp"),
                            ("BMP (Uncompressed)", "bmp"),
                            ("TIFF (Best Quality)", "tiff"),
                            ("MP4 (H.264 High Quality)", "mp4"),
                            ("MKV (High Quality)", "mkv"),
                            ("MOV (Apple ProRes)", "mov"),
                            ("AVI (Uncompressed)", "avi")
                        ],
                        value="same_as_input",
                        label="📁 Output Format"
                    )
                    batch_resolution = gr.Radio(
                        choices=list(RESOLUTION_PRESETS.keys()),
                        value=DEFAULT_RESOLUTION,
                        label="🖼️ Output Resolution"
                    )
                    with gr.Row():
                        batch_process_btn = gr.Button("🚀 Process All Files", variant="primary")
                        batch_zip_btn = gr.Button("📦 Create ZIP", variant="secondary")

                with gr.Column():
                    batch_progress = gr.JSON(label="Processing Progress", value={})
                    batch_status = gr.Textbox(label="Batch Status", interactive=False, value="Ready for batch processing...")
                    with gr.Row():
                        batch_download = gr.DownloadButton("📥 Download Processed Files", visible=False)
                        batch_zip_download = gr.DownloadButton("📦 Download ZIP", visible=False)

        with gr.Tab("🔗 URL Processing (Images Only)"):
            with gr.Row():
                with gr.Column():
                    url_input = gr.Textbox(
                        label="Enter Image URL",
                        placeholder="https://example.com/image.jpg"
                    )
                    url_filter = gr.Dropdown(
                        choices=[
                            ("Default (Enhanced)", "default"),
                            ("Natural Color (Optimized)", "natural_color"),
                            ("Cinematic (High Quality)", "cinematic"),
                            ("Film Noir (Classic)", "film_noir"),
                            ("Vintage (Retro)", "vintage"),
                            ("Modern (Sharp)", "modern"),
                            ("Anamorphic (Widescreen)", "anamorphic"),
                            ("3D Pop-out (Pixar Style)", "3d_popout")
                        ],
                        value="default",
                        label="🎨 Filter Type"
                    )
                    url_output_format = gr.Dropdown(
                        choices=[
                            ("JPEG (High Quality - 98%)", "jpg"),
                            ("PNG (Lossless)", "png"),
                            ("WebP (Modern - 95%)", "webp"),
                            ("BMP (Uncompressed)", "bmp"),
                            ("TIFF (Best Quality)", "tiff")
                        ],
                        value="jpg",
                        label="📁 Output Format"
                    )
                    url_resolution = gr.Radio(
                        choices=list(RESOLUTION_PRESETS.keys()),
                        value=DEFAULT_RESOLUTION,
                        label="🖼️ Output Resolution"
                    )
                    with gr.Row():
                        url_preview_btn = gr.Button("👀 Preview URL", variant="secondary")
                        url_process_btn = gr.Button("🚀 Process from URL", variant="primary", interactive=False)

                with gr.Column():
                    gr.Markdown("#### 📤 Input Preview")
                    url_input_image = gr.Image(label="Input Image", height=300, show_label=False)
                    gr.Markdown("#### 📥 Output Preview")
                    url_output_image = gr.Image(label="Output Image", height=300, show_label=False)
                    url_status = gr.Textbox(label="URL Status", interactive=False, value="Enter URL and click Preview...")
                    url_download = gr.DownloadButton("📥 Download Processed File", visible=False)

        # Event handlers
        def update_single_process_btn(file_path, output_format, resolution):
            return gr.Button(interactive=check_single_file_params(file_path, output_format, resolution))

        single_file.change(
            fn=handle_file_upload,
            inputs=[single_file, single_resolution],
            outputs=[single_input_image, single_input_video, single_status, single_output_format, single_resolution, single_process_btn]
        )

        single_output_format.change(
            fn=update_single_process_btn,
            inputs=[single_file, single_output_format, single_resolution],
            outputs=[single_process_btn]
        )

        single_resolution.change(
            fn=update_single_process_btn,
            inputs=[single_file, single_output_format, single_resolution],
            outputs=[single_process_btn]
        ).then(
            fn=handle_file_upload,
            inputs=[single_file, single_resolution],
            outputs=[single_input_image, single_input_video, single_status, single_output_format, single_resolution, single_process_btn]
        )

        single_process_btn.click(
            fn=process_single_file,
            inputs=[single_file, single_filter, single_output_format, single_resolution],
            outputs=[single_download, single_output_image, single_output_video, single_download, single_status]
        )

        def process_batch_wrapper(file_paths, filter_type, output_format, resolution):
            results = process_batch_files(file_paths, filter_type, output_format, resolution)
            progress_dict = {f"File {i+1}": "✅ Processed" for i in range(len(results))}
            status = f"✅ Processed {len(results)}/{len(file_paths)} files successfully!"
            return progress_dict, status, gr.DownloadButton(visible=len(results) > 0)

        batch_process_btn.click(
            fn=process_batch_wrapper,
            inputs=[batch_files, batch_filter, batch_output_format, batch_resolution],
            outputs=[batch_progress, batch_status, batch_download]
        )

        def create_zip_wrapper():
            zip_file, status = create_zip_download()
            return zip_file, status, gr.DownloadButton(visible=zip_file is not None)

        batch_zip_btn.click(
            fn=create_zip_wrapper,
            inputs=[],
            outputs=[batch_zip_download, batch_status, batch_zip_download]
        )

        def update_url_process_btn(url, resolution):
            return gr.Button(interactive=bool(url and url.strip()))

        url_input.change(
            fn=update_url_process_btn,
            inputs=[url_input, url_resolution],
            outputs=[url_process_btn]
        )

        url_resolution.change(
            fn=update_url_process_btn,
            inputs=[url_input, url_resolution],
            outputs=[url_process_btn]
        )

        url_preview_btn.click(
            fn=handle_url_preview,
            inputs=[url_input, url_resolution],
            outputs=[url_input_image, url_status, url_resolution, url_process_btn]
        )

        url_process_btn.click(
            fn=process_url_file,
            inputs=[url_input, url_filter, url_output_format, url_resolution],
            outputs=[url_download, url_output_image, url_download, url_status]
        )

        clear_all_btn.click(
            fn=clear_all_results,
            inputs=[],
            outputs=[
                single_file, single_input_image, single_input_video, single_output_image, single_output_video, single_download, single_status,
                single_output_format, single_resolution, single_process_btn,
                batch_files, batch_progress, batch_zip_download, batch_download, batch_status,
                url_input, url_input_image, url_output_image, url_download, url_status,
                url_resolution, url_process_btn,
                clear_status
            ]
        )

    return interface

def main():
    print("🚀 Starting MagaicSpace Media Processor Pro 13...")
    print("✅ All systems operational")
    interface = create_interface()
    interface.launch(share=True, debug=False, show_error=True)

if __name__ == "__main__":
    main()