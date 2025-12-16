


# ========================================================================
# 01_Download_NewYork_Tokyo_Imgs.py for downloadimg imgs of New York and Tokyo from YFCC100M dataset
python 01_Download_NewYork_Tokyo_Imgs.py | tee -a zz_output_NewYork_Tokyo_Imgs.log
# ========================================================================


# ========================================================================
# 02_all_img_to_infoTXT.py for filtering the useful information in the metadata of YFCC100M to download images
# Note that this operation is used to download all images across various locations.
python 02_all_img_to_infoTXT.py 
# ========================================================================


# ========================================================================
# 03_Shiga_Michigan_img_to_txt.py for filtering the useful information in the metadata of YFCC100M to download images from Shiga and Michigan
python 03_Shiga_Michigan_img_to_txt.py 
# ========================================================================


# ========================================================================
# 04_Download_Shiga_Michigan_Imgs.py for downloadimg imgs of Shiga and Michigan from YFCC100M dataset
python 04_Download_Shiga_Michigan_Imgs.py | tee -a zz_output_Shiga_Michigan_Imgs.log
# ========================================================================

