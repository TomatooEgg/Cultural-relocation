


# ========================================================================
# Cal_subject_face_multi_city_multi_processer.py for calculating Facial prominence
python Cal_subject_face_multi_city_multi_processer.py 
--input_image_dir ./YFCC100M/Citys 
--output_dir "./YFCC100MCitys_res/Subject_face" 
--binary_threshold 50 
--num_processes 2 
| tee -a zz_subject_face.log 
# ========================================================================




