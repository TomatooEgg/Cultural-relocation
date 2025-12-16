import os
import bz2
import urllib.request
from urllib.request import Request
import random
import time
import sys
import socket
import numpy as np
#设置超时时间为30s
socket.setdefaulttimeout(30)

# 导入geocoders模块

# from geopy.adapters import AioHTTPAdapter
# from geopy.extra.rate_limiter import AsyncRateLimiter

def img_download(url, filename):
    
    # ua = UserAgent()
    # user_agent = ua.random
    # req = urllib.request.Request(url)
    # req.add_header('User-Agent', user_agent)

    # img = urllib.request.urlopen(req, timeout=5)
    # fout = open(filename, 'wb')
    # fout.write(img.read())
    # img.close()
    # fout.close()

    
    img = urllib.request.urlopen(url, timeout=5)
    fout = open(filename, 'wb')
    fout.write(img.read())
    img.close()
    fout.close()



from contextlib import ExitStack
import itertools
# ================== dowload NewYork and Tokyo with geo ===============
def download_aws(proxies, source_aws_path, source_geo_file, save_path, city_list):
    proxy_support = urllib.request.ProxyHandler(proxies)
    opener = urllib.request.build_opener(proxy_support)
    urllib.request.install_opener(opener)
    # reading Metadata file for downloading images
    aws_file_list = os.listdir(source_aws_path)
    aws_file_list = [aws_file for aws_file in aws_file_list if 'yfcc100m_dataset' in aws_file]
    aws_file_path_list = [os.path.join(source_aws_path, aws_file) for aws_file in aws_file_list]

    idx = 0
    with ExitStack() as stack, open(source_geo_file, 'r', encoding='utf-8') as geotxtFile:
        itea_files_list = [stack.enter_context(bz2.open(aws_file_path, "rt")) for aws_file_path in aws_file_path_list]
        inFile = itertools.chain.from_iterable(itea_files_list)
        print(f'===================progress_file start ======================')
        for line in inFile:
            meteData = line.strip().split('\t')
            # merely selecting imgs and excluding videos
            if meteData[22] == '0':
                # selecting imgs with geo info
                if (meteData[10] !='' and meteData[11] !=''):
                    geo_info = geotxtFile.readline()
                    if idx < 0: 
                        pass
                    else:
                        # Read the encoded geographic information to determine whether it is Tokyo or New York
                        geo_info_list = geo_info.strip().split(';')
                        if len(geo_info_list) != 68:
                            idx += 1
                            continue
                        
                        while (int(geo_info_list[5].split('.')[0]) < idx):
                            geo_info = geotxtFile.readline()
                            geo_info_list = geo_info.strip().split(';')
                        # country_geo = geo_info_list[11]
                        # state_geo = geo_info_list[14]
                        city_geo = geo_info_list[26]
                        city_geo = city_geo.replace(' ', '').replace('ō', 'o').replace('ū', 'u')
                        for city in city_list:
                            if city_geo in city.city_name_canditate_en: 
                                longitude = meteData[10]
                                latitude = meteData[11]
                                img_name = str(idx).zfill(9) + '.jpg'
                                capture_device = meteData[5]
                                Date_taken = meteData[3]
                                Date_uploaded = meteData[4]

                                img_name_geo = geo_info_list[5]
                                assert img_name==img_name_geo, f'img_name: {img_name} != img_name_geo: {img_name_geo}'
                                longitude_geo = geo_info_list[6].strip()
                                latitude_geo = geo_info_list[7].strip()
                                tmp = f"longitude: {longitude} != longitude_geo: {longitude_geo}, latitude: {latitude} != latitude_geo: {latitude_geo}"
                                assert float(longitude_geo)==float(longitude), tmp

                                download_url = meteData[14]
                                img_save_file = os.path.join(save_path, city.name)
                                os.makedirs(img_save_file, exist_ok=True)
                                img_save_path = os.path.join(img_save_file, img_name_geo)
                                try:
                                    img_download(download_url, img_save_path)
                                    time.sleep(0.1)
                                    txt_info_path = os.path.join(save_path, city.name + '_info.txt')
                                    meteData_txt = [img_name, longitude, latitude, city_geo, Date_taken, Date_uploaded, capture_device]
                                    with open(txt_info_path, 'a') as txtfile:
                                        txtfile.writelines(' || '.join(meteData_txt) + '\n')
                                        print(f'Image: {img_name} of {city.name} is downloaded')
                                except Exception as e:
                                    print(f"{img_name}: downloading picture fialed! with error: {e}")                     
            idx += 1
            if (idx % 5e5)==0:
                print(f'idx: {idx} is processed')






