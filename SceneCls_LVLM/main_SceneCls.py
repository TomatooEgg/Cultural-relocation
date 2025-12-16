import os
import numpy as np
from icecream import ic
import multiprocessing


import torch
import torchvision.datasets as datasets
import torchvision.transforms as transforms


from mPLUG_inference import inference


os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:256"


if __name__ == '__main__': 
    system_prompt = """
    You will receive an image that requires analysis based on the following three aspects, and conclusions for each, along with the reasoning behind them:
    1. Contains people / Does not contain people, and you must output either #ContainsPeople# or #DoesNotContainPeople# based on your analysis: 
        - Determine if there are any human figures present in the image by looking for human features such as faces, bodies, or other human attributes.
        - If there are human figures, point out the number of people.
    2. Indoors or outdoors, and you must output #Indoors# or #Outdoors# or #UncertainInOut# based on your analysis: 
        - Determine if the image was taken indoors (#Indoors#) or outdoors (#Outdoors#) by considering environmental cues like the presence of walls, ceilings, floors, or natural landscapes likes trees, grass, sky.
        - If the image dose not show any indoor or outdoor elements and is difficult to determine #Indoors# or #Outdoors#, it is marked with #UncertainInOut#.
        - Point out the reasoning process and reason.
    3. Urban or natural landscape, and you must output #Urban# or #Natural# or #MixedUrNa# or #UncertainUrNa# based on your analysis: 
        - Categorize the image as an urban landscape (#Urban#) or a natural landscape (#Natural#) by looking for features that indicate urban development or natural settings, such as street, walls, ceilings, floors, desk, buildings, bridge, grass, tree, sky, river, flower.
        - If the image features both urban development and natural settings, it is marked with #MixedUrNa#.
        - In addition, if a image features a natural scene in the city, such as a building in a garden or park that is designed for public use and enjoyment, it is regarded as a mixture of natural and urban features, and so it is must be marked with #MixedUrNa#.
        - If the image dose not show any Urban or natural settings, it must be marked with #UncertainUrNa#. In addition, if the majority of the image shows food, it must be also marked with #UncertainUrNa#.
        - Point out the reasoning process and reason.
    Please provide specific conclusions for each of the three aspects for each image, explain the reasoning behind each conclusion, and attach the corresponding tags. For example, if the image contains human figures, you can respond with "#ContainsPeople# Reason: Visible human figures". If no human figures are present, respond with "#DoesNotContainPeople# Reason: No human figures are visible". Your analysis will help us better understand and categorize the content of the images.
    """
    # ic(system_prompt)


    structured_prompt = """
    Please analyze the following image: <|image|>, and provide conclusions based on the requirements in the system prompt for the following three aspects, including the reasoning for each conclusion:
    1. Does the image contain any human figures? Explain your reasoning based on the presence of human features.
    2. Was the image taken indoors or outdoors? Explain your conclusion using environmental cues present in the image.
    3. Does the image belong to an urban or natural landscape? Support your answer with features that suggest urban development or natural settings.
    Please provide concise and clear answers for each question, explain the reasoning behind each, and attach corresponding tags from [#ContainsPeople#, #DoesNotContainPeople#] for Aspect 1, [#Indoors#, #Outdoors#, #UncertainInOut#] for Aspect 2, [#Urban#, #Natural#, #MixedUrNa#, #UncertainUrNa#] for Aspect 3.
    """
    # ic(structured_prompt)


    example_prompt = """
    Image Analysis Results must align with the following form:
    for '1. Contains people/Does not contain people', the answer is:
        #ContainsPeople# Reason: Visible human figures with distinct facial features and body shapes. 
        or #DoesNotContainPeople# Reason: No human figures or features are visible in the image.
    for '2. Indoors or outdoors', the answer is: 
        #Indoors# Reason: The presence of walls, ceilings, and artificial lighting suggest an indoor setting. 
        or #Outdoors# Reason: Presence of open sky and natural light indicating an outdoor setting.
        - #UncertainInOut# Reason: The image dose not show any indoor or outdoor elements, and it is too difficult to determine Indoors or Outdoors. Thus, it is marked with UncertainInOut.
    for '3. Urban or natural landscape', the answer is: 
        #NaturalLandscape# Reason: Absence of buildings and presence of dense foliage suggest a natural environment. 
        or #UrbanLandscape# Reason: The image features buildings and other signs of urban development, indicating an urban environment.
        or #MixedUrNa# Reason: The image features both urban development and natural settings, so it is marked with MixedUrNa.
        or #UncertainUrNa# Reason: The image has no features of neither urban development nor natural settings, so it is marked with UncertainUrNa.
    """
    # ic(example_prompt)


    root_data = "/YFCC100M/Citys"
    model_path = "xxx/LLM_VLM_Models/mPLUG-Owl3-7B-241101"
    infer_save_path = r'./scenario_reason'
    os.makedirs(infer_save_path, exist_ok=True)

    normalize = transforms.Normalize(mean=[0.485, 0.456, 0.406] , 
                                     std=[0.229, 0.224, 0.225])
    transform = transforms.Compose(
        [
            transforms.Resize(384),
            transforms.ToTensor(),
        ]
    )
    

    
    eval_dataset = datasets.ImageFolder(root_data, transform)

    # classes (list): List of the class names sorted alphabetically.
    # class_to_idx (dict): Dict with items (class_name, class_index).
    # imgs (list): List of (image path, class_index) tuples
    # classes_list = eval_dataset.classes
    class_to_idx = eval_dataset.class_to_idx
    idx_to_class = {}
    for key in class_to_idx.keys():
        idx_to_class[class_to_idx[key]] = key
    imgs_path_list = eval_dataset.imgs

    select_class = []
    for item in eval_dataset.classes:
        if 'JPN--' in item:
            select_class.append(item)
        if 'Washtenaw' in item:
            select_class.append(item)

    _, class_list = zip(*eval_dataset.imgs)
    class_list = np.array(list(class_list))
    selected_idx = []
    for item in select_class:
        select_item_idx_list = np.where(class_list == class_to_idx[item])[0].tolist()
        print(f'classs {item} has {len(select_item_idx_list)} num imgs, been selected')
        selected_idx.extend(select_item_idx_list)


    selected_idx.sort()
    eval_dataset = torch.utils.data.Subset(eval_dataset, selected_idx)
    imgs_path_list = list(np.array(imgs_path_list)[selected_idx])
    
    num_imgs = len(eval_dataset)
    ic(len(eval_dataset))
    ic(len(imgs_path_list))


    ngpus = torch.cuda.device_count()
    ic(ngpus)
    torch.cuda.empty_cache()

    # 创建进程
    chunks_process = ngpus
    split = np.linspace(0, num_imgs, chunks_process + 1, dtype=int)

    process_list = []
    for proce_idx in range(chunks_process):
        process = multiprocessing.Process(target=inference, 
                                        args=(system_prompt, structured_prompt, example_prompt, 
                                        model_path, infer_save_path, 
                                        idx_to_class, imgs_path_list,
                                        eval_dataset, proce_idx, split,))
        process_list.append(process)
    
    for process in process_list:
        process.start()
    
    for process in process_list:
        process.join()
    
    print('all processes are achieved', flush=True)



    

    

    

    
    

