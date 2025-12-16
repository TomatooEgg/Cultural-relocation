

from utils import download_Michigan_Shiga_txt

import numpy as np
import multiprocessing



if __name__ == '__main__': 

    proxies = {
        'http': 'http://127.0.0.1:7890',
        'https': 'http://127.0.0.1:7890'
    }

    source_info_select_txt = r'/xxx/xxx/xxx/txt/all_img_info_city_Shiga_Michigan.txt'
    save_img_file = r'./YFCC100M/Citys/Michigan_Shiga_Imgs'

    num_cpu = multiprocessing.cpu_count()
    print(num_cpu)

    # Creating processes
    with open(source_info_select_txt, 'r', encoding='utf-8') as infotxtFile:
        lines = infotxtFile.readlines()
    
    total_num = len(lines)
    chunks_process = 8
    split = np.linspace(0, total_num, chunks_process + 1, dtype=int)


    process_list = []
    for number in range(chunks_process):
        process = multiprocessing.Process(target=download_Michigan_Shiga_txt, 
                                        args=(proxies, lines, save_img_file, number, split,))
        process_list.append(process)

    # Start the process
    for process in process_list:
        process.start()

    # Wait for all processes to complete
    for process in process_list:
        process.join()

    print('all processes are achieved')
    
