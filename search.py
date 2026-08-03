import os
import mpire
import os
os.environ["OMP_NUM_THREADS"] = "1"
import time
import multiprocessing 
from mpire import WorkerPool
from pprint import pprint
import itertools
import shutil
import random
from multiprocessing import Manager
import os

def get_folders(root):
    return [dirpath for dirpath, _, _ in os.walk(root)]

def get_files(folder_path):
    files = [
        os.path.join(folder_path, f)
        for f in os.listdir(folder_path)
        if os.path.isfile(os.path.join(folder_path, f))
    ]
    return files

def file_search(shared_dict,files_path_list,search_query):
    # files_paths = []
    for files_path in files_path_list:
        for query in search_query:
            if query in files_path:
                my_dict = {"query":query,"files_path":files_path}
                shared_dict[query] = shared_dict.get(query, []) + [files_path]
    return True

def searches(main_folder_path, search_query, progress_bar):
    search_query = list(set(search_query))
    num_cores = max(multiprocessing.cpu_count()//2,1)

    results = []
    temp_results = get_folders(main_folder_path)
    for tmp_result in temp_results:
        my_dict = {
            "folder_path":tmp_result
        }
        results.append(my_dict)
    with WorkerPool(n_jobs=num_cores,daemon=False) as pool:
        if not progress_bar:
            results = pool.map(get_files, results, progress_bar=not progress_bar)
        else:
            results = pool.map(get_files, results, progress_bar=progress_bar)

    results2 = []
    for res in results:
        my_dict = {
            "files_path_list":res,
            "search_query":search_query
        }
        results2.append(my_dict)
    with Manager() as manager:
        shared_dict = manager.dict()
        with WorkerPool(n_jobs=num_cores,shared_objects=shared_dict,daemon=False) as pool:
            if not progress_bar:
                results = pool.map(file_search, results2, progress_bar=not progress_bar)
            else:
                results = pool.map(file_search, results2, progress_bar=not progress_bar)

        result_dict = dict(shared_dict)
        return {"search_queries":list(result_dict.keys()),"results":result_dict}


# if __name__ == "__main__":
#     main_folder_path = r"C:\\Users\\gprak\\Downloads"
#     search_query = ["test","test1"]
#     progress_bar = True
#     results = searches(main_folder_path, search_query, progress_bar)
#     pprint(results)
