from utils import download_aws


class City:    
    def __init__(self, name, districts=None) -> None:
        assert isinstance(name, str)
        self.name = str(name).replace(' ', '').replace('ō', 'o').replace('ū', 'u')
        if districts is not None:
            self.districts = list(map(lambda x: x.replace(' ', '').replace('ō', 'o').replace('ū', 'u'), 
                                      districts))
            self.city_name_canditate_en = set(self.districts + [self.name])
        else:
            self.districts = None
            self.city_name_canditate_en = set([self.name])
        return

if __name__ == '__main__': 
    # The administrative level of Tokyo is 'Province', which contains multiple 'City' level districts.
    Tokyo_districts = ['Adachi', 'Arakawa', 'Itabashi', 'Edogawa', 'Ota', 'Katsushika', 
                      'Kita', 'Koto', 'Shinagawa', 'Shibuya', 'Shinjuku', 'Suginami', 
                      'Sumida', 'Setagaya', 'Taito', 'Chuo', 'Chiyoda', 'Toshima', 'Nakano', 
                      'Nerima', 'Bunkyo', 'Minato', 'Meguro']
    NewYork = City('New York')
    Tokyo = City('Tokyo', districts=Tokyo_districts)

    # source_aws_path is the path where yfcc100m_dataset-0.bz2 files are stored
    source_aws_path =  r'/xxx/xxx/xxx/YFCC100M/AWS'

    # Geo_Decode.txt is the information of administrative levels attained by the Spatial Join technique within the ArcGIS 10.8 environment (Esri, Redlands, CA)
    source_geo_file = r'xxx/YFCC100M/Geo_Decode.txt'
    save_path = r'./YFCC100M/Citys/NewYork_Tokyo_Imgs'

    proxies = {
        'http': 'http://127.0.0.1:7890',
        'https': 'http://127.0.0.1:7890'
    }

    download_aws(proxies, source_aws_path, source_geo_file, save_path, city_list=[NewYork, Tokyo])






