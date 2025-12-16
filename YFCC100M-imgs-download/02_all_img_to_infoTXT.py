import os
import utils

class City:
    def __init__(self, name) -> None:
        pass



if __name__ == '__main__': 
    # the attribute items in Geo_Decode.txt
    attribute_name_list = [
        "Field Name", "OBJECTID", "Shape", "Join_Count", "TARGET_FID",
        "Field1", "Field2","Field3",
        "UID", 
        "GID_0", "ID_0", "NAME_0", 

        "GID_1", "ID_1", "NAME_1", "VARNAME_1", "NL_NAME_1", "HASC_1", "CC_1", "TYPE_1", 
        "ENGTYPE_1", "VALIDFR_1", "VALIDTO_1", "REMARKS_1", 

        "GID_2", "ID_2", "NAME_2", "VARNAME_2", "NL_NAME_2", "HASC_2", "CC_2", "TYPE_2",
        "ENGTYPE_2", "VALIDFR_2", "VALIDTO_2", "REMARKS_2",

        "GID_3", "ID_3", "NAME_3", "VARNAME_3", "NL_NAME_3", "HASC_3", "CC_3", "TYPE_3",
        "ENGTYPE_3","VALIDFR_3", "VALIDTO_3", "REMARKS_3",

        "GID_4", "ID_4", "NAME_4", "VARNAME_4", "CC_4", "TYPE_4",
        'ENGTYPE_4', 'VALIDFR_4', 'VALIDTO_4', 'REMARKS_4', 'GID_5', 'ID_5', 'NAME_5',
        'CC_5', 'TYPE_5', 'ENGTYPE_5', 'REGION', 'VARREGION', 'zone', 'area',
]
    '''
    A example of geo_info_list:
    geo_info_list[5]: img_name: 000000000.jpg 
    geo_info_list[6]: longitude: -81.804885 
    geo_info_list[7]: latitude: 24.550558 
    geo_info_list[8]: UID (a unique identifier): 10513 

    geo_info_list[9]: GID_0 (notation at Country-level): USA
    geo_info_list[10]: ID_0 (identifier of the country): 243
    geo_info_list[11]: NAME_0 (The full name of the country): United States

    geo_info_list[12]: GID_1 (notation at Province/State-level): USA.10_1
    geo_info_list[13]: ID_1 (identifier of the Province/State): 10
    geo_info_list[14]: NAME_1 (The full name of the Province/State): Florida
    geo_info_list[19]: TYPE_1 (representing Province/State/ Autonomous Region): State

    geo_info_list[24]: GID_2 (notation at City-level): USA.10.44_1
    geo_info_list[25]: ID_2 (identifier of the City): 361
    geo_info_list[26]: NAME_2 (The full name of the City): Monroe
    geo_info_list[31]: TYPE_2 (representing County/City): City
    '''

    source_aws_path =  r'/xxx/xxx/xxx/YFCC100M\AWS'
    source_geo_file = r'/xxx/xxx/xxx/Geo_Decode.txt'
    text_save_path = r'/xxx/xxx/xxx/YFCC100M/txt'


    utils.all_img_info_txt(source_aws_path, source_geo_file, text_save_path)
    

        
            