def all_img_info_txt(source_aws_path, source_geo_file, text_save_path):  
    txt_info_path = os.path.join(text_save_path, 'all_img_info_select.txt')

    # read from Metadata
    aws_file_list = os.listdir(source_aws_path)
    aws_file_list = [aws_file for aws_file in aws_file_list if 'yfcc100m_dataset' in aws_file]
    aws_file_path_list = [os.path.join(source_aws_path, aws_file) for aws_file in aws_file_list]


    idx = 0
    city_dict = {}
    print(f'total city num is {len(list(city_dict.keys()))}')
    with ExitStack() as stack, open(source_geo_file, 'r', encoding='utf-8') as geotxtFile:
        itea_files_list = [stack.enter_context(bz2.open(aws_file_path, "rt")) for aws_file_path in aws_file_path_list]
        inFile = itertools.chain.from_iterable(itea_files_list)
        for line in inFile:
            meteData = line.strip().split('\t')
            # merely selecting imgs and excluding videos
            if meteData[22] == '0':
                # selecting imgs with geo info
                if (meteData[10] !='' and meteData[11] !=''):
                    # geo 读取一行
                    geo_info = geotxtFile.readline()
                    # Read the encoded geographic information 
                    geo_info_list = geo_info.strip().split(';')

                    if len(geo_info_list) != 68:
                        idx += 1
                        continue
                    
                    while (int(geo_info_list[5].split('.')[0]) < idx):
                        geo_info = geotxtFile.readline()
                        geo_info_list = geo_info.strip().split(';')  
                    
                    
                    meta_longitude = meteData[10]
                    meta_latitude = meteData[11]
                    img_name_meta = str(idx).zfill(9) + '.jpg'
                    meta_capture_device = meteData[5]
                    meta_Date_taken = meteData[3]
                    meta_Date_uploaded = meteData[4]
                    download_url = meteData[14]
                    

                    img_name_geo = geo_info_list[5]
                    assert img_name_meta==img_name_geo, f'img_name_meta: {img_name_meta} != img_name_geo: {img_name_geo}'
                    geo_longitude = geo_info_list[6].strip()
                    geo_latitude = geo_info_list[7].strip()
                    tmp = f"{img_name_geo}: meta_longitude: {meta_longitude} != geo_longitude: {geo_longitude}, meta_latitude: {meta_latitude} != geo_latitude: {geo_latitude}"
                    assert float(meta_longitude)==float(geo_longitude), tmp

                    country_name_short_geo = geo_info_list[9]
                    country_name_geo = geo_info_list[11]

                    province_name_short_geo = geo_info_list[12]
                    province_name_geo = geo_info_list[14]

                    city_name_short_geo = geo_info_list[24]
                    city_id_geo = geo_info_list[25]
                    city_name_geo = geo_info_list[26]

                    if city_name_short_geo=='':
                        idx += 1
                        continue
                    
                    if city_name_short_geo not in city_dict:
                        city_dict[city_name_short_geo] = []
                    
                    tmp_list = [img_name_meta, meta_longitude, meta_latitude, meta_capture_device, meta_Date_taken, 
                                meta_Date_uploaded, download_url, 
                                country_name_short_geo, country_name_geo,
                                province_name_short_geo, province_name_geo,
                                city_name_short_geo, city_name_geo
                                ]
                    with open(txt_info_path, 'a', encoding='utf-8') as txtfile:
                        txtfile.writelines(' || '.join(tmp_list) + '\n')
            idx += 1
            if (idx % 5e5)==0: 
                print(f'idx:{idx} is processed')




# ================== dowload NewYork and Tokyo with geo ===============
def download_Michigan_Shiga_txt(proxies, lines, save_img_file, number, split):
    proxy_support = urllib.request.ProxyHandler(proxies)
    opener = urllib.request.build_opener(proxy_support)
    urllib.request.install_opener(opener)

    # if number != 7:
    #     return
    
    # download_num = 500
    start_pos_key = {7:51000}
    if number in start_pos_key:
        download_num = start_pos_key[number]
    else:
        return

    # idx = split[number] + 52300
    start_idx = split[number]
    end_idx = split[number + 1]


    for idx in range(start_idx + download_num, end_idx):
        tmp_list = lines[idx].split(' || ')
        tmp_list = [item.strip() for item in tmp_list]

        img_name_meta, meta_longitude, meta_latitude, \
        meta_capture_device, meta_Date_taken, \
        meta_Date_uploaded, download_url, \
        country_name_short_geo, country_name_geo, \
        province_name_short_geo, province_name_geo, \
        city_name_short_geo, city_name_geo = tmp_list

        if country_name_short_geo == 'NULL':
            continue

        city_file_name = country_name_short_geo + '--' + province_name_geo + '--' + city_name_geo

        save_img_path = os.path.join(save_img_file, city_file_name).encode('utf-8')
        os.makedirs(save_img_path, exist_ok=True)


        img_name_meta = img_name_meta.encode('utf-8')
        save_img = os.path.join(save_img_path, img_name_meta)

        idx_print = ((idx-start_idx) // 100) * 100


        if os.path.exists(save_img):
            time.sleep(0.01)
        else:
            try:
                img_download(download_url, save_img)
                print(f'Image: {city_file_name}--{img_name_meta} with {idx_print}/{end_idx-start_idx} in thresh:{number} is downloaded')
            except Exception as e:
                print(f"Crawl imgs: {img_name_meta} with {idx_print}/{end_idx-start_idx} in thresh:{number} with error: {e}")
            time.sleep(0.21)
            # time.sleep(1.01)

            
            


    

    











                    


    
    

