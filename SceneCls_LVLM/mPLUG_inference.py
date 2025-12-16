import os
import torch
import torchvision.transforms as transforms
from PIL import Image
from transformers import AutoConfig, AutoModel
from transformers import AutoTokenizer, AutoProcessor
from decord import VideoReader, cpu  # pip install decord
from icecream import ic

import time




def inference(system_prompt, structured_prompt, example_prompt, 
              model_path, infer_save_path, 
              idx_to_class, imgs_path_list,
              eval_dataset, proce_idx, split):
    #==================================================================
    # for datasets
    unloader = transforms.ToPILImage()



    start_idx = split[proce_idx]
    end_idx = split[proce_idx + 1]

    start_img_name = {0:'000000000.jpg', 1:'000000000.jpg', 2:'000000000.jpg', 3:'000000000.jpg'}

    eval_dataset_idx = torch.utils.data.Subset(eval_dataset, range(start_idx, end_idx))

    print(len(eval_dataset_idx))



    data_loader_idx = torch.utils.data.DataLoader(
                        dataset = eval_dataset_idx, 
                        batch_size = 1, 
                        shuffle = False)

    #==================================================================
    # for load model
    device = 'cuda:' + str(proce_idx)

    config = AutoConfig.from_pretrained(model_path, trust_remote_code=True)
    if proce_idx==0:
        ic(config)
    
    model = AutoModel.from_pretrained(
        model_path,
        attn_implementation = "sdpa",
        torch_dtype = torch.bfloat16,
        trust_remote_code=True,
        device_map = device,
    )
    model.eval().to(device)

    tokenizer = AutoTokenizer.from_pretrained(model_path)
    processor = model.init_processor(tokenizer)

    #==================================================================
    # for inference
    end = time.time()
    for i, (image, label) in enumerate(data_loader_idx):
        idx = i + start_idx

        img_name = os.path.basename(imgs_path_list[idx][0])

        if img_name <= start_img_name[proce_idx]:
            print(f'{img_name} has been process, to next')
            continue

        image = image.squeeze(0)
        image = unloader(image)

        messages = [
            {
                "role": "system",
                "content": f"{system_prompt}",
            },
            {
                "role": "user",
                "content": f"{structured_prompt}",
            },
            {   "role": "assistant", 
                "content": f"{example_prompt}",
            },
        ]

        inputs = processor(messages, images=[image])
        inputs = inputs.to(device)

        rate = 'process idx is: {:d}-{:.3f}%, now num: {:d}, total num: {:d}'.format(proce_idx ,i / (end_idx-start_idx) * 100, i, end_idx-start_idx)
        token_count = inputs["input_ids"].size(1)
        ic(rate, img_name, token_count)


        
        inputs.update(
            {
                "tokenizer": tokenizer,
                "max_new_tokens": 512,
                "decode_text": True,
            }
        )
        g = model.generate(**inputs)

        
        city_name = idx_to_class[label.item()]
        txt_path = os.path.join(infer_save_path, city_name +  f'_{str(proce_idx)}.txt')
        
        print(imgs_path_list[idx][0], flush=True)
        print(g, flush=True)
        

        with open(txt_path, 'a') as txtfile:
            txtfile.writelines(img_name + '\n')
            txtfile.writelines(g[0].strip().replace('\n\n', '\n').replace('\n   - ', '. '))
            txtfile.writelines('\n')
        print(f'total spend time is {(time.time() - end)/3600} hours')
        print()
