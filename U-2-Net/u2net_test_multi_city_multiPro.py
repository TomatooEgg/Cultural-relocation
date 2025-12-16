import os
import sys
import datetime
import json
from skimage import io, transform
import torch
import torchvision
from torch.autograd import Variable
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms

import numpy as np
from PIL import Image
import glob
import argparse
import warnings
import torch.multiprocessing as mp
from multiprocessing import Pool, Process, set_start_method

warnings.filterwarnings('ignore')

from data_loader import RescaleT
from data_loader import ToTensor
from data_loader import ToTensorLab
from data_loader import SalObjDataset

from model import U2NET
from model import U2NETP

def normPRED(d):
    ma = torch.max(d)
    mi = torch.min(d)
    dn = (d - mi) / (ma - mi)
    return dn

def save_output(image_name, pred, d_dir):
    predict = pred.squeeze()
    predict_np = predict.cpu().data.numpy()
    im = Image.fromarray(predict_np * 255).convert("RGB")
    img_name = image_name.split(os.sep)[-1]
    image = io.imread(image_name)
    imo = im.resize((image.shape[1], image.shape[0]), resample=Image.BILINEAR) 
    pb_np = np.array(imo)
    
    aaa = img_name.split(".")
    bbb = aaa[0:-1]
    imidx = bbb[0]
    for i in range(1, len(bbb)):
        imidx = imidx + "." + bbb[i]
    
    final_save_path = os.path.join(d_dir, imidx + ".png")
    imo.save(final_save_path)

def save_into_json(obj, d_path, encoding="utf-8"):
    with open(d_path, "w", encoding=encoding) as json_file:
        json.dump(obj, json_file, indent=4)

def process_city(args, city_name, model, gpu_id):
    city_imgs_path = os.path.join(args.input_image_file, city_name)
    image_dir = city_imgs_path
    prediction_dir = os.path.join(args.output_dir, city_name + '_Salience')
    os.makedirs(prediction_dir, exist_ok=True)
    
    print(f'[{datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}] GPU:{gpu_id} Processing city: {city_name}')
    print(f'GPU:{gpu_id} Input img dir: {image_dir}')
    print(f'GPU:{gpu_id} Output dir: {prediction_dir}')
    
    img_name_list = glob.glob(os.path.join(image_dir, "*"))
    img_name_list.sort()
    
    save_into_json(
        [image_name.split(os.sep)[-1] for image_name in img_name_list],
        os.path.join(args.output_dir, city_name + "_all_images.json"),
    )
    
    test_salobj_dataset = SalObjDataset(
        img_name_list=img_name_list,
        lbl_name_list=[],
        transform=transforms.Compose([RescaleT(320), ToTensorLab(flag=0)]),
    )
    test_salobj_dataloader = DataLoader(
        test_salobj_dataset, batch_size=1, shuffle=False, num_workers=1
    )
    
    crashed_images = []
    for i_test, data_test in enumerate(test_salobj_dataloader):
        if not isinstance(data_test["image"], torch.Tensor):
            crashed_images.append(img_name_list[i_test].split(os.sep)[-1])
            print(f"GPU:{gpu_id} Skip crashed image:", img_name_list[i_test].split(os.sep)[-1])
            continue
        
        img_name = img_name_list[i_test].split(os.sep)[-1]
        aaa = img_name.split(".")
        bbb = aaa[0:-1]
        imidx = bbb[0]
        for i in range(1, len(bbb)):
            imidx = imidx + "." + bbb[i]
        d_dir = prediction_dir
        final_save_path = os.path.join(d_dir, imidx + ".png")
        if os.path.exists(final_save_path):
            print(f'{img_name_list[i_test]} is already')
            continue


        inputs_test = data_test["image"]
        inputs_test = inputs_test.type(torch.FloatTensor)
        
        with torch.no_grad():
            if torch.cuda.is_available():
                inputs_test = inputs_test.cuda(gpu_id)
            d1, d2, d3, d4, d5, d6, d7 = model(inputs_test)
            pred = d1[:, 0, :, :]
            pred = normPRED(pred)
            save_output(img_name_list[i_test], pred, prediction_dir)

            print(f'{img_name_list[i_test]} is predected')
        
        del d1, d2, d3, d4, d5, d6, d7
    
    save_into_json(
        crashed_images, 
        os.path.join(args.output_dir, city_name + "_crashed_images.json")
    )
    print(f'GPU:{gpu_id} Finished city: {city_name}')

def worker(rank, world_size, args, cities):
    gpu_id = rank % torch.cuda.device_count()
    torch.cuda.set_device(gpu_id)
    
    model_name = "u2net"
    model_dir = os.path.join(os.getcwd(), "saved_models", model_name, model_name + ".pth")
    
    if model_name == "u2net":
        model = U2NET(3, 1)
    elif model_name == "u2netp":
        model = U2NETP(3, 1)
    
    if torch.cuda.is_available():
        model.load_state_dict(torch.load(model_dir, map_location=f"cuda:{gpu_id}"))
        model.cuda(gpu_id)
    else:
        model.load_state_dict(torch.load(model_dir, map_location="cpu"))
    model.eval()
    
    print(f"GPU:{gpu_id} Worker started, processing {len(cities)} cities")
    for city_name in cities:
        process_city(args, city_name, model, gpu_id)

def main(args):
    input_state_file = args.input_image_file
    city_name_list = os.listdir(input_state_file)
    city_name_list.sort()
    
    num_gpus = torch.cuda.device_count()
    if num_gpus == 0:
        num_gpus = 1  # Fallback to CPU mode
    
    print(f"Found {num_gpus} GPUs available")
    print(f"Total cities to process: {len(city_name_list)}")
    
    # Split cities among GPUs
    chunk_size = len(city_name_list) // num_gpus
    city_chunks = []
    for i in range(num_gpus):
        start_idx = i * chunk_size
        end_idx = (i + 1) * chunk_size if i < num_gpus - 1 else len(city_name_list)
        city_chunks.append(city_name_list[start_idx:end_idx])
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Start processes
    processes = []
    for rank in range(num_gpus):
        p = mp.Process(
            target=worker,
            args=(rank, num_gpus, args, city_chunks[rank])
        )
        p.start()
        processes.append(p)
    
    for p in processes:
        p.join()
    
    print("All cities processed")

if __name__ == "__main__":
    # Set multiprocessing start method
    try:
        set_start_method('spawn')
    except RuntimeError:
        pass
    
    parser = argparse.ArgumentParser("U2NET Multi-GPU Inference", add_help=True)
    parser.add_argument("--input_image_file", type=str, required=True, 
                       help="Root directory containing city folders")
    parser.add_argument("--output_dir", "-o", type=str, 
                       default="outputs", required=True, 
                       help="Output directory")
    
    args = parser.parse_args()
    main(args)