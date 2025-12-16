import os
import datetime
import json
import argparse
import warnings
import multiprocessing as mp
from multiprocessing import Pool, set_start_method, Lock
import numpy as np
import cv2
from PIL import Image
from detector import detect_faces

warnings.filterwarnings('ignore')

# Global lock for file writing
write_lock = None

def save_into_json(obj, d_path, encoding="utf-8"):
    with open(d_path, "w", encoding=encoding) as json_file:
        json.dump(obj, json_file, indent=4)

def process_image(args, city_name, img_name, city_file_path, input_ori_city_dir, output_txt_path):
    global write_lock
    
    try:
        # Load original image for face detection
        img_name_jpg = img_name.split('.')[0] + '.jpg'
        ori_img_path = os.path.join(input_ori_city_dir, img_name_jpg)
        
        # Check if the image file exists
        if not os.path.exists(ori_img_path):
            return None
        
        with Image.open(ori_img_path) as ori_img:
            # Calculate image dimensions
            width, height  = ori_img.size
            
            # Detect faces in the image
            bounding_boxes, landmarks = detect_faces(ori_img)
            num_faces = len(bounding_boxes)
            ori_img.close()

        # Skip images with no faces or too many faces
        if num_faces == 0 or num_faces > args.num_face_thre:
            return None

        # Calculate face area ratios
        total_ratio = 0
        face_ratio_txt = []
        for box in bounding_boxes:
            x1, y1, x2, y2, score = box
            face_area = (x2 - x1) * (y2 - y1)
            face_ratio = 1.0 * face_area / (height * width)
            face_ratio_txt.append("{:.6f}".format(face_ratio))
            total_ratio += face_ratio
        
        # Calculate average face ratio
        avg_total_ratio = total_ratio / num_faces
        face_ratio_txt.insert(0, "{:.6f}".format(avg_total_ratio) + ' ||')
        
        # Return processing results
        return {
            "img_name": img_name_jpg,
            "width": width,
            "height": height,
            "num_faces": num_faces,
            "face_ratios": face_ratio_txt,
            # No tags available without label.json
        }
    
    except Exception as e:
        print(f"Error processing {img_name} in {city_name}: {str(e)}")
        return None

def process_city(args, city_name):
    city_file_path = os.path.join(args.input_image_dir, city_name)
    
    # Skip non-directory entries
    if not os.path.isdir(city_file_path):
        print(f"Skipping non-directory: {city_name}")
        return {}
    
    input_ori_city_dir = os.path.join(args.input_image_dir, city_name.replace('_Salience', ''))
    
    # Create output file
    output_txt_name = f"{city_name}_subject_face_{args.num_face_thre}.txt"
    output_txt_path = os.path.join(args.output_dir, output_txt_name)

    # Skip if output already exists
    if os.path.exists(output_txt_path):
        print(f"Output file {output_txt_path} already exists. Skipping city {city_name}.")
        return {}
    
    # Write header to output file
    with write_lock:
        with open(output_txt_path, 'w') as txtfile:
            txtfile.write(' || '.join(['img_name', 'img_width', 'img_height', 'num_face', 'avg_ratio & face_ratio']) + '\n')
    
    file_list = os.listdir(city_file_path)
    file_list.sort()
    
    formatted_datetime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f'{formatted_datetime}: Processing city: {city_name} with {len(file_list)} images', flush=True)
    
    # Prepare task arguments for parallel processing
    task_args = [(args, city_name, img_name, city_file_path, input_ori_city_dir, output_txt_path) 
                 for img_name in file_list]
    
    # Process images and collect results
    face_num_dict = {}
    valid_count = 0
    
    # Use process pool for parallel image processing
    with Pool(processes=args.num_processes) as pool:
        results = pool.starmap(process_image, task_args)
    
    # Write results and count face statistics
    for result in results:
        if result:
            # Update face count statistics
            num_faces = result["num_faces"]
            face_num_dict[num_faces] = face_num_dict.get(num_faces, 0) + 1
            valid_count += 1
            
            # Write result to output file
            line = ' || '.join([
                result["img_name"],
                str(result["width"]),
                str(result["height"]),
                str(num_faces),
                ' '.join(result["face_ratios"])
                # No tags column
            ]) + '\n'
            
            with write_lock:
                with open(output_txt_path, 'a') as txtfile:
                    txtfile.write(line)
    
    # Write face count statistics to output file
    with write_lock:
        with open(output_txt_path, 'a') as txtfile:
            txtfile.write('\nnum face in each img: total num of img\n')
            txtfile.write(json.dumps(face_num_dict) + '\n')
    
    print(f'City {city_name} processed: {valid_count}/{len(file_list)} valid images', flush=True)
    return face_num_dict

def main(args):
    global write_lock
    
    # Initialize write lock
    write_lock = Lock()
    
    input_dir = args.input_image_dir
    output_dir = args.output_dir
    os.makedirs(output_dir, exist_ok=True)

    print('====================================================')
    print(datetime.datetime.now().strftime('%Y-%m-%d  %H:%M:%S  %A'))
    print(f'Input mask directory: {input_dir}')
    print(f'Input image directory: {args.input_image_dir}')
    print(f'Output directory: {output_dir}')
    print(f'Number of processes: {args.num_processes}')
    print(f'Binary threshold: {args.binary_threshold}')
    print(f'Face number threshold: {args.num_face_thre}')

    # Get list of cities to process
    city_name_list = [d for d in os.listdir(input_dir) 
                      if os.path.isdir(os.path.join(input_dir, d)) and not d.endswith('.json')]
    city_name_list.sort()
    
    print(f'Found {len(city_name_list)} cities to process')
    
    # Process each city
    total_face_stats = {}
    for city_name in city_name_list:
        city_stats = process_city(args, city_name)
        # Merge face statistics
        for num_faces, count in city_stats.items():
            total_face_stats[num_faces] = total_face_stats.get(num_faces, 0) + count
    
    # Print overall statistics
    print('\nOverall face statistics:')
    for num_faces, count in sorted(total_face_stats.items()):
        print(f'Images with {num_faces} faces: {count}')
    
    print('All cities processed successfully')

if __name__ == "__main__":
    # Set multiprocessing start method
    try:
        set_start_method('spawn')
    except RuntimeError:
        pass
    
    parser = argparse.ArgumentParser("Calculate subject with face detection", add_help=True)
    parser.add_argument("--input_image_dir", type=str, required=True, help="path to original image file")
    parser.add_argument("--output_dir", "-o", 
                        type=str, default="outputs", required=True, help="output directory")
    parser.add_argument("--binary_threshold", type=int, default=50, help="binary threshold")
    parser.add_argument("--num_face_thre", type=int, default=10, help="maximum number of faces to process")
    parser.add_argument("--num_processes", type=int, default=4, help="number of processes to use")
    parser.add_argument("--device", type=str, default="cpu", help="running on cpu only!, default=False")
    
    args = parser.parse_args()
    
    main(args)