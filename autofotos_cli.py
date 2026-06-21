import os
import sys
import cv2
import argparse
from pathlib import Path
from tqdm import tqdm
from ultralytics import YOLO

def format_timestamp(seconds):
    seconds = int(round(seconds))
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    
    if h > 0:
        return f"{h:02d}h{m:02d}m{s:02d}s"
    else:
        return f"{m:02d}m{s:02d}s"

def get_yolo_model():
    script_dir = Path(__file__).parent
    local_path = script_dir / "yolo11n.pt"
    
    if local_path.exists():
        print(f"Cargando modelo local: {local_path}")
        return YOLO(str(local_path))
    else:
        print("Modelo local 'yolo11n.pt' no encontrado. Descargando modelo base 'yolov8n.pt'...")
        return YOLO("yolov8n.pt")

def parse_args():
    parser = argparse.ArgumentParser(description="AutoFotos CLI - Extrae fotos de personas de un vídeo.")
    parser.add_argument("--video", type=str, help="Ruta al archivo de vídeo")
    parser.add_argument("--interval", type=float, default=5.0, help="Intervalo en segundos para analizar el vídeo (por defecto: 5.0)")
    parser.add_argument("--conf", type=float, default=0.4, help="Umbral de confianza para la detección de personas (0.0 a 1.0, por defecto: 0.4)")
    parser.add_argument("--mode", type=str, choices=["crop", "full"], default="crop", help="Modo de guardado: 'crop' (recortar persona) o 'full' (guardar frame completo)")
    parser.add_argument("--output", type=str, default="fotos", help="Carpeta de salida para guardar las fotos (por defecto: 'fotos')")
    
    if len(sys.argv) == 1:
        return None
    return parser.parse_args()

def run_interactive():
    print("\n" + "=" * 50)
    print("          AUTOFOTOS")
    print("=" * 50)
    
    video = input("Introduce la ruta del vídeo: ").strip().strip('"')
    while not video or not os.path.exists(video):
        print(f"Error: El archivo '{video}' no existe o la ruta es incorrecta.")
        video = input("Introduce la ruta del vídeo: ").strip().strip('"')
        
    interval_str = input("Intervalo de análisis en segundos (por defecto 5.0): ").strip()
    try:
        interval = float(interval_str) if interval_str else 5.0
    except ValueError:
        interval = 5.0
        print("Valor no válido. Se usará 5.0 segundos.")
    
    conf_str = input("Umbral de confianza para detección [0.1 - 0.9] (por defecto 0.4): ").strip()
    try:
        conf = float(conf_str) if conf_str else 0.4
    except ValueError:
        conf = 0.4
        print("Valor no válido. Se usará 0.4.")
        
    mode = input("Modo de guardado [crop = recortar persona, full = fotograma completo] (por defecto crop): ").strip().lower()
    if mode not in ["crop", "full"]:
        mode = "crop"
        
    output = input("Carpeta de salida (por defecto 'fotos'): ").strip()
    if not output:
        output = "fotos"
        
    return video, interval, conf, mode, output

def process_video(video_path, interval, conf, mode, output_dir):
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    
    try:
        model = get_yolo_model()
    except Exception as e:
        print(f"Error al cargar el modelo de detección: {e}")
        return
        
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: No se pudo abrir el archivo de vídeo '{video_path}'")
        return
        
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if fps <= 0 or total_frames <= 0:
        print("Error: No se pudo leer la duración del vídeo.")
        cap.release()
        return
        
    duration = total_frames / fps
    print(f"\nProcesando vídeo: {Path(video_path).name}")
    print(f"Las imágenes se guardarán en: {out_path.resolve()}\n")
    
    target_seconds = []
    t = 0.0
    while t < duration:
        target_seconds.append(t)
        t += interval
        
    saved_count = 0
    video_stem = Path(video_path).stem
    
    for sec in tqdm(target_seconds, desc="Progreso del vídeo"):
        frame_idx = int(sec * fps)
        if frame_idx >= total_frames:
            break
            
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret or frame is None:
            continue
            
  
        results = model(frame, classes=[0], conf=conf, verbose=False)
        
        if len(results) > 0:
            boxes = results[0].boxes
            if len(boxes) > 0:
                h_img, w_img = frame.shape[:2]
                time_str = format_timestamp(sec)
                
                if mode == "full":
                  
                    frame_draw = frame.copy()
                    for idx, box in enumerate(boxes):
                        xyxy = box.xyxy[0].cpu().numpy().astype(int)
                        cv2.rectangle(frame_draw, (xyxy[0], xyxy[1]), (xyxy[2], xyxy[3]), (0, 255, 0), 2)
                        
                    filename = f"{video_stem}_{time_str}.jpg"
                    filepath = out_path / filename
                    cv2.imwrite(str(filepath), frame_draw)
                    saved_count += 1
                else:
                    for idx, box in enumerate(boxes):
                        xyxy = box.xyxy[0].cpu().numpy().astype(int)
                        x1, y1, x2, y2 = xyxy
                        
                        pad_w = int((x2 - x1) * 0.1)
                        pad_h = int((y2 - y1) * 0.1)
                        
                        x1_p = max(0, x1 - pad_w)
                        y1_p = max(0, y1 - pad_h)
                        x2_p = min(w_img, x2 + pad_w)
                        y2_p = min(h_img, y2 + pad_h)
                        
                        crop = frame[y1_p:y2_p, x1_p:x2_p]
                        if crop.size > 0:
                            filename = f"{video_stem}_{time_str}_p{idx+1}.jpg"
                            filepath = out_path / filename
                            cv2.imwrite(str(filepath), crop)
                            saved_count += 1
                            
    cap.release()
    print(f"\nProcesamiento completado.")

def main():
    args = parse_args()
    if args is None:
        video, interval, conf, mode, output = run_interactive()
        process_video(video, interval, conf, mode, output)
    else:
        if not args.video:
            print("Error: Se requiere especificar la ruta del vídeo")
            sys.exit(1)
        if not os.path.exists(args.video):
            print(f"Error: El archivo de vídeo '{args.video}' no existe.")
            sys.exit(1)
        process_video(args.video, args.interval, args.conf, args.mode, args.output)

if __name__ == "__main__":
    main()
